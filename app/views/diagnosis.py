import plotly.graph_objects as go
import streamlit as st

from common import (AXIS, BLUE, DETAIL_YEARS, INK_MUTED, ORANGE, prefecture_year,
                    selected_year, show, style)

year = selected_year()
st.title("Diagnosis: is the gap about industries, or performance?")

if year not in DETAIL_YEARS:
    st.info(f"No diagnosis exists for {year}: the 2021 Economic Census has no prefecture x "
            "industry detail. Pick another year in the sidebar.")
    st.stop()

df = prefecture_year(year)
pref = st.session_state.get("focus_prefecture", "Aichi")

fig = go.Figure()
others = df[df.name_en != pref]
me = df[df.name_en == pref]
size = lambda s: 8 + 40 * (s / df.employment.max()) ** 0.5  # noqa: E731  diameter ~ sqrt, so area tracks employment
for part, color, opacity in [(others, BLUE, 0.65), (me, ORANGE, 1.0)]:
    fig.add_scatter(
        x=part.mix_effect, y=part.performance_effect, mode="markers+text" if part is me else "markers",
        text=part.name_en if part is me else None, textposition="top center",
        marker=dict(size=size(part.employment), color=color, opacity=opacity,
                    line=dict(color="white", width=1)),
        customdata=part[["name_en", "diagnosis", "va_per_worker"]],
        hovertemplate="<b>%{customdata[0]}</b><br>mix %{x:+.2f}, performance %{y:+.2f}"
                      "<br>VA per worker %{customdata[2]:.2f}<br>%{customdata[1]}<extra></extra>")
fig.add_hline(y=0, line_color=AXIS, line_width=1)
fig.add_vline(x=0, line_color=AXIS, line_width=1)
lim_x = df.mix_effect.abs().max() * 1.15
lim_y = df.performance_effect.abs().max() * 1.15
for x, y, label, xa, ya in [
        (lim_x, lim_y, "Strong mix, strong performance", "right", "top"),
        (-lim_x, lim_y, "Weak mix, strong performance", "left", "top"),
        (lim_x, -lim_y, "Strong mix, weak performance", "right", "bottom"),
        (-lim_x, -lim_y, "Weak mix, weak performance", "left", "bottom")]:
    fig.add_annotation(x=x, y=y, text=label, showarrow=False, xanchor=xa, yanchor=ya,
                       font=dict(color=INK_MUTED, size=11))
fig.update_xaxes(title="Industry mix effect (which industries it hosts)",
                 range=[-lim_x, lim_x], zeroline=False)
fig.update_yaxes(title="Performance (its industries against the same ones nationally)",
                 range=[-lim_y, lim_y], zeroline=False)
fig.update_layout(title=f"All 47 prefectures, {year}. Bubble area = manufacturing employment")
show(style(fig, height=620), key="diagnosis_scatter")

st.caption(f"Highlighted: **{pref}** (change it on the Prefecture benchmark page). "
           "Both axes in million yen per worker, relative to the national benchmark.")

counts = df.diagnosis.value_counts()
look = {
    "Strong mix, strong performance": "Protect what works",
    "Weak mix, strong performance": "The industry base, not the firms",
    "Strong mix, weak performance": "Performance inside the industries held",
    "Weak mix, weak performance": "Both",
}
st.dataframe(
    [{"Diagnosis": k, "Prefectures": int(counts.get(k, 0)), "Where to look first": v,
      "Examples": ", ".join(df[df.diagnosis == k].nlargest(3, "employment").name_en)}
     for k, v in look.items()],
    hide_index=True)

st.warning(
    "Prefectures near a line can switch group easily, and the groups depend on how the "
    "overlap between mix and performance is counted. Performance also reflects product mix, "
    "plant size and equipment age, not only efficiency.", icon=":material/info:")
