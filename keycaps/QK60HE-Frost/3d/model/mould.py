"""Periodic relief and roughness of a fine bead-textured cap, in an 8 mm tile."""
from pathlib import Path

import numpy as np
from PIL import Image


def build(output):
    rng = np.random.default_rng(601220)
    size = 256
    f = np.fft.fftfreq(size)
    radius2 = f[:, None] ** 2 + f[None, :] ** 2

    def noise(sigma):
        spectrum = np.fft.fft2(rng.standard_normal((size, size)))
        field = np.fft.ifft2(spectrum * np.exp(-2 * np.pi**2 * sigma**2 * radius2)).real
        return (field - field.mean()) / field.std()

    # Fine bead pits dominate the crown. A slower, weaker change in bead
    # density keeps the larger areas of the spacebar softly mottled.
    fines, grit, cloud = noise(.53), noise(1.35), noise(5.4)
    density = 1 + .09 * cloud.clip(-2, 2)
    relief = (.53 * fines + .36 * grit - .09 * (grit**2 - 1)) * density
    du = (np.roll(relief, -1, 1) - np.roll(relief, 1, 1)) / 2
    dv = (np.roll(relief, -1, 0) - np.roll(relief, 1, 0)) / 2
    normal = np.stack([-du, dv, np.ones_like(relief)], axis=2)
    normal /= np.linalg.norm(normal, axis=2, keepdims=True)
    encoded = np.rint((normal * .5 + .5) * 255).astype(np.uint8)
    Image.fromarray(encoded).save(output / "mould-normal.png")
    # The green channel supplies roughness in both Three.js and glTF.
    roughness = 208 + density * (18 * fines + 12 * grit) + 4 * cloud
    mr = np.zeros((size, size, 3), dtype=np.uint8)
    mr[..., 0] = 255
    mr[..., 1] = np.rint(roughness.clip(128, 254))
    Image.fromarray(mr).save(output / "mould-roughness.png")


if __name__ == "__main__":
    build(Path(__file__).parent)
