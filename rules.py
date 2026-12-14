"""Simple if-then rules. Each finding is (condition, reason, advice)."""


def bmi(p):
    return p["weight"] / (p["height"] / 100) ** 2


def check_conditions(p, risk):
    found = []

    def add(condition, reason, advice):
        found.append((condition, reason, advice))

    if risk >= 0.5:
        add("Coronary artery disease", f"The model estimates a {risk:.0%} probability.",
            "Consider cardiology referral and further tests.")
    if p["trestbps"] >= 140:
        add("Possible hypertension",
            f"Resting systolic blood pressure is {p['trestbps']} mmHg (140 or more).",
            "Repeat the measurement; review salt intake and activity.")
    if p["chol"] >= 240:
        add("High cholesterol", f"Total cholesterol is {p['chol']} mg/dL (240 or more).",
            "Order a full lipid panel; advise on diet and exercise.")
    elif p["chol"] >= 200:
        add("Borderline cholesterol", f"Total cholesterol is {p['chol']} mg/dL (200-239).",
            "Advise on diet and re-check later.")
    if p["fbs"]:
        add("Possible diabetes or prediabetes", "Fasting blood sugar is above 120 mg/dL.",
            "Confirm with fasting glucose or HbA1c.")
    if p["exang"] or p["cp"] == 1:
        add("Possible angina", "Typical or exercise-related chest pain was reported.",
            "Evaluate the chest pain soon.")
    if p["thalach"] < 0.85 * (220 - p["age"]):
        add("Low maximum heart rate",
            f"{p['thalach']} bpm is under 85% of the age-predicted maximum.",
            "Interpret together with medicines and fitness.")

    # only when test results were entered
    if p["level"] == "detailed":
        if p["oldpeak"] >= 1:
            add("Possible ischaemia in the exercise test",
                f"ST depression is {p['oldpeak']:.1f} mm (1 mm or more).",
                "Review the exercise ECG.")
        if p["restecg"] == 2:
            add("Possible left ventricular hypertrophy", "Seen on the resting ECG.",
                "Consider echocardiography.")
        if p["restecg"] == 1:
            add("ST-T abnormality", "Seen on the resting ECG.", "Compare with earlier ECGs.")
        if p["ca"] >= 1:
            add("Vessel findings on fluoroscopy", f"{p['ca']} major vessel(s) coloured.",
                "Consider coronary imaging.")
        if p["thal"] == 7:
            add("Reversible perfusion defect", "Reported by the thallium test.",
                "This can indicate reduced blood flow; consider further evaluation.")

    # lifestyle: not used by the model
    if p["smoker"]:
        add("Smoking", "A major risk factor for heart disease.", "Offer help to stop smoking.")
    if bmi(p) >= 30:
        add("Obesity", f"Body mass index is {bmi(p):.1f} (30 or more).",
            "Plan weight management.")
    elif bmi(p) >= 25:
        add("Overweight", f"Body mass index is {bmi(p):.1f} (25-29.9).",
            "Advise on diet and activity.")
    if p["family"]:
        add("Family history", "A close relative had early heart disease.",
            "Follow risk factors more closely.")
    if not p["active"]:
        add("Low physical activity", "Less than 150 minutes of exercise per week.",
            "Suggest regular moderate exercise, if safe for the patient.")
    return found
