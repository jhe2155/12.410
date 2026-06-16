"""Sub-pixel centroiding and frame-to-frame star tracking."""

from __future__ import annotations

import math
import os
from typing import List, Tuple

from astropy.io import fits
from photutils.centroids import centroid_2dg

Coord = Tuple[float, float]


def refine_centroid(
    fits_file: str,
    previous_centroid: Coord = (2400, 2100),
    cutout_size: int = 25,
) -> Coord:
    """Refine a star position to sub-pixel accuracy with a 2D Gaussian fit.

    A small cutout is taken around an approximate position and fit with
    :func:`photutils.centroids.centroid_2dg`. The fitted centroid is mapped
    back to full-frame coordinates.

    Parameters
    ----------
    fits_file : str
        Path to the FITS image.
    previous_centroid : tuple of float
        Approximate ``(x, y)`` position to search around.
    cutout_size : int
        Half-width of the square search box in pixels.

    Returns
    -------
    tuple of float
        Refined ``(x, y)`` centroid in full-frame coordinates.
    """
    with fits.open(fits_file) as hdulist:
        data = hdulist[0].data

    x0, y0 = previous_centroid
    cutout = data[y0 - cutout_size : y0 + cutout_size, x0 - cutout_size : x0 + cutout_size]
    cx, cy = centroid_2dg(cutout)
    return (cx + x0 - cutout_size, cy + y0 - cutout_size)


def track_centers(fits_folder: str, start: Coord = (2400, 2100)) -> List[Coord]:
    """Track a star across an ordered sequence of frames.

    Each frame is centroided using the previous frame's result as the seed,
    so the aperture follows the star as it drifts on the detector.

    Parameters
    ----------
    fits_folder : str
        Folder of time-ordered FITS frames.
    start : tuple of float
        Approximate position of the star in the first frame.

    Returns
    -------
    list of tuple
        Refined integer ``(x, y)`` centers, one per frame.
    """
    previous = start
    centers: List[Coord] = []
    for fits_file in sorted(os.listdir(fits_folder)):
        if not fits_file.lower().endswith(".fit"):
            continue
        file_path = os.path.join(fits_folder, fits_file)
        cx, cy = refine_centroid(file_path, previous)
        previous = (math.ceil(cx), math.ceil(cy))
        centers.append(previous)
    return centers
