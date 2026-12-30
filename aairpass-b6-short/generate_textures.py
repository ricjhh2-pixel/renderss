import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

TEX_DIR = Path(__file__).parent / "build" / "textures"
TEX_DIR.mkdir(parents=True, exist_ok=True)


def height_to_normal(height: np.ndarray, strength: float = 3.0) -> Image.Image:
    h = height.astype(np.float32)
    dx = np.roll(h, -1, axis=1) - np.roll(h, 1, axis=1)
    dy = np.roll(h, -1, axis=0) - np.roll(h, 1, axis=0)
    nx = -dx * strength
    ny = -dy * strength
    nz = np.ones_like(h)
    norm = np.sqrt(nx * nx + ny * ny + nz * nz) + 1e-6
    rgb = np.stack([(nx / norm) * 0.5 + 0.5, (ny / norm) * 0.5 + 0.5, (nz / norm) * 0.5 + 0.5], axis=-1)
    return Image.fromarray(np.clip(rgb * 255, 0, 255).astype(np.uint8), "RGB")


def fbm_noise(size: int, octaves: int = 5, seed: int = 42) -> np.ndarray:
    rng = np.random.default_rng(seed)
    acc = np.zeros((size, size), dtype=np.float32)
    amp = 1.0
    total_amp = 0.0
    for o in range(octaves):
        freq = 2 ** (o + 2)
        small = rng.random((freq, freq)).astype(np.float32)
        up = np.array(Image.fromarray((small * 255).astype(np.uint8)).resize((size, size), Image.BICUBIC), dtype=np.float32) / 255.0
        acc += up * amp
        total_amp += amp
        amp *= 0.5
    return acc / total_amp


def save_pbr_set(name: str, albedo: Image.Image, height: np.ndarray, roughness: np.ndarray, ao: np.ndarray, n_strength: float = 4.0):
    albedo.save(TEX_DIR / f"{name}_albedo.png")
    height_to_normal(height, n_strength).save(TEX_DIR / f"{name}_normal.png")
    Image.fromarray(np.clip(roughness * 255, 0, 255).astype(np.uint8), "L").save(TEX_DIR / f"{name}_roughness.png")
    Image.fromarray(np.clip(ao * 255, 0, 255).astype(np.uint8), "L").save(TEX_DIR / f"{name}_ao.png")


def make_marble():
    sz = 1024
    n1 = fbm_noise(sz, 6, seed=11)
    yy, xx = np.mgrid[0:sz, 0:sz].astype(np.float32) / sz
    veins = np.abs(np.sin((xx * 4.0 + yy * 2.5 + n1 * 2.2) * math.pi))
    vein_mask = np.clip((veins - 0.12) / 0.18, 0.0, 1.0)
    base = np.stack([
        0.91 - (1 - vein_mask) * 0.25 - n1 * 0.05,
        0.89 - (1 - vein_mask) * 0.27 - n1 * 0.05,
        0.86 - (1 - vein_mask) * 0.24 - n1 * 0.04,
    ], axis=-1)
    tile = 256
    seam = ((np.arange(sz) % tile) < 3).astype(np.float32)
    seam2d = np.maximum(seam[:, None], seam[None, :])
    height = np.clip(vein_mask * 0.25 + 0.75 - seam2d * 0.6, 0, 1)
    rough = np.clip(0.08 + (1 - vein_mask) * 0.09 + seam2d * 0.55, 0.05, 0.9)
    ao = np.clip(1.0 - seam2d * 0.45 - (1 - vein_mask) * 0.08, 0.3, 1.0)
    save_pbr_set("marble", Image.fromarray((np.clip(base, 0, 1) * 255).astype(np.uint8)), height, rough, ao, n_strength=5.5)


def make_cork():
    sz = 1024
    n = fbm_noise(sz, 6, seed=29)
    rng = np.random.default_rng(7)
    speck = rng.random((sz, sz)).astype(np.float32)
    h = np.clip(0.6 * n + 0.4 * speck, 0, 1)
    rgb = np.stack([0.62 + h * 0.18, 0.43 + h * 0.14, 0.25 + h * 0.09], axis=-1)
    rough = np.clip(0.75 + 0.2 * (1 - h), 0.65, 0.98)
    ao = np.clip(0.55 + 0.45 * h, 0.4, 1.0)
    save_pbr_set("cork", Image.fromarray((np.clip(rgb, 0, 1) * 255).astype(np.uint8)), h, rough, ao, n_strength=6.5)


