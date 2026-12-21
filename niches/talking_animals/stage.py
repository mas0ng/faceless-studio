"""Small CPU stage. Coordinates use a 540 by 960 canvas with +z toward the viewer."""

from functools import lru_cache
from math import sin, cos, pi
from pathlib import Path
import random

import numpy as np
from PIL import Image, ImageColor, ImageDraw, ImageFont

# coat, bib, markings, inner ear, ear shape, face detail
CAST = {
    "fox": ("#ef6830", "#fff0cf", "#582339", "#ffaf86", "tip", "mask"),
    "rabbit": ("#ceb4fb", "#ffefe6", "#753a76", "#ff8c9b", "long", "teeth"),
    "cat": ("#fba442", "#fff1c9", "#9c4228", "#ff8697", "tip", "stripes"),
    "bear": ("#995233", "#ffcf8c", "#5c2d29", "#d38066", "round", "bear"),
    "panda": ("#fff6dd", "#fff6dd", "#302941", "#805568", "round", "patch"),
    "dog": ("#e79558", "#fff5cc", "#703936", "#b15946", "drop", "spot"),
    "hamster": ("#e48d39", "#fff2ce", "#884129", "#ff9698", "round", "teeth"),
    "mouse": ("#949bb8", "#fff4d9", "#3e3c60", "#ffa0a5", "big", "teeth"),
}
SCENES = ("night", "garden", "studio", "gate", "mirror", "exit")
SHOTS = ("wide", "medium", "reaction", "side", "insert", "reverse", "pair", "reveal")
ACTIONS = ("idle", "hop", "enter", "dash", "turn")
POSES = ("talk", "point", "shrug", "shock", "squint", "wave", "radio")
INK = "#20182b"


@lru_cache(None)
def font(size):
    f = ImageFont.truetype(str(Path(__file__).resolve().parents[2] / "fonts/Nunito.ttf"), size)
    try:
        f.set_variation_by_axes([970])
    except (AttributeError, OSError):
        pass
    return f


def rotate(yaw=0, roll=0, pitch=0):
    a, b, c, d, e, f = cos(yaw), sin(yaw), cos(roll), sin(roll), cos(pitch), sin(pitch)
    return (
        np.array([[c, -d, 0], [d, c, 0], [0, 0, 1]])
        @ np.array([[a, 0, b], [0, 1, 0], [-b, 0, a]])
        @ np.array([[1, 0, 0], [0, e, -f], [0, f, e]])
    )


@lru_cache(None)
def mesh(kind, detail):
    # Rings of an ellipsoid. Tapered ears have an offset apex.
    corners = []
    for j in range(detail + 1):
        lat = pi * (j / detail - 0.5)
        for i in range(detail * 2):
            lon = pi * i / detail
            r = cos(lat) * (1 + 0.85 * sin(lat) if kind == "tip" else 1)
            corners.append([r * cos(lon), sin(lat), r * sin(lon)])
    tris = []
    for j in range(detail):
        for i in range(detail * 2):
            k = j * detail * 2
            a, b = k + i, k + (i + 1) % (detail * 2)
            tris.extend([(a, b, a + 2 * detail), (b, b + 2 * detail, a + 2 * detail)])
    return np.array(corners)[tris]


@lru_cache(1024)
def solid(rgb, shape, scale, detail):
    vs = mesh(shape, detail) * scale
    n = np.cross(vs[:, 2] - vs[:, 0], vs[:, 1] - vs[:, 0])
    flip = (n * vs.mean(1)).sum(1) < 0
    n[flip] *= -1
    n /= np.maximum(1e-10, np.linalg.norm(n, axis=1)[:, None])
    return vs, n, np.array(ImageColor.getrgb(rgb))


class Stage:
    def __init__(self):
        self.polys = []
        self.colors = []

    def part(self, frame, pos, size, color, angle=0, kind="ball", detail=6):
        base, rot = frame
        center = base + rot @ pos
        r = rot @ rotate(roll=angle) if angle else rot
        vs, ns, rgb = solid(color, kind, tuple(size), detail)
        normals = ns @ r.T
        keep = normals[:, 2] > 0
        n = normals[keep]
        light = np.clip(n @ [-0.43, -0.72, 0.54], 0, 1)
        glow = np.maximum(0, n[:, 0] - 0.55) * np.maximum(0, -n[:, 1] + 0.4)
        self.colors.append(
            np.clip(
                rgb * (0.76 + 0.31 * light[:, None]) + glow[:, None] * [110, 74, 38] + [5, 3, 7],
                0,
                255,
            )
        )
        self.polys.append(vs[keep] @ r.T + center)

    def draw(self, image, scale, zoom, center_y):
        corners = np.concatenate(self.polys)
        rgb = np.concatenate(self.colors).astype(np.uint8).tolist()
        depth = corners[:, :, 2].mean(1)
        points = ((corners[:, :, :2] - [0, center_y]) * zoom + [270, 456]) * scale
        points = points.reshape(-1, 6).round().astype(int).tolist()
        draw = ImageDraw.Draw(image)
        for i in depth.argsort():
            draw.polygon(points[i], tuple(rgb[i]))


