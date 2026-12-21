"""Depth-tested cartoon stage for desktop OpenGL. World units are rig pixels, +y down."""

import math
import random
from functools import lru_cache
import numpy as np
from PIL import Image, ImageColor
from .stage import character, rotate, mesh, caption, CAST

VERT = """#version 330
in vec3 pos;
in vec3 normal;
in vec3 color;
out vec3 N,C,P;
uniform vec3 aim;
uniform float lens;
uniform mat3 camera;
uniform bool depthPass;
vec3 lamp(vec3 v){return vec3(.766*v.x+.643*v.z,.675*v.y-.474*v.x+.566*v.z,
  dot(v,vec3(.47,.8,-.56))*.38)/800.;}
void main(){
    N=normal; C=color; P=pos;
    vec3 v=camera*(pos-aim);
    float k=1.-v.z/1820.;
    gl_Position=depthPass ? vec4(lamp(pos),1.) :
        vec4(lens*v.x/270.,lens*v.y/480.,k*1.055-.25,k);
}"""
FRAG = (
    """#version 330
in vec3 N,C,P;
uniform sampler2DShadow shadow;
out vec4 result;
"""
    + VERT[VERT.index("vec3 lamp") : VERT.index("void main")]
    + """
void main(){
    vec3 proj=lamp(P)*.5+.5;
    vec3 n=normalize(N);
    float l=max(0.,dot(n,normalize(vec3(-.47,-.8,.56))));
    float vis=1.;
    if(max(abs(proj.x-.5),abs(proj.y-.5))<.497){
        vis=0.;
        for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++)
            vis+=texture(shadow,proj+vec3(float(i)*.0012,float(j)*.0012,-.0010))/9.;
    }
    vec3 rim=vec3(.37,.55,.82)*pow(max(0.,dot(n,normalize(vec3(.8,-.48,-.49)))),3.);
    vec3 color=C*(vec3(.68,.69,.78)+vec3(.48,.40,.32)*l*vis)+rim*.43;
    color*=.85+.15*vis;
    if(C.r>1.)color=C;
    color=mix(color,vec3(.31,.35,.57),clamp((-P.z-600.)*.000086,0.,.25));
    result=vec4(color,1.);
}"""
)
unit = np.eye(3)


def cube():
    corners = np.array([[i, j, k] for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)], float)
    return corners[
        [
            [a, b, c]
            for a, b, c, d in [
                (0, 1, 3, 2),
                (4, 5, 7, 6),
                (1, 3, 7, 5),
                (0, 2, 6, 4),
                (2, 3, 7, 6),
                (0, 1, 5, 4),
            ]
            for a, b, c in ((a, b, c), (a, c, d))
        ]
    ]


@lru_cache(128)
def shape(kind, detail):
    v = cube() if kind == "box" else mesh(kind, detail)
    n = np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0])
    n[(n * v.mean(1)).sum(1) < 0] *= -1
    n /= np.maximum(np.linalg.norm(n, axis=1)[:, None], 1e-8)
    return v.reshape(-1, 3), np.repeat(n, 3, axis=0)


@lru_cache(2000)
def model(kind, detail, scale, col):
    v, n = shape(kind, detail)
    c = np.array(ImageColor.getrgb(col)) / 255.0 if isinstance(col, str) else np.array(col)
    out = np.empty((len(v), 9), np.float32)
    out[:, :3] = v * scale
    out[:, 3:6] = n / scale
    out[:, 6:] = c
    return out


class Group:
    def __init__(self):
        self.items = []

    def part(self, frame, pos, size, color, angle=0, kind="ball", detail=6):
        origin, rot = frame
        v = model(kind, detail, tuple(size), color).copy()
        r = rot @ rotate(roll=angle) if angle else rot
        v[:, :3] = v[:, :3] @ r.T + origin + rot @ pos
        v[:, 3:6] = v[:, 3:6] @ r.T
        self.items.append(v)

    def box(self, x, y, z, w, h, d, c, a=0):
        self.part((np.zeros(3), unit), (x, y, z), (w, h, d), c, a, "box")

    def blob(self, x, y, z, w, h, d, c, a=0):
        self.part((np.zeros(3), unit), (x, y, z), (w, h, d), c, a, "ball", 5)

    def data(self):
        return np.concatenate(self.items)


