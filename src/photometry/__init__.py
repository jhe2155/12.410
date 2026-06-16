"""End-to-end differential aperture photometry for variable-star light curves.

Pipeline: calibrate frames -> track centroids -> optimize aperture ->
extract flux -> differential calibration -> variability test + period search.
"""

from .analysis import find_period, test_variability, times_to_hours
from .calibration import create_master
from .centroid import refine_centroid, track_centers
from .differential import calibrate_differential, flux_to_magnitude
from .photometry import extract_lightcurve, optimize_aperture_radius
from .plotting import plot_lightcurve, plot_periodogram

__all__ = [
    "create_master",
    "refine_centroid",
    "track_centers",
    "optimize_aperture_radius",
    "extract_lightcurve",
    "calibrate_differential",
    "flux_to_magnitude",
    "test_variability",
    "find_period",
    "times_to_hours",
    "plot_lightcurve",
    "plot_periodogram",
]

__version__ = "0.1.0"
