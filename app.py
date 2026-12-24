import os
from datetime import date

import streamlit as st

from core import ai_report, analyse, basic_report, load

st.title("AI Sprint Status Reporter")
file = st.file_uploader("Upload a Jira CSV export (or use the sample)", type="csv")
today = st.date_input("Report date", date.today())
key = st.text_input("Groq API key (optional)", os.getenv("GROQ_API_KEY", ""),
                    type="password")

try:
    data = load(file or "sample_tasks.csv")
except ValueError as e:
    st.error(str(e))
    st.stop()

m = analyse(data, today)
a, b, c = st.columns(3)
a.metric("Points done", f"{m['percent_done']}%")
b.metric("Tasks done", f"{m['tasks_done']}/{m['tasks']}")
c.metric("At risk", len(m["risks"]))

st.subheader("Open points by person")
st.bar_chart(m["open_points_by_person"])
st.subheader("Risks")
st.dataframe(m["risks"])

if st.button("Generate report"):
    if key:
        try:
            report = ai_report(m, key)
        except Exception as e:
            st.warning(f"AI call failed ({e}). Showing the basic report.")
            report = basic_report(m)
    else:
        report = basic_report(m)
    st.markdown(report)
    st.download_button("Download report", report, "sprint_report.md")
