# Model Card

## Model Name

12-week combined clinical success prediction model.

## Intended Use

This calculator estimates the probability of combined clinical success at 12 weeks after treatment for chronic cervical radicular pain. It is designed for research presentation, protocol communication, and collaborator discussion.

## Outcome

Combined clinical success at 12 weeks.

## Algorithm

Interpretable logistic regression.

Formula:

```text
p = 1 / (1 + exp(-logit))
```

## Predictors

- Treatment strategy.
- Baseline Neck Disability Index.
- Baseline arm pain NPRS.
- Central Sensitization Inventory.
- Conditioned pain modulation.
- painDETECT.
- Tampa Scale for Kinesiophobia.
- Cervical joint-position error.
- Home-exercise adherence.
- High irritability.
- Mechanistic phenotype.

## Coding

- `group`: 0 = usual guideline care, 1 = phenotype-guided precision physiotherapy.
- `phenotype`: Central is the reference; Mixed and Peripheral are dummy coded.
- `irritability_high`: 0 = no, 1 = yes.

## Performance Summary

- Apparent AUC: 0.785.
- Cross-validated AUC: 0.681.
- Brier score: 0.178.

## Deployment Files

- Static deployment: `index.html`.
- Streamlit deployment: `streamlit_app.py`.
- Coefficients: `model_coefficients.json`.
- Supporting tables: `assets/`.

## Responsible Use

This tool should not be used as a standalone medical decision-making system. Clinical decisions should be made by qualified clinicians using full patient assessment.
