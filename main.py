"""Heart Disease Risk - a small Clinical Decision Support System (INF410 project).

Run with:  python -m streamlit run main.py

main.py     choose who is using it
patient.py  simple questions for patients (if-then rules)
doctor.py   detailed screen for doctors (machine learning)
model.py    data and model      rules.py  findings      report.py  report      ui.py  look
"""
import streamlit as st

import doctor
import patient
import ui

st.set_page_config(page_title="Heart Disease Risk", page_icon="❤️", layout="wide")
ui.header()

# keep the doctor's form values when switching between the two screens
# (Streamlit forgets the answers of a screen that is not shown, so they are kept here)
for key in list(st.session_state):
    if key in doctor.START or str(key).startswith("p_"):
        st.session_state[key] = st.session_state[key]

who = st.segmented_control("Who is using the app?", ["For patients", "For doctors"],
                           default="For patients", required=True, width="stretch")
if who == "For doctors":
    doctor.show()
else:
    patient.show()
