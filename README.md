# Heart Disease Risk: a small Clinical Decision Support System

A Streamlit app that estimates heart disease risk from a patient's values and explains what it found. It was built as a course project for **INF410 Medical Informatics** (Galatasaray University).

> **This is a prototype for education, not a medical device.** It does not diagnose. It supports a decision, it does not make one.

## What it does

The app has two screens, chosen at the top of the page:

| Screen | For | How it works |
|---|---|---|
| **For patients** | A person with a few simple answers (age, blood pressure, cholesterol, lifestyle) | Simple if-then rules give findings and advice, plus a risk estimate from the basic model |
| **For doctors** | A clinician with detailed test results (ECG, exercise test, thallium test) | A more detailed model, a list of findings with reasons, an explanation of which values raised or lowered the risk, and a report |

## Machine learning part

- **Data:** [UCI Heart Disease dataset](https://archive.ics.uci.edu/dataset/45/heart+disease) (Cleveland hospital, about 300 patients, 13 features). Target: any heart disease (1) or none (0).
- **Model:** logistic regression in a scikit-learn pipeline (standard scaling for numbers, one-hot encoding for categories). Chosen because each value's effect on the risk can be shown and explained.
- **Two versions:** a *basic* model (few easy-to-know values) and a *detailed* model (adds ECG and test results).
- **Evaluation:** 5-fold stratified cross-validation, so every score is measured on patients the model did not train on.

| Model | Patients | Accuracy | Sensitivity | ROC AUC |
|---|---|---|---|---|
| Basic | 303 | 0.785 | 0.734 | 0.864 |
| Detailed | 297 | 0.825 | 0.781 | 0.900 |

- **Other-hospital check:** the basic model, trained on Cleveland, was tried on 262 patients from the Hungarian hospital (accuracy 0.767, sensitivity 0.808, ROC AUC 0.849).
- **Explanation:** for each patient the app shows how much each value pushed the risk up or down compared with an average patient (coefficient times the difference from the average).

## Limits

- The data is small and old, from a few hospitals decades ago.
- Scores come from one dataset. The app has not been tested on real clinical use.
- The if-then rules are simple screening rules, not clinical guidelines.

## Run it

```bash
pip install -r requirements.txt
python -m streamlit run main.py
```

The data file (`heart+disease.zip`) is included. The app reads the Cleveland and Hungarian files from it.

## Files

| File | Purpose |
|---|---|
| `main.py` | Starts the app and lets the user choose the screen |
| `patient.py` | Patient screen (simple questions, if-then rules) |
| `doctor.py` | Doctor screen (detailed form, model results, explanation) |
| `model.py` | Data loading, model training, evaluation, explanation |
| `rules.py` | If-then findings and advice |
| `report.py` | Report text |
| `ui.py` | Look and layout |

## Data credit

Detrano, R., Janosi, A., Steinbrunn, W., Pfisterer, M., Schmid, J., Sandhu, S., Guppy, K., Lee, S., Froelicher, V. (1989). *International application of a new probability algorithm for the diagnosis of coronary artery disease.* American Journal of Cardiology. Data: UCI Machine Learning Repository, CC BY 4.0.

## Development

Built with Python, pandas, scikit-learn and Streamlit, with AI assistance (Claude) for code and explanations.
