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

    fines, grit, cloud = noise(.68), noise(1.8), noise(6.0)
    relief = .58 * fines + .39 * grit + .21 * cloud
    du = (np.roll(relief, -1, 1) - np.roll(relief, 1, 1)) / 2
    dv = (np.roll(relief, -1, 0) - np.roll(relief, 1, 0)) / 2
    normal = np.stack([-du, dv, np.ones_like(relief)], axis=2)
    normal /= np.linalg.norm(normal, axis=2, keepdims=True)
    encoded = np.rint((normal * .5 + .5) * 255).astype(np.uint8)
    Image.fromarray(encoded).save(output / "mould-normal.png")
    # The green channel supplies roughness in both Three.js and glTF.
    roughness = np.rint(np.clip(208 + 17 * fines + 11 * grit + 7 * cloud, 128, 249)).astype(np.uint8)
    Image.fromarray(roughness).save(output / "mould-roughness.png")


if __name__ == "__main__":
    build(Path(__file__).parent)
