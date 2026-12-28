# Daily Faceless Horror Shorts (Laptop-OFF Automation)

Runs every day at **6:00 PM IST (`12:30 UTC`)** on GitHub Actions for **\$0**:
1. Writes a fresh `"In this town..."` dark cinematic horror Short via **Gemini API** (with built-in fallback stories).
2. Generates eerie storyteller voiceover via free **edge-tts** (`en-US-AndrewNeural`).
3. Generates 10–12 vertical `1080×1920` dark cinematic horror scenes via **Pollinations.ai**.
4. Edits with **FFmpeg** (slow Ken Burns zoom/pan, dark vignette, `assets/bgm.mp3`, bold word-by-word captions).
5. Uploads `short.mp4` to a public **GitHub Release** link and pings **`ZAPIER_WEBHOOK_URL`** to auto-post to **YouTube Shorts** and **Instagram Reels**.

## One-time GitHub Secrets setup
Go to **Settings → Secrets and variables → Actions → New repository secret**:
- `GEMINI_API_KEY`: your Google AI Studio Gemini API key
- `ZAPIER_WEBHOOK_URL`: the Catch Hook URL from your Zapier workflow

## Manual test run
Go to **Actions → Daily Faceless Horror Short → Run workflow**.
