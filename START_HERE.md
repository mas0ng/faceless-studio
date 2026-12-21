# Faceless Studio • Agent entry point

Use these instructions when the user asks to make a video. Work inside a new project folder. Keep the user's files private. Never publish, share or commit their audio, scripts, keys or exports.

## Route the request

1. If the user named **Talking Animals**, immediately read `.claude/skills/animal-video/SKILL.md` and follow it. The first question is the duration menu. Do not ask them to repeat information.
2. If a niche is missing, ask which niche they want and show the available choices. The currently supported niche is **Talking Animals**. Be honest about unimplemented requests.
3. If this is an existing project, continue from the last confirmed step. An audio upload after a script means resume with that file.

## Getting the files

If you can see this document but do not yet have the files, fetch https://github.com/mas0ng/faceless-studio/archive/refs/heads/main.zip into a fresh workspace and extract the project, or clone https://github.com/mas0ng/faceless-studio.git. Read the actual local instructions, including hidden folders. Do not overwrite an existing project. If GitHub access is blocked, ask for the project ZIP instead of guessing what the renderer does. If only a browser is available, the skill is also at https://raw.githubusercontent.com/mas0ng/faceless-studio/main/.claude/skills/animal-video/SKILL.md .

The chat must have file access and Python execution to render directly. If unavailable, still run the guided conversation and supply the personalized plan and local commands. Never promise that an untested tool is installed.
