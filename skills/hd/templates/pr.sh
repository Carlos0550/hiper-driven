#!/usr/bin/env bash
set -uo pipefail

remoto="${HD_REMOTO:-origin}"
intervalo="${HD_INTERVALO:-60}"
tope_min="${HD_TOPE_MIN:-120}"
espera_checks="${HD_ESPERA_CHECKS:-5}"

uso() {
  echo "uso: pr.sh abrir <base> <rama> <título> <archivo del cuerpo> <normal|riesgo-alto> [pedido textual del humano]" >&2
  echo "     pr.sh vigilar <pr>" >&2
  echo "     pr.sh cerrar <pr> <base> <sha> <sha-base> [--ok <respuesta textual del humano>]" >&2
  echo "     pr.sh produccion <pr> <productiva> <sha> <sha-productiva> <pedido textual del humano> [borrar-rama]" >&2
  exit 2
}

etiqueta_riesgo="hd:riesgo-alto"

campo() { gh pr view "$1" --json "$2" --jq ".$2" 2>/dev/null; }
riesgo_alto() { gh pr view "$1" --json labels --jq '.labels[].name' 2>/dev/null | grep -qx "$etiqueta_riesgo"; }
punta_base() { git ls-remote "$remoto" "refs/heads/$1" | cut -f1; }

protegida() {
  case "$(printf '%s' "$1" | tr '[:upper:]' '[:lower:]')" in
    main|master|prod|production|produccion) return 0 ;;
    *) return 1 ;;
  esac
}

estado_checks() {
  local buckets
  buckets="$(gh pr checks "$1" --json bucket --jq '.[].bucket' 2>/dev/null)"
  if [ -z "$buckets" ]; then echo ninguno
  elif grep -qE '^(fail|cancel)$' <<<"$buckets"; then echo rojo
  elif grep -q '^pending$' <<<"$buckets"; then echo pendiente
  elif grep -q '^pass$' <<<"$buckets"; then echo verde
  else echo ninguno
  fi
}

vigilar() {
  local pr="$1" base base_sha base_ahora sha sha_verde="" vacios=0 fin
  base="$(campo "$pr" baseRefName)"
  [ -n "$base" ] || { echo "ERROR no se pudo leer el PR $pr"; exit 1; }
  base_sha="$(punta_base "$base")"
  fin=$(( $(date +%s) + tope_min * 60 ))
  while [ "$(date +%s)" -lt "$fin" ]; do
    case "$(campo "$pr" state)" in
      MERGED) echo "YA_MERGEADO"; exit 0 ;;
      CLOSED) echo "CERRADO_SIN_MERGE"; exit 1 ;;
    esac
    [ "$(campo "$pr" mergeable)" = "CONFLICTING" ] && { echo "CONFLICTO con $base"; exit 1; }
    base_ahora="$(punta_base "$base")"
    if [ -n "$base_sha" ] && [ -n "$base_ahora" ] && [ "$base_ahora" != "$base_sha" ]; then
      echo "BASE_AVANZO: $base cambió durante la corrida"
      exit 1
    fi
    sha="$(campo "$pr" headRefOid)"
    case "$(estado_checks "$pr")" in
      rojo)
        echo "ROJO $sha"
        gh pr checks "$pr" --json name,bucket,link \
          --jq '.[] | select(.bucket == "fail" or .bucket == "cancel") | "\(.name) \(.link)"'
        exit 1 ;;
      verde)
        if [ -n "$sha" ] && [ "$sha" = "$sha_verde" ]; then
          if protegida "$base"; then
            echo "VERDE: pr.sh produccion $pr $base $sha $base_sha \"<pedido textual del humano>\""
          elif riesgo_alto "$pr"; then
            echo "VERDE_ESPERA_OK: riesgo alto, el merge espera el OK del humano: pr.sh cerrar $pr $base $sha $base_sha --ok \"<respuesta textual del humano>\""
          else
            echo "VERDE: pr.sh cerrar $pr $base $sha $base_sha"
          fi
          exit 0
        fi
        sha_verde="$sha" ;;
      ninguno)
        sha_verde=""
        vacios=$((vacios + 1))
        [ "$vacios" -ge "$espera_checks" ] && { echo "SIN_CHECKS"; exit 1; } ;;
      *) sha_verde="" ;;
    esac
    sleep "$intervalo"
  done
  echo "TIEMPO_AGOTADO a los $tope_min minutos"
  exit 1
}