@lru_cache(6)
def background(scene, s):
    top, bottom = {
        "night": ("#13132f", "#5867b9"),
        "garden": ("#37b7dd", "#ffefb3"),
        "studio": ("#462899", "#fa8b96"),
    }[scene]
    im = Image.new("RGB", (540 * s, 960 * s))
    d = ImageDraw.Draw(im)
    for y in range(960 * s):
        a = y / (960 * s)
        d.line(
            (0, y, 540 * s, y),
            tuple(
                round(i * (1 - a) + j * a)
                for i, j in zip(ImageColor.getrgb(top), ImageColor.getrgb(bottom))
            ),
        )

    def box(coords, color, roundness=0):
        d.rounded_rectangle([round(v * s) for v in coords], roundness * s, fill=color)

    def orb(x, y, r, col):
        d.ellipse([(x - r) * s, (y - r) * s, (x + r) * s, (y + r) * s], col)

    rng = random.Random(54)
    if scene == "night":
        orb(400, 167, 48, "#fff7c2")
        for i in range(60):
            orb(rng.randrange(540), rng.randrange(380), rng.choice((1, 2)), "#fffab9")
        for x in range(-12, 540, 65):
            y = rng.randrange(250, 510)
            box((x, y, x + 64, 800), "#292852")
            for r in range(y + 12, 670, 36):
                for u in (8, 36):
                    box(
                        (x + u, r, x + u + 17, r + 19),
                        rng.choice(["#454074", "#43416a", "#ffb04a"]),
                        3,
                    )
        for x in (24, 505):
            box((x, 0, x + 11, 847), "#181933")
        box((0, 660, 540, 960), "#272b4c")
        box((0, 660, 540, 673), "#8487d7")
    elif scene == "garden":
        orb(115, 167, 63, "#ffed94")
        for x in (34, 380, 457):
            orb(x, 261, 47, "#fff8dc")
            orb(x + 55, 274, 34, "#fff8dc")
        for j in range(2):
            for x in range(-60, 650, 95):
                orb(x, 520 + 180 * j + rng.randrange(80), 168, ["#239991", "#126772"][j])
        box((0, 700, 540, 960), "#084f61")
    else:
        for x in range(-10, 580, 46):
            box((x, 0, x + 7, 793), "#66449f")
        for i in range(19):
            orb(i * 31, 145 + 45 * sin(i / 6), 7, "#ffe69c")
        box((0, 708, 540, 960), "#371f58")
    return im


