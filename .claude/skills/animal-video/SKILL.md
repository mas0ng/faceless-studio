---
name: animal-video
description: Create or resume a Talking Animals short in Faceless Studio. Use for an animated animal request, character and accent prompt, or returned voiceover. Guide length selection, check ElevenLabs, handle manual audio, and render a captioned vertical MP4.
---

# Talking Animals

## 1. Ask first

For every new project your first question must be **How long would you like your video to be?** Present a single-choice question with these exact four labels, in order. Use AskUserQuestion or equivalent if available, otherwise show this numbered menu and accept a number or label.

1. 20-30s
2. 30-40s
3. 40-60s
4. Just over 1 min

**Wait for the answer.** No defaults or bundled questions. For a resumed project with a confirmed choice, skip this step. Keep the selected string for `length` in the plan.

## 2. Write for the character

Reuse the animal, accent, language, personality and situation the user gave. Ask for missing animal and accent, and invite a personality or topic if missing. Use English unless another language is requested. Keep an accent in the performance direction. Avoid phonetic caricatures. Read `niches/talking_animals/FORMAT.md` from the repository root to see what the renderer supports. For a new animal, make a distinct local model extension and check its preview before promising a match. If you cannot extend it, offer supported alternatives and wait for their choice.

Read `niches/talking_animals/SHOTS.md`. Use cinema mode by default. Open with a visual problem, escalate it twice and finish on a short payoff. Allow pauses. Aim for about 55–65, 78–90, 110–130 or 150–165 spoken words respectively. Target 25, 35, 50 or 65 seconds. Adapt to pace. Show the script as a single clean, copyable dialogue block. Put voice direction, speaker notes and suggested timing outside it. No automatic promotion, creator references, catchphrases or third-party voices.

## 3. Check the actual ElevenLabs connection

Discover available tools, including deferred tools or MCP connections, for ElevenLabs speech generation and voice search. If exposed, use a read-only account or voice-list call to confirm that it works. If the user configured an official local ElevenLabs CLI with speech support, check its help and authenticated voice list instead. Do not inspect secret files, display tokens, ask for API keys in chat or install a voice connector. A Python package, an inaccessible tool, or a text description of an integration alone does not confirm a connection. Never use a paid request as a test. State the result briefly.

- **Available** — suggest one or two available voices matching the requested accent or use a voice the user has rights to. Confirm script, voice and permission to spend credits. Offer manual upload as an alternative. After approval generate only the approved dialogue, once. Poll the same job and download the file privately to `work/`. Do not duplicate a paid request on timeout. If authentication or download fails, explain and switch to the manual route. Respect the tool's own instructions.
- **Missing, blocked, unverified or manual** — show the clean script if not already visible, plus a short direction on accent, energy and pacing. Explicitly ask the user to paste just the dialogue into their preferred voice generator, select the requested voice, generate the audio, download it, then **upload the MP3 or WAV here** or give a readable local path. **Stop and wait.** A file on the user's computer is not accessible to a remote chat unless uploaded. Never substitute a synthetic placeholder, a different voice, a silent movie or an unrelated recording.
- **Audio already supplied** — use it without paid generation. If its words differ from the script, align to the recorded take using available transcription with permission, or ask for the exact transcript.

## 4. Build and deliver

1. Use a fresh `work/` subfolder for the project. Store the take, selected duration, approved script and `plan.json` there for resumption. If the environment is temporary provide a project download before the user leaves.
2. Follow `niches/talking_animals/FORMAT.md`. Use natural caption phrases matching the spoken take. Prefer explicit seconds from available word timestamps. Otherwise omit every `at` and check the estimated breaks. Plan changes in pose, zoom and setting around story beats. Set `"style":"cinema"`. Use at least three motivated camera angles, a visible story object or supporting character, and a visual payoff. Choose a custom action if the available ones do not tell the story. Render and inspect stills of the opening, key action and payoff first. If OpenGL is unavailable, disclose the simpler result and use `--classic`.
3. Use the repository's `studio.py` and the setup instructions in `README.md`. Use an isolated environment when needed. If a recorded duration misses the range, report actual and requested lengths. Offer a revised script and new take, or acceptance of the actual length. Never truncate speech, spend more credits, pad with silence or change speed on your own.
4. Render the MP4. Check the audio and video streams, duration, first and last spoken words, a few frames, mouth movement and caption placement when tools permit. Check the final line has room to finish. Correct any problems you can verify. State checks you could not run. Provide the finished MP4 as a downloadable attachment or actual local path and a short post caption.
5. If sandbox limits block rendering, give the personalized JSON plan as a file or a complete copyable block, the exact expected audio filename, and commands from README adapted to their OS. Include a project ZIP if possible. Do not claim an export exists until it does.
