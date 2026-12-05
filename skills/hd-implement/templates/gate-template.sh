#!/usr/bin/env bash
# Gate de HD. El orquestador copia este archivo a .hd/<trabajo>/herramientas/gate.sh
# y llena los comandos de estado.md. Salida: una sola línea, GATE OK o GATE ROJO.
# Uso: gate.sh <sha-base> [ruta-de-logs]
set -u
BASE="${1:?uso: gate.sh <sha-base> [logs]}"
LOGS="${2:-.hd/<trabajo>/logs/gate-$(date +%Y%m%d-%H%M%S)}"
mkdir -p "$LOGS"

BUILD_CMD='<build o typecheck>'
LINT_CMD='<lint>'
STD_CMD='<estándares, o vacío>'
AFFECTED_CMD='<tests afectados con cobertura y duraciones, recibe la lista de archivos en $FILES>'
COVERAGE_CHECK='<comando que imprime "archivo líneas% ramas%" por archivo tocado>'
DURATIONS_CHECK='<comando que imprime "test segundos" de la última corrida>'
BASELINE_FILE='.hd/<trabajo>/logs/baseline-firmas.txt'
MIN_COV=90
MAX_SECS=5

FILES="$(git diff --name-only "$BASE"..HEAD)"
export FILES
FAILS=()

run() { local name="$1" cmd="$2"; [ -z "$cmd" ] && return 0
  bash -c "$cmd" >"$LOGS/$name.log" 2>&1 || FAILS+=("$name(ver $LOGS/$name.log)"); }

run build "$BUILD_CMD"
run lint "$LINT_CMD"
run estandares "$STD_CMD"

COMMENTS="$(git diff -U0 "$BASE"..HEAD -- $FILES | grep -E '^\+[^+]' \
  | grep -E '^\+\s*(//|#[^!]|/\*|\*\s|<!--|--\s)' \
  | grep -viE 'eslint|ts-(ignore|expect-error|nocheck)|noqa|type: ?ignore|pragma|prettier-ignore|istanbul|c8|license|copyright|@ts-' \
  | head -5)"
[ -n "$COMMENTS" ] && { echo "$COMMENTS" >"$LOGS/comentarios.log"; FAILS+=("comentarios($(wc -l <"$LOGS/comentarios.log"))"); }

if ! bash -c "$AFFECTED_CMD" >"$LOGS/tests.log" 2>&1; then
  NEW="$(grep -E 'FAIL|FAILED|Error' "$LOGS/tests.log" | sort -u | grep -vxFf "$BASELINE_FILE" 2>/dev/null | head -5)"
  [ -n "$NEW" ] && FAILS+=("tests: $(echo "$NEW" | tr '\n' ';' | cut -c1-200)")
fi

LOW="$(bash -c "$COVERAGE_CHECK" 2>/dev/null | awk -v m=$MIN_COV '$2<m || $3<m {print $1" "$2"/"$3}' | head -5)"
[ -n "$LOW" ] && FAILS+=("cobertura<$MIN_COV: $(echo "$LOW" | tr '\n' ';')")

SLOW="$(bash -c "$DURATIONS_CHECK" 2>/dev/null | awk -v m=$MAX_SECS '$2>m {print $1" "$2"s"}' | head -5)"
[ -n "$SLOW" ] && FAILS+=("lentos>$MAX_SECS s: $(echo "$SLOW" | tr '\n' ';')")

if [ ${#FAILS[@]} -eq 0 ]; then
  echo "GATE OK — logs $LOGS"
else
  printf 'GATE ROJO — %s — logs %s\n' "$(IFS='|'; echo "${FAILS[*]}")" "$LOGS"
  exit 1
fi
