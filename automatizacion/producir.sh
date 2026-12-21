#!/bin/bash
# Produce one short of MA Studio from its guion.json (Spanish only).
# usage: automatizacion/producir.sh <carpeta con guion.json>
# Needs PIXABAY_API_KEY in the environment; music (CC0) lives in assets/musica.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd); S=$ROOT/scripts; FF=$S/node_modules/ffmpeg-static/ffmpeg
DIR=$(cd "$1" && pwd); shift; LANGS=${*:-es}
MUSICA=${MUSICA:-$ROOT/assets/musica}
PY=${PY:-python3}
# one track per short, picked from the slug 
TRACKS=("$MUSICA"/*-FULL.mp3); N=$(( $(basename "$DIR" | cksum | cut -d' ' -f1) % ${#TRACKS[@]} )); MUSIC=${TRACKS[$N]}
mkdir -p "$DIR/entrega"
for L in $LANGS; do
  W=$DIR/trabajo_$L
  "$PY" "$S/montar.py" "$DIR/guion.json" "$L" "$W" "$FF" "$MUSIC"
  (cd "$S" && node render.js "$FF" "$W/timeline.json" "$W/audio.wav" "$DIR/entrega/$L.mp4")
done
ls -la "$DIR/entrega"
