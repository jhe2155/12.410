"""Differential photometry calibration and flux-to-magnitude conversion."""

from __future__ import annotations

from typing import List, Sequence, Tuple

import numpy as np


def calibrate_differential(
    target_fluxes: Sequence[float],
    target_errors: Sequence[float],
    comp_fluxes: Sequence[Sequence[float]],
    comp_errors: Sequence[Sequence[float]],
    times: Sequence | None = None,
    normalize: bool = True,
) -> Tuple[Sequence, np.ndarray, np.ndarray]:
    """Calibrate a target light curve against an ensemble of comparison stars.

    Dividing the target by the mean comparison-star flux removes shared
    systematics (atmospheric transparency, airmass, exposure variations),
    isolating intrinsic variability. Errors are propagated through the
    ensemble average and the division.

    Parameters
    ----------
    target_fluxes, target_errors : sequence of float
        Target-star flux and error per frame.
    comp_fluxes, comp_errors : sequence of sequence of float
        Per-comparison-star flux/error series: ``[[c1...], [c2...], ...]``.
    times : sequence, optional
        Observation times, passed through unchanged.
    normalize : bool
        If True, rescale the calibrated curve to a mean of 1.0.

    Returns
    -------
    tuple
        ``(times, calibrated_fluxes, calibrated_errors)``.
    """
    target_fluxes = np.asarray(target_fluxes)
    target_errors = np.asarray(target_errors)
    comp_fluxes = np.asarray(comp_fluxes)
    comp_errors = np.asarray(comp_errors)

    ensemble_flux = np.mean(comp_fluxes, axis=0)
    ensemble_error = np.sqrt(np.sum(comp_errors**2, axis=0)) / len(comp_fluxes)

    calibrated = target_fluxes / ensemble_flux
    rel_target = target_errors / target_fluxes
    rel_ensemble = ensemble_error / ensemble_flux
    calibrated_errors = calibrated * np.sqrt(rel_target**2 + rel_ensemble**2)

    if normalize:
        mean_flux = np.mean(calibrated)
        calibrated /= mean_flux
        calibrated_errors /= mean_flux

    return times, calibrated, calibrated_errors


def flux_to_magnitude(
    times: Sequence,
    fluxes: Sequence[float],
    flux_errors: Sequence[float],
    zero_point: float = 25.0,
) -> Tuple[Sequence, List[float], List[float]]:
    """Convert flux to instrumental magnitude with propagated errors.

    Uses ``m = zp - 2.5 log10(flux)`` and the standard error propagation
    ``sigma_m = 2.5 / ln(10) * sigma_flux / flux``.

    Raises
    ------
    ValueError
        If any flux is non-positive (undefined magnitude).
    """
    fluxes = np.asarray(fluxes, dtype=float)
    flux_errors = np.asarray(flux_errors, dtype=float)

    if np.any(fluxes <= 0):
        raise ValueError("Non-positive flux encountered; magnitude is undefined.")

    magnitudes = zero_point - 2.5 * np.log10(fluxes)
    magnitude_errors = 2.5 * (flux_errors / fluxes) / np.log(10)
    return times, magnitudes.tolist(), magnitude_errors.tolist()
