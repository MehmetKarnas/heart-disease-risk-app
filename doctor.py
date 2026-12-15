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
    "Medium-risk example": dict(START, age=56, sex="Male", smoker="Yes", weight=82,
                                cp="Atypical angina", trestbps=140, chol=240, thalach=140),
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


    def yes_no(column, label, key, help=None):
        column.segmented_control(label, ["No", "Yes"], required=True, key=key, help=help)

    assessment, what_if, about = st.tabs(["Patient assessment", "What if?", "About the model"])

    # ---------------------------------------------------------------- assessment
    with assessment:
        left, right = st.columns([11, 9], gap="large")

        with left:
            st.subheader("Patient values")
            for column, name in zip(st.columns(3), EXAMPLES):
                column.button(name, on_click=load_example, args=(name,), width="stretch")
            st.toggle("Test results are available (ECG, exercise test, imaging)", key="has_tests")

            with st.container():
                st.markdown("**Patient and lifestyle**")
                a, b = st.columns(2)
                a.slider("Age", 18, 100, key="age")
                b.segmented_control("Sex", ["Female", "Male"], required=True, key="sex")
                a.slider("Height (cm)", 120, 220, key="height")
                b.slider("Weight (kg)", 35, 200, key="weight")
                yes_no(a, "Smoker?", "smoker")
                yes_no(b, "Family history of early heart disease?", "family",
                       "Father or brother before 55, mother or sister before 65.")
                yes_no(st, "At least 150 minutes of exercise per week?", "active")

                st.markdown("**Symptoms and measurements**")
                st.segmented_control("Chest pain type", list(CHEST_PAIN), required=True, key="cp", help=(
                    "Typical angina: pressure-like pain on effort, relieved by rest. "
                    "Atypical: only some of these features. Non-anginal: unlikely from the heart."))
                a, b = st.columns(2)
                a.slider("Resting systolic blood pressure (mmHg)", 80, 220, key="trestbps",
                               help="The upper blood pressure number, measured at rest.")
                b.slider("Total cholesterol (mg/dL)", 100, 600, key="chol")
                st.slider("Maximum heart rate in exercise test (bpm)", 60, 220, key="thalach")
                a, b = st.columns(2)
                yes_no(a, "Fasting blood sugar above 120 mg/dL?", "fbs")
                yes_no(b, "Chest pain during exercise?", "exang")

                if st.session_state.has_tests:
                    st.markdown("**Test results**")
                    st.segmented_control("Resting ECG result", list(ECG), required=True, key="restecg")
                    a, b = st.columns(2)
                    a.slider("ST depression (mm)", 0.0, 6.5, step=0.1, key="oldpeak",
                                   help="How far the ST segment drops during exercise.")
                    b.segmented_control("Slope of the ST segment", list(SLOPE), required=True, key="slope",
                                help="Shape of the ST segment at peak exercise.")
                    a.segmented_control("Major vessels coloured by fluoroscopy", [0, 1, 2, 3], required=True, key="ca")
                    b.segmented_control("Thallium test result", list(THAL), required=True, key="thal",
                                help="Imaging test of blood flow in the heart muscle.")


        # the result is recalculated every time a value changes (no button needed)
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
        if False:
            pass
        else:
            st.write("Move the sliders to see how the estimate changes if the values change.")
            changed = dict(values)
            for key, label, low, high in [
                    ("trestbps", "Systolic blood pressure (mmHg)", 80, 220),
                    ("chol", "Total cholesterol (mg/dL)", 100, 600),
                    ("thalach", "Maximum heart rate (bpm)", 60, 220)]:
                changed[key] = st.slider(label, low, high, values[key], key=f"{key}_{values[key]}")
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
        st.subheader("What does the model do?")
        st.write("It is a **logistic regression** model. It learned from 303 real patients "
                 "of the Cleveland Clinic (UCI Heart Disease dataset) which values often go "
                 "together with **coronary artery disease** (narrowed heart arteries). For a "
                 "new patient it gives a probability from 0% to 100%. The doctor makes the "
                 "decision; the model only supports it.")
        a, b = st.columns(2)
        a.info("**Initial assessment** uses values a doctor can get quickly: age, sex, "
               "chest pain type, blood pressure, cholesterol, blood sugar, maximum heart rate "
               "and chest pain during exercise.")
        b.info("**Detailed assessment** also uses the test results: resting ECG, "
               "ST depression and slope, coloured vessels and the thallium test.")

        st.subheader("How good is it?")
        st.write("We tested each model on patients it had not seen during training "
                 "(5-fold cross-validation).")
        explain_text = {
            "Accuracy": "out of 100 patients, about {n} are classified correctly",
            "Sensitivity": "out of 100 patients who really have the disease, it finds about {n}",
            "ROC AUC": "how well it separates sick and healthy patients "
                       "(0.5 = coin toss, 1.0 = perfect)"}
        for level, (_, scores) in models.items():
            st.markdown(f"**{LEVEL_NAMES[level]}** ({scores['patients']} patients)")
            for column, name in zip(st.columns(3), ["Accuracy", "Sensitivity", "ROC AUC"]):
                column.metric(name, f"{scores[name]:.2f}", border=True)
                column.caption(explain_text[name].format(n=round(scores[name] * 100)))
            with st.expander("Show correct and wrong predictions"):
                st.table(scores["matrix"])
                st.caption("A patient who is 'Actually disease' but 'Predicted healthy' is a "
                           "missed case. This is the most dangerous error, so sensitivity "
                           "matters most here.")

        other = test_on_other_hospital(models["basic"][0])
        if other:
            count, scores = other
            st.subheader("Does it work in another hospital?")
            st.write(f"We tried the initial model on **{count} patients from Hungary**. "
                     "The model never saw these patients and they come from a different "
                     "hospital. The results stay close, so the model is not only memorising "
                     "Cleveland.")
            for column, name in zip(st.columns(3), ["Accuracy", "Sensitivity", "ROC AUC"]):
                column.metric(name, f"{scores[name]:.2f}", border=True)

        st.subheader("Limits")
        st.markdown(
            "- The data is small and from the 1980s.\n"
            "- These patients were already being examined for heart problems, so the "
            "percentage does not apply directly to the general public. That is why the "
            "patient screen gives advice and no percentage.\n"
            "- Smoking, weight, family history and exercise are not in the dataset. They "
            "appear in *Conditions to check* but do not change the percentage.\n"
            "- It is a support tool. It does not diagnose.")
