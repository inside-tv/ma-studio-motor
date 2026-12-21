#!/bin/bash
# Save a secret in the GitHub repo without it ever showing in the chat: asks for it hidden (or reads a credentials file).
# usage: bash automatizacion/subir_secreto.sh NOMBRE     (DATOS_PAT reads credenciales/datos_pat)
set -euo pipefail
cd "$(dirname "$0")/.."; N=${1:?nombre del secreto}
case "$N" in
  DATOS_PAT) gh secret set "$N" < credenciales/datos_pat ;;
  *) read -rsp "Pega el valor de $N (no se verá) y pulsa Enter: " v; echo; printf '%s' "$v" | gh secret set "$N" ;;
esac
echo "secreto $N guardado"
