"""The Stars Have Aligned: where should a finance graduate live?

FINN 43203 capstone (Amy Hernandez). Run with:  streamlit run app.py
"""
import base64
import math
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
import streamlit.components.v1 as components

import scoring as S
from launch import landing_html, launch_html
from sound import INSTALLER

HERE = Path(__file__).parent
st.set_page_config(page_title="The Stars Have Aligned", page_icon="assets/sky.png", layout="wide")

# ---------------------------------------------------------------- theme
SKY = base64.b64encode((HERE / "assets" / "sky.png").read_bytes()).decode()
st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Press+Start+2P&display=swap');
[data-testid="stApp"] {{
  background: #150f38 url(data:image/png;base64,{SKY}) center bottom / cover fixed no-repeat;
  image-rendering: pixelated;
}}
[data-testid="stHeader"] {{ background: transparent; }}
[data-testid="stMain"] .block-container {{
  background: rgba(21,15,56,.88); border: 4px solid #6b3388; padding: 2rem 2.2rem;
  margin-top: 2.5rem; margin-bottom: 2rem; max-width: 1150px;
}}
[data-testid="stSidebar"] {{ background: rgba(21,15,56,.96); border-right: 4px solid #6b3388; }}
h1, h2, h3, .pixel {{ font-family: 'Press Start 2P', monospace !important; color: #fcc47a !important; line-height: 1.6 !important; }}
h1 {{ font-size: 1.5rem !important; }} h2 {{ font-size: 1.05rem !important; }} h3 {{ font-size: .85rem !important; }}
.stButton > button, .stDownloadButton > button {{
  font-family: 'Press Start 2P', monospace; font-size: .65rem; border-radius: 0;
  border: 3px solid #fcc47a; background: #2a2260; color: #f5e6c8; padding: .7rem 1rem;
}}
.stButton > button:hover {{ background: #ef7f73; color: #150f38; border-color: #fdd08a; }}
.turn-tag {{ font-family: 'Press Start 2P', monospace; color: #3fb8af; font-size: .7rem; letter-spacing: 1px; }}
.landing {{ border: 4px solid #fcc47a; background: #2a2260; padding: 1.2rem 1.4rem; margin: .5rem 0 1rem; }}
.badge {{ background: #6b3388; color: #fdd08a; padding: 2px 6px; font-size: .75rem; }}
</style>
""", unsafe_allow_html=True)

PLOT_BG = dict(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(42,34,96,.55)",
               font=dict(color="#f5e6c8", size=13), margin=dict(l=10, r=10, t=50, b=10))
FACTOR_COLORS = {"col": "#e0707c", "salary": "#fff2b0", "transit": "#5f7fd0", "fuel": "#ef7f73", "schools": "#3fb8af", "safety": "#fcc47a", "poverty": "#b17ab8",
                 "density": "#7fe0d0", "population": "#f6996c", "college": "#9fd8ff", "nature": "#7fbf4c"}


# ---------------------------------------------------------------- data
@st.cache_data
def load():
    # The table lives at the top of the repository (counties_factors.csv); data/ is the older location.
    path = HERE / "counties_factors.csv"
    if not path.exists():
        path = HERE / "data" / "counties_factors.csv"
    d = pd.read_csv(path, dtype={"fips": str})
    d["place"] = d["county"] + ", " + d["state"]
    return d


DF = load()

# ---------------------------------------------------------------- the turns
STATE_NAMES = {"AL": "Alabama", "AK": "Alaska", "AZ": "Arizona", "AR": "Arkansas", "CA": "California",
    "CO": "Colorado", "CT": "Connecticut", "DE": "Delaware", "DC": "District of Columbia", "FL": "Florida",
    "GA": "Georgia", "HI": "Hawaii", "ID": "Idaho", "IL": "Illinois", "IN": "Indiana", "IA": "Iowa",
    "KS": "Kansas", "KY": "Kentucky", "LA": "Louisiana", "ME": "Maine", "MD": "Maryland", "MA": "Massachusetts",
    "MI": "Michigan", "MN": "Minnesota", "MS": "Mississippi", "MO": "Missouri", "MT": "Montana", "NE": "Nebraska",
    "NV": "Nevada", "NH": "New Hampshire", "NJ": "New Jersey", "NM": "New Mexico", "NY": "New York",
    "NC": "North Carolina", "ND": "North Dakota", "OH": "Ohio", "OK": "Oklahoma", "OR": "Oregon",
    "PA": "Pennsylvania", "RI": "Rhode Island", "SC": "South Carolina", "SD": "South Dakota", "TN": "Tennessee",
    "TX": "Texas", "UT": "Utah", "VT": "Vermont", "VA": "Virginia", "WA": "Washington", "WV": "West Virginia",
    "WI": "Wisconsin", "WY": "Wyoming"}
NO_PREF = "No preference, search all states"
_counts = DF["state"].value_counts()
STATE_OPTIONS = [NO_PREF] + [f"{STATE_NAMES[s]} · {_counts[s]} {'county' if _counts[s] == 1 else 'counties'}"
                             for s in sorted(_counts.index, key=lambda s: STATE_NAMES[s])]
STATE_FROM_OPTION = {o: s for o, s in zip(STATE_OPTIONS[1:], sorted(_counts.index, key=lambda s: STATE_NAMES[s]))}

STATE_TURN = dict(key="state", title="Destination", q="Which state do you want to land in?",
                  note="Type a state's name to search, or choose no preference to search the whole country.")

TURNS = [
    dict(key="fuel", title="Rent and home price", q="How tight is your fuel budget?",
         note=None,
         thrust={"Every dollar counts": 3, "Careful but comfortable": 2, "A little flexible": 1, "Money's no object": 0}),
    dict(key="col", title="Cost of living", q="How much does the overall cost of living matter to you?",
         note=None),
    dict(key="salary", title="Entry-level finance salary",
         q="How much does a high starting salary for a new finance graduate matter? Would you give up some salary for your other priorities?",
         note=None,
         thrust={"Top salary is a must": 3, "Salary matters": 2, "I'd give up some salary": 1,
                 "I'd give up salary for my other priorities": 0}),
    dict(key="schools", title="Schools", q="How important are strong schools on this voyage?",
         note=None),
    dict(key="safety", title="Safety", q="Shields up: how much does a low homicide rate matter?",
         note=None),
    dict(key="poverty", title="Low poverty", q="How much do you want a lower-poverty landing zone?",
         note=None),
    dict(key="density", title="Landing zone", q="How populated do you want your landing zone?",
         note=None,
         pick=list(S.DENSITY_TARGET)),
    dict(key="population", title="Neighbors", q="How many neighbors within your landing area?",
         note=None,
         pick=list(S.POP_TARGET)),
    dict(key="transit", title="Getting around", q="How do you want to get around: public transit or driving?",
         note=None,
         pick=list(S.TRANSIT_TARGET)),
    dict(key="college", title="College distance", q="How close should you dock to a college or university?",
         note=None,
         pick=list(S.COLLEGE_TARGET)),
    dict(key="nature", title="Nature", q="Wilderness or city lights?",
         note=None,
         pick=list(S.NATURE_TARGET)),
]
STEPS = [STATE_TURN] + TURNS          # turn 1 is the state; the rest set the weights
N = len(STEPS)
DEFAULT_PICKS = {"density": "Suburbs", "population": "Medium crowd", "nature": "A bit of both", "college": "Nearby is nice",
                 "transit": "A mix of both"}

ss = st.session_state
ss.setdefault("step", 0)
ss.setdefault("astro", None)
ss.setdefault("ans", {})       # key -> thrust label
ss.setdefault("picks", dict(DEFAULT_PICKS))
for _k, _v in DEFAULT_PICKS.items():
    ss.picks.setdefault(_k, _v)
ss.setdefault("state", NO_PREF)


def thrust_points():
    pts = {}
    for t in TURNS:
        opts = t.get("thrust", S.THRUST)
        lab = ss.ans.get(t["key"])
        pts[t["key"]] = opts[lab] if lab is not None else 2   # unanswered turns cruise (2)
    return pts


def voyage_done():
    return ss.step > N


def chosen_state():
    return STATE_FROM_OPTION.get(ss.state)          # None = no preference


def results():
    """Fit scores for every county, then (if a state was chosen) only that state's counties, re-ranked."""
    pts = thrust_points()
    if sum(pts.values()) == 0:
        return None, pts
    res = S.fit_scores(DF, pts, ss.picks)
    st_ = chosen_state()
    if st_:
        res = res[res["state"] == st_].reset_index(drop=True)
        res["rank"] = np.arange(1, len(res) + 1)
    return res, pts


def scope_text():
    st_ = chosen_state()
    return f"in {STATE_NAMES[st_]}" if st_ else "across the US"


# ---------------------------------------------------------------- formatting
def na(v, f):
    return "N/A" if v is None or (isinstance(v, float) and math.isnan(v)) else f(v)


def school_rating(score_pct):
    return na(score_pct, lambda p: f"{max(1, math.ceil(p / 10))}/10")


def display_table(r):
    rating = S.higher_better(DF.set_index("fips")["school_score"])
    return pd.DataFrame({
        "Rank": r["rank"],
        "County": r["place"],
        "Fit score (0-100)": r["fit"].round(1),
        "Rent ($/month)": r["rent"].map(lambda v: na(v, lambda x: f"${x:,.0f}")),
        "Home price ($)": r["home_value"].map(lambda v: na(v, lambda x: f"${x:,.0f}")),
        "Cost of living (US=100)": r["cost_of_living"].map(lambda v: na(v, lambda x: f"{x:.0f}")),
        "Entry-level finance salary ($/yr)": r["entry_salary"].map(lambda v: na(v, lambda x: f"${x:,.0f}")),
        "School rating (1-10)": r["fips"].map(rating).map(school_rating),
        "Homicides (per 100k)": r["homicide_rate"].map(lambda v: na(v, lambda x: f"{x:.1f}")),
        "Poverty (%)": r["poverty_rate"].map(lambda v: na(v, lambda x: f"{x:.1f}%")),
        "Density (people/sq mi)": r["density"].map(lambda v: na(v, lambda x: f"{x:,.0f}")),
        "Population": r["population"].map(lambda v: na(v, lambda x: f"{x:,.0f}")),
        "Drive alone to work (%)": r["drive_alone"].map(lambda v: na(v, lambda x: f"{x:.0f}%")),
        "Nearest college (mi)": r["college_miles"].map(lambda v: na(v, lambda x: f"{x:.1f}")),
        "Nearest nature (mi)": r["nature_miles"].map(lambda v: na(v, lambda x: f"{x:.1f}")),
        "Data": np.where(r["partial"], "partial data", "complete"),
    })


# ---------------------------------------------------------------- sidebar: navigation panel
def sidebar():
    with st.sidebar:
        st.markdown("<div class='pixel' style='font-size:.8rem'>NAVIGATION PANEL</div>", unsafe_allow_html=True)
        if ss.astro:
            st.caption(f"Pilot: Captain {ss.astro.title()}")
        st.caption(f"Destination: {STATE_NAMES[chosen_state()] if chosen_state() else 'anywhere in the US'}")
        st.markdown("**Voyage theme**: original chiptune. It starts on your first click and loops; "
                    "use the MUSIC button in the corner to turn it off.")
        components.html(INSTALLER, height=0)
        st.markdown("**Weight each factor gets**")
        pts = thrust_points()
        w = S.weights_from_thrust(pts)
        for t in TURNS:
            k = t["key"]
            answered = k in ss.ans
            lab = f"{t['title']}: {w[k]:.0f}%" + ("" if answered else " (default)")
            st.progress(min(1.0, w[k] / 100), text=lab)
        st.caption("Weight = a factor's points divided by the total points, in percent. "
                   "Very important = 3, Somewhat important = 2, A little important = 1, Not important = 0. "
                   "Questions you haven't answered yet count as Somewhat important (2).")
        if st.button("Restart voyage"):
            for k in ["step", "astro", "ans", "picks"]:
                ss.pop(k, None)
            st.rerun()


# ---------------------------------------------------------------- page: voyage
def page_voyage():
    if ss.step == 0:
        st.title("The stars have aligned")
        st.markdown("Where should a finance graduate live? Pick your astronaut, launch, and steer "
                    "through **12 turns**. Pick a state (or not), and your answers become the weights that rank **795 US counties**.")
        components.html(
            "<div style='width:min(100%,calc(100vh*170/110));margin:auto'>" + launch_html(ss.astro) + "</div>",
            height=480)
        if not ss.astro:
            c1, c2 = st.columns(2)
            if c1.button("Choose Captain Nova", use_container_width=True):
                ss.astro = "nova"; st.rerun()
            if c2.button("Choose Captain Luna", use_container_width=True):
                ss.astro = "luna"; st.rerun()
        else:
            st.success(f"Captain {ss.astro.title()} is on board. Liftoff in progress!")
            if st.button("Begin the voyage", type="primary"):
                ss.step = 1; st.rerun()
        return

    if 1 <= ss.step <= N:
        t = STEPS[ss.step - 1]
        st.markdown(f"<div class='turn-tag'>TURN {ss.step} OF {N}</div>", unsafe_allow_html=True)
        st.progress(ss.step / N)
        st.header(t["q"])
        if t["note"]:
            st.caption(t["note"])
        if t["key"] == "state":
            ss.state = st.selectbox("Destination state", STATE_OPTIONS, index=STATE_OPTIONS.index(ss.state),
                                    key="state_box", placeholder="Type a state...")
            if chosen_state() and _counts[chosen_state()] < 5:
                st.warning(f"Heads up: the course table has only {_counts[chosen_state()]} "
                           f"{'county' if _counts[chosen_state()] == 1 else 'counties'} in {STATE_NAMES[chosen_state()]}, "
                           "so the ranking will be short.")
            c1, _, c2 = st.columns([1, 2, 1])
            if c1.button("Back"):
                ss.step -= 1; st.rerun()
            if c2.button("Next turn", type="primary"):
                ss.step += 1; st.rerun()
            return
        if "pick" in t:
            cur = ss.picks.get(t["key"], DEFAULT_PICKS[t["key"]])
            ss.picks[t["key"]] = st.radio("Your heading", t["pick"], index=t["pick"].index(cur),
                                          horizontal=True, key=f"pick_{t['key']}")
            q2 = "How much does this matter?"
        else:
            q2 = "How important is this to you?"
        optmap = t.get("thrust", S.THRUST)
        opts = list(optmap)
        default = next((o for o in opts if optmap[o] == 2), opts[0])   # start every turn at 2 points
        cur = ss.ans.get(t["key"], default)
        ss.ans[t["key"]] = st.radio(q2, opts, index=opts.index(cur), horizontal=True, key=f"thr_{t['key']}")
        c1, _, c2 = st.columns([1, 2, 1])
        if c1.button("Back"):
            ss.step -= 1; st.rerun()
        if c2.button("Land" if ss.step == N else "Next turn", type="primary"):
            ss.step += 1; st.rerun()
        return

    # landed
    res, pts = results()
    if res is None:
        st.error("Every factor is set to Not important, so nothing can be ranked. Restart and mark at least one factor as important.")
        return
    top = res.iloc[0]
    st.title("The stars have aligned")
    components.html(
        "<div style='width:min(100%,calc(100vh*170/110));margin:auto'>"
        + landing_html(ss.astro, top["county"], STATE_NAMES.get(top["state"], top["state"])) + "</div>",
        height=480)
    st.markdown(
        f"<div class='landing'><div class='pixel' style='font-size:.8rem'>Captain {(ss.astro or 'nova').title()} landed in</div>"
        f"<div class='pixel' style='font-size:1.3rem;margin:.6rem 0'>{top['place']}</div>"
        f"Fit score <b>{top['fit']:.1f}</b> out of 100 · best match {scope_text()}"
        + (" <span class='badge'>partial data</span>" if top["partial"] else "") + "</div>",
        unsafe_allow_html=True)
    m = st.columns(5)
    m[0].metric("Rent ($/month)", na(top["rent"], lambda x: f"${x:,.0f}"))
    m[1].metric("Home price", na(top["home_value"], lambda x: f"${x:,.0f}"))
    m[2].metric("Entry-level finance salary", na(top["entry_salary"], lambda x: f"${x:,.0f}"))
    m[3].metric("Cost of living", na(top["cost_of_living"], lambda x: f"{x:.0f} (US=100)"))
    m[4].metric("Poverty rate", na(top["poverty_rate"], lambda x: f"{x:.1f}%"))

    st.subheader("Your weights")
    w = S.weights_from_thrust(pts)
    wt = pd.DataFrame({"Factor": [t["title"] for t in TURNS],
                       "Your answer": [ss.ans.get(t["key"], "Somewhat important, default") +
                                       (f" · {ss.picks[t['key']]}" if "pick" in t else "") for t in TURNS],
                       "Points": [pts[t["key"]] for t in TURNS],
                       "Weight (%)": [round(w[t["key"]], 1) for t in TURNS]})
    st.dataframe(wt, hide_index=True, use_container_width=True)

    st.subheader(f"Top landing zones {scope_text()}")
    st.dataframe(display_table(res.head(20)), hide_index=True, use_container_width=True,
                 column_config={"Fit score (0-100)": st.column_config.ProgressColumn(
                     "Fit score (0-100)", min_value=0, max_value=100, format="%.1f")})
    st.caption("N/A = the source published no value for that county. Counties marked partial data are scored "
               "on the factors they have (see How this works).")
    st.plotly_chart(contribution_chart(res.head(10), pts), use_container_width=True)

    st.subheader("Finance graduate salaries across the map")
    st.plotly_chart(salary_map(res.head(10)), use_container_width=True)
    c1, c2, c3 = st.columns(3)
    c1.metric(f"Starting salary in {top['salary_area']}", f"${top['entry_salary']:,.0f}")
    c2.metric("After cost of living", f"${top['entry_salary'] / (top['cost_of_living'] / 100):,.0f}",
              help="Salary divided by the state's cost-of-living index / 100: what the paycheck is worth in an average-priced US place.")
    c3.metric("US middle county", f"${DF['entry_salary'].median():,.0f}")
    st.caption("Entry-level finance salary = the 25th-percentile annual pay of financial and investment analysts "
               "(BLS Occupational Employment and Wage Statistics, May 2025): a quarter of analysts earn less, which is "
               "where new graduates usually start. Metro-area value where BLS publishes one, otherwise the statewide value.")
    st.info("Next: compare two counties side by side, or open the star charts, from the menu.")


def salary_map(top10):
    """Choropleth of statewide entry-level finance salary, with the visitor's top 10 counties as stars."""
    sal = (DF.groupby("state")[["entry_salary_state", "cost_of_living"]].first().reset_index()
             .rename(columns={"entry_salary_state": "salary"})
             .assign(real=lambda x: x["salary"] / (x["cost_of_living"] / 100)))
    sal["name"] = sal["state"].map(STATE_NAMES)
    fig = go.Figure(go.Choropleth(
        locations=sal["state"], locationmode="USA-states", z=sal["salary"],
        colorscale=[[0, "#3b2c7c"], [.5, "#bb4f8b"], [1, "#fdd08a"]],
        marker_line_color="#150f38", marker_line_width=.8,
        colorbar=dict(title="Entry-level<br>finance salary<br>($ per year)", tickprefix="$", tickformat=",.0f"),
        customdata=sal[["name", "cost_of_living", "real"]].values,
        hovertemplate="<b>%{customdata[0]}</b><br>Statewide entry-level finance salary: $%{z:,.0f}<br>"
                      "Cost of living: %{customdata[1]:.0f} (US = 100)<br>"
                      "Salary after cost of living: $%{customdata[2]:,.0f}<extra></extra>",
        name="Salary"))
    fig.add_trace(go.Scattergeo(
        lon=top10["pop_lon"], lat=top10["pop_lat"], mode="markers+text",
        text=top10["rank"].astype(str), textposition="top center", textfont=dict(color="#fff2b0", size=11),
        marker=dict(size=14, symbol="star", color="#fff2b0", line=dict(color="#150f38", width=1)),
        hovertext=top10["rank"].astype(str) + ". " + top10["place"] + "<br>Entry-level finance salary: $"
                  + top10["entry_salary"].map("{:,.0f}".format) + "<br>(" + top10["salary_area"] + ")",
        hoverinfo="text", name="Your top 10 landing zones"))
    fig.update_geos(scope="usa", bgcolor="rgba(0,0,0,0)", lakecolor="#1d1548", showlakes=True)
    fig.update_layout(**PLOT_BG, height=520,
                      title="Entry-level finance salary by state (stars = your top 10 landing zones)",
                      legend=dict(orientation="h", y=-0.05))
    return fig


def contribution_chart(r, pts):
    """Stacked bars: how many fit-score points each factor contributed."""
    w = S.weights_from_thrust(pts)
    used = [k for k in w if w[k] > 0]
    rows = []
    for _, row in r.iterrows():
        present = [k for k in used if not pd.isna(row[f"score_{k}"])]
        wsum = sum(w[k] for k in present)
        for k in present:
            rows.append({"County": row["place"], "Factor": S.FACTORS[k]["label"], "key": k,
                         "Points": w[k] * row[f"score_{k}"] / wsum})
    cd = pd.DataFrame(rows)
    fig = px.bar(cd, y="County", x="Points", color="Factor", orientation="h",
                 color_discrete_map={S.FACTORS[k]["label"]: FACTOR_COLORS[k] for k in S.FACTORS},
                 category_orders={"County": list(r["place"])},
                 title="Top 10: where each county's fit score comes from")
    fig.update_layout(**PLOT_BG, height=460, legend_title_text="Factor",
                      xaxis_title="Fit score points contributed (out of 100)", yaxis_title="")
    return fig


# ---------------------------------------------------------------- page: compare
def page_compare():
    st.title("Compare two counties")
    res, pts = results()
    if res is None:
        st.error("Every factor is set to Not important. Restart the voyage and mark at least one factor as important.")
        return
    if not voyage_done():
        st.info("You haven't finished the voyage, so unanswered questions count as Somewhat important.")
    if len(res) < 2:
        st.info(f"Your destination state has only one county in the table, so you can compare it with any county in the US. "
                "Ranks below are national.")
        res = S.fit_scores(DF, pts, ss.picks)
    elif chosen_state():
        st.caption(f"Showing counties {scope_text()} (your destination). Ranks are within the state.")
    places = list(res["place"])
    c1, c2 = st.columns(2)
    a = c1.selectbox("First county", places, index=0)
    b = c2.selectbox("Second county", places, index=1)
    ra, rb = res[res.place == a].iloc[0], res[res.place == b].iloc[0]
    w = S.weights_from_thrust(pts)
    rows = [
        ("Fit score (0-100)", f"{ra['fit']:.1f}", f"{rb['fit']:.1f}", "100%"),
        ("Rank", f"{ra['rank']}", f"{rb['rank']}", ""),
        ("Rent ($/month)", na(ra.rent, lambda x: f"${x:,.0f}"), na(rb.rent, lambda x: f"${x:,.0f}"), f"{w['fuel']:.0f}%, rent and home price"),
        ("Home price ($)", na(ra.home_value, lambda x: f"${x:,.0f}"), na(rb.home_value, lambda x: f"${x:,.0f}"), "included above"),
        ("Cost of living index (US average = 100)", na(ra.cost_of_living, lambda x: f"{x:.0f}"), na(rb.cost_of_living, lambda x: f"{x:.0f}"), f"{w['col']:.0f}%"),
        ("Entry-level finance salary ($ per year)", na(ra.entry_salary, lambda x: f"${x:,.0f}"), na(rb.entry_salary, lambda x: f"${x:,.0f}"), f"{w['salary']:.0f}%"),
        ("School score (grade level, 3rd grade)", na(ra.school_score, lambda x: f"{x:.2f}"), na(rb.school_score, lambda x: f"{x:.2f}"), f"{w['schools']:.0f}%"),
        ("Homicides (per 100,000)", na(ra.homicide_rate, lambda x: f"{x:.1f}"), na(rb.homicide_rate, lambda x: f"{x:.1f}"), f"{w['safety']:.0f}%"),
        ("Poverty rate (%)", na(ra.poverty_rate, lambda x: f"{x:.1f}%"), na(rb.poverty_rate, lambda x: f"{x:.1f}%"), f"{w['poverty']:.0f}%"),
        ("Density (people per sq mi)", na(ra.density, lambda x: f"{x:,.0f}"), na(rb.density, lambda x: f"{x:,.0f}"), f"{w['density']:.0f}%"),
        ("Population (2024)", na(ra.population, lambda x: f"{x:,.0f}"), na(rb.population, lambda x: f"{x:,.0f}"), f"{w['population']:.0f}%"),
        ("Workers who drive alone to work (%)", na(ra.drive_alone, lambda x: f"{x:.0f}%"), na(rb.drive_alone, lambda x: f"{x:.0f}%"), f"{w['transit']:.0f}%"),
        ("Nearest college (miles)", na(ra.college_miles, lambda x: f"{x:.1f}"), na(rb.college_miles, lambda x: f"{x:.1f}"), f"{w['college']:.0f}%"),
        ("Nearest park/forest/refuge (miles)", na(ra.nature_miles, lambda x: f"{x:.1f}"), na(rb.nature_miles, lambda x: f"{x:.1f}"), f"{w['nature']:.0f}%"),
    ]
    st.dataframe(pd.DataFrame(rows, columns=["Factor", a, b, "Your weight"]), hide_index=True, use_container_width=True)
    st.caption(f"Nearest college: {a}: {ra.nearest_college or 'N/A'} · {b}: {rb.nearest_college or 'N/A'}  \n"
               f"Nearest nature: {a}: {ra.nature_name or 'N/A'} · {b}: {rb.nature_name or 'N/A'}")
    cd = pd.DataFrame([{"Factor": S.FACTORS[k]["label"], "County": p, "Score": rr[f"score_{k}"]}
                       for k in S.FACTORS for p, rr in [(a, ra), (b, rb)]])
    fig = px.bar(cd, x="Factor", y="Score", color="County", barmode="group",
                 color_discrete_sequence=["#ef7f73", "#3fb8af"],
                 title="Factor scores side by side (0-100, higher = better fit for you)")
    fig.update_layout(**PLOT_BG, height=420, yaxis_title="Factor score (0-100)", xaxis_title="", yaxis_range=[0, 100])
    st.plotly_chart(fig, use_container_width=True)
    st.caption("A missing bar means N/A: the source has no value for that county.")


# ---------------------------------------------------------------- page: star charts
def page_charts():
    st.title("Star charts")
    res, pts = results()
    if res is None:
        st.error("Every factor is set to Not important. Restart the voyage and mark at least one factor as important.")
        return
    if not voyage_done():
        st.info("You haven't finished the voyage, so unanswered questions count as Somewhat important.")
    top10 = res.head(10)
    fig = go.Figure()
    fig.add_trace(go.Scattergeo(lon=res["pop_lon"], lat=res["pop_lat"], text=res["place"] + "<br>Fit " + res["fit"].round(1).astype(str) + "<br>Entry-level finance salary $" + res["entry_salary"].map("{:,.0f}".format),
                                hoverinfo="text", mode="markers",
                                marker=dict(size=5, color=res["fit"], colorscale=[[0, "#3b2c7c"], [.5, "#bb4f8b"], [1, "#fdd08a"]],
                                            cmin=0, cmax=100, colorbar=dict(title="Fit score<br>(0-100)")), name="All counties"))
    fig.add_trace(go.Scattergeo(lon=top10["pop_lon"], lat=top10["pop_lat"], text=top10["rank"].astype(str) + ". " + top10["place"],
                                hoverinfo="text", mode="markers+text", textposition="top center",
                                textfont=dict(color="#fff2b0", size=11),
                                marker=dict(size=13, symbol="star", color="#fff2b0", line=dict(color="#150f38", width=1)),
                                name="Your top 10"))
    fig.update_geos(scope="usa", bgcolor="rgba(0,0,0,0)", landcolor="#2a2260", lakecolor="#1d1548",
                    subunitcolor="#6b3388", showlakes=True)
    fig.update_layout(**PLOT_BG, height=560, title="Star map: every county by fit score (stars = your top 10)",
                      legend=dict(orientation="h", y=-0.05))
    st.plotly_chart(fig, use_container_width=True)

    w = S.weights_from_thrust(pts)
    wd = pd.DataFrame({"Factor": [S.FACTORS[k]["label"] for k in w], "Weight": list(w.values()), "key": list(w)})
    fig2 = px.bar(wd, x="Weight", y="Factor", orientation="h", color="Factor",
                  color_discrete_map={S.FACTORS[k]["label"]: FACTOR_COLORS[k] for k in S.FACTORS},
                  title="Your weights")
    fig2.update_layout(**PLOT_BG, height=380, showlegend=False, xaxis_title="Weight (% of fit score)", yaxis_title="")
    st.plotly_chart(fig2, use_container_width=True)

    sc = res.dropna(subset=["rent"])
    fig3 = px.scatter(sc, x="rent", y="fit", hover_name="place", color="poverty_rate",
                      color_continuous_scale=["#fdd08a", "#bb4f8b", "#3b2c7c"],
                      labels={"rent": "Typical rent ($/month, Oct 2026)", "fit": "Fit score (0-100)",
                              "poverty_rate": "Poverty (%)"},
                      title="Rent vs. fit: is your best fit also affordable?")
    fig3.update_layout(**PLOT_BG, height=460)
    st.plotly_chart(fig3, use_container_width=True)
    st.caption("Each dot is one county. Counties with no Zillow rent value are not shown in this chart.")


# ---------------------------------------------------------------- page: how this works
def page_method():
    st.title("How this works")
    d = DF
    st.markdown(f"""
### The data
The site ranks the **{len(d)} counties** in the course county table (FINN 43203 fda-data repository),
joined by five-digit county FIPS code (kept as text, so 05007 keeps its zero) to the sources below.

| Factor (turn) | What it measures | Better when | Source | Date |
|---|---|---|---|---|
| Rent and home price | Typical monthly rent | Lower | Zillow Observed Rent Index (county) | October 2026 |
| Rent and home price | Typical home value | Lower | Zillow Home Value Index, via course county table | December 2025 |
| Cost of living | Cost-of-living index for the state (US average = 100) | Lower | Course county table; state values calibrated to BEA Regional Price Parities | Course data, 2026 |
| Entry-level finance salary | 25th-percentile annual pay of financial and investment analysts (SOC 13-2051) in the county's metro area, or statewide where no metro value exists | Higher | BLS Occupational Employment and Wage Statistics | May 2025 |
| Schools | Average 3rd-grade reading and math scores (grade levels) | Higher | Stanford Education Data Archive, via County Health Rankings 2025 | 2019 |
| Safety | Homicides per 100,000 residents | Lower | NCHS mortality files, via County Health Rankings 2025 | 2016-2022 |
| Low poverty | Share of all residents below the poverty line | Lower | Census SAIPE, via USDA Economic Research Service | 2023 |
| Landing zone | People per square mile | Closest to your pick | Census population estimates ÷ Census Gazetteer land area | 2024 / 2025 |
| Neighbors | Total county population | Closest to your pick | Census Bureau Vintage 2024 population estimates | July 2024 |
| Getting around | Share of workers who drive alone to work | Your pick: public transit, a mix, or driving | American Community Survey 5-year estimates, via County Health Rankings 2025 | 2019-2023 |
| College distance | Miles to the nearest college or university | Your pick: next door, nearby, or far away | NCES EDGE Postsecondary School Locations | School year 2025-26 |
| Nature | Miles to the nearest national park unit, national forest, or national wildlife refuge | Your pick (closer, middle, or farther) | NPS unit boundaries; USFS Forest Administrative Boundaries; USFWS National Realty Boundaries | 2025-2026 files |

Distances are measured from each county's **center of population** (Census Bureau, 2020), not its
geographic center, so they reflect where residents actually live.

### Your destination state
Turn 1 asks which state you want to land in. If you pick one, every county is still scored against all
795 counties (so a 90 means the same thing everywhere), and then only that state's counties are shown and
ranked 1, 2, 3... within the state. "No preference" ranks the whole country. The state choice is a filter,
not a weight. Some states have only a few counties in the course table (for example, Vermont has one).

### How your answers become weights
Turns 2-12 each give a factor **points**, from 0 to 3: Very important = 3, Somewhat important = 2, A little important = 1, Not important = 0
(the rent and salary questions use their own answer labels with the same 0-3 points; on the salary question, "I'd give up salary for my other priorities" = 0, so salary does not count at all). A factor's **weight** is its
points divided by the total points of all the factor turns, shown as a percent. The navigation panel and the
"Your weights" table show the exact weights used.

### How the fit score is computed
1. **Factor scores (0-100).** For each factor, counties are ranked against all counties that have a value.
   The best county scores 100 and the worst 0 (percentile rank).
   - *Lower is better* (rent, home price, cost of living, homicides, poverty): score = 100 − percentile.
   - *Higher is better* (entry-level finance salary, school scores): score = percentile.
   - *Closest to your pick* (landing zone, neighbors, getting around, college distance, nature): your pick sets a target percentile
     (density: big city 95, suburbs 70, small town 35, countryside 10; population: big 90, medium 50, small 10;
     car-free share (fewest people driving alone = 100): public transit 100, a mix 50, drive my own car 0;
     college closeness: right next door 100, nearby 60, far away 0; nature closeness: deep in nature 100, a bit of both 50, city lights 0). Score = 100 × (1 − distance from the
     target ÷ the largest possible distance).
   - *Rent and home price* is the average of the rent score and the home-price score.
2. **Fit score** = Σ (weight × factor score) ÷ Σ (weight), over the factors the county has a value for.
3. Counties are sorted by fit score. The school rating (1-10) in the tables is the school percentile divided by 10, rounded up.

### Caveats
- **N/A values.** No county is left out. When a source has no value, the table shows N/A and the county is scored
  on its other factors, marked *partial data*. Counts missing: school scores {d.school_score.isna().sum()},
  homicide rate {d.homicide_rate.isna().sum()}, rent {d.rent.isna().sum()}, drive-alone share {d.drive_alone.isna().sum()}, poverty {d.poverty_rate.isna().sum()},
  population and density {d.population.isna().sum()}.
- **Connecticut.** Its 8 counties have no 2024 population, land area or poverty value, because the Census Bureau replaced
  Connecticut's counties with planning regions in 2022.
- **Entry-level salary** is estimated as the 25th percentile of pay for all financial and investment analysts, since BLS does
  not publish pay by years of experience. {(d.entry_salary_level == "state").sum()} counties use the statewide value because
  BLS publishes no value for their metro area or they are outside a metro area. Counties are matched to metro areas with the
  Census Bureau's July 2023 metro area delineation file.
- **Cost of living is a state-level teaching value** from the course data (calibrated to BEA Regional Price Parities),
  so every county in a state shares the same cost-of-living number. It is not an official county statistic.
- **Getting around** uses the share of workers who drive alone as the measure: fewer solo drivers usually means
  more transit, walking, and carpooling. It does not measure bus or train service directly.
- **Crime** covers homicides only. The FBI's county-level violent crime rate was last published for 2014 and 2016, so it is not used.
- **Schools.** New York has no school scores in this source; scores are from 2019, before later test years.
  Counties with only a reading or only a math score use the one they have.
- **Small counties** often have suppressed homicide rates (too few deaths to publish reliably).
- **Colleges** are institutions with "College" or "University" in the name (system offices removed); a few career colleges are included.
- **National forest boundaries** outline each forest's administrative area and include some private land, so a few
  counties read closer to a forest than the nearest public trailhead.
- **Home prices** come from the course county table and are the latest month in it (December 2025).
- The ranking describes counties, not neighborhoods: places within one county can differ a lot.

### Credits
Built by Amy Hernandez for FINN 43203 Financial Data Analytics I, Walton College, University of Arkansas,
by directing an AI agent. The pixel art and the chiptune music are original, generated by code in this repository.
""")


sidebar()
pg = st.navigation([
    st.Page(page_voyage, title="Voyage", default=True),
    st.Page(page_compare, title="Compare counties", url_path="compare"),
    st.Page(page_charts, title="Star charts", url_path="charts"),
    st.Page(page_method, title="How this works", url_path="how-this-works"),
])
pg.run()
