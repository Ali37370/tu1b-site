#!/usr/bin/env python3
"""Builds the ad from a recorded voice (pieces + plan in voice_plan.json): part 1 motion + part 2 TU1B scroll."""
import json, os, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "out"); os.makedirs(OUT, exist_ok=True)
PLAN = json.load(open(f"{HERE}/voice_plan.json"))
def run(cmd):
    print("+", " ".join(cmd)[:200], flush=True); subprocess.run(cmd, check=True)
def part(n, base_inputs, base_filter, out):
    items = PLAN[str(n)]
    inputs = list(base_inputs); k = sum(1 for x in base_inputs if x == "-i")
    filt = base_filter; last = "base"; c = 0
    for it in items:
        for png, s, e in it["caps"]:
            inputs += ["-i", f"{HERE}/{png}"]
            filt += f";[{last}][{k}:v]overlay=0:1668:enable='between(t,{s:.2f},{e:.2f})'[c{c}]"
            last = f"c{c}"; k += 1; c += 1
    ain = []
    for j, it in enumerate(items):
        inputs += ["-i", f"{HERE}/{it['wav']}"]; ms = int(it["start"] * 1000)
        filt += f";[{k}:a]aresample=44100,adelay={ms}|{ms},apad[a{j}]"; ain.append(f"[a{j}]"); k += 1
    filt += f";{''.join(ain)}amix=inputs={len(ain)}:normalize=0:dropout_transition=0,atrim=0:15[aout]"
    run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", filt, "-map", f"[{last}]", "-map", "[aout]",
         "-t", "15", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-r", "30",
         "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-ac", "2", out])

# part 1: existing motion video (picture only)
part(1, ["-i", f"{HERE}/part1_src.mp4"], "[0:v]scale=1080:1920,fps=30,setsar=1,trim=0:15,setpts=PTS-STARTPTS[base]", f"{OUT}/v1.mp4")
# part 2: scroll recording in the phone frame
part(2, ["-framerate", "30", "-i", f"{HERE}/../frames/%04d.png", "-i", f"{HERE}/frame.png", "-i", f"{HERE}/title.png", "-i", f"{HERE}/handle.png"],
     "color=c=0x111214:s=1080x1920:r=30:d=15[bg];[0:v]scale=720:1356:flags=lanczos[s];[bg][s]overlay=180:282[a0];[a0][1:v]overlay=0:0[a1];"
     "[a1][2:v]overlay=0:12:enable='lt(t,11)'[a2];[a2][3:v]overlay=0:12:enable='gte(t,11)'[base]", f"{OUT}/v2.mp4")
run(["ffmpeg", "-v", "error", "-y", "-i", f"{OUT}/v1.mp4", "-i", f"{OUT}/v2.mp4", "-filter_complex",
     "[0:v][0:a][1:v][1:a]concat=n=2:v=1:a=1[v][a]", "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "medium",
     "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", f"{OUT}/mawqe3_ad.mp4"])
for tt in [1, 4, 8, 11, 16, 20, 24, 28]:
    run(["ffmpeg", "-v", "error", "-y", "-ss", str(tt), "-i", f"{OUT}/mawqe3_ad.mp4", "-frames:v", "1", "-vf", "scale=300:-1", f"{OUT}/thumb_{tt:02d}.jpg"])
