"""The screen for patients: simple questions and if-then rules (no percentage).

The machine learning model is not used here: it learned from hospital patients who
were already being examined, so its percentage would mislead the general public.
"""
import streamlit as st

import ui

UNSURE = "I don't know"


def assess(a):
    """Return (level, symptoms, risk factors, tips) from the answers."""
    symptoms, factors, tips = [], [], []
    if a["pain_effort"]:
        symptoms.append("Chest pain or pressure when you walk fast or climb stairs")
    if a["breath"]:
        symptoms.append("Shortness of breath during light activity")
    if a["faint"]:
        symptoms.append("Fainting or nearly fainting")
    if a["palpitations"]:
        symptoms.append("Irregular or very fast heartbeat")
    if a["swelling"]:
        symptoms.append("Swollen ankles or legs")

    def factor(name, tip):
        factors.append(name)
        tips.append(tip)

    if a["age"] >= (45 if a["sex"] == "Male" else 55):
        factor("Age", "Have your heart health checked regularly.")
    if a["pressure"] == "High":
        factor("High blood pressure", "Use less salt, measure your blood pressure often "
               "and take prescribed medicine regularly.")
    if a["cholesterol"] == "High":
        factor("High cholesterol", "Eat more vegetables and fibre, and less fried and fatty food.")
    if a["diabetes"] == "Yes":
        factor("Diabetes", "Keep your blood sugar under control with your doctor.")
    if a["smoker"]:
        factor("Smoking", "Stopping smoking is one of the best things you can do for your heart.")
    if a["family"]:
        factor("Family history", "Tell your doctor about heart disease in your family.")
    if a["weight"] / (a["height"] / 100) ** 2 >= 30:
        factor("Obesity", "Even a small weight loss helps your heart.")
    if not a["active"]:
        factor("Little exercise", "Start gently, for example with a daily walk. "
               "If you have symptoms, ask a doctor first.")

    unknown = [n for n in ("pressure", "cholesterol", "diabetes") if a[n] == UNSURE]
    if unknown:
        names = {"pressure": "blood pressure", "cholesterol": "cholesterol",
                 "diabetes": "blood sugar"}
        tips.append("Get these measured: " + ", ".join(names[n] for n in unknown) + ".")

    if symptoms:
        level = "soon"
    elif len(factors) >= 2 or (unknown and a["age"] >= 40):
        level = "checkup"
    else:
        level = "ok"
    return level, symptoms, factors, tips


def show():
    st.subheader("Are you having any of these right now?")
    urgent = [
        st.checkbox("Chest pain or pressure at rest, or lasting more than a few minutes"),
        st.checkbox("Pain spreading to the arm, jaw or back, with sweating or nausea"),
        st.checkbox("Severe shortness of breath, or you have just fainted"),
    ]
    if any(urgent):
        st.warning("**It is best to get checked now.** Stay calm, stop what you are doing "
                   "and sit down. These symptoms can be related to the heart, so call 112 "
                   "and they will guide you.")

    with st.form("patient_form"):
        st.subheader("In the last few weeks")
        a, b = st.columns(2)
        answers = {
            "pain_effort": a.checkbox("Chest pain or pressure when walking fast or climbing"),
            "breath": b.checkbox("Short of breath during light activity"),
            "faint": a.checkbox("Fainted or nearly fainted"),
            "palpitations": b.checkbox("Irregular or very fast heartbeat"),
            "swelling": a.checkbox("Swollen ankles or legs"),
        }
        st.subheader("About you")
        a, b = st.columns(2)
        answers["age"] = a.number_input("Your age", 18, 100, 40)
        answers["sex"] = b.selectbox("Your sex", ["Female", "Male"])
        answers["height"] = a.number_input("Your height (cm)", 120, 220, 170)
        answers["weight"] = b.number_input("Your weight (kg)", 35, 200, 70)
        answers["pressure"] = a.selectbox("Your blood pressure", [UNSURE, "Normal", "High"],
                                          help="High means 140/90 or more.")
        answers["cholesterol"] = b.selectbox("Your cholesterol", [UNSURE, "Normal", "High"])
        answers["diabetes"] = a.selectbox("Do you have diabetes?", [UNSURE, "No", "Yes"])
        answers["smoker"] = b.radio("Do you smoke?", ["No", "Yes"], horizontal=True) == "Yes"
        answers["family"] = a.radio("Early heart disease in your close family?",
                                    ["No", "Yes"], horizontal=True) == "Yes"
        answers["active"] = b.radio("Do you exercise about 150 minutes a week?",
                                    ["No", "Yes"], index=1, horizontal=True) == "Yes"
        pressed = st.form_submit_button("See my result", type="primary", width="stretch")

    if pressed:
        st.session_state["patient_answers"] = answers
    answers = st.session_state.get("patient_answers")
    if not answers:
        return

    level, symptoms, factors, tips = assess(answers)
    st.subheader("Your result")
    if level == "soon":
        st.error("**See a doctor soon.** You reported symptoms that should be examined: "
                 + "; ".join(symptoms).lower() + ".")
    elif level == "checkup":
        st.warning("**Book a check-up.** You reported no warning symptoms, but a check-up "
                   "is a good idea for you.")
    else:
        st.success("**No urgent warning signs in your answers.** Keep your healthy habits. "
                   "If you feel unwell, see a doctor.")

    st.write(f"**Risk factors: {len(factors)} of 8**"
             + (f" ({', '.join(factors)})" if factors else ""))
    st.progress(len(factors) / 8)
    if tips:
        st.subheader("What you can do")
        st.markdown("\n".join(f"- {tip}" for tip in tips))
    st.caption("This is general information, not a diagnosis. It cannot rule out heart disease.")
