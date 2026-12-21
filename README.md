# Faceless Studio

Turn one voice recording into a talking animal short. The first niche is **Talking Animals**. Use the same prompt in ChatGPT or Claude Code.

## Copy this starter prompt

```text
Download https://github.com/mas0ng/faceless-studio into a new folder,
read START_HERE.md and follow it. Use the Talking Animals niche.
Make a fox with a Scottish accent who takes his security job way too seriously.
```

Change the last line to describe your animal, accent and personality. Keep **Talking Animals** in the prompt. For example, try “Make a rabbit with a Welsh accent who runs a garden like a five-star hotel.”

![A fox at night, a rabbit in the garden, a panda in the studio and a cat at night](examples/cast.jpg)

## What happens next

1. Pick **20-30s**, **30-40s**, **40-60s** or **Just over 1 min** (61–75 seconds).
2. Review your script. Your agent checks whether it can actually use ElevenLabs. If connected, choose a voice and approve credit use. Otherwise, paste the dialogue into your own voice generator and upload the MP3 or WAV to the same chat. Your own recording works too.
3. The agent makes a shot plan, previews it and renders a vertical 1080 × 1920 MP4 with captions and sound. Use voices you have permission to use. No API key is needed by the renderer.

**Access varies by chat.** Direct rendering needs file access and Python execution with the dependencies below. If your chat cannot fetch GitHub, [download the ZIP](https://github.com/mas0ng/faceless-studio/archive/refs/heads/main.zip) and attach it with the prompt. If code execution is unavailable, ask for your `plan.json` and follow the local steps. A link alone cannot enable missing tools.

## Render on your computer

Use Python 3.11–3.14. Open a terminal inside the extracted project. Make a virtual environment once.

**Windows PowerShell**

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe studio.py examples/fox.json preview.png --still 5
```

**macOS or Linux**

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python studio.py examples/fox.json preview.png --still 5
```

The still works without audio. Save the matching voiceover and personalized plan as `work/voice.mp3` and `work/plan.json`. Create the `work` folder if needed. Change the filename for WAV. Choose a new output name for each render.

```powershell
# Windows
.\.venv\Scripts\python.exe studio.py work/plan.json work/video.mp4 --audio work/voice.mp3
```

```sh
# macOS or Linux
.venv/bin/python studio.py work/plan.json work/video.mp4 --audio work/voice.mp3
```

Add `--draft` for a quick 540 × 960 preview. FFmpeg comes from PATH or imageio-ffmpeg on supported systems. Use a local FFmpeg build with libx264 if no binary is available. No GPU or Blender required.

## Make the example

Record [the fox script](examples/fox.txt) in about 22 seconds. [The example plan](examples/fox.json) has specific timings for one take. Adjust `at` to your recording or remove every `at` to estimate pauses automatically. The renderer uses voice energy to animate the jaw. It does not transcribe audio or generate speech. Always check captions against the take.

## Customize

- [Shot plan reference](niches/talking_animals/FORMAT.md) covers eight built-in animals, three backgrounds, poses, colors and timing. Other species require extending the model.
- [Agent instructions](START_HERE.md) route the prompt to the [Talking Animals skill](.claude/skills/animal-video/SKILL.md). Add future niches in their own folders under `niches/` with their own skill and register them in the entry point.
- Run `python -m unittest discover -s tests` from the project root with the dependencies installed.
- The bundled [Nunito typeface](https://github.com/google/fonts/tree/main/ofl/nunito) is distributed under its [SIL Open Font License](fonts/OFL.txt).
