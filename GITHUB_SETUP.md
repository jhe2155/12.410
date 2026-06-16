# Pushing this repo to GitHub

This guide sets up the repository with a clean, professional commit history —
staged in logical chunks rather than one bulk "add everything" commit. Run all
commands from inside the `variable-star-photometry/` folder.

## 1. Create the repository on GitHub

Go to https://github.com/new and create an **empty** repo named
`variable-star-photometry` — do **not** initialize it with a README, .gitignore,
or license, since this folder already has them. Copy the URL, e.g.
`https://github.com/YOUR_USERNAME/variable-star-photometry.git`.

## 2. Set your git identity (skip if already configured)

```bash
git config --global user.name  "Your Name"
git config --global user.email "you@example.com"
```

## 3. Initialize and make a structured commit history

Committing in logical stages makes the history readable and signals deliberate
development. Run these in order.

```bash
git init
git branch -M main

# 1) Project scaffolding
git add .gitignore LICENSE requirements.txt
git commit -m "Add project scaffolding: license, requirements, gitignore"

# 2) Core photometry package
git add src/
git commit -m "Add photometry package: calibration, centroiding, aperture photometry, differential calibration, and period analysis"

# 3) FITS inspection utility
git add scripts/
git commit -m "Add inspect_fits CLI for header and pixel-statistics summaries"

# 4) Sample data
git add -f data/sample/wallace_p3_r_120s_sample.fit
git commit -m "Add cropped Wallace Observatory sample frame for the real-data example"

# 5) Demonstration notebooks
git add notebooks/
git commit -m "Add demo notebooks: full synthetic pipeline and real-data per-frame example"

# 6) Real-data result figures
git add docs/
git commit -m "Add result figures: calibrated light curves and periodogram for two delta Scuti stars"

# 7) Documentation
git add README.md GITHUB_SETUP.md
git commit -m "Add README and setup documentation"
```

## 4. Push

```bash
git remote add origin https://github.com/YOUR_USERNAME/variable-star-photometry.git
git push -u origin main
```

## Notes

- The sample frame must be force-added (`git add -f`) because `.gitignore`
  excludes all `*.fit` files; the ignore rule has an exception for
  `data/sample/*.fit`, but `-f` is still needed the first time.
- Raw observatory frames placed anywhere else in the folder will **not** be
  committed, keeping the repo small.
- Before making the repo public: confirm the name on `LICENSE` is correct and
  that you have the right to publish all the code (relevant if any was written
  with a collaborator or for coursework).

## If you prefer a single commit

A structured history is nicer, but a clean single commit is perfectly
acceptable:

```bash
git init
git branch -M main
git add .
git add -f data/sample/wallace_p3_r_120s_sample.fit
git commit -m "Initial commit: variable-star differential photometry pipeline"
git remote add origin https://github.com/YOUR_USERNAME/variable-star-photometry.git
git push -u origin main
```
