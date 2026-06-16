# Variable-Star Photometry Pipeline

A differential aperture-photometry pipeline for reducing time-series CCD imaging
into calibrated light curves, detecting variability, and measuring periods. Built
to reduce ground-based observations of ZTF-catalogued candidate variable stars
from the MIT Wallace Astrophysical Observatory; the same code produced a published
light curve and period estimate.

## What it does

Given a folder of time-ordered FITS frames containing a target and one or more
comparison stars, the pipeline:

1. **Builds master calibration frames** (median-combined, mean-normalized flats/darks/bias).
2. **Tracks centroids** frame-to-frame with sub-pixel 2D-Gaussian fitting, following stellar drift.
3. **Optimizes the photometric aperture** by maximizing SNR under a CCD noise model (source + sky + read noise).
4. **Extracts flux** via background-subtracted circular-aperture photometry with error propagation.
5. **Calibrates differentially** against a comparison-star ensemble to remove atmospheric and instrumental systematics.
6. **Tests for variability** with a chi-squared test against a constant-brightness model.
7. **Measures the period** with a Lomb-Scargle periodogram, including a peak-width uncertainty estimate.

## Results on real data

The pipeline was used to observe and reduce two δ Scuti variable stars from the
ZTF catalogue, imaged at the MIT Wallace Astrophysical Observatory in the r' band.

**ZTF J184607.62+344207.8** (2024-10-21, 85 frames). The calibrated light curve
shows clear sub-hour pulsation, and a Lomb-Scargle periodogram recovers a dominant
period of **1.0665 ± 0.3511 hours**, consistent with δ Scuti pulsation timescales.

![Calibrated light curve of ZTF J184607.62+344207.8](docs/results/ztf_j1846_lightcurve_2024-10-21.png)

![Lomb-Scargle periodogram of ZTF J184607.62+344207.8](docs/results/ztf_j1846_periodogram_2024-10-21.png)

**ZTF J214229.31+551422.8** (2024-10-07, 31 frames). The calibrated light curve
captures a clear brightness decline and recovery over the observing window.

![Calibrated light curve of ZTF J214229.31+551422.8](docs/results/ztf_j2142_lightcurve_2024-10-07.png)

Both targets show statistically significant variability (chi-squared test against
a constant-brightness model, p < 0.01).

## Quick start

```bash
pip install -r requirements.txt
jupyter notebook notebooks/demo.ipynb
```

Two notebooks are included:

- **`notebooks/demo.ipynb`** runs the *full* pipeline end-to-end on **synthetic
  FITS frames** modeled on the real instrument (16-bit, ~390 ADU sky background,
  120 s r'-band exposures) with a known 2.5 h injected period, so it reproduces
  without any proprietary data and recovers the injected period to within a few percent.
- **`notebooks/real_data_example.ipynb`** runs the per-frame stages (inspection,
  centroiding, aperture optimization) on a **real Wallace Observatory frame**
  included in `data/sample/`. Differential calibration and period-finding need the
  full time series, so they are demonstrated on synthetic data in `demo.ipynb`.

## Inspecting a frame

To print header keywords and pixel statistics for any FITS file:

```bash
python scripts/inspect_fits.py path/to/frame.fit
```

## Usage

```python
import sys; sys.path.insert(0, "src")
import photometry as ph

# 1. Track the target and comparison stars across all frames
target  = ph.track_centers("frames/", start=(3675, 1875))
comp1   = ph.track_centers("frames/", start=(2400, 2100))
comp2   = ph.track_centers("frames/", start=(1900, 2500))

# 2. Pick the best aperture radius on a representative frame
opt = ph.optimize_aperture_radius("frames/first.fit", target[0])
r = opt["optimal_aperture"]

# 3. Extract raw light curves
times, t_flux, t_err   = ph.extract_lightcurve("frames/", target, r)
_,     c1_flux, c1_err = ph.extract_lightcurve("frames/", comp1, r)
_,     c2_flux, c2_err = ph.extract_lightcurve("frames/", comp2, r)

# 4. Differential calibration
times, flux, err = ph.calibrate_differential(
    t_flux, t_err, [c1_flux, c2_flux], [c1_err, c2_err], times
)

# 5. Variability + period
print(ph.test_variability(flux, err))
hours = ph.times_to_hours(times)
period, unc, periods, power = ph.find_period(hours, flux, err)
```

## Package layout

```
src/photometry/
  calibration.py   master flat/dark/bias frame construction
  centroid.py      sub-pixel centroiding and frame-to-frame tracking
  photometry.py    SNR-based aperture optimization + flux extraction
  differential.py  ensemble calibration + flux-to-magnitude conversion
  analysis.py      chi-squared variability test + Lomb-Scargle period search
  plotting.py      light-curve and periodogram plotting helpers
scripts/
  inspect_fits.py  CLI to summarize a FITS frame's header and pixel stats
data/sample/
  wallace_p3_r_120s_sample.fit   real cropped frame (1200x1200) for the example
notebooks/
  demo.ipynb               full pipeline on synthetic frames
  real_data_example.ipynb  per-frame stages on the real sample frame
docs/results/
  *.png                    calibrated light curves and periodogram from real runs
```

## Data and instrument

Developed against observations from the **MIT Wallace Astrophysical Observatory**
(Westford, MA), Pier 3: a 356 mm (14") f/11.7 telescope on a Paramount ME mount
with a 6252x4176 16-bit detector (3.76 um pixels), imaging in the r' band at 120 s
exposures. Targets were ZTF-catalogued variable-star candidates.

## Method notes

- **Noise model.** SNR and photometric errors combine source (Poisson), sky, and
  read noise in quadrature. Read noise defaults to 4.685 e- and should be set per
  instrument (the value here was taken from the camera specification, as the FITS
  headers do not record a `GAIN`/`RDNOISE` keyword).
- **Pixel-coordinate astrometry.** Frames carry no WCS solution, so the pipeline
  deliberately works in detector pixel coordinates and tracks stars by centroiding
  rather than by sky coordinates.
- **Differential photometry.** Comparison stars are ensemble-averaged with full
  error propagation through the average and the target/ensemble division, then
  optionally normalized to unit mean.
- **Period uncertainty.** Estimated from the half-width at half-maximum of the
  dominant periodogram peak, propagated as `dP = P^2 * df`.

## Requirements

Python 3.10+, with `numpy`, `scipy`, `astropy`, `photutils`, and `matplotlib`.

## License

MIT
