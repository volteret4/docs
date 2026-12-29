# docs

Documentación de todos mis proyectos públicos en una sola web: qué hace cada uno, cómo se instala y cómo se usa.

**[Instalación](#instalación)** · **[Uso](#uso)** · **[Ver la web](https://volteret4.github.io/docs/)**

Cada página se genera a partir del README de su repo, así que no hay textos duplicados: para corregir una página, se corrige el README del proyecto. Está hecha con [Hugo](https://gohugo.io/) y el tema [Relearn](https://mcshelby.github.io/hugo-theme-relearn/).

## Instalación

Necesitas Python 3 con PyYAML y Hugo en su edición extendida (0.170 o posterior).

```bash
git clone --recurse-submodules https://github.com/volteret4/docs.git && cd docs
```

```bash
python3 herramientas/generar.py && hugo server
```

Se abre en <http://localhost:1313/docs/>.

## Uso

**Versión pública:** <https://volteret4.github.io/docs/>. Tiene buscador y un menú por temas.

### Añadir un proyecto

Añade una línea a su sección de [`proyectos.yml`](proyectos.yml) y sube el cambio. Solo repos públicos.

### Cambiar una página

| Qué | Dónde |
|---|---|
| El texto de un proyecto | El README de su repo |
| Título, resumen, botones y sección | [`proyectos.yml`](proyectos.yml) |
| Páginas propias, como «Antes de instalar» | [`paginas/`](paginas/) |

GitHub Actions vuelve a publicar la web en cada push y cada madrugada. Para no esperar:

```bash
gh workflow run publicar.yml -R volteret4/docs
```

### README en revisión

Si un repo tiene abierto un PR desde la rama `tarea/documentacion-proyectos`, la web enseña ese README con un aviso, para leerlo antes de aceptarlo. Para aceptarlos:

```bash
herramientas/readmes_pendientes.sh
```

Lista los PR abiertos. Con `--aceptar` los mergea todos, y con `--aceptar REPO...`, solo esos.
