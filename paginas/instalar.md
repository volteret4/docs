---
title: Antes de instalar
description: Lo que tienen en común casi todos los proyectos
weight: 900
menuPre: '<i class="fa-fw fas fa-download"></i> '
---

Cada proyecto tiene su apartado **Instalación**, con los comandos exactos. Esto es lo que se repite en casi todos.

## ¿Hace falta instalar algo?

Si la página del proyecto tiene el botón **Abrir la web**, puedes probarlo sin instalar nada. En las versiones para navegador, tus datos y tus claves se guardan solo en tu navegador.

Instálalo si quieres usar tu propia colección, tus cuentas o que se actualice solo.

## Requisitos

| Tipo de proyecto | Qué necesitas |
|---|---|
| Servicios con web (la mayoría) | [Docker](https://docs.docker.com/engine/install/) con `docker compose`, y `git` |
| Webs estáticas y juegos | `git` y Python 3, para servir la carpeta |
| Blogs | `git` y [Hugo](https://gohugo.io/installation/) en su edición extendida |
| Scripts | `git` y Python 3 o Bash |

## Los pasos de siempre

1. **Clona el repo** y entra en su carpeta.
2. **Copia `.env.example` a `.env`** y rellénalo. Cada variable está explicada dentro o en el README. No subas nunca ese fichero.
3. **Arranca** con `docker compose up -d --build`.
4. **Abre la web** en `http://localhost:<puerto>`.

Para actualizar, desde la carpeta del proyecto:

```bash
git pull && docker compose up -d --build
```

Para pararlo:

```bash
docker compose down
```

## Varios a la vez

Muchos proyectos forman parte de [tumtumpa](/tumtumpa/tumtumpa-web), que tiene un instalador: eliges los módulos de una lista y él los clona, te pregunta las variables y los arranca.

## Tareas automáticas

Los que se actualizan solos traen un segundo contenedor, [Ofelia](https://github.com/mcuadros/ofelia), que lanza sus tareas a la hora indicada en `docker-compose.yml`. Necesita leer el socket de Docker. Si no lo quieres:

```bash
docker compose stop ofelia
```

## Seguridad

Casi todos están pensados para tu red local y no tienen usuarios ni contraseña. No los abras a internet sin un proxy con autenticación delante, o usa una VPN como Tailscale.

## La API de Last.fm

Desde diciembre de 2026, Last.fm solo deja leer datos con una cuenta Pro. Los proyectos que lo permiten usan [ListenBrainz](https://listenbrainz.org/) en su lugar, que es gratis; el README de cada uno lo indica.
