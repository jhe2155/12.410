"""Aperture photometry: SNR-based aperture optimization and flux extraction."""

from __future__ import annotations

import os
from typing import Dict, List, Tuple

import numpy as np
from astropy.io import fits
from photutils.aperture import (
    CircularAnnulus,
    CircularAperture,
    aperture_photometry,
)

# Default CCD read noise in electrons; override per instrument.
DEFAULT_READ_NOISE = 4.685


def optimize_aperture_radius(
    fits_path: str,
    star_center: Tuple[float, float],
    min_radius: int = 2,
    max_radius: int = 40,
    read_noise: float = DEFAULT_READ_NOISE,
) -> Dict:
    """Find the aperture radius that maximizes signal-to-noise ratio.

    For each trial radius the source flux is background-subtracted using a
    surrounding annulus, and the SNR is computed from a CCD noise model
    (source + sky + read noise added in quadrature).

    Parameters
    ----------
    fits_path : str
        Path to a representative FITS frame.
    star_center : tuple of float
        ``(x, y)`` position of the star.
    min_radius, max_radius : int
        Inclusive range of aperture radii (pixels) to test.
    read_noise : float
        Detector read noise in electrons.

    Returns
    -------
    dict
        ``optimal_aperture`` (best radius), ``snr_values`` (radius -> SNR),
        and ``star_center``.
    """
    with fits.open(fits_path) as hdul:
        image = np.asarray(hdul[0].data)

    x, y = star_center
    snr_values: Dict[int, float] = {}

    for r in range(min_radius, max_radius + 1):
        aperture = CircularAperture((x, y), r=r)
        r_in, r_out = r + 2, r + 5
        annulus = CircularAnnulus((x, y), r_in=r_in, r_out=r_out)

        phot = aperture_photometry(image, [aperture, annulus])
        aperture_area = np.pi * r**2
        annulus_area = np.pi * (r_out**2 - r_in**2)

        background_per_pixel = phot["aperture_sum_1"][0] / annulus_area
        total_background = background_per_pixel * aperture_area
        signal = phot["aperture_sum_0"][0] - total_background

        sky_noise = np.sqrt(total_background)
        total_noise = np.sqrt(signal + aperture_area * read_noise**2 + sky_noise**2)
        snr_values[r] = signal / total_noise if total_noise > 0 else 0.0

    optimal_radius = max(snr_values, key=snr_values.get)
    return {
        "optimal_aperture": optimal_radius,
        "snr_values": snr_values,
        "star_center": star_center,
    }


def extract_lightcurve(
    folder: str,
    centers: List[Tuple[float, float]],
    aperture_radius: float,
    radius_in_offset: float | None = None,
    radius_out_offset: float | None = None,
    read_noise: float = DEFAULT_READ_NOISE,
) -> Tuple[List[str], List[float], List[float]]:
    """Extract a raw light curve via aperture photometry across a frame set.

    Parameters
    ----------
    folder : str
        Folder of time-ordered FITS frames.
    centers : list of tuple
        Per-frame star centers (e.g. from :func:`track_centers`).
    aperture_radius : float
        Photometric aperture radius in pixels.
    radius_in_offset, radius_out_offset : float, optional
        Background-annulus offsets added to the aperture radius. Default to
        ``1.5 * aperture_radius`` and ``2.5 * aperture_radius``.
    read_noise : float
        Detector read noise in electrons.

    Returns
    -------
    tuple
        ``(times, fluxes, errors)`` where ``times`` are ISO ``DATE-OBS``
        strings and ``fluxes`` are background-subtracted in ADU.
    """
    if not os.path.exists(folder):
        raise ValueError(f"Folder {folder} does not exist")
    if not centers:
        raise ValueError("No center coordinates provided")

    if radius_in_offset is None:
        radius_in_offset = 1.5 * aperture_radius
    if radius_out_offset is None:
        radius_out_offset = 2.5 * aperture_radius

    times: List[str] = []
    fluxes: List[float] = []
    errors: List[float] = []

    fits_files = [
        f for f in sorted(os.listdir(folder))
        if f.lower().endswith((".fit", ".fits"))
    ]

    for index, fits_file in enumerate(fits_files):
        if index >= len(centers):
            break
        with fits.open(os.path.join(folder, fits_file)) as hdulist:
            data = hdulist[0].data
            times.append(hdulist[0].header.get("DATE-OBS"))

        r_in = aperture_radius + radius_in_offset
        r_out = aperture_radius + radius_out_offset

        annulus = CircularAnnulus(centers[index], r_in=r_in, r_out=r_out)
        background_per_pixel = (
            aperture_photometry(data, annulus)["aperture_sum"][0] / annulus.area
        )

        aperture = CircularAperture(centers[index], r=aperture_radius)
        raw = aperture_photometry(data, aperture)["aperture_sum"][0]
        total_background = background_per_pixel * aperture.area
        signal = raw - total_background

        sky_noise = np.sqrt(total_background)
        total_noise = np.sqrt(signal + read_noise**2 + sky_noise**2)

        fluxes.append(signal)
        errors.append(total_noise)

    return times, fluxes, errors
