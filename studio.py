"""Faceless Studio. Render a plan to a still or a voiced short, entirely locally."""

import argparse
import bisect
import json
import math
from pathlib import Path
import shutil
import subprocess
import tempfile

import numpy as np
from niches.talking_animals.stage import CAST, SCENES, POSES, SHOTS, ACTIONS, frame

LENGTHS = {"20-30s": (20, 30), "30-40s": (30, 40), "40-60s": (40, 60), "Just over 1 min": (61, 75)}
RATE = 24000


def read_plan(path):
    plan = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    for field, allowed in (("length", LENGTHS), ("animal", CAST), ("scene", SCENES)):
        if plan.get(field) not in allowed:
            raise ValueError(f"Choose {field} from {list(allowed)}")
    if plan.get("style", "classic") not in ("cinema", "classic"):
        raise ValueError("Choose cinema or classic.")
    beats = plan.get("beats", [])
    if not beats:
        raise ValueError("Include at least one caption beat.")
    last = -1
    for i, b in enumerate(beats):
        if not b.get("text", "").strip() or len(b["text"]) > 65:
            raise ValueError(f"Beat {i + 1} needs a caption of 1 to 65 characters.")
        if b.get("pose", "talk") not in POSES or b.get("scene", plan["scene"]) not in SCENES:
            raise ValueError(f"Unknown pose or scene on beat {i + 1}.")
        if b.get("shot", "medium") not in SHOTS or b.get("action", "idle") not in ACTIONS:
            raise ValueError(f"Unknown shot or action on beat {i + 1}.")
        if b.get("partner", "fox") not in CAST:
            raise ValueError("Choose a partner from the cast.")
        if b.get("prop") not in (None, "key", "phone", "letter", "carrot"):
            raise ValueError("Choose a supported handheld prop.")
        if not -3.15 <= b.get("turn", 0) <= 3.15 or not -240 <= b.get("x", 0) <= 240:
            raise ValueError("Check character position or turn.")
        if not 0.8 <= b.get("zoom", 1) <= 1.4:
            raise ValueError("Keep zoom between 0.8 and 1.4.")
        if "at" in b:
            x = b["at"]
            if not math.isfinite(x) or x <= last or (i == 0 and x != 0):
                raise ValueError("Start times must increase from zero.")
            last = x
        elif any("at" in beat for beat in beats):
            raise ValueError("Either time every beat or omit all at fields.")
    return plan


def ffmpeg():
    if shutil.which("ffmpeg"):
        return shutil.which("ffmpeg")
    try:
        import imageio_ffmpeg

        return imageio_ffmpeg.get_ffmpeg_exe()
    except (ImportError, RuntimeError) as e:
        raise RuntimeError("Install requirements.txt or put FFmpeg on PATH.") from e


def decode(path):
    # Restrict the demuxer to local input. Never treat a plan as a shell command.
    result = subprocess.run(
        [
            ffmpeg(),
            "-v",
            "error",
            "-nostdin",
            "-protocol_whitelist",
            "file,pipe",
            "-i",
            str(Path(path).resolve(strict=True)),
            "-t",
            "91",
            "-vn",
            "-ac",
            "1",
            "-ar",
            str(RATE),
            "-f",
            "s16le",
            "-",
        ],
        stdout=subprocess.PIPE,
        check=True,
    )
    pcm = np.frombuffer(result.stdout, dtype="<i2").astype(float) / 32768
    if len(pcm) < RATE or np.max(np.abs(pcm)) < 0.001:
        raise ValueError("This recording is empty, too short or silent.")
    return pcm


