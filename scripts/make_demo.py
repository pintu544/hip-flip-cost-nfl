import json, math, os, subprocess, sys, textwrap, urllib.request
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from synthetic import synthetic_cut_trace
from features import attempt_features
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.join(os.path.dirname(__file__), "..")
OUT = os.path.join(ROOT, "demo_build"); os.makedirs(OUT, exist_ok=True)
F = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
def font(p, s):
    try: return ImageFont.truetype(p, s)
    except Exception: return ImageFont.load_default()

SCENES = [
 ("Hip-Flip Cost", "Where the body faces vs where it moves.\nNFL Big Data Bowl 2027 — Open Track explorer.\nSYNTHETIC demo: no competition data used yet.",
  "Hip Flip Cost. Where the body faces, versus where it moves. An explorer for the NFL Big Data Bowl 2027 Open Track. This demo uses synthetic data only. No competition data has been used yet."),
 ("The blind spot", "A stopwatch compresses a cut into one number.\nIt never says how long the hips pointed\nthe wrong way after the direction change.",
  "A stopwatch compresses a cut into one number. It never says how long a prospect's hips kept pointing the wrong way after he changed direction."),
 ("Measure it at 10 Hz", "Misalignment integral · hip-flip latency\nSpeed retention · exit burst · curvature\nPer drill attempt, from orientation vs movement.",
  "With ten hertz tracking, we measure it directly: misalignment integral, hip flip latency, speed retention, exit burst, and curvature, for every drill attempt."),
 ("Reliability before outcomes", "Features must repeat for the same player (ICC gate)\nbefore any outcome model. Then: position-normalised,\ndraft-slot residualised, grouped CV, bootstrap CIs.",
  "Reliability comes before outcomes. A feature must repeat for the same player before any model sees it. Then we adjust for position and draft slot, with grouped cross validation and bootstrap confidence intervals."),
 ("Honest gates", "Next: entrant joins Kaggle (Open Track), notebook\nruns on real data, placeholders become real results.\nNull effect = report the null. Nothing submitted.",
  "The next step is the entrant joining on Kaggle in the Open Track, then running the notebook on real data. If the effect is null, we report the null. Nothing has been submitted."),
]

def slide(i, title, body, caption):
    im = Image.new("RGB", (1280, 720), (11, 18, 32)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 1280, 10], fill=(255, 176, 32))
    d.text((70, 60), title, font=font(F, 54), fill=(232, 238, 248))
    y = 160
    for line in body.split("\n"):
        d.text((70, y), line, font=font(FR, 30), fill=(147, 164, 189)); y += 46
    if i == 2:  # synthetic trace
        tr = synthetic_cut_trace(skill=0.35)
        pts = [(120 + p["x"]*42, 620 - p["y"]*42) for p in tr]
        d.line(pts, fill=(45, 212, 191), width=5)
        for p, (px, py) in zip(tr[::3], pts[::3]):
            r = math.radians(p["o"]); d.line([px, py, px+34*math.cos(r), py-34*math.sin(r)], fill=(255, 176, 32), width=4)
        f = attempt_features(tr)
        d.text((700, 470), f"SYNTHETIC  latency {f['hip_flip_latency_s']}s  retention {int(f['speed_retention']*100)}%",
               font=font(FR, 24), fill=(45, 212, 191))
    # caption bar
    d.rectangle([0, 640, 1280, 720], fill=(0, 0, 0))
    lines = textwrap.wrap(caption, 78)[:2]
    for j, ln in enumerate(lines):
        d.text((40, 652 + j*30), ln, font=font(FR, 24), fill=(255, 255, 255))
    p = os.path.join(OUT, f"scene{i}.png"); im.save(p); return p

def doppler_get(name):
    r = subprocess.run(["python3", os.path.expanduser("~/workspace/custom-connectors/custom.doppler/bin/doppler.py"),
                        "get", "--project", "muse", "--config", "dev", name], capture_output=True, text=True)
    # helper may print JSON or raw; extract without logging value
    out = r.stdout.strip()
    try:
        d = json.loads(out)
        if isinstance(d, dict):
            v = d.get("value", d)
            if isinstance(v, dict): return str(v.get("computed") or v.get("raw") or "")
            return str(v)
    except Exception:
        pass
    return out.splitlines()[-1].strip() if out else ""

def tts(text, path):
    key = doppler_get("ELEVENLABS_API_KEY"); voice = doppler_get("ELEVENLABS_VOICE_ID") or "21m00Tcm4TlvDq8ikWAM"
    if not key: raise RuntimeError("no ElevenLabs key")
    req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{voice}",
        data=json.dumps({"text": text, "model_id": "eleven_multilingual_v2"}).encode(),
        headers={"xi-api-key": key, "Content-Type": "application/json", "Accept": "audio/mpeg"})
    with urllib.request.urlopen(req, timeout=90) as resp:
        open(path, "wb").write(resp.read())

def dur(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                       capture_output=True, text=True)
    return float(r.stdout.strip() or 5)

segs, srt, t = [], [], 0.0
for i, (title, body, narration) in enumerate(SCENES):
    img = slide(i, title, body, narration)
    mp3 = os.path.join(OUT, f"scene{i}.mp3"); tts(narration, mp3)
    d = dur(mp3) + 0.4
    seg = os.path.join(OUT, f"seg{i}.mp4")
    subprocess.run(["ffmpeg", "-y", "-loop", "1", "-i", img, "-i", mp3, "-t", str(d),
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "aac", "-shortest", seg],
                   capture_output=True, check=True)
    segs.append(seg)
    def ts(x): return f"{int(x//3600):02d}:{int(x//60)%60:02d}:{int(x)%60:02d},{int(x*1000)%1000:03d}"
    srt.append(f"{i+1}\n{ts(t)} --> {ts(t+d)}\n{narration}\n"); t += d
    print(f"scene {i} {d:.1f}s")
open(os.path.join(OUT, "list.txt"), "w").write("\n".join(f"file '{s}'" for s in segs))
subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", os.path.join(OUT, "list.txt"),
                "-c", "copy", os.path.join(ROOT, "demo.mp4")], capture_output=True, check=True)
open(os.path.join(ROOT, "demo.srt"), "w").write("\n".join(srt))
print("total", round(t, 1), "s -> demo.mp4 + demo.srt")
