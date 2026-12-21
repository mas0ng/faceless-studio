[![Faceless Studio — download the 2 minute 8 second video walkthrough](examples/tutorial.gif)](https://github.com/mas0ng/faceless-studio/releases/download/v1.1.0/Faceless-Studio-Tutorial.mp4)

# Faceless Studio

[English subtitles](https://github.com/mas0ng/faceless-studio/releases/download/v1.1.0/Faceless-Studio-English.srt) · [Watch the example MP4](https://github.com/mas0ng/faceless-studio/releases/download/v1.1.0/Night-Guard.mp4)

**Turn a voice recording into a captioned animal short.** Choose a character, describe its personality and let your agent plan the shots. The first niche is **Talking Animals**.

[**Download the tutorial** · MP4, 1080p, 2:08](https://github.com/mas0ng/faceless-studio/releases/download/v1.1.0/Faceless-Studio-Tutorial.mp4) &nbsp; · &nbsp; [Copy the prompt](#copy-this-starter-prompt) &nbsp; · &nbsp; [Render locally](#render-on-your-computer)

On your PC, open the [ChatGPT desktop app](https://help.openai.com/en/articles/20001276-moving-to-the-new-chatgpt-desktop-app), select **Codex** and choose an empty project folder. You can also open **Claude Code** in an empty folder.

## Copy this starter prompt

```text
Download https://github.com/mas0ng/faceless-studio into a new folder,
read START_HERE.md and follow it. Use the Talking Animals niche.
Make a fox with a Scottish accent who takes his security job way too seriously.
```

Change the last line to describe your animal, accent and personality. Keep **Talking Animals** in the prompt. For example, try “Make a rabbit with a Welsh accent who runs a garden like a five-star hotel.”

![A fox at night, a rabbit in the garden, a panda in the studio and a cat at night](examples/cast.jpg)

## What happens next

| Step | Your part | What the agent does |
| --- | --- | --- |
| 01 · Length | Pick **20-30s**, **30-40s**, **40-60s** or **Just over 1 min** | Waits for your choice before writing the script. The last option targets 61–75 seconds. |
| 02 · Story | Review the dialogue | Writes a hook, builds the joke and checks for an active ElevenLabs connection. |
| 03 · Voice | Choose a voice and approve credits, or supply your own recording | Generates an approved take if connected. Otherwise it gives you the script and waits for your MP3 or WAV. |
| 04 · Export | Check the timing and captions | Animates the character, adds subtitles and renders a **1080 × 1920** vertical MP4 with audio. |

**No voice connection?** Copy only the dialogue into your preferred voice generator. Pick the accent, generate your take, then attach the audio in the same conversation or give the agent a local path. Use voices you have permission to use. The renderer needs no API key.

<details>
<summary><strong>Video chapters</strong></summary>

| Time | Chapter |
| --- | --- |
| 0:00 | Cleaning Day and Six Hours on the Wheel from @jamaihammy |
| 0:25 | Set up an empty Codex project |
| 0:38 | Copy the prompt and choose a character |
| 0:57 | Choose the duration and check voice access |
| 1:11 | Generate and return a recording manually |
| 1:32 | Direct the action and reaction with two cameras |
| 1:43 | Watch the full Night Guard short |

The GitHub shots are screen captures. The Codex transcript excerpts come from a real run in a fresh folder. The two creator references are excerpts from earlier productions. The fox video is the actual cinema export.

</details>

<details>
<summary><strong>What if downloads or execution are blocked?</strong></summary>

Direct rendering needs local file access, Python and permission to run the renderer. If GitHub is blocked, [download the ZIP](https://github.com/mas0ng/faceless-studio/archive/refs/heads/main.zip) and attach it with the prompt, or extract it into your project and ask the agent to follow `START_HERE.md`. If execution is unavailable, ask for the personalized `plan.json` and follow the steps below.

</details>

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

Add `--draft` for a quick 540 × 960 preview. FFmpeg comes from PATH or imageio-ffmpeg on supported systems. Use a local FFmpeg build with libx264 if no binary is available. Cinema mode uses OpenGL 3.3. Add `--classic` to use the simplified CPU portrait renderer without camera cuts or extra props. Neither mode needs Blender.

## Make the example

To follow the tutorial with the same shots, choose **20-30s** and send the following after the starter prompt.

```text
Use examples/fox.txt and the cinema plan in examples/fox.json.
Show me the script and wait for my recording. Then adapt the timing
to my audio, check the first and last shots and render the full MP4.
```

Record [the fox script](examples/fox.txt) in about 22 seconds. [The example plan](examples/fox.json) has specific timings for one take. Adjust `at` to your recording or remove every `at` to estimate pauses automatically. The renderer uses voice energy to animate the jaw. It does not transcribe audio or generate speech. Always check captions against the take.

## Customize

- [Shot plan reference](niches/talking_animals/FORMAT.md) covers eight built-in animals, six scene presets, poses, colors and timing. [Direct the action](niches/talking_animals/SHOTS.md) with camera cuts, props and a second character. Other species require extending the model.
- [Agent instructions](START_HERE.md) route the prompt to the [Talking Animals skill](.claude/skills/animal-video/SKILL.md). Add future niches in their own folders under `niches/` with their own skill and register them in the entry point.
- Run `python -m unittest discover -s tests` from the project root with the dependencies installed.
- The bundled [Nunito typeface](https://github.com/google/fonts/tree/main/ofl/nunito) is distributed under its [SIL Open Font License](fonts/OFL.txt).
