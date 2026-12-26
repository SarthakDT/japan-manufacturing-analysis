import plotly.graph_objects as go
import streamlit as st

from common import AXIS, BLUE, ORANGE, load, show, style

st.title("Automation and ageing")
st.caption("Uses 2021-2024 investment and the 2020 population census. The year picker does not "
           "change this page.")

d = load("ageing")
japan, d = d[d.prefecture_code == "00"].iloc[0], d[d.prefecture_code != "00"]
pref = st.session_state.get("focus_prefecture", "Aichi")

st.subheader("Older factory workforces tend to go with less machinery investment")
fig = go.Figure()
for part, color in [(d[d.name != pref], BLUE), (d[d.name == pref], ORANGE)]:
    fig.add_scatter(
        x=part.older_share_2020, y=part.machinery_vs_industry, mode="markers",
        marker=dict(size=11, color=color, line=dict(color="white", width=1)),
        customdata=part.name,
        hovertemplate="<b>%{customdata}</b><br>aged 55+: %{x:.1%}"
                      "<br>machinery investment %{y:+.0%} vs industry level<extra></extra>")
fig.add_hline(y=0, line_color=AXIS, line_width=1)
fig.update_xaxes(title="Manufacturing workers aged 55 or over, 2020", tickformat=".0%")
fig.update_yaxes(title="Machinery investment per worker<br>vs same industries nationally",
                 tickformat="+.0%", zeroline=False)
show(style(fig, height=480), key="ageing_scatter")
st.caption(f"Highlighted: **{pref}** (change it on the Prefecture benchmark page). Plants with "
           "30+ employees. This is an association, not proof that ageing lowers investment. "
           "About half of it goes away once plant size is taken into account.")

st.subheader("Extra output per worker needed by 2030 to make up for fewer workers")
c1, c2 = st.columns(2)
c1.metric("Japan", f"{japan.rise_needed:+.1%}", border=True)
r = d[d.name == pref].iloc[0]
c2.metric(pref, f"{r.rise_needed:+.1%}", border=True)
ranked = d.sort_values("rise_needed")
fig = go.Figure(go.Bar(
    x=ranked.rise_needed, y=ranked.name, orientation="h",
    marker_color=[ORANGE if n == pref else BLUE for n in ranked.name],
    hovertemplate="<b>%{y}</b>: %{x:+.1%}<extra></extra>"))
fig.update_xaxes(title="Rise from 2020 needed to keep output unchanged", tickformat=".0%")
fig.update_yaxes(tickfont_size=10)
show(style(fig, height=900), key="ageing_need")
st.caption("Workers aged 30 and over are carried forward ten years at the national 2015-2020 "
           "rates. The number under 30 is held at its 2020 level, which is optimistic.")
