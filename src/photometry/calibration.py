"""Master calibration-frame construction (flats, darks, bias)."""

from __future__ import annotations

import glob
import os

import numpy as np
from astropy.io import fits


def create_master(directory: str, output_path: str, max_frames: int = 10) -> np.ndarray:
    """Combine a set of calibration FITS frames into a single master frame.

    Each frame is normalized by its mean before a median combine, which
    rejects cosmic rays and transient artifacts.

    Parameters
    ----------
    directory : str
        Folder containing the calibration FITS files (``.fit`` / ``.fits``).
    output_path : str
        Destination filename for the combined master frame.
    max_frames : int, optional
        Maximum number of frames to combine (default: 10).

    Returns
    -------
    numpy.ndarray
        The combined master calibration frame.
    """
    cal_files = sorted(
        glob.glob(os.path.join(directory, "*.fit"))
        + glob.glob(os.path.join(directory, "*.fits"))
    )
    if not cal_files:
        raise ValueError(f"No FITS files found in directory: {directory}")

    cal_files = cal_files[:max_frames]
    first_frame = fits.getdata(cal_files[0])

    stack = np.zeros((len(cal_files), *first_frame.shape), dtype=np.float32)
    for i, cal_file in enumerate(cal_files):
        frame = fits.getdata(cal_file)
        stack[i] = frame / np.mean(frame)

    master = np.median(stack, axis=0)

    hdu = fits.PrimaryHDU(master)
    hdu.header["IMAGETYP"] = "Master Frame"
    hdu.header["NCOMBINE"] = len(cal_files)
    hdu.writeto(output_path, overwrite=True)

    return master
