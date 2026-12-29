#!/usr/bin/env python3
"""Genera content/ a partir de proyectos.yml y del README de cada repo.

El README es la única fuente: para corregir una página, se corrige el README.
Si el repo tiene abierto un PR desde RAMA_REVISION, se enseña el README de esa rama,
con un aviso, para poder revisarlo aquí antes de aceptarlo.

Uso: python3 herramientas/generar.py     (GITHUB_TOKEN opcional: sin él, sin aviso de PR)
"""
import json
import os
import re
import shutil
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import yaml

RAIZ = Path(__file__).resolve().parent.parent
SALIDA = RAIZ / 'content'
RAMA_REVISION = 'tarea/documentacion-proyectos'
TOKEN = os.environ.get('GITHUB_TOKEN', '')


def pide(url, token=False):
    """Texto de la URL, o None si no existe. Reintenta los fallos de red."""
    cab = {'User-Agent': 'docs-generador'}
    if token and TOKEN:
        cab['Authorization'] = f'Bearer {TOKEN}'
    for intento in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=cab), timeout=30) as r:
                return r.read().decode('utf-8', 'replace')
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            if intento == 2 or e.code in (401, 403):
                raise
        except OSError:
            if intento == 2:
                raise
        time.sleep(2 * (intento + 1))


def slug(repo):
    return repo.lstrip('-').lower().replace('.', '-')


def pr_abierto(usuario, repo):
    if not TOKEN:
        return None
    q = urllib.parse.urlencode({'state': 'open', 'head': f'{usuario}:{RAMA_REVISION}'})
    prs = json.loads(pide(f'https://api.github.com/repos/{usuario}/{repo}/pulls?{q}', token=True) or '[]')
    return prs[0]['html_url'] if prs else None


def fuera_de_codigo(texto, f):
    """Aplica f a cada línea que no esté dentro de un bloque de código."""
    sal, valla = [], None
    for linea in texto.split('\n'):
        m = re.match(r'\s*(`{3,}|~{3,})', linea)
        if m:
            if valla is None:
                valla = m[1][:3]
            elif m[1].startswith(valla):
                valla = None
            sal.append(linea)
        else:
            sal.append(linea if valla else f(linea))
    return '\n'.join(sal)


def adapta(texto, usuario, repo):
    """README de GitHub → página: sin el título (lo pone la web) y con los enlaces relativos resueltos."""
    base = f'https://github.com/{usuario}/{repo}'
    crudo = f'https://raw.githubusercontent.com/{usuario}/{repo}/HEAD'
    titulos = []
    fuera_de_codigo(texto, lambda l: titulos.append(l) or l if re.match(r'# ', l) else l)
    visto = [False]

    def enlace(m):
        imagen, txt, url = m[1], m[2], m[3]
        if re.match(r'[a-z][a-z0-9+.-]*:|#|//', url, re.I):
            return m[0]
        ruta = url.lstrip('./')
        return f'{imagen}[{txt}]({crudo}/{ruta})' if imagen else f'[{txt}]({base}/blob/HEAD/{ruta})'

    def linea(l):
        if re.match(r'# ', l) and not visto[0]:
            visto[0] = True
            return ''
        if len(titulos) > 1 and re.match(r'#{1,5} ', l):
            l = '#' + l                       # varios títulos de primer nivel: baja uno todo
        l = re.sub(r' · \[Documentación\]\(https://volteret4\.github\.io/docs/[^)]*\)', '', l)
        return re.sub(r'(!?)\[((?:[^\[\]]|\[[^\]]*\])*)\]\(([^)\s]+)\)', enlace, l)

    texto = fuera_de_codigo(texto.replace('\r\n', '\n'), linea)
    return re.sub(r'\{\{([<%])(.*?)([>%])\}\}', r'{{\1/*\2*/\3}}', texto).strip()


def cabecera(**campos):
    return '---\n' + yaml.safe_dump(campos, allow_unicode=True, sort_keys=False) + '---\n\n'


def boton(texto, url, icono, estilo='default'):
    return f'{{{{% button href="{url}" icon="{icono}" style="{estilo}" %}}}}{texto}{{{{% /button %}}}}'


