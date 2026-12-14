"""Data and machine learning part (UCI Heart Disease, logistic regression)."""
import io
import zipfile
from pathlib import Path

import pandas as pd
import streamlit as st
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, recall_score, roc_auc_score
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

FOLDER = Path(__file__).parent
COLUMNS = ["age", "sex", "cp", "trestbps", "chol", "fbs", "restecg",
           "thalach", "exang", "oldpeak", "slope", "ca", "thal", "num"]

# The values each model uses: measured numbers, yes/no values and categories
MODELS = {
    "basic": {"numbers": ["age", "trestbps", "chol", "thalach"],
              "yes_no": ["sex", "fbs", "exang"],
              "categories": {"cp": [1, 2, 3, 4]}},
    "detailed": {"numbers": ["age", "trestbps", "chol", "thalach", "oldpeak", "ca"],
                 "yes_no": ["sex", "fbs", "exang"],
                 "categories": {"cp": [1, 2, 3, 4], "restecg": [0, 1, 2],
                                "slope": [1, 2, 3], "thal": [3, 6, 7]}},
}

LABELS = {"age": "Age", "trestbps": "Blood pressure", "chol": "Cholesterol",
          "thalach": "Maximum heart rate", "sex": "Sex", "fbs": "Blood sugar",
          "exang": "Exercise chest pain", "cp": "Chest pain type",
          "restecg": "Resting ECG", "oldpeak": "ST depression", "slope": "ST slope",
          "ca": "Coloured vessels", "thal": "Thallium test"}


def features(level):
    spec = MODELS[level]
    return spec["numbers"] + spec["yes_no"] + list(spec["categories"])


def read_data(hospital="cleveland"):
    """Return one hospital's data as a table, or None if the file is missing."""
    name = f"processed.{hospital}.data"
    source = FOLDER / name
    if not source.exists():
        source = None
        for archive in FOLDER.glob("*.zip"):
            with zipfile.ZipFile(archive) as z:
                if name in z.namelist():
                    source = io.BytesIO(z.read(name))
                    break
    if source is None:
        return None
    data = pd.read_csv(source, header=None, names=COLUMNS, na_values="?")
    data["disease"] = (data["num"] > 0).astype(int)   # 0 = healthy, 1-4 = disease
    return data


def scores_of(truth, probability):
    predicted = (probability >= 0.5).astype(int)
    return {"Accuracy": accuracy_score(truth, predicted),
            "Sensitivity": recall_score(truth, predicted),
            "ROC AUC": roc_auc_score(truth, probability)}


@st.cache_resource
def train_model(data, level):
    """Train logistic regression and measure it with 5-fold cross-validation."""
    spec = MODELS[level]
    data = data.dropna(subset=features(level))
    X, y = data[features(level)], data["disease"]
    prepare = ColumnTransformer([
        ("numbers", StandardScaler(), spec["numbers"]),
        ("yes_no", "passthrough", spec["yes_no"]),
        ("categories", OneHotEncoder(categories=list(spec["categories"].values())),
         list(spec["categories"])),
    ], sparse_threshold=0)
    model = Pipeline([("prepare", prepare),
                      ("classify", LogisticRegression(max_iter=1000))])

    folds = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    probability = cross_val_predict(model, X, y, cv=folds, method="predict_proba")[:, 1]
    scores = scores_of(y, probability)
    scores["patients"] = len(data)
    scores["matrix"] = pd.crosstab(
        y.map({0: "Actually healthy", 1: "Actually disease"}),
        pd.Series(probability >= 0.5, index=y.index).map(
            {False: "Predicted healthy", True: "Predicted disease"}),
        rownames=[None], colnames=[None])

    model.fit(X, y)
    return model, scores


def predict(model, values, level):
    risk = float(model.predict_proba(pd.DataFrame([values])[features(level)])[0, 1])
    return min(max(risk, 0.01), 0.99)     # a model is never completely certain


def test_on_other_hospital(model, hospital="hungarian"):
    """Try the basic model on patients from a hospital it has never seen."""
    data = read_data(hospital)
    if data is None:
        return None
    data = data.dropna(subset=features("basic"))
    probability = model.predict_proba(data[features("basic")])[:, 1]
    return len(data), scores_of(data["disease"], probability)


def explain(model, data, values, level):
    """How much each value pushes the risk up (+) or down (-) vs. an average patient."""
    prepare, classify = model["prepare"], model["classify"]
    known = data.dropna(subset=features(level))[features(level)]
    average = prepare.transform(known).mean(axis=0)
    patient = prepare.transform(pd.DataFrame([values])[features(level)])[0]
    effect = classify.coef_[0] * (patient - average)
    # "categories__cp_4" -> "cp"
    names = [n.split("__")[1].split("_")[0] for n in prepare.get_feature_names_out()]
    return pd.Series(effect, index=[LABELS[n] for n in names]).groupby(level=0).sum()