abrir() {
  local base="$1" rama="$2" titulo="$3" cuerpo="$4" riesgo="$5" pedido="${6:-}" etiquetas=()
  case "$riesgo" in normal|riesgo-alto) ;; *) uso ;; esac
  [ -f "$cuerpo" ] || { echo "FRENADO: no existe el archivo del cuerpo $cuerpo"; exit 2; }
  if protegida "$rama"; then
    echo "FRENADO: $rama no es una rama de trabajo"
    exit 3
  fi
  if protegida "$base"; then
    case "$pedido" in
      ""|"<"*) echo "FRENADO: un PR a $base necesita el pedido textual del humano que lo autoriza"; exit 3 ;;
    esac
  fi
  if [ "$riesgo" = "riesgo-alto" ]; then
    gh label create "$etiqueta_riesgo" --color B60205 --description "HD: el merge espera el OK del humano" --force >/dev/null \
      || { echo "FRENADO: no se pudo crear la etiqueta $etiqueta_riesgo"; exit 1; }
    etiquetas=(--label "$etiqueta_riesgo")
  fi
  gh pr create --base "$base" --head "$rama" --title "$titulo" --body-file "$cuerpo" ${etiquetas[@]+"${etiquetas[@]}"} || { echo "PR_RECHAZADO"; exit 1; }
}

mergear() {
  gh pr merge "$1" --merge --match-head-commit "$2" || { echo "MERGE_RECHAZADO"; exit 1; }
  [ "$(campo "$1" state)" = "MERGED" ] || { echo "MERGE_PENDIENTE: GitHub todavía no lo mergeó"; exit 1; }
}

arbol_de() {
  git worktree list --porcelain | awk -v ref="branch refs/heads/$1" '
    /^worktree / { ruta = substr($0, 10) }
    $0 == ref { print ruta; exit }'
}

limpiar() {
  local base="$1" rama="$2" principal arbol arbol_base
  principal="$(git worktree list --porcelain | sed -n '1s/^worktree //p')"
  arbol="$(arbol_de "$rama")"
  cd "$principal" || { echo "MERGEADO, sin limpiar: no se pudo entrar a $principal"; exit 1; }
  if [ "$arbol" = "$principal" ]; then
    git switch "$base" || { echo "MERGEADO, sin limpiar: no se pudo cambiar a $base"; exit 1; }
  fi
  arbol_base="$(arbol_de "$base")"
  if [ -n "$arbol_base" ]; then
    git -C "$arbol_base" pull --ff-only "$remoto" "$base" || { echo "MERGEADO, sin limpiar: no se pudo actualizar $base en $arbol_base"; exit 1; }
  else
    git fetch "$remoto" "$base:$base" || { echo "MERGEADO, sin limpiar: $base local divergió"; exit 1; }
  fi
  git merge-base --is-ancestor "refs/heads/$rama" "refs/heads/$base" || { echo "MERGEADO, sin limpiar: $rama tiene commits que no están en $base"; exit 1; }
  if [ -n "$arbol" ] && [ "$arbol" != "$principal" ]; then
    git worktree remove "$arbol" || { echo "MERGEADO, sin limpiar: no se pudo quitar el worktree $arbol"; exit 1; }
  fi
  git branch -D "$rama" || { echo "MERGEADO, sin limpiar: no se pudo borrar $rama local"; exit 1; }
  if [ -n "$(punta_base "$rama")" ]; then
    git push "$remoto" --delete "$rama" || { echo "MERGEADO, sin limpiar: no se pudo borrar $rama en $remoto"; exit 1; }
  fi
  git fetch --prune "$remoto"
  echo "LISTO: $base @ $(git rev-parse --short "refs/heads/$base"), $rama borrada; $principal quedó en $(git branch --show-current)"
}