def pagina(usuario, seccion, peso, p):
    repo = p['repo']
    pr = pr_abierto(usuario, repo)
    rama = RAMA_REVISION if pr else 'HEAD'
    readme = pide(f'https://raw.githubusercontent.com/{usuario}/{urllib.parse.quote(repo)}/{rama}/README.md')
    botones = []
    if p.get('web'):
        botones.append(boton('Abrir la web', p['web'], 'globe', 'primary'))
    botones.append(boton('Código', f'https://github.com/{usuario}/{repo}', 'fab fa-github'))
    botones += [boton(t, u, 'book') for t, u in p.get('extra', [])]
    cuerpo = cabecera(title=p.get('titulo', repo), description=p['resumen'], weight=peso, url=f'/proyectos/{slug(repo)}/')
    cuerpo += ' '.join(botones) + '\n\n'
    if pr:
        cuerpo += f'> [!info] Texto en revisión\n> Viene de un [cambio pendiente de aceptar]({pr}) en el README.\n\n'
    cuerpo += adapta(readme, usuario, repo) if readme else 'Este repo aún no tiene README.'
    destino = SALIDA / seccion / f'{slug(repo)}.md'
    destino.write_text(cuerpo + '\n')
    return repo, bool(readme), bool(pr)


def indices(cat):
    secs = cat['secciones']
    total = sum(len(s['proyectos']) for s in secs)
    t = cabecera(title='Documentación', description='Qué hace cada proyecto, cómo instalarlo y cómo usarlo')
    t += f'Qué hace cada uno de mis {total} proyectos públicos, cómo instalarlo y cómo usarlo. Muchos tienen una versión en la web que se puede probar sin instalar nada.\n\n'
    for s in secs:
        t += f'### [{s["titulo"]}](/{s["id"]})\n\n{s["intro"]}\n\n'
        t += ' · '.join(f'[{p.get("titulo", p["repo"])}](/{s["id"]}/{slug(p["repo"])})' for p in s['proyectos']) + '\n\n'
    t += '### Más información\n\n- [Antes de instalar](/instalar): lo que tienen en común casi todos.\n- [Otras documentaciones](/otras): las webs que ya existían.\n'
    (SALIDA / '_index.md').write_text(t)

    for n, s in enumerate(secs, 1):
        t = cabecera(title=s['titulo'], description=s['intro'], weight=n * 10, menuPre=f'<i class="fa-fw fas fa-{s["icono"]}"></i> ')
        t += s['intro'] + '\n\n| Proyecto | Qué hace | Web |\n|---|---|---|\n'
        for p in s['proyectos']:
            web = f'[abrir]({p["web"]})' if p.get('web') else ''
            t += f'| [{p.get("titulo", p["repo"])}](/{s["id"]}/{slug(p["repo"])}) | {p["resumen"]} | {web} |\n'
        (SALIDA / s['id'] / '_index.md').write_text(t)

    t = cabecera(title='Otras documentaciones', description='Webs de documentación que ya existían', weight=910, menuPre='<i class="fa-fw fas fa-link"></i> ')
    t += 'Webs con más detalle sobre algunos proyectos. Siguen en su sitio.\n\n| Web | Qué cuenta | Repo |\n|---|---|---|\n'
    t += ''.join(f'| [{n}]({w}) | {d} | [código]({r}) |\n' for n, w, r, d in cat['otras'])
    (SALIDA / 'otras.md').write_text(t)


def main():
    cat = yaml.safe_load((RAIZ / 'proyectos.yml').read_text())
    if SALIDA.exists():
        shutil.rmtree(SALIDA)
    trabajos = []
    for s in cat['secciones']:
        (SALIDA / s['id']).mkdir(parents=True)
        trabajos += [(cat['usuario'], s['id'], i * 10, p) for i, p in enumerate(s['proyectos'], 1)]
    slugs = [slug(t[3]['repo']) for t in trabajos]
    if repes := {x for x in slugs if slugs.count(x) > 1}:
        sys.exit(f'Direcciones repetidas: {repes}')
    with ThreadPoolExecutor(8) as ex:
        res = list(ex.map(lambda t: pagina(*t), trabajos))
    indices(cat)
    shutil.copytree(RAIZ / 'paginas', SALIDA, dirs_exist_ok=True)
    print(f'{len(res)} páginas, {sum(r[2] for r in res)} con el README en revisión')
    if sin := [r[0] for r in res if not r[1]]:
        print('Sin README:', ', '.join(sin))


if __name__ == '__main__':
    main()
