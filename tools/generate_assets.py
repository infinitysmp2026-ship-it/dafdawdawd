#!/usr/bin/env python3
"""
Generates the two entity textures (128x128 PNG) for PIXY WEREWOLF.
The cuboid UV layout here MUST match BeastModel.java / WerewolfModel.java.
Run:  python3 tools/generate_assets.py   (needs: pip install pillow numpy)
"""
import os
import numpy as np
from PIL import Image

OUT = os.path.join(os.path.dirname(__file__), "..", "src", "main", "resources",
                   "assets", "pixywerewolf", "textures", "entity")
os.makedirs(OUT, exist_ok=True)
rng = np.random.RandomState(1234)


def fur(base, var=18, streak=0.5):
    """Return a function (x, y) -> RGBA with fur-like vertical streaking."""
    col_bias = rng.randint(-int(var * streak), int(var * streak) + 1, size=256)

    def f(x, y):
        n = rng.randint(-var, var + 1) + col_bias[x % 256]
        return tuple(int(max(0, min(255, c + n))) for c in base) + (255,)
    return f


def solid(c):
    return lambda x, y: tuple(c) + (255,)


def faces(u, v, w, h, d):
    """Pixel rectangles (x, y, width, height) of each cuboid face (standard Minecraft unwrap)."""
    return {
        "top": (u + d, v, w, d), "bottom": (u + d + w, v, w, d),
        "right": (u, v + d, d, h), "front": (u + d, v + d, w, h),
        "left": (u + d + w, v + d, d, h), "back": (u + 2 * d + w, v + d, w, h),
    }


def paint(img, u, v, w, h, d, base, per_face=None):
    per_face = per_face or {}
    px = img.load()
    for name, (fx, fy, fw, fh) in faces(u, v, w, h, d).items():
        fn = per_face.get(name, base)
        for yy in range(fh):
            for xx in range(fw):
                px[fx + xx, fy + yy] = fn(fx + xx, fy + yy)


def put(img, x, y, c):
    img.load()[x, y] = tuple(c) + (255,)


# ------------------------------------------------------------------ BEAST
def beast():
    img = Image.new("RGBA", (128, 128), (0, 0, 0, 0))
    brown = fur((92, 64, 44), 16)
    dkbrown = fur((70, 52, 40), 14)
    grey = fur((62, 60, 64), 12)
    dk = fur((44, 42, 46), 10)
    bone = solid((232, 228, 210))

    # torso: brown back, dark-grey belly
    paint(img, 0, 0, 12, 12, 22, brown, {"bottom": dk, "left": fur((78, 70, 64), 14), "right": fur((78, 70, 64), 14)})
    paint(img, 0, 36, 14, 8, 10, grey)                       # shoulder hump (dark grey)
    # head
    paint(img, 70, 0, 10, 10, 9, brown, {"top": dkbrown, "bottom": dk})
    fx, fy, _, _ = faces(70, 0, 10, 10, 9)["front"]
    for (cx, cy) in [(1, 2), (2, 2), (1, 3), (2, 3), (7, 2), (8, 2), (7, 3), (8, 3)]:
        put(img, fx + cx, fy + cy, (255, 28, 24))            # glowing red eyes
    for (cx, cy) in [(1, 2), (8, 2)]:
        put(img, fx + cx, fy + cy, (255, 150, 90))           # hot core
    for cx in (0, 3, 6, 9):                                   # angry brow
        put(img, fx + cx, fy + 1, (30, 24, 24))
    paint(img, 70, 20, 6, 4, 8, fur((112, 84, 60), 12), {"bottom": fur((80, 50, 46), 10)})
    sx, sy, _, _ = faces(70, 20, 6, 4, 8)["front"]
    put(img, sx + 2, sy, (10, 10, 10)); put(img, sx + 3, sy, (10, 10, 10))   # nose
    paint(img, 100, 0, 2, 3, 2, grey); paint(img, 108, 0, 2, 3, 2, grey)    # ears
    for fu, fv in [(100, 20), (104, 20), (100, 24), (104, 24)]:
        paint(img, fu, fv, 1, 2, 1, bone)                    # fangs
    # jaw: dark flesh outside, red mouth interior (top face)
    paint(img, 70, 34, 5, 2, 14, fur((74, 48, 44), 10), {"top": fur((130, 28, 34), 12)})
    # legs and claws
    for i, u in enumerate((0, 20, 40, 60)):
        paint(img, u, 70, 5, 12, 5, brown if i < 2 else dkbrown, {"bottom": dk})
        paint(img, u, 88, 5, 2, 3, bone)
    paint(img, 0, 100, 4, 4, 12, grey)                       # tail
    return img


