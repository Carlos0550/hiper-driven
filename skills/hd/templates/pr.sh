#!/usr/bin/env bash
set -uo pipefail

rama="hd-fast"
remoto="${HD_REMOTO:-origin}"
intervalo="${HD_INTERVALO:-60}"
tope_min="${HD_TOPE_MIN:-120}"
espera_checks="${HD_ESPERA_CHECKS:-5}"

uso() {
  echo "uso: pr.sh vigilar <pr>" >&2
  echo "     pr.sh cerrar <pr> <base> <sha> <sha-base>" >&2
  echo "     pr.sh produccion <pr> <productiva> <sha> <sha-productiva> <pedido textual del humano>" >&2
  exit 2
}

campo() { gh pr view "$1" --json "$2" --jq ".$2" 2>/dev/null; }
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
  local pr="$1" base base_sha sha sha_verde="" vacios=0 fin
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

mergear() {
  gh pr merge "$1" --merge --match-head-commit "$2" || { echo "MERGE_RECHAZADO"; exit 1; }
  [ "$(campo "$1" state)" = "MERGED" ] || { echo "MERGE_PENDIENTE: GitHub todavía no lo mergeó"; exit 1; }
}

limpiar() {
  local base="$1"
  git switch "$base" || { echo "MERGEADO, sin limpiar: no se pudo cambiar a $base"; exit 1; }
  git pull --ff-only "$remoto" "$base" || { echo "MERGEADO, sin limpiar: $base local divergió"; exit 1; }
  git merge-base --is-ancestor "$rama" HEAD || { echo "MERGEADO, sin limpiar: $rama tiene commits que no están en $base"; exit 1; }
  git branch -d "$rama" || { echo "MERGEADO, sin limpiar: no se pudo borrar $rama local"; exit 1; }
  if [ -n "$(punta_base "$rama")" ]; then
    git push "$remoto" --delete "$rama" || { echo "MERGEADO, sin limpiar: no se pudo borrar $rama en $remoto"; exit 1; }
  fi
  git fetch --prune "$remoto"
  echo "LISTO: en $base @ $(git rev-parse --short HEAD), $rama borrada"
}

cerrar() {
  local pr="$1" base="$2" sha="$3" base_sha="$4"
  local base_real
  base_real="$(campo "$pr" baseRefName)"
  if protegida "$base" || protegida "$base_real"; then
    echo "FRENADO: el PR $pr va a $base_real y necesita la autorización explícita del humano"
    exit 3
  fi
  [ "$base_real" = "$base" ] || { echo "FRENADO: el PR $pr no va a $base"; exit 3; }
  [ "$(campo "$pr" headRefName)" = "$rama" ] || { echo "FRENADO: el PR $pr no sale de $rama"; exit 3; }
  [ "$(git rev-parse --verify -q "refs/heads/$rama")" = "$sha" ] || { echo "FRENADO: $rama local no es el commit que dio verde; hay trabajo sin pushear o sin traer"; exit 1; }
  [ "$(estado_checks "$pr")" = verde ] || { echo "FRENADO: los checks no están en verde"; exit 1; }
  [ "$(punta_base "$base")" = "$base_sha" ] || { echo "BASE_AVANZO: gh pr update-branch $pr y volver a vigilar"; exit 1; }

  mergear "$pr" "$sha"
  limpiar "$base"
}

produccion() {
  local pr="$1" base="$2" sha="$3" base_sha="$4" pedido="$5" origen
  case "$pedido" in
    ""|"<"*) echo "FRENADO: falta el pedido textual del humano que autoriza el paso a $base"; exit 3 ;;
  esac
  [ "$(campo "$pr" baseRefName)" = "$base" ] || { echo "FRENADO: el PR $pr no va a $base"; exit 3; }
  [ "$(campo "$pr" headRefOid)" = "$sha" ] || { echo "FRENADO: el PR tiene commits posteriores al que dio verde"; exit 1; }
  [ "$(estado_checks "$pr")" = verde ] || { echo "FRENADO: los checks no están en verde"; exit 1; }
  [ "$(punta_base "$base")" = "$base_sha" ] || { echo "PRODUCTIVA_AVANZO: $base cambió desde la corrida; decide el humano"; exit 1; }
  origen="$(campo "$pr" headRefName)"
  mergear "$pr" "$sha"
  if [ "$origen" = "$rama" ]; then
    limpiar "$base"
  else
    git fetch --prune "$remoto"
    echo "LISTO: $origen está en $base @ $(punta_base "$base" | cut -c1-7)"
  fi
}

case "${1:-}" in
  vigilar) [ $# -eq 2 ] || uso; vigilar "$2"; exit ;;
  cerrar) [ $# -eq 5 ] || uso; cerrar "$2" "$3" "$4" "$5"; exit ;;
  produccion) [ $# -eq 6 ] || uso; produccion "$2" "$3" "$4" "$5" "$6"; exit ;;
  *) uso ;;
esac
