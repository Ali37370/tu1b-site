#!/usr/bin/env python3
"""Builds the ad with a new TTS voice: part 1 (motion) + part 2 (TU1B scroll), timed captions."""
import asyncio, json, os, subprocess, sys
import edge_tts

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "out")
os.makedirs(OUT, exist_ok=True)
VOICE = os.environ.get("TTS_VOICE", "ar-SA-HamedNeural")
RATE = os.environ.get("TTS_RATE", "+0%")

# (part, text, caption png, earliest start)
LINES = [
    (1, "تحتاج موقع مرتب، كل أمورك فيه؟", "p1.png", 0.6),
    (1, "فقط اطلب، واحنا ننفّذ.", "p2.png", 0.0),
    (1, "تحتاج منيو مطعمك بشكل فخم؟", "p3.png", 7.2),
    (1, "فقط اطلب، واحنا ننفّذ.", "p4.png", 0.0),
    (2, "وهذا من شغلنا.", "cap1.png", 0.6),
    (2, "موقع الستريمر تيوب.", "cap2.png", 0.0),
    (2, "لايف مباشر، هدف المتابعين، والجدول،", "cap3.png", 0.0),
    (2, "بمكان واحد.", "cap4.png", 0.0),
    (2, "تبي مثله؟ راسلنا خاص.", "cap5.png", 10.0),
]
GAP = 0.3

def run(cmd):
    print("+", " ".join(cmd)[:200], flush=True)
    subprocess.run(cmd, check=True)

def dur(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]).decode().strip())

async def tts():
    for i, (_, text, _, _) in enumerate(LINES):
        await edge_tts.Communicate(text, VOICE, rate=RATE).save(f"{HERE}/l{i}.mp3")
asyncio.run(tts())
# trim leading/trailing silence so durations are exact
for i in range(len(LINES)):
    run(["ffmpeg", "-v", "error", "-y", "-i", f"{HERE}/l{i}.mp3", "-af",
         "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,apad=pad_dur=0.05",
         "-ar", "44100", "-ac", "1", f"{HERE}/l{i}.wav"])

sched = {1: [], 2: []}
t = {1: 0.0, 2: 0.0}
for i, (part, text, png, earliest) in enumerate(LINES):
    d = dur(f"{HERE}/l{i}.wav")
    s = max(earliest, t[part])
    sched[part].append({"i": i, "png": png, "start": round(s, 2), "end": round(s + d, 2), "text": text})
    t[part] = s + d + GAP
json.dump(sched, open(f"{OUT}/schedule.json", "w"), ensure_ascii=False, indent=1)
print(json.dumps(sched, ensure_ascii=False, indent=1))

def part(n, base_inputs, base_filter, out):
    items = sched[n]
    inputs = list(base_inputs)
    k = sum(1 for x in base_inputs if x == "-i")
    filt = base_filter
    last = "base"
    for j, it in enumerate(items):
        nxt = items[j + 1]["start"] if j + 1 < len(items) else 15
        end = min(15, max(it["end"] + 0.25, nxt - 0.05)) if j + 1 < len(items) else 15
        inputs += ["-i", f"{HERE}/{it['png']}"]
        filt += f";[{last}][{k}:v]overlay=0:1668:enable='between(t,{it['start']:.2f},{end:.2f})'[c{j}]"
        last = f"c{j}"; k += 1
    ain = []
    for j, it in enumerate(items):
        inputs += ["-i", f"{HERE}/l{it['i']}.wav"]
        ms = int(it["start"] * 1000)
        filt += f";[{k}:a]aresample=44100,adelay={ms}|{ms},apad[a{j}]"
        ain.append(f"[a{j}]"); k += 1
    filt += f";{''.join(ain)}amix=inputs={len(ain)}:normalize=0:dropout_transition=0,volume=1.6,atrim=0:15[aout]"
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
