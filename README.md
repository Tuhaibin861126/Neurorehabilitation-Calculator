# Precision Physiotherapy Probability Calculator

This repository contains a web calculator for estimating the probability of 12-week combined clinical success after treatment for chronic cervical radicular pain.

## Files

- `index.html`: static web calculator for GitHub Pages.
- `streamlit_app.py`: Streamlit version for Streamlit Community Cloud.
- `model_coefficients.json`: locked model coefficients and performance summary.
- `requirements.txt`: Python dependencies for Streamlit deployment.
- `assets/`: calibration, decision-curve, validation, and probability support tables.
- `MODEL_CARD.md`: model summary, variable coding, and deployment notes.
- `DEPLOYMENT_GUIDE_CN.md`: Chinese deployment guide for GitHub Pages and Streamlit Cloud.

## GitHub Pages

Use `index.html` as the static website entry point. After uploading the repository, enable GitHub Pages from the repository settings and publish from the main branch root.

## Streamlit Cloud

Use `streamlit_app.py` as the main file path when creating a Streamlit app from this GitHub repository.

## Calculator Output

The calculator reports:

- Current strategy probability.
- Phenotype-guided strategy probability.
- Usual guideline care probability.
- Individualized absolute probability gain.
- Decision-curve and calibration visualizations in the Streamlit version.

## Model Version

Model version: `research_v0.1`.

The calculator is intended for research presentation and protocol communication, not for standalone medical decision-making.