def make_wood():
    sz = 1024
    n = fbm_noise(sz, 5, seed=3)
    yy, xx = np.mgrid[0:sz, 0:sz].astype(np.float32) / sz
    grain = 0.5 + 0.5 * np.sin((xx * 26.0 + n * 4.5) * math.pi)
    h = np.clip(grain * 0.6 + n * 0.4, 0, 1)
    rgb = np.stack([0.36 + h * 0.24, 0.21 + h * 0.15, 0.11 + h * 0.08], axis=-1)
    rough = np.clip(0.28 + 0.22 * (1 - grain), 0.2, 0.65)
    ao = np.clip(0.75 + 0.25 * h, 0.55, 1.0)
    save_pbr_set("wood", Image.fromarray((np.clip(rgb, 0, 1) * 255).astype(np.uint8)), h, rough, ao, n_strength=3.5)


def make_gold_card():
    sz = 1024
    n = fbm_noise(sz, 4, seed=77)
    yy, xx = np.mgrid[0:sz, 0:sz].astype(np.float32) / sz
    brush = 0.5 + 0.5 * np.sin((yy * 280.0 + n * 6.0) * math.pi)
    rgb = np.stack([0.92 + brush * 0.06, 0.72 + brush * 0.08, 0.22 + brush * 0.06], axis=-1)
    img = Image.fromarray((np.clip(rgb, 0, 1) * 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    d.rectangle([28, 28, sz - 28, sz - 28], outline=(255, 244, 180), width=12)
    d.text((80, 110), "FIRST CLASS LIFETIME PASS", fill=(60, 40, 10))
    d.text((80, 210), "UNLIMITED - GLOBAL - VIP", fill=(90, 58, 12))
    d.text((80, 820), "HOLDER: BIMA  |  NO. 0001", fill=(60, 40, 10))
    rough = np.clip(0.14 + 0.16 * (1 - brush), 0.08, 0.38)
    ao = np.ones((sz, sz), dtype=np.float32)
    save_pbr_set("gold_card", img, brush, rough, ao, n_strength=2.2)


def make_world_map():
    w, h = 1024, 1024
    img = Image.new("RGB", (w, h), (22, 42, 68))
    d = ImageDraw.Draw(img)
    polys = [
        [(110, 220), (310, 200), (350, 390), (250, 490), (140, 410)],
        [(230, 510), (340, 540), (310, 820), (240, 770)],
        [(460, 210), (620, 190), (650, 350), (490, 370)],
        [(470, 410), (620, 420), (610, 710), (500, 680)],
        [(620, 200), (930, 210), (910, 490), (670, 460)],
        [(770, 630), (910, 630), (900, 760), (770, 750)],
    ]
    for p in polys:
        d.polygon(p, fill=(214, 196, 154), outline=(250, 232, 190))
    for y in range(20, h, 28):
        for x in range(20, w, 28):
            d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=(60, 92, 128))
    img = img.filter(ImageFilter.SMOOTH)
    arr = np.array(img, dtype=np.float32) / 255.0
    elev = np.where(arr[:, :, 0] > 0.5, 0.72, 0.18).astype(np.float32)
    rough = np.where(arr[:, :, 0] > 0.5, 0.72, 0.24).astype(np.float32)
    ao = np.clip(0.8 + elev * 0.2, 0.6, 1.0)
    save_pbr_set("world_map", img, elev, rough, ao, n_strength=4.0)


def make_sunset_hdri():
    w, h = 1024, 512
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    v = yy / h
    u = xx / w
    horizon = np.exp(-((v - 0.52) / 0.14) ** 2)
    sky_top = np.array([0.14, 0.26, 0.58])
    sky_mid = np.array([0.96, 0.56, 0.30])
    sky_bot = np.array([0.18, 0.16, 0.22])
    rgb = np.zeros((h, w, 3), dtype=np.float32)
    for c in range(3):
        upper = sky_top[c] * (1 - horizon) + sky_mid[c] * horizon
        rgb[:, :, c] = np.where(v < 0.55, upper, sky_bot[c] * (1 - horizon * 0.5) + sky_mid[c] * horizon * 0.5)
    sun = np.exp(-(((u - 0.28) / 0.03) ** 2 + ((v - 0.44) / 0.05) ** 2))
    rgb += sun[:, :, None] * np.array([2.0, 1.4, 0.8])
    Image.fromarray(np.clip(rgb * 255, 0, 255).astype(np.uint8)).save(TEX_DIR / "sunset_sky.png")


if __name__ == "__main__":
    make_marble()
    make_cork()
    make_wood()
    make_gold_card()
    make_world_map()
    make_sunset_hdri()
    print(f"[TEXTURES] Generated PBR maps in {TEX_DIR}")
