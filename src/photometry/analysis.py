"""Variability testing and Lomb-Scargle period analysis."""

from __future__ import annotations

from typing import Dict, Sequence, Tuple

import numpy as np
from astropy.time import Time
from astropy.timeseries import LombScargle
from scipy import stats


def times_to_hours(times: Sequence[str]) -> np.ndarray:
    """Convert ISO ``DATE-OBS`` strings to hours since the first observation."""
    jd = Time(times, format="isot", scale="utc").jd
    return (jd - jd[0]) * 24.0


def test_variability(
    fluxes: Sequence[float], errors: Sequence[float]
) -> Dict:
    """Chi-squared test for significant variability against a constant model.

    Compares the light curve to its mean and reports the chi-squared
    statistic, reduced chi-squared, p-value, and a plain-language verdict.

    Returns
    -------
    dict
        Keys: ``chi_squared``, ``degrees_of_freedom``,
        ``reduced_chi_squared``, ``p_value``, ``assessment``.
    """
    fluxes = np.asarray(fluxes)
    errors = np.asarray(errors)

    mean_flux = np.mean(fluxes)
    chi_squared = np.sum(((fluxes - mean_flux) / errors) ** 2)
    dof = len(fluxes) - 1
    p_value = 1 - stats.chi2.cdf(chi_squared, dof)

    if p_value < 0.01:
        assessment = "Significant variability (>99% confidence)"
    elif p_value < 0.05:
        assessment = "Possible variability (>95% confidence)"
    else:
        assessment = "No significant variability detected"

    return {
        "chi_squared": chi_squared,
        "degrees_of_freedom": dof,
        "reduced_chi_squared": chi_squared / dof,
        "p_value": p_value,
        "assessment": assessment,
    }


def find_period(
    times: Sequence[float],
    fluxes: Sequence[float],
    errors: Sequence[float] | None = None,
    min_period: float = 0.1,
    max_period: float = 10.0,
    samples_per_peak: int = 10,
) -> Tuple[float, float, np.ndarray, np.ndarray]:
    """Estimate the dominant period via a Lomb-Scargle periodogram.

    Uncertainty is estimated from the half-width at half-maximum of the
    dominant peak, propagated to period units via ``dP = P^2 * df``.

    Parameters
    ----------
    times : sequence of float
        Observation times in hours (see :func:`times_to_hours`).
    fluxes : sequence of float
        Flux or relative-flux measurements.
    errors : sequence of float, optional
        Flux uncertainties, used to weight the periodogram.
    min_period, max_period : float
        Period search bounds in hours.
    samples_per_peak : int
        Frequency-grid oversampling factor.

    Returns
    -------
    tuple
        ``(best_period, period_uncertainty, periods, power)`` where the last
        two arrays are suitable for plotting the periodogram.
    """
    times = np.asarray(times)
    fluxes = np.asarray(fluxes)

    ls = LombScargle(times, fluxes, errors) if errors is not None else LombScargle(times, fluxes)
    frequency, power = ls.autopower(
        minimum_frequency=1 / max_period,
        maximum_frequency=1 / min_period,
        samples_per_peak=samples_per_peak,
    )

    peak_idx = np.argmax(power)
    best_period = 1 / frequency[peak_idx]

    half_max = power[peak_idx] / 2
    left = np.where(power[:peak_idx] < half_max)[0]
    right = np.where(power[peak_idx:] < half_max)[0]
    if len(left) == 0 or len(right) == 0:
        period_uncertainty = float("nan")
    else:
        freq_width = frequency[peak_idx + right[0]] - frequency[left[-1]]
        period_uncertainty = best_period**2 * freq_width

    return best_period, period_uncertainty, 1 / frequency, power
