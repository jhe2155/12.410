"""Plotting utilities for light curves and periodograms."""

from __future__ import annotations

from datetime import datetime
from typing import Sequence

import matplotlib.pyplot as plt
from matplotlib.dates import DateFormatter


def _to_datetimes(times: Sequence):
    """Parse ISO time strings to datetimes; pass through non-string input."""
    if times and isinstance(times[0], str):
        for fmt in ("%Y-%m-%dT%H:%M:%S.%f", "%Y-%m-%dT%H:%M:%S"):
            try:
                return [datetime.strptime(t, fmt) for t in times]
            except ValueError:
                continue
    return times


def plot_lightcurve(
    times,
    values,
    errors=None,
    *,
    title="Light Curve",
    ylabel="Flux (ADU)",
    xlabel="Observation Time (UTC)",
    time_format="%H:%M",
    figsize=(10, 5),
    invert_yaxis=False,
    label="Target Star",
):
    """Plot a light curve with optional error bars.

    Set ``invert_yaxis=True`` when plotting magnitudes (brighter = up).
    Returns the matplotlib ``Figure``.
    """
    t = _to_datetimes(times)
    fig = plt.figure(figsize=figsize)

    if errors is not None:
        plt.errorbar(t, values, yerr=errors, fmt="o", color="royalblue",
                     ecolor="gray", capsize=3, markersize=5, label=label)
    else:
        plt.plot(t, values, "o", color="royalblue", label=label)

    plt.title(title, fontsize=14)
    plt.xlabel(xlabel, fontsize=12)
    plt.ylabel(ylabel, fontsize=12)
    if t and isinstance(t[0], datetime):
        plt.gca().xaxis.set_major_formatter(DateFormatter(time_format))
    plt.grid(True, linestyle="--", alpha=0.6)
    if invert_yaxis:
        plt.gca().invert_yaxis()
    plt.tight_layout()
    return fig


def plot_periodogram(periods, power, best_period, title=None):
    """Plot a Lomb-Scargle periodogram with the best period marked."""
    fig = plt.figure(figsize=(10, 4))
    plt.plot(periods, power)
    plt.axvline(best_period, color="red", linestyle="--",
                label=f"Best period = {best_period:.4f} h")
    plt.xlabel("Period (hours)")
    plt.ylabel("Lomb-Scargle Power")
    plt.title(title or "Lomb-Scargle Periodogram")
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    return fig