@lru_cache(12)
def scenery(name):
    g = Group()
    q = g.box
    b = g.blob
    r = random.Random(25)
    night = name in ("night", "gate", "mirror", "exit")
    garden = name == "garden"
    q(0, -600, -3200, 5300, 3000, 10, "#191746" if night else "#6bddf6" if garden else "#684494")
    if night:
        for i in range(82):
            b(r.randrange(-1550, 1550), -r.randrange(260, 1570), -2570, 4, 4, 3, (1.2, 0.94, 0.75))
        b(341, -623, -1710, 116, 116, 116, (1.3, 0.93, 0.64))
        for x in range(-2270, 2271, 173):
            y = r.randrange(-490, 92)
            q(x, y + 545, -1770, 81, 545, 92, r.choice(["#2d3e74", "#302958", "#374477"]))
            for u in range(3):
                for j in range(6):
                    q(
                        x + u * 46 - 46,
                        y + 45 + j * 76,
                        -1675,
                        13,
                        19,
                        6,
                        r.choice(["#536e9c", "#5873ac", "#ffd789", "#8ed8ed"]),
                    )
        if name == "night":
            for i in range(-13, 14):
                q(i * 95, 138, -711, 5, 184, 9, "#415980")
            q(0, -45, -712, 1300, 11, 12, "#4a6480")
        else:
            for i in (-1, 1):
                x = i * 746
                q(x, -241, -403, 469, 577, 49, "#367798")
                q(i * 270, -104, -333, 25, 435, 34, "#13203a")
                q(i * 264, -104, -295, 8, 435, 6, "#ffc462")
                for j in range(7):
                    q(i * 694, j * 139 - 600, -352, 380, 4, 5, "#1f506c")
                q(i * 429, 82, -275, 35, 221, 36, "#e85038")
                for j in range(4):
                    q(i * 429, 21 + j * 53, -235, 34, 13, 7, "#ffebad", 0.25)
            q(0, -492, -340, 324, 92, 50, "#112443")
            q(0, -456, -278, 235, 9, 9, (1.4, 0.86, 0.44))
            if name != "exit":
                q(0, -31, -359, 243, 336, 10, "#254459")
                q(0, -38, -343, 220, 314, 7, "#81b5cd")
                for j in [-78, 32]:
                    q(j, -46, -333, 16, 275, 2, "#aae0ea", 0.33)
                q(188, 57, -316, 12, 74, 14, "#f8bc56")
                q(0, 282, -331, 242, 22, 14, "#162b48")
            else:
                for j in range(7):
                    q((j - 3) * 74, 297, -354, 22, 6, 65, "#ffd469", -0.1)
                for i in [-1, 1]:
                    q(-233, 100 + i * 110, -293, 22, 31, 5, "#acb8cc")
    elif garden:
        for i in range(-9, 10):
            x = i * 197
            q(x, 75, -832, 27, 261, 27, "#744632")
            b(x, -215, -852, 183, 258, 168, r.choice(["#379c70", "#47c374", "#6ddd76"]))
            q(x, -51, -527, 91, 362, 19, "#ebad60")
            q(x, -51, -502, 80, 334, 6, "#f9c176")
            for j in range(3):
                b(x + j * 68, 238, -429, 87, 108, 63, r.choice(["#2b8164", "#2ea763"]))
        for i in range(52):
            x = r.randint(-710, 710)
            y = r.randint(184, 292)
            b(x, y, -355, 11, 11, 11, r.choice(["#ff764c", "#fff896", "#ffe6de"]))
    else:
        for j in range(-20, 21):
            q(j * 71, -326, -651, 33, 685, 44, "#55488b" if j % 2 else "#473f80")
            if j % 3 == 0:
                q(j * 71, -296, -593, 4, 689, 6, "#d280b4")
        for i in (-1, 1):
            q(i * 337, 20, -416, 104, 292, 89, "#281f48")
            for j in [0, 1]:
                b(i * 337, -103 + 229 * j, -309, 89, 89, 36, "#6258a6")
                b(i * 337, -103 + 229 * j, -278, 44, 44, 17, "#211838")
    for j in range(-7, 15):
        q(
            0,
            322,
            j * 130,
            2400,
            18,
            64.6,
            ("#406288" if j % 2 else "#49698e") if night else ("#e89750" if j % 2 else "#efa456"),
        )
    for i in range(-9, 10):
        yy = -404 + 59 * math.cos(i * 0.6)
        x = i * 122
        q(x, yy - 55, -586, 3, 49, 3, "#192438")
        b(x, yy, -586, 14, 19, 14, (1.25, 0.79, 0.35) if i % 2 else (1.12, 0.97, 0.76))
    return g.data()


