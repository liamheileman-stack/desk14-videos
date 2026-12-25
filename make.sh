#!/bin/bash
# make.sh ep04 -> ep04.mp4, and fails if the result is not a valid Short
set -e; cd "$(dirname "$0")"; e=$1
v/bin/python audio.py model $e; node render.js $e; rm -rf build/f_$e
ffprobe -v error -select_streams v -show_entries stream=width,height:format=duration -of csv=p=0 $e.mp4 | tr '\n' ',' | awk -F, '{d=0; for(i=3;i<=NF;i++) if($i!="") d=$i; ok=($1==1080 && $2==1920 && d>15 && d<60); print (ok?"ok ":"BAD ") $1"x"$2" "d"s"; exit !ok}'
