#!/bin/bash
set -e
cd "$(dirname "$0")"
source urls.env
mkdir -p ../out
curl -sfL "$VOICE_URL" -o voice.mp4 && ffprobe -v error -show_entries format=duration -of csv=p=0 voice.mp4 | tee ../out/voice_dur.txt
curl -sfL "$FULL_URL" -o full.mp4 && ffprobe -v error -show_entries format=duration -of csv=p=0 full.mp4 | tee ../out/full_dur.txt
ffmpeg -v error -y -i voice.mp4 -vn -ac 1 -ar 44100 ../out/voice.wav
ffmpeg -i voice.mp4 -af silencedetect=noise=-32dB:d=0.25 -f null - 2>&1 | grep silence_ > ../out/silence.txt || true
# build overlay chain
inputs=(-framerate 30 -i ../frames/%04d.png -i frame.png -i title.png -i handle.png)
filt="color=c=0x111214:s=1080x1920:r=30:d=15[bg];[0:v]scale=720:1356:flags=lanczos[s];[bg][s]overlay=180:282[a0];[a0][1:v]overlay=0:0[a1];[a1][2:v]overlay=0:12:enable='lt(t,11)'[a2];[a2][3:v]overlay=0:12:enable='gte(t,11)'[v0]"
n=4; last=v0
while read f s e; do
  inputs+=(-i "$f"); filt="$filt;[$last][$n:v]overlay=0:1668:enable='between(t,$s,$e)'[v$n]"; last="v$n"; n=$((n+1))
done < times.txt
inputs+=(-i voice.mp4)
ffmpeg -v error -y "${inputs[@]}" -filter_complex "$filt" -map "[$last]" -map "$n:a" -t 15 -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -r 30 -c:a aac -b:a 192k -ar 44100 -ac 2 ../out/tu1b_part.mp4
# page 1 = first 15s of the earlier export
ffmpeg -v error -y -i full.mp4 -t 15 -vf "scale=1080:1920,fps=30,setsar=1" -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k -ar 44100 -ac 2 ../out/part1.mp4
ffmpeg -v error -y -i ../out/part1.mp4 -i ../out/tu1b_part.mp4 -filter_complex "[0:v][0:a][1:v][1:a]concat=n=2:v=1:a=1[v][a]" -map "[v]" -map "[a]" -c:v libx264 -preset medium -crf 19 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart ../out/mawqe3_ad.mp4
for t in 1 4 6 9 13 17 22 27; do ffmpeg -v error -y -ss $t -i ../out/mawqe3_ad.mp4 -frames:v 1 -vf scale=360:-1 ../out/thumb_$t.jpg; done
ls -la ../out
