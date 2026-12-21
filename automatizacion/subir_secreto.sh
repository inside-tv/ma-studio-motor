#!/bin/bash
# Save a secret in the GitHub repo without it ever showing in the chat: asks for it hidden in the terminal, or in a
# password window when there is no terminal (e.g. launched from Claude), or reads a credentials file.
# usage: bash automatizacion/subir_secreto.sh NOMBRE     (DATOS_PAT reads credenciales/datos_pat)
set -euo pipefail
cd "$(dirname "$0")/.."; N=${1:?nombre del secreto}
case "$N" in
  DATOS_PAT) gh secret set "$N" < credenciales/datos_pat ;;
  *) if [ -t 0 ]; then read -rsp "Pega el valor de $N (no se verá) y pulsa Enter: " v; echo
     else v=$(zenity --password --title="MA Studio · $N" 2>/dev/null) || { echo "cancelado"; exit 1; }; fi
     [ -n "$v" ] || { echo "valor vacío: no se guardó"; exit 1; }
     printf '%s' "$v" | gh secret set "$N" ;;
esac
echo "secreto $N guardado"