# ------------------------------------------------------------------ ALPHA WEREWOLF (upright, massive)
# Part tree. Box = (x, y, z, w, h, d, material, decor). This list generates BOTH the texture and
# WerewolfModelData.java, so UV layout can never get out of sync.
BLACK, GREY, LIGHT, DARK, MUZZLE, BONE = "black", "grey", "light", "dark", "muzzle", "bone"

def eyes(img, u, v, w, h, d):                 # skull front face is 9x9
    fx, fy, _, _ = faces(u, v, w, h, d)["front"]
    for (cx, cy) in [(1, 3), (2, 3), (1, 4), (2, 4), (6, 3), (7, 3), (6, 4), (7, 4)]:
        put(img, fx + cx, fy + cy, (176, 60, 255))     # glowing purple eyes
    for (cx, cy) in [(1, 3), (7, 3)]:
        put(img, fx + cx, fy + cy, (245, 205, 255))    # bright core
    for cx in range(9):
        put(img, fx + cx, fy + 2, (8, 8, 10))          # heavy angry brow
    for cx in (3, 5):
        put(img, fx + cx, fy + 1, (50, 50, 56))

def nose(img, u, v, w, h, d):
    fx, fy, _, _ = faces(u, v, w, h, d)["front"]
    put(img, fx + 2, fy, (4, 4, 6)); put(img, fx + 3, fy, (4, 4, 6))

def mouth(img, u, v, w, h, d):                # dark-red mouth interior on the jaw's top face
    fx, fy, fw, fh = faces(u, v, w, h, d)["top"]
    for yy in range(fh):
        for xx in range(fw):
            put(img, fx + xx, fy + yy, (150 + (xx * 9) % 30, 24, 40))

