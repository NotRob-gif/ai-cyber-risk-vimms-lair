"""The dashboard. Start it from this folder with:

    streamlit run app.py
"""

import streamlit as st

from dashboard import views
from riskcase.report import CREDIT

st.set_page_config(page_title="Vimm's Lair cyber risk case study", page_icon=":material/shield:", layout="wide")

pages = {
    "Risk": [
        st.Page(views.overview, title="Overview", icon=":material/dashboard:", default=True),
        st.Page(views.incident, title="What happened", icon=":material/timeline:"),
        st.Page(views.register, title="Risk register", icon=":material/list_alt:"),
        st.Page(views.matrix, title="Risk matrix", icon=":material/grid_view:"),
        st.Page(views.controls, title="NIST controls", icon=":material/verified_user:"),
        st.Page(views.tracker, title="Fix tracker", icon=":material/checklist:"),
    ],
    "Detection": [
        st.Page(views.alerts, title="Alert review", icon=":material/notifications:"),
        st.Page(views.scores, title="Detector scores", icon=":material/leaderboard:"),
        st.Page(views.oversight, title="AI oversight", icon=":material/gavel:"),
    ],
    "Export": [st.Page(views.reports, title="Reports", icon=":material/download:")],
}
page = st.navigation(pages)
st.sidebar.caption(
    f"Independent educational case study. Not an audit of Vimm's Lair. Monitoring data and progress are simulated.  \n{CREDIT}"
)
page.run()
