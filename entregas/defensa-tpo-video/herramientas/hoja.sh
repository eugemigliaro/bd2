#!/usr/bin/env bash
# Hoja de contactos de un video: un cuadro cada N segundos, en una grilla.
# Uso: herramientas/hoja.sh video.mp4 salida.png [cada_segundos] [columnas]
set -euo pipefail
video=$1; salida=$2; cada=${3:-4}; cols=${4:-4}
dur=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$video")
n=$(python3 -c "import math;print(math.ceil($dur/$cada))")
filas=$(python3 -c "import math;print(math.ceil($n/$cols))")
ffmpeg -v error -y -i "$video" -vf "fps=1/$cada,scale=480:-1,drawtext=text='%{pts\:hms}':x=5:y=5:fontcolor=yellow:fontsize=16,tile=${cols}x${filas}" -frames:v 1 "$salida"
echo "$dur s, $n cuadros"
