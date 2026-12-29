#!/usr/bin/env bash
# Lista o acepta los PR de README abiertos desde la rama de la tarea de documentación.
#   readmes_pendientes.sh                     lista
#   readmes_pendientes.sh --aceptar           mergea todos (pide confirmación)
#   readmes_pendientes.sh --aceptar REPO...   mergea solo esos
set -euo pipefail
usuario=volteret4
rama=tarea/documentacion-proyectos

mapfile -t prs < <(gh search prs --owner "$usuario" --state open --head "$rama" --limit 200 \
    --json repository,url -q '.[] | "\(.repository.name) \(.url)"' | sort)
[[ ${#prs[@]} -gt 0 ]] || { echo 'No hay README pendientes.'; exit 0; }

if [[ ${1:-} != --aceptar ]]; then
    printf '%s\n' "${prs[@]}"
    echo "${#prs[@]} pendientes"
    exit 0
fi
shift

elegidos=()
for pr in "${prs[@]}"; do
    [[ $# -eq 0 || " $* " == *" ${pr%% *} "* ]] && elegidos+=("${pr#* }")
done
[[ ${#elegidos[@]} -gt 0 ]] || { echo 'Ninguno coincide.'; exit 1; }
read -rp "¿Aceptar ${#elegidos[@]} PR? [s/N] " r
[[ $r == [sS] ]] || exit 0
for url in "${elegidos[@]}"; do
    # Solo README: si el PR toca algo más, no se acepta desde aquí
    if [[ $(gh pr diff "$url" --name-only) != README.md ]]; then
        echo "SALTADO (cambia algo más que el README): $url"
        continue
    fi
    gh pr merge "$url" --squash --delete-branch && echo "aceptado $url" || echo "FALLÓ $url"
done
gh workflow run publicar.yml -R "$usuario/docs"
