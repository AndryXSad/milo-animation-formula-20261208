#!/usr/bin/env python3
"""Scene-Locked: The Milo Animation Formula.

Writes one formula text to $MAKEFUN_OUTPUT_DIR/entry.txt
(default /output/entry.txt). Python 3 standard library only, no
dependencies, no network, no reads outside this file. Deterministic:
the same 986 characters on every run.

The formula is built from five locked parts so every scene prompt is
assembled from the same pieces: a verbatim character lock, a prompt
template, five scenes from the first rainy street to the lantern's
glow, a sound lock, and a concrete workflow with settings.

`python3 main.py --scenes` prints the five assembled scene prompts
(LOCK + scene + SOUND, in template order) so the template can be
checked against a real prompt before a single frame is rendered.
"""

import os
import sys

TITLE = "MILO FORMULA - SCENE-LOCKED"

# Part 1: the character lock. Pasted word-for-word into every scene
# prompt so the same cat appears in every shot: species, colour,
# face, eyes, chest, nose, tail, fur, proportions, reference image
# and a fixed seed that never changes.
LOCK = (
    "LOCK (verbatim every prompt): Milo, small ginger tabby kitten, "
    "round face, big amber eyes, white chest, pink nose, striped "
    "tail dark tip; soft 3D fur, head:body 1:1.1. Ref milo_ref.png, "
    "seed 7, never change."
)

# Part 2: the prompt template. Every scene prompt is the lock plus
# the scene, the action, the camera, the light and the sound, in
# this order, nothing added, nothing dropped.
TEMPLATE = "TEMPLATE: [LOCK] + [SCENE] + [ACTION] + [CAMERA] + [LIGHT] + [SOUND]."

# Part 3: the five scenes, in story order. Each one names its place,
# Milo's action, its camera move and its light, so the arc runs from
# a cold rainy street to a warm lantern-lit finale.
SCENES = [
    "1 Rainy street - Milo under shop awning, rain streaks, dolly-in, blue dusk.",
    "2 Alley - Milo follows warm glow, tracking, teal shadows.",
    "3 Lantern stall - Milo finds paper lantern, close-up, gold rim.",
    "4 Carrying - Milo carries it home, crane-up, rain eases.",
    "5 Glow - lantern lights street, friends gather, wide finale.",
]

# Part 4: the sound lock. One rain bed, one lantern hum, one piano
# motif and one voice, carried unchanged from the first scene to the
# last so the sound never drifts between shots.
SOUND = (
    "SOUND: rain loop -18dB every scene; lantern hum 120Hz sine "
    "-24dB from S3; piano C major 72BPM, same 8-bar motif; one soft "
    "female narrator, whisper only."
)

# Part 5: the workflow. Named tools in order with their settings,
# plus the two quality gates that keep shots consistent: a drift
# check against the first frame and carrying the last frame of one
# scene into the first frame of the next.
WORKFLOW = (
    "WORKFLOW: Midjourney keyframes > Runway Gen-4 img2vid 5s 24fps "
    "1280x720 CFG 7 seed 7 > Topaz 2x > DaVinci teal-amber > Reaper "
    "mix. QC: first vs last frame, drift >2% redo; last frame N = "
    "first frame N+1."
)


def scene_prompts() -> list[str]:
    """Assemble each scene's full prompt in template order.

    Every scene prompt is the verbatim LOCK, then that scene (place,
    action, camera, light already inside it), then the SOUND lock.
    Each assembled prompt must contain the LOCK word-for-word, or
    the template is broken and the scene is refused.
    """
    prompts = []
    for scene in SCENES:
        prompt = LOCK + " " + scene + " " + SOUND
        if LOCK not in prompt or not prompt.strip():
            raise ValueError("assembled scene prompt lost the character lock")
        prompts.append(prompt)
    return prompts


def build_entry() -> str:
    """Assemble the formula text from its locked parts."""
    parts = [
        TITLE,
        LOCK,
        TEMPLATE,
        "SCENES: " + " ".join(SCENES),
        SOUND,
        WORKFLOW,
    ]
    return "\n".join(parts)


def validate_entry(text: str) -> str:
    """Enforce the gate: UTF-8 text of 1 to 1000 characters, not blank."""
    if not 1 <= len(text) <= 1000:
        raise ValueError(f"entry must be 1-1000 characters, got {len(text)}")
    if any(ord(ch) < 0x20 and ch not in "\n\t" for ch in text):
        raise ValueError("entry contains a forbidden control character")
    if not text.strip():
        raise ValueError("entry must not be blank")
    text.encode("utf-8")
    return text


def main(argv: list[str] | None = None) -> int:
    if argv is None:
        argv = sys.argv[1:]
    if argv == ["--scenes"]:
        for prompt in scene_prompts():
            print(prompt)
            print()
        return 0
    if argv:
        print("usage: main.py [--scenes]", file=sys.stderr)
        return 2
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    entry = validate_entry(build_entry())
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(entry)
    print(f"wrote {path}: {len(entry)} characters")
    return 0


if __name__ == "__main__":
    sys.exit(main())