def character(st, animal, pose, accent, t, mouth, badge, palette):
    fur, bib, dark, ear, shape, detail = CAST[animal]
    fur, bib = palette.get("coat", fur), palette.get("bib", bib)
    p = st.part
    bounce = 5 * sin(t * 5) + 4 * mouth
    body = np.array([0, 0, 0]), rotate(roll=0.027 * sin(4 * t))
    head = (
        np.array([4 * sin(3 * t), -bounce, 0]),
        rotate(
            0.15 * sin(2.54 * t) + (0.23 if pose == "point" else 0),
            0.058 * sin(4 * t) + (0.12 if pose == "shrug" else 0),
            0.028 * sin(7 * t),
        ),
    )
    panda = detail == "patch"
    paws = dark if panda or animal == "fox" else fur
    p(body, (0, 163, 0), (119, 142, 90), fur, detail=9)
    p(body, (0, 177, 43), (80, 104, 58), bib)
    for i in (-1, 1):
        p(body, (i * 66, 274, 44), (49, 29, 53), paws)
        lift = pose in ("shock", "shrug") or (pose in ("wave", "point", "radio") and i == 1)
        y = (44 if pose == "wave" else 81) if lift else 183
        x = 167 if lift else 109
        if pose == "wave" and lift:
            x += sin(12 * t) * 24
        y += 7 * sin(6 * t + i) + mouth * 6
        p(
            body,
            (i * (x + 77) / 2, (y + 128) / 2, 43),
            (33, 61, 34),
            paws,
            i * (0.92 if lift else -0.47),
        )
        p(body, (i * x, y, 92), (36, 39, 32), paws)
        if lift:
            p(body, (i * x, y + 4, 118), (18, 16, 10), ear)
            for j in (-1, 0, 1):
                p(body, (i * x + j * 15, y - 16 + abs(j) * 5, 116), (6, 7, 7), ear)
        if pose == "radio" and i == 1:
            p(body, (x - 16, y, 140), (28, 46, 13), INK)
            p(body, (x - 2, y - 54, 139), (5, 30, 5), INK)
            p(body, (x - 16, y - 11, 153), (18, 8, 3), "#86e1cb")
    p(body, (0, 117, 35), (121, 37, 96), accent)
    p(body, (-58, 167, 103), (29, 62, 15), accent, 0.33)
    if badge:
        p(body, (34, 162, 115), (28, 29, 7), "#ffb625", detail=5)
        p(body, (34, 162, 122), (17, 18, 4), "#fff394", detail=5)
    p(head, (0, 0, 0), (151, 127, 112), fur, detail=10)
    blink = max(0, 1 - abs((t + 0.37) % 2.72 - 1.36) * 13)
    for i in (-1, 1):
        ex, ey, ew, eh, ang = {
            "long": (69, -144, 40, 107, 0.19),
            "tip": (99, -91, 44, 86, 0.32),
            "big": (121, -103, 70, 70, 0),
            "round": (101, -95, 50, 50, 0),
            "drop": (136, -32, 44, 91, -0.27),
        }[shape]
        kind = "tip" if shape == "tip" else "ball"
        ang = i * (ang + 0.04 * sin(6 * t))
        p(
            head,
            (ex * i, ey, -12),
            (ew, eh, 34),
            dark if panda or shape == "drop" else fur,
            ang,
            kind,
        )
        p(head, (ex * i, ey, 9), (ew * 0.69, eh * 0.7, 21), ear, ang, kind)
        p(head, (i * 69, 49, 56), (84, 60, 50), bib, -i * 0.14, detail=8)
        if panda or (detail == "spot" and i == -1):
            p(head, (i * 65, -13, 82), (48, 56, 29), dark, i * 0.32)
        if detail == "stripes":
            p(head, (i * 41, -83, 73), (10, 28, 16), dark, i * 0.27)
        ey = -10
        openness = (1 - 0.93 * blink) * (0.49 if pose == "squint" else 1)
        radius = 33 if pose == "shock" else 26
        p(head, (i * 64, ey, 106), (radius, radius * 1.17 * openness, 16), INK, detail=9)
        if openness > 0.3:
            p(head, (i * 64 - 8, ey - 10 * openness, 122), (8, 8 * openness, 3), "#ffffff")
            p(head, (i * 64 + 9, ey + 9 * openness, 122), (3, 3, 2), "#ffe0a0")
        p(
            head,
            (i * 68, -55 - (pose == "shock") * 10 + 4 * sin(4 * t + i), 94),
            (23, 6, 8),
            INK,
            i * (0.19 if pose != "squint" else -0.37),
        )
        p(head, (i * 102, 31, 102), (20, 10, 6), "#fa9180")
    if detail == "stripes":
        p(head, (0, -85, 76), (11, 34, 17), dark)
    p(head, (0, 53, 105), (34 + 7 * mouth, 8 + 26 * mouth, 15), INK, detail=9)
    if mouth > 0.13:
        p(head, (0, 57 + 16 * mouth, 119), (21, 11 * mouth, 5), "#f26b78")
    if detail == "teeth":
        for i in (-1, 1):
            p(head, (i * 8, 52, 122), (8, 13, 4), "#fffdf0")
    for i in (-1, 1):
        p(head, (i * 19, 28, 110), (33, 22, 24), bib)
    p(head, (0, 15, 133), (22, 15, 13), "#b94661" if detail == "teeth" else INK)
    p(head, (-6, 10, 145), (6, 3, 2), "#ffd2c2")


def frame(plan, beat, t, amplitude, scale=2, local=None):
    if plan.get("style") == "cinema":
        from .cinema import shoot

        return shoot(
            plan,
            beat,
            t,
            amplitude,
            scale,
            max(0, t - beat.get("at", 0)) if local is None else local,
        )
    scene = beat.get("scene", plan["scene"])
    im = background(scene if scene in ("night", "garden", "studio") else "night", scale).copy()
    st = Stage()
    character(
        st,
        plan["animal"],
        beat.get("pose", "talk"),
        plan.get("scarf", "#137799"),
        t,
        amplitude,
        plan.get("badge", False),
        plan.get("palette", {}),
    )
    zoom = beat.get("zoom", 1) + 0.025 * sin(t * 3)
    st.draw(im, scale, zoom, 35 / zoom)
    if beat.get("text"):
        caption(im, beat["text"], scale, plan.get("highlight", "#ffe171"))
    return im


def caption(im, text, s, highlight):
    d = ImageDraw.Draw(im)
    words = text.split()
    for pt in range(43, 16, -1):
        f = font(pt * s)
        lines = [""]
        for word in words:
            candidate = (lines[-1] + " " + word).strip()
            if f.getlength(candidate) > 431 * s:
                lines.append(word)
            else:
                lines[-1] = candidate
        if len(lines) <= 2 and all(f.getlength(line) <= 431 * s for line in lines):
            break
    if len(lines) > 2 or not lines[0]:
        raise ValueError("Split this caption into shorter beats: " + text)
    for j, line in enumerate(lines):
        y = 699 + (j - (len(lines) - 1) * 0.5) * pt * 1.12
        d.text(
            (257 * s, y * s),
            line,
            font=f,
            anchor="mm",
            fill=highlight if j == len(lines) - 1 else "white",
            stroke_width=round(0.108 * pt * s),
            stroke_fill=INK,
        )
