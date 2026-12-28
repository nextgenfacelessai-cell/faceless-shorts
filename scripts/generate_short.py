"""Daily Faceless Dark Cinematic Horror Short generator (100% free, laptop-OFF via GitHub Actions)."""
import asyncio
import datetime
import json
import os
import random
import re
import subprocess
import time
import urllib.parse
from pathlib import Path

import edge_tts
from gtts import gTTS
import requests
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "out"
SCENES_DIR = OUT_DIR / "scenes"
BGM_PATH = ROOT / "assets" / "bgm.mp3"
HISTORY_PATH = ROOT / "history.json"

VOICE = "en-US-AndrewNeural"
RATE = "+5%"
PITCH = "-4Hz"
FPS = 30
W, H = 1080, 1920

FALLBACK_STORIES = [
    {
        "title": "In This Town, Never Look Out Your Window at 3 AM",
        "caption": "In this town, every curtain closes before 3 AM. One night, I forgot why.\nWould you have looked outside? Watch until the end.\n\n#InThisTown #HorrorStory #ScaryStories #Shorts #Reels",
        "hashtags": "#InThisTown #HorrorStory #ScaryStories #CreepyStories #PlotTwist #Shorts #Reels #TikTokHorror",
        "orange_words": ["window", "curtain", "knock", "shadow", "smile", "mirror"],
        "scenes": [
            {"narration": "In this town, every curtain closes before three in the morning.", "image_prompt": "quiet foggy suburban street at 3am, dark wooden houses, every window tightly shut with dark curtains, single flickering yellow streetlamp, eerie shadows, dark cinematic horror film still, vertical 9:16, no text, no watermark"},
            {"narration": "If you look outside, something tall looks straight back at you.", "image_prompt": "view through a bedroom window crack into thick blue fog, a very tall thin dark silhouette standing under a streetlamp staring upward, unsettling cinematic horror, moody lighting, vertical 9:16, no text"},
            {"narration": "Last night, I forgot to latch my blinds.", "image_prompt": "dimly lit bedroom at night, cold blue moonlight spilling through slightly open blinds across wooden floor, dark atmospheric horror photography, vertical 9:16, no text"},
            {"narration": "Three quiet taps echoed against the second floor glass.", "image_prompt": "close up of dark rainy bedroom window at night, faint condensation and pale fingertips lightly touching the outside glass, horror thriller cinematography, vertical 9:16, no text"},
            {"narration": "My bedroom is on the second floor. There is no balcony.", "image_prompt": "exterior low angle looking up at a dark two-story house in heavy fog at night, sheer brick wall beneath a dimly lit second floor window, eerie silence, cinematic horror, vertical 9:16, no text"},
            {"narration": "I held my breath and kept my eyes glued to the floor.", "image_prompt": "person silhouette sitting frozen on edge of dark bed looking down, long cold shadows across bedroom rug, moody teal and amber horror lighting, vertical 9:16, no text"},
            {"narration": "Then my mom's voice whispered from outside the glass.", "image_prompt": "eerie misty window pane glowing softly in cold moonlight, faint blurred ghostly reflection on the glass, psychological horror film frame, vertical 9:16, no text"},
            {"narration": "Open up, honey. It's freezing out here.", "image_prompt": "dark foggy backyard seen from above through tree branches, lonely yellow porch light glowing weakly into blue mist, chilling horror mood, vertical 9:16, no text"},
            {"narration": "Except my mom was sleeping in the room right next door.", "image_prompt": "dark narrow wooden hallway at night, one bedroom door slightly ajar with soft warm nightlight leaking out, deep shadows, suspenseful horror still, vertical 9:16, no text"},
            {"narration": "I didn't move until the sky turned pale grey.", "image_prompt": "quiet dawn breaking over foggy small town rooftops, pale blue-grey sky, lingering mist between brick houses, eerie calm after night, vertical 9:16, no text"},
            {"narration": "When I finally checked the glass, there were no fingerprints.", "image_prompt": "pale morning light hitting an empty dusty window glass from inside a quiet bedroom, clean untouched glass, haunting subtle horror atmosphere, vertical 9:16, no text"},
            {"narration": "Just a wet handprint—on the inside of my window.", "image_prompt": "chilling cinematic horror close up of a faint dark wet handprint pressed on the inside surface of a foggy bedroom window, cold morning light, vertical 9:16, no text"},
        ],
    },
    {
        "title": "In This Town, Your Reflection Moves One Second Late",
        "caption": "In this town, everyone avoids mirrors after midnight.\nWait until the very last line...\n\n#InThisTown #HorrorStory #ScaryStories #Shorts #Reels",
        "hashtags": "#InThisTown #HorrorStory #ScaryStories #MirrorHorror #PlotTwist #Shorts #Reels #TikTokHorror",
        "orange_words": ["mirror", "reflection", "midnight", "late", "smile", "blink"],
        "scenes": [
            {"narration": "In this town, every mirror lags one second behind you.", "image_prompt": "dimly lit vintage bathroom at night, foggy antique mirror reflecting empty dark doorway behind sink, flickering warm bulb, cinematic horror film still, vertical 9:16, no text"},
            {"narration": "If you wave, your reflection waits a heartbeat before waving back.", "image_prompt": "eerie dark hallway mirror with soft blue candlelight, blurred shadowy figure standing slightly out of sync in reflection, moody horror photography, vertical 9:16, no text"},
            {"narration": "Nobody really talks about it. We just turn mirrors away at night.", "image_prompt": "small town antique bedroom at dusk, tall oval mirror covered with a heavy dark cloth sheet, eerie shadows, vertical 9:16, no text"},
            {"narration": "Last Tuesday, my hallway clock struck midnight.", "image_prompt": "old grandfather clock in shadowed hallway showing midnight, cold moonlight streaming through narrow window, horror movie aesthetic, vertical 9:16, no text"},
            {"narration": "I forgot to cover the mirror at the top of the stairs.", "image_prompt": "dark wooden staircase leading up toward an uncovered antique wall mirror glowing faintly in moonlight, atmospheric horror, vertical 9:16, no text"},
            {"narration": "I froze halfway up and raised my right hand.", "image_prompt": "silhouette of a young person halfway up dark creaking stairs, cold blue mist, deep dramatic shadows, cinematic thriller still, vertical 9:16, no text"},
            {"narration": "One second passed. Nothing moved.", "image_prompt": "still moody bathroom mirror surface slightly fogged over, unsettling darkness behind the glass, low amber rim light, horror film frame, vertical 9:16, no text"},
            {"narration": "Two seconds passed. Then the figure in the glass smiled.", "image_prompt": "dark eerie reflection inside a dusty cracked mirror, vague shadowy face smiling faintly in deep darkness, subtle psychological horror, vertical 9:16, no text"},
            {"narration": "I wasn't smiling.", "image_prompt": "dramatic dark shadow falling across hallway floor beside a flickering lamp, eerie quiet terror, vertical 9:16, no text"},
            {"narration": "I sprinted back down the stairs and flipped every light switch on.", "image_prompt": "bright harsh hallway lights illuminating empty wooden stairs at night, long sharp shadows retreating into corners, cinematic horror, vertical 9:16, no text"},
            {"narration": "The mirror looked normal again. Empty. Still.", "image_prompt": "quiet empty hallway mirror reflecting only a warm glowing lamp and bare wallpaper, haunting stillness, vertical 9:16, no text"},
            {"narration": "Until I blinked—and realized it didn't blink with me.", "image_prompt": "extreme moody cinematic horror shot of a dimly lit antique mirror with faint glowing dust particles in cold blue light, unsettling atmosphere, vertical 9:16, no text"},
        ],
    },
]