def actor(plan, beat, t, amp):
    g = Group()
    kind = plan["animal"]
    pose = "point" if beat.get("prop") else beat.get("pose", "talk")
    character(
        g,
        kind,
        pose,
        plan.get("scarf", "#137799"),
        t,
        amp,
        plan.get("badge", False),
        plan.get("palette", {}),
    )
    fur, bib, dark, *_ = CAST[kind]
    fur = plan.get("palette", {}).get("coat", fur)
    if kind in ["fox", "cat", "dog", "mouse"]:
        for j in range(11):
            a = j / 10
            x = -77 - 99 * math.sin(a * 1.91) + 13 * a * math.cos(4 * t)
            y = 222 - 151 * a + 14 * a * math.sin(5 * t)
            w = 9 if kind == "mouse" else 16 if kind != "fox" else 24 + 21 * math.sin(math.pi * a)
            g.blob(x, y, -70 - a * 22, w, w * 1.13, w, bib if a > 0.78 else fur)
    prop = beat.get("prop")
    if prop:
        y = 81 + 7 * math.sin(6 * t + 1) + amp * 6
        if prop == "phone":
            g.box(152, y, 146, 34, 62, 10, "#242246", -0.09)
            g.blob(138, y - 35, 160, 11, 11, 6, "#768ba8")
            g.blob(138, y - 35, 164, 7, 7, 4, "#141532")
        elif prop == "carrot":
            for i in range(9):
                g.blob(152 + i * 3, y + 51 - i * 14, 154, 8 + i * 3, 16, 9 + i * 2, "#ff721c")
            for j in [-1, 0, 1]:
                g.blob(183 + j * 19, y - 95, 157, 11, 32, 15, "#65c943", j * 0.44)
        elif prop == "letter":
            g.box(128, y, 155, 62, 41, 6, "#ffedb9")
            for i in (-1, 1):
                g.box(128 + i * 31, y - 17, 162, 37, 2, 2, "#db9762", -i * 0.55)
            g.blob(128, y + 3, 167, 12, 12, 6, "#d22d4e")
        elif prop == "key":
            g.box(142, y + 13, 158, 8, 66, 8, "#feb52d")
            for j in (53, 73):
                g.box(153, y + j, 158, 12, 7, 7, "#ffe079")
            for j in range(18):
                g.blob(
                    142 + 26 * math.sin(j * 0.349),
                    y - 41 + 26 * math.cos(j * 0.349),
                    158,
                    9,
                    9,
                    9,
                    "#ffcf35",
                )
    if plan.get("badge"):
        g.box(35, 162, 132, 13, 13, 3, "#ff9b23", math.pi / 4)
    if pose == "radio":
        y = 81 + 7 * math.sin(6 * t + 1) + amp * 6
        for j in range(3):
            g.box(151, y + 6 + 7 * j, 155, 14, 2, 2, "#937eaa")
        g.blob(163, y - 27, 150, 5, 5, 4, (1.3, 0.24, 0.12))
    return g.data()


def transform(v, x=0, y=0, z=0, yaw=0, scale=1, mirror=False):
    out = v.copy()
    r = rotate(yaw=yaw)
    if mirror:
        r[:, 0] *= -1
    out[:, :3] = (out[:, :3] @ r.T) * scale + [x, y, z]
    out[:, 3:6] = out[:, 3:6] @ r.T
    return out


@lru_cache(2)
def device(scale):
    import moderngl as gl

    try:
        ctx = gl.create_standalone_context(require=330)
    except Exception:
        ctx = gl.create_standalone_context(require=330, backend="egl")
    program = ctx.program(vertex_shader=VERT, fragment_shader=FRAG)
    buf = ctx.buffer(reserve=12_000_000, dynamic=True)
    vao = ctx.vertex_array(program, [(buf, "3f 3f 3f", "pos", "normal", "color")])
    size = (540 * scale, 960 * scale)
    ms = ctx.simple_framebuffer(size, samples=min(4, ctx.max_samples))
    out = ctx.simple_framebuffer(size)
    z = ctx.depth_texture((1536, 1536))
    z.repeat_x = z.repeat_y = False
    sf = ctx.framebuffer(depth_attachment=z)
    ctx.enable(gl.DEPTH_TEST)
    return ctx, program, buf, vao, ms, out, z, sf


