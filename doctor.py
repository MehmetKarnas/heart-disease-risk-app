"""The screen for doctors: machine learning estimate from measurements and tests."""
import streamlit as st

import ui
from model import explain, predict, read_data, test_on_other_hospital, train_model
from report import build_report
from rules import bmi, check_conditions

CHEST_PAIN = {"Typical angina": 1, "Atypical angina": 2,
              "Non-anginal pain": 3, "No chest pain (asymptomatic)": 4}
ECG = {"Normal": 0, "ST-T wave abnormality": 1, "Left ventricular hypertrophy": 2}
SLOPE = {"Upsloping": 1, "Flat": 2, "Downsloping": 3}
THAL = {"Normal": 3, "Fixed defect": 6, "Reversible defect": 7}
LEVEL_NAMES = {"basic": "Initial assessment (no test results)",
               "detailed": "Detailed assessment (with test results)"}

# ---------------------------------------------------------------- demo patients
START = dict(age=50, sex="Female", height=170, weight=70, smoker="No", family="No",
             active="Yes", cp="Typical angina", trestbps=120, chol=200, thalach=150,
             fbs="No", exang="No", has_tests=False, restecg="Normal", oldpeak=0.0,
             slope="Upsloping", ca=0, thal="Normal")
EXAMPLES = {
    "Low-risk example": dict(START, age=35, cp="Non-anginal pain", trestbps=115, chol=180,
                             thalach=175, height=168, weight=60),
    "High-risk example": dict(START, age=63, sex="Male", smoker="Yes", family="Yes",
                              active="No", weight=94, cp="No chest pain (asymptomatic)",
                              trestbps=160, chol=286, thalach=108, fbs="Yes", exang="Yes",
                              has_tests=True, restecg="Left ventricular hypertrophy",
                              oldpeak=1.4, slope="Flat", ca=1, thal="Normal"),
}

