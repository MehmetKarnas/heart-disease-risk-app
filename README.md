# Heart Disease Risk: a small Clinical Decision Support System

An interactive Streamlit app that supports decisions about heart disease. Patients get clear advice from simple rules. Doctors get a machine learning estimate of coronary artery disease with an explanation. It was built as a course project for **INF410 Medical Informatics** (Galatasaray University).

> **This is a prototype for education, not a medical device.** It does not diagnose. It supports a decision; the clinician decides.

![Patient screen](screenshots/patient.png)

## What it does

The app has two screens, chosen at the top of the page. Every answer is a tap on a button or a slider, and the result updates at once (there is no submit button).

| Screen | For | How it works |
|---|---|---|
| **For patients** | Anyone who worries about their heart | Questions about urgent signs, recent symptoms, personal details, health, family history and habits. "I don't know" is always allowed. If-then rules give one of three results (see a doctor soon, book a check-up, no urgent warning signs), count 8 risk factors and give advice. **No percentage is shown** (see *Why patients see no percentage*). |
| **For doctors** | A clinician with measurements and, optionally, test results | A logistic regression model estimates the probability of coronary artery disease on a gauge (low below 30%, moderate 30 to 59%, high from 60%). Bars show which values raised or lowered the estimate. Rules list conditions to check, a *What if?* tab shows how the estimate reacts to changed values, and the doctor can download a report with their own assessment. Three example patients (low, medium, high risk) load with one click. |

### Patient screen

- **Urgent signs** (for example chest pain at rest): the result turns red and advises getting medical help quickly, and calling 112 if the pain is severe, gets worse or does not pass within a few minutes. An urgent sign is never answered with a calm result.
- **Help icons** explain the thresholds, for example total cholesterol of 240 mg/dL or more is high, and blood pressure of 140/90 or more is high.
- **8 risk factors:** age (men 45+, women 55+), high blood pressure, high cholesterol, diabetes, smoking, family history of early or inherited heart disease, obesity (BMI 30+), little exercise.

### Doctor screen

![Doctor screen](screenshots/doctor.png)

## Machine learning part

- **Data:** [UCI Heart Disease dataset](https://archive.ics.uci.edu/dataset/45/heart+disease), Cleveland Clinic, 303 patients (139 with disease). Target: angiography showing more than 50% narrowing (1) or not (0).
- **Model:** logistic regression in a scikit-learn pipeline (standard scaling for numbers, one-hot encoding for categories). Chosen because it suits a small dataset and each value's effect can be explained.
- **Two versions:** a *basic* model with 8 values a doctor can get quickly (age, sex, chest pain type, blood pressure, cholesterol, fasting blood sugar above 120, maximum heart rate, exercise chest pain) and a *detailed* model that adds 5 test results (resting ECG, ST depression, ST slope, coloured vessels, thallium test).
- **Evaluation:** 5-fold stratified cross-validation, so every score is measured on patients the model did not train on.

| Model | Patients | Accuracy | Sensitivity | ROC AUC |
|---|---|---|---|---|
| Basic | 303 | 0.79 | 0.73 | 0.86 |
| Detailed | 297 | 0.82 | 0.78 | 0.90 |
| Basic, tested on another hospital (Hungary) | 262 | 0.77 | 0.81 | 0.85 |

- **Explanation:** for each patient the app shows how much each value pushed the risk up or down compared with an average patient (coefficient times the difference from the average).

## Why patients see no percentage

In this dataset, patients **without** chest pain had disease most often (73%), because they were examined in hospital for other findings. With otherwise normal values the model gives a 50-year-old man without chest pain about 59%. Shown to the general public, such a number would mislead, so the patient screen uses rules and advice instead.

## Limits

- The data is small, from the 1980s, mostly men, and from patients already under cardiac investigation.
- Smoking, weight, family history and exercise are not in the dataset. They appear in the findings and the patient risk factor count, but do not change the percentage.
- The rules were compared with guidelines (for example ESC 2024 uses 140/90 for high blood pressure; AHA/ACC uses 130/80), but the risk levels and the factor count are our own simplification, not a validated score.
- Not tested by doctors or with real users.

![About the model tab](screenshots/about.png)

## Run it

```bash
pip install -r requirements.txt
python -m streamlit run main.py
```

The data file (`heart+disease.zip`) is included. The app reads the Cleveland and Hungarian files from it.

## Files

| File | Purpose |
|---|---|
| `main.py` | Starts the app, lets the user choose the screen and keeps each screen's answers |
| `patient.py` | Patient screen (tap questions, if-then rules, live result) |
| `doctor.py` | Doctor screen (live values, model result, explanation, what if, about the model) |
| `model.py` | Data loading, model training, evaluation, explanation |
| `rules.py` | If-then findings and advice for doctors |
| `report.py` | Downloadable patient report |
| `ui.py` | Look and layout (header, gauge, bars, cards) |

## Data credit

Detrano, R., Janosi, A., Steinbrunn, W., Pfisterer, M., Schmid, J., Sandhu, S., Guppy, K., Lee, S., Froelicher, V. (1989). *International application of a new probability algorithm for the diagnosis of coronary artery disease.* American Journal of Cardiology. Data: UCI Machine Learning Repository, CC BY 4.0.

## Development

Built by Mehmet Karnas with Python, pandas, scikit-learn and Streamlit, with AI assistance (Claude) for code and explanations.
