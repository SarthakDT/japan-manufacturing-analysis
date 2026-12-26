"""
Japanese manufacturing: where does a prefecture's gap come from?

Streamlit front-end over the shared dashboard/data/ extract. Run from the repository root:

    streamlit run app/streamlit_app.py
"""

import streamlit as st

from common import DETAIL_YEARS, load

st.set_page_config(page_title="Prefecture manufacturing benchmark",
                   page_icon=":material/factory:", layout="wide")

years = load("dim_year")
all_years = years.reference_year.tolist()

with st.sidebar:
    st.selectbox(
        "Reference year", all_years, index=all_years.index(DETAIL_YEARS[-1]),
        key="year",
        help="2016-2019: Census of Manufacture. 2020: Economic Census, prefecture totals only. "
             "2021 onward: Economic Structure Survey, which also covers plants with 1-3 "
             "workers, so it is not directly comparable with earlier years.")
    st.caption("Value added per worker, million yen, nominal. "
               "Source: METI Census of Manufacture, Economic Census and Economic Structure "
               "Survey via e-Stat.")

pages = [
    st.Page("views/overview.py", title="Overview", icon=":material/leaderboard:", default=True),
    st.Page("views/benchmark.py", title="Prefecture benchmark", icon=":material/location_on:"),
    st.Page("views/diagnosis.py", title="Diagnosis", icon=":material/scatter_plot:"),
    st.Page("views/industry.py", title="Industry context", icon=":material/precision_manufacturing:"),
    st.Page("views/ageing.py", title="Automation and ageing", icon=":material/elderly:"),
    st.Page("views/notes.py", title="Notes", icon=":material/info:"),
]
st.navigation(pages).run()