def show():
    data = read_data()
    if data is None:
        st.error("Data file not found. Put the UCI zip in the same folder as main.py.")
        return
    models = {level: train_model(data, level) for level in LEVEL_NAMES}
    for key, value in START.items():
        st.session_state.setdefault(key, value)

    def load_example(name):
        st.session_state.update(EXAMPLES[name])
        st.session_state["calculate"] = True


    def yes_no(column, label, key, help=None):
        column.radio(label, ["No", "Yes"], horizontal=True, key=key, help=help)

    assessment, what_if, about = st.tabs(["Patient assessment", "What if?", "About the model"])

    # ---------------------------------------------------------------- assessment
    with assessment:
        left, right = st.columns([11, 9], gap="large")

        with left:
            st.subheader("Patient values")
            for column, name in zip(st.columns(2), EXAMPLES):
                column.button(name, on_click=load_example, args=(name,), width="stretch")
            st.toggle("Test results are available (ECG, exercise test, imaging)", key="has_tests")

            with st.form("patient"):
                st.markdown("**Patient and lifestyle**")
                a, b = st.columns(2)
                a.number_input("Age", 18, 100, key="age")
                b.selectbox("Sex", ["Female", "Male"], key="sex")
                a.number_input("Height (cm)", 120, 220, key="height")
                b.number_input("Weight (kg)", 35, 200, key="weight")
                yes_no(a, "Smoker?", "smoker")
                yes_no(b, "Family history of early heart disease?", "family",
                       "Father or brother before 55, mother or sister before 65.")
                yes_no(st, "At least 150 minutes of exercise per week?", "active")

                st.markdown("**Symptoms and measurements**")
                st.selectbox("Chest pain type", list(CHEST_PAIN), key="cp", help=(
                    "Typical angina: pressure-like pain on effort, relieved by rest. "
                    "Atypical: only some of these features. Non-anginal: unlikely from the heart."))
                a, b = st.columns(2)
                a.number_input("Resting systolic blood pressure (mmHg)", 80, 220, key="trestbps",
                               help="The upper blood pressure number, measured at rest.")
                b.number_input("Total cholesterol (mg/dL)", 100, 600, key="chol")
                st.number_input("Maximum heart rate in exercise test (bpm)", 60, 220, key="thalach")
                a, b = st.columns(2)
                yes_no(a, "Fasting blood sugar above 120 mg/dL?", "fbs")
                yes_no(b, "Chest pain during exercise?", "exang")

                if st.session_state.has_tests:
                    st.markdown("**Test results**")
                    st.selectbox("Resting ECG result", list(ECG), key="restecg")
                    a, b = st.columns(2)
                    a.number_input("ST depression (mm)", 0.0, 6.5, step=0.1, key="oldpeak",
                                   help="How far the ST segment drops during exercise.")
                    b.selectbox("Slope of the ST segment", list(SLOPE), key="slope",
                                help="Shape of the ST segment at peak exercise.")
                    a.selectbox("Major vessels coloured by fluoroscopy", [0, 1, 2, 3], key="ca")
                    b.selectbox("Thallium test result", list(THAL), key="thal",
                                help="Imaging test of blood flow in the heart muscle.")
                pressed = st.form_submit_button("Calculate risk", type="primary", width="stretch")

        # remember the last calculation, so the result stays on screen
        if pressed or st.session_state.pop("calculate", False):
            s = st.session_state
            level = "detailed" if s.has_tests else "basic"
            values = {"level": level, "age": s.age, "sex": int(s.sex == "Male"),
                      "cp": CHEST_PAIN[s.cp], "trestbps": s.trestbps, "chol": s.chol,
                      "fbs": int(s.fbs == "Yes"), "thalach": s.thalach,
                      "exang": int(s.exang == "Yes"), "height": s.height, "weight": s.weight,
                      "smoker": s.smoker == "Yes", "family": s.family == "Yes",
                      "active": s.active == "Yes"}
            rows = [("Age", s.age), ("Sex", s.sex), ("Height (cm)", s.height),
                    ("Weight (kg)", s.weight), ("Smoker", s.smoker), ("Family history", s.family),
                    ("Regular exercise", s.active), ("Chest pain type", s.cp),
                    ("Systolic blood pressure", s.trestbps), ("Cholesterol", s.chol),
                    ("Maximum heart rate", s.thalach), ("Fasting sugar above 120", s.fbs),
                    ("Exercise chest pain", s.exang)]
            if level == "detailed":
                values.update(restecg=ECG[s.restecg], oldpeak=s.oldpeak, slope=SLOPE[s.slope],
                              ca=s.ca, thal=THAL[s.thal])
                rows += [("Resting ECG", s.restecg), ("ST depression (mm)", s.oldpeak),
                         ("ST slope", s.slope), ("Coloured vessels", s.ca), ("Thallium test", s.thal)]
            s["result"] = (values, rows)
            s["run"] = s.get("run", 0) + 1     # resets the "What if?" sliders

        values, rows = st.session_state.get("result", (None, None))
        if values:
            level = values["level"]
            model = models[level][0]
            risk = predict(model, values, level)
            conditions = check_conditions(values, risk)

        with right:
            st.subheader("Estimated risk of coronary artery disease")
            ui.gauge(risk if values else None)
            if not values:
                st.info("Enter the patient values and press **Calculate risk**.")
            else:
                st.caption(f"{LEVEL_NAMES[level]}. Body mass index: {bmi(values):.1f}")
                st.subheader("What affected the model result?")
                st.caption("Compared with an average patient: red bars raise the risk, "
                           "green bars lower it.")
                ui.factor_bars(explain(model, data, values, level))
                if values["cp"] == 4:
                    st.info("In this dataset, patients without chest pain often had disease (they "
                            "were examined for other findings), so the model raises the risk here.")

        if values:
            st.divider()
            st.subheader("Conditions to check")
            if conditions:
                ui.cards(conditions)
            else:
                st.success("No warning signs in these values. Keep regular check-ups.")

            st.subheader("Doctor's assessment")
            note = st.text_area("Your own opinion and plan (added to the report)", key="note")
            st.download_button("Download patient report",
                               build_report(rows, risk, LEVEL_NAMES[level], conditions, note),
                               file_name="heart_risk_report.html", mime="text/html")

    # ---------------------------------------------------------------- what if
    with what_if:
        if not values:
            st.info("First calculate a risk in **Patient assessment**.")
        else:
            st.write("Move the sliders to see how the estimate changes if the values change.")
            run = st.session_state["run"]
            changed = dict(values)
            for key, label, low, high in [
                    ("trestbps", "Systolic blood pressure (mmHg)", 80, 220),
                    ("chol", "Total cholesterol (mg/dL)", 100, 600),
                    ("thalach", "Maximum heart rate (bpm)", 60, 220)]:
                changed[key] = st.slider(label, low, high, values[key], key=f"{key}_{run}")
            new_risk = predict(model, changed, level)
            a, b = st.columns(2)
            a.metric("Current estimate", f"{risk:.0%}", border=True)
            b.metric("With the new values", f"{new_risk:.0%}",
                     f"{(new_risk - risk) * 100:+.0f} points" if round((new_risk - risk) * 100) else None,
                     delta_color="inverse", border=True)
            st.caption("This shows how the model reacts. It does not prove that a treatment "
                       "would change the patient's real risk by this amount.")

    # ---------------------------------------------------------------- about
    with about:
        st.write("**Logistic regression** trained on patients from the Cleveland Clinic "
                 "(UCI Heart Disease dataset).")
        for level, (_, scores) in models.items():
            st.subheader(LEVEL_NAMES[level])
            for column, name in zip(st.columns(3), ["Accuracy", "Sensitivity", "ROC AUC"]):
                column.metric(name, f"{scores[name]:.2f}", border=True)
            st.caption(f"{scores['patients']} patients, 5-fold cross-validation.")
            st.table(scores["matrix"])

        other = test_on_other_hospital(models["basic"][0])
        if other:
            count, scores = other
            st.subheader("Test on another hospital (Hungary)")
            st.write(f"The initial model, trained only in Cleveland, tried on {count} patients "
                     "it had never seen:")
            for column, name in zip(st.columns(3), ["Accuracy", "Sensitivity", "ROC AUC"]):
                column.metric(name, f"{scores[name]:.2f}", border=True)
        st.write("**Limits:** the data is small and from the 1980s, and these patients were "
                 "already under cardiac investigation. The percentage does not apply directly "
                 "to the general population. Lifestyle answers do not change the percentage.")
