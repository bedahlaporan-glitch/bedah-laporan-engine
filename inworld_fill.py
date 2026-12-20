#!/usr/bin/env python3
"""Isi audio narasi bedah_engine dengan Inworld TTS (suara Rizky).
Pakai: INWORLD_KEY_FILE=/path/key python3 -I inworld_fill.py <spec.json> <outdir>
Menghasilkan <outdir>/audio/<id>/<hash>.mp3 + .json (format alignment ElevenLabs) sehingga
bedah_engine.py build/preview melewati langkah TTS ElevenLabs."""
import json, sys, os, re, hashlib, base64, subprocess, urllib.request, urllib.error, time

VOICE, MODEL, LIMIT = "Rizky", "inworld-tts-1.5-max", 1500
key = open(os.environ["INWORLD_KEY_FILE"]).read().strip()
spec = json.load(open(sys.argv[1])); work = os.path.abspath(sys.argv[2]); sid = spec["id"]
os.makedirs(f"{work}/audio/{sid}", exist_ok=True)

def tts(text):
    body = json.dumps({"text": text, "voiceId": VOICE, "modelId": MODEL,
                       "audioConfig": {"audioEncoding": "MP3", "sampleRateHertz": 44100},
                       "timestampType": "CHARACTER"}).encode()
    for attempt in range(3):
        try:
            req = urllib.request.Request("https://api.inworld.ai/tts/v1/voice", data=body,
                                         headers={"Authorization": "Basic " + key, "Content-Type": "application/json"})
            return json.load(urllib.request.urlopen(req, timeout=180))
        except urllib.error.HTTPError as e:
            msg = e.read()[:300]
            if e.code in (429, 500, 502, 503) and attempt < 2: time.sleep(5); continue
            raise SystemExit(f"Inworld HTTP {e.code}: {msg}")

def chunks(text):
    sents = [s for s in re.split(r'(?<=[.?!])\s+', text) if s.strip()]
    out, cur = [], ""
    for s in sents:
        if cur and len(cur) + 1 + len(s) > LIMIT: out.append(cur); cur = s
        else: cur = (cur + " " + s).strip()
    if cur: out.append(cur)
    return out

def dur(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]))

for p in spec["panels"]:
    text = p["text"]; h = hashlib.sha1(text.encode()).hexdigest()[:10]
    mp3 = f"{work}/audio/{sid}/{h}.mp3"; js = f"{work}/audio/{sid}/{h}.json"
    if os.path.exists(mp3) and os.path.exists(js): continue
    chars, st, en, parts, t = [], [], [], [], 0.0
    cs = chunks(text)
    for i, c in enumerate(cs):
        r = tts(c); f = f"{work}/audio/{sid}/part{i}.mp3"
        open(f, "wb").write(base64.b64decode(r["audioContent"])); parts.append(f)
        al = r["timestampInfo"]["characterAlignment"]
        for ch, a, b in zip(al["characters"], al["characterStartTimeSeconds"], al["characterEndTimeSeconds"]):
            if ch == "": continue
            chars.append(ch); st.append(t + a); en.append(t + b)
        t += dur(f)
        if i < len(cs) - 1: chars.append(" "); st.append(t); en.append(t)
    if len(parts) == 1: os.replace(parts[0], mp3)
    else:
        lst = f"{work}/audio/{sid}/l.txt"
        open(lst, "w").write("".join(f"file '{x}'\n" for x in parts))
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst,
                        "-c:a", "libmp3lame", "-b:a", "128k", mp3], check=True)
        for x in parts: os.remove(x)
    json.dump({"characters": chars, "character_start_times_seconds": st, "character_end_times_seconds": en}, open(js, "w"))
    print("inworld", sid, h, round(t, 1), flush=True)