cerrar() {
  local pr="$1" base="$2" sha="$3" base_sha="$4" ok="${5:-}"
  local base_real rama
  base_real="$(campo "$pr" baseRefName)"
  rama="$(campo "$pr" headRefName)"
  if protegida "$base" || protegida "$base_real"; then
    echo "FRENADO: el PR $pr va a $base_real y necesita la autorización explícita del humano"
    exit 3
  fi
  [ "$base_real" = "$base" ] || { echo "FRENADO: el PR $pr no va a $base"; exit 3; }
  if riesgo_alto "$pr"; then
    case "$ok" in
      ""|"<"*) echo "FRENADO: el PR $pr es de riesgo alto; el merge necesita el OK textual del humano (--ok)"; exit 3 ;;
    esac
  fi
  if [ -z "$rama" ] || [ "$rama" = "$base" ] || protegida "$rama"; then
    echo "FRENADO: el PR $pr no sale de una rama de trabajo"
    exit 3
  fi
  [ "$(git rev-parse --verify -q "refs/heads/$rama")" = "$sha" ] || { echo "FRENADO: $rama local no es el commit que dio verde; hay trabajo sin pushear o sin traer"; exit 1; }
  [ "$(estado_checks "$pr")" = verde ] || { echo "FRENADO: los checks no están en verde"; exit 1; }
  [ "$(punta_base "$base")" = "$base_sha" ] || { echo "BASE_AVANZO: traer $base a $rama, push y volver a vigilar"; exit 1; }

  mergear "$pr" "$sha"
  limpiar "$base" "$rama"
}

produccion() {
  local pr="$1" base="$2" sha="$3" base_sha="$4" pedido="$5" borrar="${6:-}" origen
  case "$borrar" in ""|borrar-rama) ;; *) uso ;; esac
  case "$pedido" in
    ""|"<"*) echo "FRENADO: falta el pedido textual del humano que autoriza el paso a $base"; exit 3 ;;
  esac
  [ "$(campo "$pr" baseRefName)" = "$base" ] || { echo "FRENADO: el PR $pr no va a $base"; exit 3; }
  [ "$(campo "$pr" headRefOid)" = "$sha" ] || { echo "FRENADO: el PR tiene commits posteriores al que dio verde"; exit 1; }
  [ "$(estado_checks "$pr")" = verde ] || { echo "FRENADO: los checks no están en verde"; exit 1; }
  [ "$(punta_base "$base")" = "$base_sha" ] || { echo "PRODUCTIVA_AVANZO: $base cambió desde la corrida; decide el humano"; exit 1; }
  origen="$(campo "$pr" headRefName)"
  mergear "$pr" "$sha"
  if [ "$borrar" = "borrar-rama" ]; then
    limpiar "$base" "$origen"
  else
    git fetch --prune "$remoto"
    echo "LISTO: $origen está en $base @ $(punta_base "$base" | cut -c1-7)"
  fi
}

case "${1:-}" in
  abrir) { [ $# -eq 6 ] || [ $# -eq 7 ]; } || uso; abrir "$2" "$3" "$4" "$5" "$6" "${7:-}"; exit ;;
  vigilar) [ $# -eq 2 ] || uso; vigilar "$2"; exit ;;
  cerrar)
    if [ $# -eq 5 ]; then cerrar "$2" "$3" "$4" "$5"
    elif [ $# -eq 7 ] && [ "$6" = "--ok" ]; then cerrar "$2" "$3" "$4" "$5" "$7"
    else uso
    fi
    exit ;;
  produccion) { [ $# -eq 6 ] || [ $# -eq 7 ]; } || uso; produccion "$2" "$3" "$4" "$5" "$6" "${7:-}"; exit ;;
  *) uso ;;
esac