def chest(img, u, v, w, h, d):                # lighter grey chest/stomach fur on the front face
    fx, fy, fw, fh = faces(u, v, w, h, d)["front"]
    for yy in range(1, fh):
        for xx in range(3, fw - 3):
            n = rng.randint(-10, 11)
            put(img, fx + xx, fy + yy, (104 + n, 106 + n, 114 + n))
    for xx in range(fw):                       # dark pec line
        put(img, fx + xx, fy + fh // 2 - 1, (22, 22, 26))

def belly(img, u, v, w, h, d):
    fx, fy, fw, fh = faces(u, v, w, h, d)["front"]
    for yy in range(fh):
        for xx in range(1, fw - 1):
            n = rng.randint(-8, 9)
            put(img, fx + xx, fy + yy, (88 + n, 90 + n, 98 + n))

def B(x, y, z, w, h, d, mat, decor=None):
    return (x, y, z, w, h, d, mat, decor)

def arm_parts(side, sx):
    return [
        (side + "_arm", "body", (sx * 12, -16, 0), [B(-4, -2, -4, 8, 10, 8, BLACK), B(-5, -4, -5, 10, 4, 10, GREY)]),
        (side + "_fore", side + "_arm", (0, 9, 0), [B(-3.5, 0, -3.5, 7, 10, 7, BLACK)]),
        (side + "_hand", side + "_fore", (0, 10, 0),
         [B(-4, 0, -4.5, 8, 4, 9, DARK)] + [B(cx, 2, -7, 1, 6, 2, BONE) for cx in (-3.5, -1.5, 0.5, 2.5)]),
    ]

def leg_parts(side, sx):
    return [
        (side + "_leg", None, (sx * 5, 6, 1), [B(-3.5, 0, -3.5, 7, 8, 7, BLACK)]),
        (side + "_shin", side + "_leg", (0, 8, 0), [B(-3, 0, -3, 6, 8, 6, GREY)]),
        (side + "_foot", side + "_shin", (0, 8, 0),
         [B(-3.5, 0, -8, 7, 3, 10, DARK)] + [B(cx, 1, -10, 1, 2, 2, BONE) for cx in (-3, -1, 1, 2.5)]),
    ]

PARTS = [
    ("body", None, (0, 6, 0), [B(-5, -6, -3.5, 10, 6, 7, DARK, belly), B(-9, -18, -5, 18, 12, 10, BLACK, chest),
                                B(-10, -20, -6, 20, 4, 12, GREY)]),
    ("mane", "body", (0, -19, 3), [B(-4, -4, 0, 8, 4, 5, GREY), B(-2.5, -8, 1, 5, 4, 4, GREY),
                                    B(-1.5, -11, 2, 3, 3, 3, LIGHT)]),
    ("head", "body", (0, -19, -2), [B(-4.5, -9, -4.5, 9, 9, 9, BLACK, eyes), B(-3, -4, -12, 6, 4, 8, MUZZLE, nose),
                                     B(-4.5, -13, -1, 3, 4, 2, DARK), B(1.5, -13, -1, 3, 4, 2, DARK),
                                     B(-2.5, 0, -12, 1, 2, 1, BONE), B(1.5, 0, -12, 1, 2, 1, BONE)]),
    ("jaw", "head", (0, 0, -4), [B(-2.5, 0, -8, 5, 2, 8, MUZZLE, mouth), B(-2.5, -2, -8, 1, 2, 1, BONE),
                                  B(1.5, -2, -8, 1, 2, 1, BONE)]),
] + arm_parts("right", -1) + arm_parts("left", 1) + leg_parts("right", -1) + leg_parts("left", 1) + [
    ("tail", None, (0, 5, 5), [B(-2.5, -2.5, 0, 5, 5, 10, BLACK)]),
    ("tail_tip", "tail", (0, 0, 10), [B(-4, -4, 0, 8, 8, 10, GREY)]),
]

MATS = {
    BLACK: lambda: fur((30, 30, 36), 9),
    GREY: lambda: fur((82, 84, 90), 11),
    LIGHT: lambda: fur((124, 126, 134), 12),
    DARK: lambda: fur((17, 17, 22), 7),
    MUZZLE: lambda: fur((34, 34, 40), 7),
    BONE: lambda: solid((228, 226, 212)),
}

def pack(boxes, size):
    """Shelf-pack all cuboid nets into size x size; returns list of (u, v) or None."""
    order = sorted(range(len(boxes)), key=lambda i: -(boxes[i][5] + boxes[i][4]))
    pos = [None] * len(boxes)
    x = y = shelf = 0
    for i in order:
        _, _, _, w, h, d, _, _ = boxes[i]
        bw, bh = 2 * d + 2 * w, d + h
        if x + bw > size:
            x, y, shelf = 0, y + shelf, 0
        if y + bh > size:
            return None
        pos[i] = (x, y)
        x += bw
        shelf = max(shelf, bh)
    return pos

def fmt(v):
    return ("%g" % v) + "f"

def werewolf():
    boxes = [b for p in PARTS for b in p[3]]
    size = 64
    while True:
        pos = pack(boxes, size)
        if pos:
            break
        size *= 2
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    mat_fns = {k: v() for k, v in MATS.items()}
    for (x, y, z, w, h, d, mat, decor), (u, v) in zip(boxes, pos):
        paint(img, u, v, w, h, d, mat_fns[mat])
        if decor:
            decor(img, u, v, w, h, d)
    # ---- emit Java model data ----
    lines = []
    it = iter(pos)
    for name, parent, piv, bs in PARTS:
        b = ".".join(
            "uv(%d, %d).cuboid(%s, %s, %s, %s, %s, %s)" % ((*next(it),) + tuple(fmt(c) for c in bx[:6])) for bx in bs)
        owner = "root" if parent is None else parent
        lines.append('        ModelPartData %s = %s.addChild("%s", ModelPartBuilder.create().%s, at(%s, %s, %s));'
                     % (name, owner, name, b, fmt(piv[0]), fmt(piv[1]), fmt(piv[2])))
    java = """package com.pixy.werewolf.client.render;

import net.minecraft.client.model.ModelData;
import net.minecraft.client.model.ModelPartBuilder;
import net.minecraft.client.model.ModelPartData;
import net.minecraft.client.model.ModelTransform;
import net.minecraft.client.model.TexturedModelData;

/** GENERATED by tools/generate_assets.py - do not edit by hand (edit the PARTS list in the script). */
final class WerewolfModelData {
    private WerewolfModelData() {}

    private static ModelTransform at(float x, float y, float z) {
        return ModelTransform.of(x, y, z, 0f, 0f, 0f);
    }

    static TexturedModelData create() {
        ModelData data = new ModelData();
        ModelPartData root = data.getRoot();
%s
        return TexturedModelData.of(data, %d, %d);
    }
}
""" % ("\n".join(lines), size, size)
    jf = os.path.join(os.path.dirname(__file__), "..", "src", "main", "java", "com", "pixy", "werewolf",
                      "client", "render", "WerewolfModelData.java")
    open(jf, "w").write(java)
    return img


if __name__ == "__main__":
    beast().save(os.path.join(OUT, "werewolf_beast.png"))
    werewolf().save(os.path.join(OUT, "pixy_werewolf.png"))
    print("textures + WerewolfModelData.java written")