def load_history() -> list[str]:
    if HISTORY_PATH.exists():
        try:
            return json.loads(HISTORY_PATH.read_text(encoding="utf-8"))
        except Exception:
            return []
    return []


def save_history(titles: list[str]) -> None:
    HISTORY_PATH.write_text(json.dumps(titles[-50:], indent=2), encoding="utf-8")


def generate_story_gemini(past_titles: list[str]) -> dict | None:
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        return None
    avoid = ", ".join(past_titles[-15:]) if past_titles else "none"
    prompt = f"""Write ONE original viral faceless vertical horror story Short (~55-65 seconds spoken, ~150-170 words total).
Hook must start with "In this town, ..." and deliver a chilling, clever twist on the final line.
Do NOT repeat any of these past titles: {avoid}.
Return ONLY valid JSON (no markdown fences) with this exact structure:
{{
  "title": "catchy short title under 70 chars",
  "caption": "2-line engaging spoiler-free caption ending with a question + hashtags",
  "hashtags": "#InThisTown #HorrorStory #ScaryStories #PlotTwist #Shorts #Reels #TikTokHorror",
  "orange_words": ["5-6 single lowercase horror keywords from the story"],
  "scenes": [
    {{
      "narration": "1 short crisp spoken sentence (8-16 words)",
      "image_prompt": "detailed dark cinematic horror film still prompt matching the sentence, moody blue/amber lighting, atmospheric fog/shadows, vertical 9:16, no text, no watermark, no gore"
    }}
  ]
}}
Use 10 to 12 scenes total. Keep it creepy, suspenseful, PG-13, and advertiser-safe."""

    for model in ("gemini-2.5-flash", "gemini-2.0-flash"):
        try:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
            r = requests.post(
                url,
                json={"contents": [{"parts": [{"text": prompt}]}],
                      "generationConfig": {"temperature": 1.0, "responseMimeType": "application/json"}},
                timeout=45,
            )
            r.raise_for_status()
            txt = r.json()["candidates"][0]["content"]["parts"][0]["text"].strip()
            txt = re.sub(r"^```(?:json)?\s*|\s*```$", "", txt, flags=re.I)
            data = json.loads(txt)
            if isinstance(data.get("scenes"), list) and len(data["scenes"]) >= 6:
                print(f"Generated fresh story via {model}: {data['title']}")
                return data
        except Exception as e:
            print(f"Gemini {model} error: {e}")
    return None