def shoot(plan, beat, t, amp, scale, local):
    ctx, program, buf, vao, ms, out, z, sf = device(scale)
    name = beat.get("scene", plan["scene"])
    shot = beat.get("shot", "medium")
    # aim height, magnification, camera yaw, camera elevation
    y, k, az, el = {
        "wide": (47, 0.82, 0.09, 0.13),
        "medium": (46, 1.1, 0, 0.09),
        "reaction": (8, 1.45, -0.12, 0.035),
        "side": (51, 1.04, 0.48, 0.12),
        "insert": (121, 1.56, 0.13, 0.038),
        "reverse": (43, 0.93, -0.27, 0.09),
        "pair": (49, 0.89, 0, 0.075),
        "reveal": (20, 0.73, 0.07, 0.11),
    }[shot]
    u = min(local / 0.95, 1.0)
    u = u * u * (3 - 2 * u)
    k *= beat.get("zoom", 1) * (1 + 0.046 * u)
    az += 0.053 * math.sin(1.66 * t)
    yaw = beat.get("turn", 0) + 0.065 * math.sin(2.51 * t)
    movement = beat.get("action", "idle")
    jump = 0
    dx = 0
    if movement == "hop":
        jump = -75 * max(0, 1 - ((local - 0.28) / 0.28) ** 2)
    if movement == "enter":
        dx = -557 * (1 - u)
        jump = -37 * abs(math.sin(u * 2 * math.pi))
    if movement == "dash":
        dx = 760 * u
        jump = -24 * abs(math.sin(u * 3 * math.pi))
    if movement == "turn":
        yaw += u * 1.34
    hero = actor(plan, beat, t, amp)
    chunks = [scenery(name)]
    x = beat.get("x", 0)
    if shot == "reverse":
        chunks.append(transform(hero, 31, 16, -182, -0.16, 0.94, True))
        chunks.append(transform(hero, -177 + dx, jump, 287, 3.0, 0.95))
    elif shot == "pair":
        chunks.append(transform(hero, -140, 75 + jump, 0, 0.46, 0.75))
        second = beat.get("partner")
        partner = (
            actor(
                dict(plan, animal=second, badge=False, palette={}),
                dict(beat, pose="shrug", prop=None),
                t + 0.4,
                0,
            )
            if second
            else hero
        )
        chunks.append(transform(partner, 140, 75 + jump, 0, -0.46, 0.75, not second))
    elif shot == "reveal":
        chunks.append(transform(hero, -248, 113, 158, 2.43, 0.63))
    else:
        chunks.append(transform(hero, x + dx, jump, 0, yaw))
    # The stolen door passes the opening in the distance during the reveal.
    if shot == "reveal" and name == "exit":
        thief = Group()
        thief.box(0, -77, 0, 189, 287, 12, "#193951")
        thief.box(0, -77, 15, 166, 264, 6, "#83cedc")
        thief.box(-38, -94, 25, 16, 226, 4, "#c0f6f7", 0.28)
        thief.box(119, -17, 28, 16, 54, 9, "#ffd258")
        for side in (-1, 1):
            foot = side * math.sin(local * 27)
            thief.blob(side * 64 + foot * 24, 266 + foot * 14, 0, 41, 23, 45, "#412d3b")
            thief.box(side * 64, 234, 0, 13, 29, 20, "#412d3b")
        chunks.append(
            transform(thief.data(), -649 + 1203 * local, 9 * math.sin(27 * local), -816, -0.27)
        )
    v = np.concatenate(chunks)
    buf.write(v)
    program["aim"].value = (0, y, 0)
    program["camera"].write(rotate(yaw=az, pitch=min(0.074, el)).T.astype("f4").copy())
    program["lens"].value = k
    sf.use()
    sf.clear()
    program["depthPass"].value = True
    vao.render(vertices=len(v))
    ms.use()
    ms.clear(0.28, 0.44, 0.74)
    program["depthPass"].value = False
    z.use(0)
    vao.render(vertices=len(v))
    ctx.copy_framebuffer(out, ms)
    im = Image.frombytes("RGB", out.size, out.read(alignment=1))
    if beat.get("text"):
        caption(im, beat["text"], scale, plan.get("highlight", "#ffffff"))
    return im
