#!/usr/bin/env python3
"""Final ad: base videos (no text) + recorded voice + motion-graphics overlay rendered from overlay.html."""
import json, os, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..")
OUT = os.path.join(ROOT, "out"); os.makedirs(OUT, exist_ok=True)
PLAN = json.load(open(f"{HERE}/voice_plan.json"))
def run(cmd):
    print("+", " ".join(cmd)[:160], flush=True); subprocess.run(cmd, check=True)
enc = ["-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-r", "30"]
run(["ffmpeg", "-v", "error", "-y", "-i", f"{HERE}/part1_src.mp4", "-vf", "scale=1080:1920,fps=30,setsar=1", "-t", "15", "-an", *enc, f"{OUT}/b1.mp4"])
run(["ffmpeg", "-v", "error", "-y", "-framerate", "30", "-i", f"{ROOT}/frames/%04d.png", "-i", f"{HERE}/frame.png", "-filter_complex",
     "color=c=0x111214:s=1080x1920:r=30:d=15[bg];[0:v]scale=720:1356:flags=lanczos[s];[bg][s]overlay=180:282[a];[a][1:v]overlay=0:0",
     "-t", "15", *enc, f"{OUT}/b2.mp4"])
# voice track (30 s)
ins, filt, mix = [], [], []
k = 0
for part, off in (("1", 0.0), ("2", 15.0)):
    for it in PLAN[part]:
        ins += ["-i", f"{HERE}/{it['wav']}"]; ms = int((it["start"] + off) * 1000)
        filt.append(f"[{k}:a]aresample=44100,adelay={ms}|{ms},apad[a{k}]"); mix.append(f"[a{k}]"); k += 1
music = os.path.exists(f"{HERE}/music.mp3")
if music:
    ins += ["-i", f"{HERE}/music.mp3"]; filt.append(f"[{k}:a]aresample=44100,volume=0.18,apad[m]"); mix.append("[m]"); k += 1
filt.append(f"{''.join(mix)}amix=inputs={len(mix)}:normalize=0:dropout_transition=0,atrim=0:30[out]")
run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(filt), "-map", "[out]", "-ar", "44100", "-ac", "2", f"{OUT}/voice.wav"])
import glob
print("ov frames", len(glob.glob(f"{ROOT}/ov/*.png")), flush=True)
for n, (b, start) in enumerate(((f"{OUT}/b1.mp4", 0), (f"{OUT}/b2.mp4", 450)), 1):
    run(["ffmpeg", "-v", "warning", "-y", "-i", b, "-thread_queue_size", "512", "-framerate", "30", "-start_number", str(start), "-i", f"{ROOT}/ov/%04d.png",
         "-filter_complex", "[1:v]format=rgba[o];[0:v][o]overlay=0:0:eof_action=pass[v]", "-map", "[v]", "-frames:v", "450",
         "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-r", "30", f"{OUT}/o{n}.mp4"])
    run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=nb_frames,duration", "-of", "csv=p=0", f"{OUT}/o{n}.mp4"])
run(["ffmpeg", "-v", "warning", "-y", "-i", f"{OUT}/o1.mp4", "-i", f"{OUT}/o2.mp4", "-i", f"{OUT}/voice.wav",
     "-filter_complex", "[0:v][1:v]concat=n=2:v=1:a=0[v]", "-map", "[v]", "-map", "2:a", "-t", "30",
     "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", f"{OUT}/mawqe3_ad.mp4"])
for tt in [1, 4, 8, 13, 15, 17, 21, 26, 29]:
    run(["ffmpeg", "-v", "error", "-y", "-ss", str(tt), "-i", f"{OUT}/mawqe3_ad.mp4", "-frames:v", "1", "-vf", "scale=300:-1", f"{OUT}/thumb_{tt:02d}.jpg"])
