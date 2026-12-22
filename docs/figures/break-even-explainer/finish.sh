#!/bin/sh
# Mix, render and join the film. Usage: sh finish.sh   (run voice.mjs first)
set -e
FF=node_modules/ffmpeg-static/ffmpeg.exe
node sound.mjs
rm -rf build/parts
node render.mjs 0 3 & node render.mjs 1 3 & node render.mjs 2 3 & wait
ls build/parts/*.mp4 | sed "s|build/parts/|file '|; s|\$|'|" > build/parts/list.txt
test "$(grep -c mp4 build/parts/list.txt)" = 28
# Two steps: raise the level, then hold the peaks. The margin leaves room for the small overshoot of AAC.
$FF -y -loglevel error -i build/mix.wav -af "volume=5.9dB,aresample=192000,alimiter=limit=0.7:attack=2:release=40:level=disabled,aresample=48000" -ar 48000 -c:a pcm_s16le build/master.wav
$FF -y -loglevel error -f concat -safe 0 -i build/parts/list.txt -i build/master.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -movflags +faststart video.mp4