def pick_story() -> dict:
    past = load_history()
    story = generate_story_gemini(past)
    if not story:
        candidates = [s for s in FALLBACK_STORIES if s["title"] not in past]
        story = random.choice(candidates or FALLBACK_STORIES)
        print(f"Using fallback story: {story['title']}")
    past.append(story["title"])
    save_history(past)
    return story


def get_dur(path: Path) -> float:
    out = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(path),
    ], text=True).strip()
    return float(out)


async def synth_scene_voice(idx: int, text: str) -> tuple[Path, float, list[dict]]:
    mp3 = SCENES_DIR / f"s{idx:02d}.mp3"
    wav = SCENES_DIR / f"s{idx:02d}.wav"
    events = []
    voices = [VOICE, "en-US-GuyNeural", "en-US-BrianNeural", "en-US-ChristopherNeural"]
    ok = False
    for attempt in range(4):
        v = voices[attempt % len(voices)]
        try:
            events = []
            comm = edge_tts.Communicate(text, v, rate=RATE, pitch=PITCH)
            with open(mp3, "wb") as f:
                async for chunk in comm.stream():
                    if chunk["type"] == "audio":
                        f.write(chunk["data"])
                    elif chunk["type"] == "WordBoundary":
                        events.append({
                            "w": chunk["text"],
                            "s": chunk["offset"] / 1e7,
                            "e": (chunk["offset"] + chunk["duration"]) / 1e7,
                        })
            if mp3.exists() and mp3.stat().st_size > 1000:
                ok = True
                break
        except Exception as e:
            print(f"Scene {idx:02d} edge-tts attempt {attempt+1} ({v}) failed: {e}")
            await asyncio.sleep(1.5 + attempt * 1.0)
    if not ok:
        print(f"Scene {idx:02d} falling back to gTTS")
        events = []
        gTTS(text=text, lang="en", slow=False).save(str(mp3))
    subprocess.run([
        "ffmpeg", "-y", "-i", str(mp3), "-ar", "48000", "-ac", "1", str(wav),
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    dur = get_dur(wav)
    if not events:
        toks = text.replace("—", " ").split()
        total_chars = max(1, sum(len(t) for t in toks))
        cur = 0.0
        for t in toks:
            wd = dur * (len(t) / total_chars)
            events.append({"w": t, "s": cur, "e": cur + wd})
            cur += wd
    return wav, dur, events


def make_fallback_image(path: Path, seed: int) -> None:
    rng = random.Random(seed)
    img = Image.new("RGB", (W, H), (10, 14, 24))
    draw = ImageDraw.Draw(img)
    for y in range(H):
        t = y / H
        r = int(10 + 18 * (1 - t))
        g = int(14 + 26 * (1 - t))
        b = int(26 + 44 * (1 - t))
        draw.line([(0, y), (W, y)], fill=(r, g, b))
    cx, cy = rng.randint(360, 720), rng.randint(520, 920)
    for rad in range(360, 40, -20):
        alpha = max(0, 1 - rad / 360)
        col = (int(28 + 140 * alpha), int(34 + 100 * alpha), int(52 + 40 * alpha))
        draw.ellipse([cx - rad, cy - rad, cx + rad, cy + rad], fill=col)
    img = img.filter(ImageFilter.GaussianBlur(18))
    img.save(path, "JPEG", quality=92)


def fetch_scene_image(idx: int, prompt: str) -> Path:
    out = SCENES_DIR / f"s{idx:02d}.jpg"
    full_prompt = f"{prompt}, cinematic lighting, ultra detailed, photorealistic dark thriller, 9:16 portrait, no text, no watermark"
    encoded = urllib.parse.quote(full_prompt)
    seed = random.randint(1000, 999999)
    url = f"https://image.pollinations.ai/prompt/{encoded}?width={W}&height={H}&model=flux&nologo=true&seed={seed}"
    for attempt in range(3):
        try:
            r = requests.get(url, timeout=65)
            if r.status_code == 200 and len(r.content) > 15000:
                out.write_bytes(r.content)
                with Image.open(out) as im:
                    im = im.convert("RGB").resize((W, H), Image.Resampling.LANCZOS)
                    im.save(out, "JPEG", quality=92)
                print(f"Scene {idx:02d} image OK")
                return out
        except Exception as e:
            print(f"Scene {idx:02d} image attempt {attempt+1} failed: {e}")
        time.sleep(2.5)
    print(f"Scene {idx:02d} using moody fallback backdrop")
    make_fallback_image(out, seed)
    return out


def fmt_ass(sec: float) -> str:
    sec = max(0.0, sec)
    h = int(sec // 3600)
    m = int((sec % 3600) // 60)
    s = sec % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def clean_word(w: str) -> str:
    return re.sub(r"[^a-z]", "", w.lower())


def write_ass(all_words: list[dict], orange_set: set[str], font_name: str) -> Path:
    ass_path = OUT_DIR / "captions.ass"
    header = f"""[Script Info]
Title: Daily Horror Short
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,{font_name},84,&H00FFFFFF,&H00FFFFFF,&H00000000,&H90000000,-1,0,0,0,100,100,0,0,1,7,2,5,60,60,60,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines = [header]
    by_scene: dict[int, list[dict]] = {}
    for w in all_words:
        by_scene.setdefault(w["scene"], []).append(w)

    for sid in sorted(by_scene):
        sw = by_scene[sid]
        chunks = []
        i = 0
        while i < len(sw):
            rem = len(sw) - i
            take = 2 if rem == 4 else min(3, rem)
            chunks.append(sw[i : i + take])
            i += take
        for c_idx, ch in enumerate(chunks):
            for w_idx, active in enumerate(ch):
                t0 = float(active["s"])
                if w_idx + 1 < len(ch):
                    t1 = float(ch[w_idx + 1]["s"])
                elif c_idx + 1 < len(chunks):
                    t1 = min(float(active["e"]) + 0.08, float(chunks[c_idx + 1][0]["s"]))
                else:
                    t1 = float(active["e"])
                if t1 <= t0:
                    t1 = t0 + 0.08
                parts = []
                for j, it in enumerate(ch):
                    txt = it["w"].replace("\\", "").replace("{", "").replace("}", "")
                    if sid == 0 and c_idx == 0:
                        txt = txt.upper()
                    is_o = clean_word(it["w"]) in orange_set
                    if j == w_idx:
                        col = "&H1A8CFF&" if is_o else "&H30E0FF&"
                        parts.append(f"{{\\c{col}}}{txt}{{\\c&HFFFFFF&}}")
                    elif is_o:
                        parts.append(f"{{\\c&H50A8FF&}}{txt}{{\\c&HFFFFFF&}}")
                    else:
                        parts.append(txt)
                lines.append(
                    f"Dialogue: 0,{fmt_ass(t0)},{fmt_ass(t1)},Default,,0,0,0,,{{\\an5\\pos(540,1248)}}{' '.join(parts)}\n"
                )
    ass_path.write_text("".join(lines), encoding="utf-8")
    return ass_path


def render_scene_clip(idx: int, img_path: Path, dur: float) -> Path:
    clip = SCENES_DIR / f"s{idx:02d}.mp4"
    n_frames = max(1, int(round(dur * FPS)))
    zoom_in = (idx % 2 == 0)
    z_expr = f"min(zoom+0.0012,1.14)" if zoom_in else f"if(eq(on,1),1.14,max(zoom-0.0012,1.0))"
    vf = (
        f"scale=1242:2208:force_original_aspect_ratio=increase,crop=1242:2208,"
        f"zoompan=z='{z_expr}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n_frames}:s={W}x{H}:fps={FPS},"
        f"vignette=PI/4,format=yuv420p"
    )
    subprocess.run([
        "ffmpeg", "-y", "-loop", "1", "-i", str(img_path),
        "-vf", vf, "-frames:v", str(n_frames), "-r", str(FPS),
        "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
        str(clip),
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return clip


async def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    SCENES_DIR.mkdir(parents=True, exist_ok=True)

    story = pick_story()
    scenes = story["scenes"]
    orange_set = {clean_word(w) for w in story.get("orange_words", [])}

    clips = []
    voice_wavs = []
    all_words = []
    t_cursor = 0.0

    for idx, sc in enumerate(scenes):
        wav, vdur, we = await synth_scene_voice(idx, sc["narration"])
        slot = vdur + (0.28 if idx in (0, len(scenes) - 1) else 0.16)
        img = fetch_scene_image(idx, sc["image_prompt"])
        clip = render_scene_clip(idx, img, slot)
        clips.append(clip)
        voice_wavs.append((wav, t_cursor))
        for item in we:
            all_words.append({
                "scene": idx,
                "w": item["w"],
                "s": round(t_cursor + item["s"], 4),
                "e": round(t_cursor + item["e"], 4),
            })
        t_cursor += slot
        print(f"Prepared scene {idx+1}/{len(scenes)} ({slot:.2f}s)")

    total_dur = t_cursor + 0.5
    concat_file = OUT_DIR / "concat.txt"
    concat_file.write_text(
        "".join(f"file '{c.resolve().as_posix()}'\n" for c in clips),
        encoding="utf-8",
    )

    # Mix voiceover + BGM
    inputs = ["-stream_loop", "-1", "-i", str(BGM_PATH)] if BGM_PATH.exists() else []
    filters = ["[0:a]volume=0.22[bgm]"] if BGM_PATH.exists() else []
    labels = ["[bgm]"] if BGM_PATH.exists() else []
    start_idx = 1 if BGM_PATH.exists() else 0

    for k, (wpath, offset_s) in enumerate(voice_wavs):
        inputs.extend(["-i", str(wpath)])
        ms = int(round(offset_s * 1000))
        lbl = f"v{k}"
        filters.append(f"[{start_idx + k}:a]adelay={ms}|{ms},volume=1.22[{lbl}]")
        labels.append(f"[{lbl}]")

    filters.append(
        f"{''.join(labels)}amix=inputs={len(labels)}:duration=longest:normalize=0,"
        f"atrim=0:{total_dur:.3f},apad=whole_dur={total_dur:.3f}[outa]"
    )
    master_wav = OUT_DIR / "master.wav"
    subprocess.run([
        "ffmpeg", "-y", *inputs, "-filter_complex", ";".join(filters),
        "-map", "[outa]", "-ar", "48000", "-ac", "2", str(master_wav),
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    font_name = "Arial Black" if os.name == "nt" else "DejaVu Sans"
    ass_path = write_ass(all_words, orange_set, font_name)
    ass_esc = ass_path.resolve().as_posix().replace(":", "\\:")

    fade_st = max(0.0, total_dur - 0.5)
    final_mp4 = OUT_DIR / "short.mp4"
    subprocess.run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_file),
        "-i", str(master_wav),
        "-vf", f"ass='{ass_esc}',fade=t=out:st={fade_st:.3f}:d=0.45,format=yuv420p",
        "-c:v", "libx264", "-preset", "medium", "-b:v", "8M", "-maxrate", "10M", "-bufsize", "16M",
        "-c:a", "aac", "-b:a", "192k", "-r", str(FPS), "-shortest", "-movflags", "+faststart",
        str(final_mp4),
    ], check=True)

    meta = {
        "date": datetime.datetime.utcnow().strftime("%Y-%m-%d"),
        "title": story["title"],
        "caption": story["caption"],
        "hashtags": story["hashtags"],
        "full_caption": f"{story['caption']}\n\n{story['hashtags']}",
        "duration": round(total_dur, 2),
    }
    (OUT_DIR / "meta.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print(f"DONE -> {final_mp4} ({total_dur:.2f}s)")


if __name__ == "__main__":
    asyncio.run(main())
