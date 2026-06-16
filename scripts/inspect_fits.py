"""Inspect a FITS frame: print header keywords and pixel statistics.

Usage
-----
    python scripts/inspect_fits.py path/to/frame.fit

Prints a compact summary of the most relevant header keywords (instrument,
exposure, filter, pointing, timing) followed by pixel statistics useful for
photometry planning (background level, dynamic range, saturation).
"""

from __future__ import annotations

import argparse

import numpy as np
from astropy.io import fits

# Header keywords most relevant to photometric reduction.
KEYS_OF_INTEREST = [
    "TELESCOP", "INSTRUME", "OBSERVER", "OBJECT",
    "EXPTIME", "FILTER", "XBINNING", "YBINNING",
    "CCD-TEMP", "DATE-OBS", "AIRMASS",
    "OBJCTRA", "OBJCTDEC", "GAIN", "RDNOISE",
]


def inspect(path: str) -> None:
    with fits.open(path) as hdul:
        header = hdul[0].header
        data = hdul[0].data

    print(f"File: {path}")
    print("=" * 60)
    print("HEADER (selected keywords)")
    print("=" * 60)
    for key in KEYS_OF_INTEREST:
        if key in header:
            print(f"{key:>10} = {header[key]}")

    if data is None:
        print("\n(No image data in primary HDU.)")
        return

    data = np.asarray(data)
    print("\n" + "=" * 60)
    print("PIXEL STATISTICS")
    print("=" * 60)
    print(f"shape  = {data.shape}   dtype = {data.dtype}")
    print(f"min    = {data.min()}")
    print(f"max    = {data.max()}")
    print(f"median = {np.median(data):.1f}   (background estimate)")
    print(f"mean   = {data.mean():.1f}")
    print(f"std    = {data.std():.1f}")
    for pct in (1, 50, 99, 99.9):
        print(f"{pct:>5}th pct = {np.percentile(data, pct):.1f}")

    near_sat = int((data >= data.max() * 0.99).sum())
    print(f"near-saturation pixels (>=99% of max) = {near_sat}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Inspect a FITS frame.")
    parser.add_argument("path", help="Path to a FITS file (.fit / .fits)")
    args = parser.parse_args()
    inspect(args.path)


if __name__ == "__main__":
    main()