def analyze(plan, pcm, fps, allow_mismatch=False):
    duration = len(pcm) / RATE
    lo, hi = LENGTHS[plan["length"]]
    if duration > 90 or (not allow_mismatch and not lo <= duration <= hi):
        raise ValueError(
            f"Recording is {duration:.2f}s. Target {lo} to {hi}s. "
            "Use a matching take, or --accept-length for an approved change up to 90s."
        )
    count = math.ceil(duration * fps)
    samples = np.pad(pcm, (0, count * (RATE // fps) - len(pcm))).reshape(count, -1)
    rms = np.sqrt((samples**2).mean(1))
    level = np.clip((rms / max(np.percentile(rms, 93), 1e-6) - 0.045) * 1.25, 0, 1) ** 0.65
    mouth = np.convolve(level, [0.16, 0.72, 0.12], mode="same")
    beats = plan["beats"]
    if "at" in beats[0]:
        starts = [b["at"] for b in beats]
        if starts[-1] >= duration:
            raise ValueError("Final caption is outside audio. Retime the beats.")
    else:
        # Estimate speech boundaries by word weights and nearby pauses.
        weight = np.array(
            [len(b["text"].split()) + 0.35 + (0.6 if b["text"][-1] in ".!?" else 0) for b in beats]
        )
        starts = [0.0]
        edges = np.r_[0, weight.cumsum() / weight.sum() * duration]
        for i, ideal in enumerate(edges[1:-1], 1):
            radius = min(0.6, 0.42 * min(ideal - edges[i - 1], edges[i + 1] - ideal))
            idx = np.arange(
                max(0, int((ideal - radius) * fps)), min(count, int((ideal + radius) * fps) + 1)
            )
            score = mouth[idx] + 0.35 * np.abs(idx / fps - ideal) / max(radius, 0.001)
            starts.append(float(idx[score.argmin()] / fps))
        if min(np.diff(starts + [duration])) < 0.14:
            raise ValueError("Too many beats for this audio. Combine short captions.")
    return mouth, starts


def render(plan, audio, output, scale, fps, allow_mismatch=False):
    pcm = decode(audio)
    mouth, starts = analyze(plan, pcm, fps, allow_mismatch)
    print("Caption starts in seconds", [round(t, 2) for t in starts], flush=True)
    w, h = 540 * scale, 960 * scale
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        movie = Path(tmp) / "render.mp4"
        command = [
            ffmpeg(),
            "-v",
            "error",
            "-f",
            "rawvideo",
            "-s",
            f"{w}x{h}",
            "-pix_fmt",
            "rgb24",
            "-r",
            str(fps),
            "-i",
            "-",
            "-protocol_whitelist",
            "file,pipe",
            "-i",
            str(audio.resolve()),
            "-map",
            "0:v:0",
            "-map",
            "1:a:0",
            "-map_metadata",
            "-1",
            "-c:v",
            "libx264",
            "-crf",
            "17",
            "-preset",
            "veryfast",
            "-pix_fmt",
            "yuv420p",
            "-c:a",
            "aac",
            "-b:a",
            "160k",
            "-ar",
            "48000",
            "-movflags",
            "+faststart",
            "-shortest",
            str(movie),
        ]
        with subprocess.Popen(command, stdin=subprocess.PIPE) as proc:
            try:
                for i, level in enumerate(mouth):
                    t = i / fps
                    index = bisect.bisect_right(starts, t) - 1
                    beat = plan["beats"][index]
                    image = frame(
                        plan, beat, t, round(float(level) * 20) / 20, scale, t - starts[index]
                    )
                    proc.stdin.write(image.tobytes())
            finally:
                proc.stdin.close()
            if proc.wait():
                raise RuntimeError("FFmpeg failed to encode the MP4.")
        movie.replace(output)
    print(f"Saved {output} at {w}x{h} / {len(pcm) / RATE:.2f}s")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--audio", type=Path, help="Local narration for MP4 export")
    parser.add_argument("--still", type=int, help="Render one beat to PNG, starting at 1")
    parser.add_argument("--draft", action="store_true", help="540x960 and 15 frames per second")
    parser.add_argument(
        "--accept-length", action="store_true", help="Allow a different recording length"
    )
    parser.add_argument("--classic", action="store_true", help="Force the CPU portrait renderer")
    args = parser.parse_args()
    plan = read_plan(args.plan)
    if args.classic:
        plan["style"] = "classic"
    if plan.get("style") == "cinema":
        try:
            from niches.talking_animals.cinema import device

            device(1 if args.draft else 2)
        except Exception as exc:
            parser.error(
                f"Cinema needs a working OpenGL 3.3 context ({exc}). Try --classic for the simplified CPU version."
            )
    scale = 1 if args.draft else 2
    if args.output.exists():
        parser.error("Output already exists. Choose a new filename.")
    if args.still is not None:
        if not 1 <= args.still <= len(plan["beats"]) or args.output.suffix.lower() != ".png":
            parser.error("Use a valid beat number and a PNG output.")
        args.output.parent.mkdir(parents=True, exist_ok=True)
        frame(plan, plan["beats"][args.still - 1], 0.5, 0.6, scale, 0.75).save(args.output)
    elif args.audio and args.output.suffix.lower() == ".mp4":
        render(plan, args.audio, args.output, scale, 15 if args.draft else 30, args.accept_length)
    else:
        parser.error("Supply --audio for an MP4 or --still N for a PNG.")


if __name__ == "__main__":
    main()
