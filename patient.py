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
    if a.get("family_unsure"):
        tips.append("Ask your family whether heart disease runs in the family.")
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


URGENT = ["Chest pain or pressure at rest, or lasting more than a few minutes",
          "Pain spreading to the arm, jaw or back, with sweating or nausea",
          "Severe shortness of breath, or you have just fainted"]
RECENT = {"pain_effort": "Chest pain when walking fast or climbing",
          "breath": "Short of breath in light activity",
          "faint": "Fainted or nearly fainted",
          "palpitations": "Irregular or very fast heartbeat",
          "swelling": "Swollen ankles or legs"}


def choice(label, options, key, default, help=None):
    """One tap on a button chooses the answer."""
    return st.segmented_control(label, options, default=default, required=True,
                                key=key, help=help)


def show():
    left, right = st.columns([3, 2], gap="large")

    with left:
        card = st.container(border=True, key="card_1")
        with card:
            st.subheader("1. Right now")
            urgent = st.pills("Are you having any of these right now? (tap all that apply)",
                              URGENT, selection_mode="multi", key="p_urgent") or []

        card = st.container(border=True, key="card_2")
        with card:
            st.subheader("2. In the last few weeks")
            recent = st.pills("Have you noticed any of these? (tap all that apply)",
                              list(RECENT.values()), selection_mode="multi", key="p_recent") or []

        card = st.container(border=True, key="card_3")
        with card:
            st.subheader("3. About you")
            a, b = st.columns(2)
            with a:
                age = st.slider("Your age", 18, 100, 40, key="p_age")
                height = st.slider("Your height (cm)", 120, 220, 170, key="p_height")
            with b:
                sex = choice("Your sex", ["Female", "Male"], "p_sex", "Female")
                weight = st.slider("Your weight (kg)", 35, 200, 70, key="p_weight")

        card = st.container(border=True, key="card_4")
        with card:
            st.subheader("4. Your health")
            pressure = choice("Your blood pressure", [UNSURE, "Normal", "High"], "p_pressure",
                              UNSURE, help="High means 140/90 or more.")
            cholesterol = choice("Your cholesterol", [UNSURE, "Normal", "High"], "p_chol", UNSURE,
                                 help="Total cholesterol: under 200 mg/dL is desirable, 200-239 is "
                                      "borderline, 240 mg/dL or more is high. Choose High if a "
                                      "doctor told you that your cholesterol is high.")
            diabetes = choice("Do you have diabetes?", [UNSURE, "No", "Yes"], "p_diabetes", UNSURE,
                              help="Choose Yes if a doctor told you that you have diabetes or "
                                   "high blood sugar.")
            family = choice("Does heart disease run in your family?", [UNSURE, "No", "Yes"],
                            "p_family", UNSURE,
                            help="Yes if a parent, brother or sister had a heart attack or heart "
                                 "disease at a young age (a man before 55, a woman before 65), or "
                                 "if an inherited heart condition runs in your family, such as "
                                 "very high cholesterol from birth.")

        card = st.container(border=True, key="card_5")
        with card:
            st.subheader("5. Your habits")
            a, c = st.columns(2)
            with a:
                smoker = choice("Do you smoke?", ["No", "Yes"], "p_smoker", "No")
            with c:
                active = choice("Exercise about 150 minutes a week?", ["No", "Yes"],
                                "p_active", "Yes")

    answers = {key: text in recent for key, text in RECENT.items()}
    answers.update(age=age, sex=sex, height=height, weight=weight, pressure=pressure,
                   cholesterol=cholesterol, diabetes=diabetes, smoker=smoker == "Yes",
                   family=family == "Yes", family_unsure=family == UNSURE, active=active == "Yes")
    level, symptoms, factors, tips = assess(answers)
    if urgent:
        level = "urgent"          # an urgent sign is never answered with a calm result

    with right:
        st.html('<span class="result-anchor"></span>')
        right = st.container(border=True, key="card_result")
    with right:
        st.subheader("Your result")
        if level == "urgent":
            ui.result_box("red", "Please get medical help quickly",
                          "You tapped a warning sign that can be related to the heart. Stop "
                          "what you are doing, sit down and rest, and tell someone near you. "
                          "Go to a doctor or an emergency department today. If the pain is "
                          "severe, gets worse or does not pass within a few minutes, "
                          "call 112.")
        elif level == "soon":
            ui.result_box("red", "See a doctor soon",
                          "You reported symptoms that should be examined: "
                          + "; ".join(symptoms).lower() + ".")
        elif level == "checkup":
            if len(factors) >= 2:
                why = f"you have {len(factors)} risk factors"
            else:
                why = ("your age is 40 or more and your blood pressure, cholesterol or "
                       "blood sugar is not known yet")
            ui.result_box("amber", "Book a check-up",
                          f"No warning symptoms, but a check-up is a good idea because {why}.")
        else:
            ui.result_box("green", "No urgent warning signs",
                          "Keep your healthy habits. If you feel unwell, see a doctor.")

        st.markdown(f"**Risk factors: {len(factors)} of 8**")
        st.progress(len(factors) / 8)
        if factors:
            ui.chips(factors)
        st.caption(f"Body mass index: {weight / (height / 100) ** 2:.1f}")
        if tips:
            st.markdown("**What you can do**")
            st.markdown("\n".join(f"- {tip}" for tip in tips))
        st.caption("This is general information, not a diagnosis. "
                   "It cannot rule out heart disease.")
