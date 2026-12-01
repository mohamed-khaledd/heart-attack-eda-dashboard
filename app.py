"""Heart Disease Indicators (CDC 2022) - Streamlit app.

Reads data/heart_clean.parquet (saved at the end of analysis.ipynb).
Every chart reads the *filtered* data, and each chart title states a finding
that is recomputed from whatever the filters currently select.
"""
import pandas as pd
import plotly.express as px
import streamlit as st

# --------------------------------------------------------------------------
# Page + look
# --------------------------------------------------------------------------
st.set_page_config(
    page_title="Who reports a heart attack?",
    page_icon="🫀",
    layout="wide",
    initial_sidebar_state="expanded",
)

INK, ACCENT, TEAL, MUTED = "#14262B", "#B8303F", "#1F6F78", "#8A9AA0"
PALETTE = [TEAL, ACCENT, "#D79A2B", "#5B6C9D", "#3C9D7B", MUTED]
FONT = "Public Sans, sans-serif"

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Public+Sans:wght@400;500;600;700&display=swap');
    .stApp, .stApp h1, .stApp h2, .stApp h3, .stApp p, .stApp label,
    .stApp [data-testid="stMetricValue"], .stApp [data-testid="stMetricLabel"] {
        font-family: 'Public Sans', sans-serif;
    }
    .block-container { padding-top: 2.2rem; max-width: 1250px; }
    h1 { font-weight: 700; letter-spacing: -0.02em; }
    [data-testid="stMetric"] {
        background: #FFFFFF; border: 1px solid #D9E2E5; border-radius: 10px;
        padding: 14px 18px;
    }
    [data-testid="stMetricValue"] { font-weight: 600; }
    [data-testid="stSidebar"] { border-right: 1px solid #D9E2E5; }
    button[data-baseweb="tab"] { font-weight: 500; }
    </style>
    """,
    unsafe_allow_html=True,
)

# --------------------------------------------------------------------------
# Constants (same orders as the notebook)
# --------------------------------------------------------------------------
AGE_ORDER = ["18-24", "25-29", "30-34", "35-39", "40-44", "45-49", "50-54",
             "55-59", "60-64", "65-69", "70-74", "75-79", "80+"]
SMOKE_ORDER = ["Never smoked", "Former smoker",
               "Current smoker(Some days)", "Current smoker(Every day)"]
SLEEP_ORDER = ["5 h or less", "6 h", "7 h", "8 h", "9 h or more"]
BMI_ORDER = ["Underweight (<18.5)", "Normal (18.5-24.9)", "Overweight (25-29.9)",
             "Obese I (30-34.9)", "Obese II (35-39.9)", "Obese III (40+)"]
COUNT_ORDER = ["0", "1", "2", "3", "4", "5+"]
RACE_ORDER = ["White", "Black", "Hispanic", "Multi Racial", "Other Race"]
CONDITIONS = {
    "HadAngina": "Angina", "HadStroke": "Stroke", "HadCOPD": "COPD",
    "HadKidneyDisease": "Kidney disease", "HadDiabetes": "Diabetes",
    "HadAsthma": "Asthma", "HadArthritis": "Arthritis",
    "HadDepressiveDisorder": "Depression", "HadSkinCancer": "Skin cancer",
}
US_ABBR = {
    "Alabama": "AL", "Alaska": "AK", "Arizona": "AZ", "Arkansas": "AR", "California": "CA",
    "Colorado": "CO", "Connecticut": "CT", "Delaware": "DE", "District of Columbia": "DC",
    "Florida": "FL", "Georgia": "GA", "Hawaii": "HI", "Idaho": "ID", "Illinois": "IL",
    "Indiana": "IN", "Iowa": "IA", "Kansas": "KS", "Kentucky": "KY", "Louisiana": "LA",
    "Maine": "ME", "Maryland": "MD", "Massachusetts": "MA", "Michigan": "MI",
    "Minnesota": "MN", "Mississippi": "MS", "Missouri": "MO", "Montana": "MT",
    "Nebraska": "NE", "Nevada": "NV", "New Hampshire": "NH", "New Jersey": "NJ",
    "New Mexico": "NM", "New York": "NY", "North Carolina": "NC", "North Dakota": "ND",
    "Ohio": "OH", "Oklahoma": "OK", "Oregon": "OR", "Pennsylvania": "PA",
    "Rhode Island": "RI", "South Carolina": "SC", "South Dakota": "SD", "Tennessee": "TN",
    "Texas": "TX", "Utah": "UT", "Vermont": "VT", "Virginia": "VA", "Washington": "WA",
    "West Virginia": "WV", "Wisconsin": "WI", "Wyoming": "WY",
}
MIN_CELL = 100    # hide any group with fewer respondents than this (too noisy)
MIN_STATE = 300   # same idea for the state map


# --------------------------------------------------------------------------
# Data (loaded once)
# --------------------------------------------------------------------------
@st.cache_data(show_spinner="Loading data...")
def load_data() -> pd.DataFrame:
    return pd.read_parquet("data/heart_clean.parquet")


df = load_data()
OVERALL = df["HeartAttackFlag"].mean() * 100  # baseline from ALL respondents

# --------------------------------------------------------------------------
# Sidebar filters
# --------------------------------------------------------------------------
with st.sidebar:
    st.header("Filters")
    sexes = sorted(df["Sex"].dropna().unique())
    sex_sel = st.multiselect("Sex", sexes, default=sexes)
    age_sel = st.multiselect(
        "Age group", AGE_ORDER, default=AGE_ORDER,
        help="Scrollable list: remove groups to compare people of similar age.",
    )
    state_sel = st.multiselect(
        "State", sorted(df["State"].dropna().unique()), placeholder="All states",
        help="Leave empty to include every state.",
    )
    smoke_sel = st.multiselect(
        "Smoking status", SMOKE_ORDER, default=SMOKE_ORDER,
    )
    st.markdown("**More filters**")
    race_sel = st.multiselect("Race / ethnicity", RACE_ORDER, placeholder="All")
    bmi_sel = st.multiselect("BMI category", BMI_ORDER, placeholder="All")
    act_sel = st.multiselect("Physical activity", ["Yes", "No"], placeholder="All")
    alc_sel = st.multiselect("Alcohol drinker", ["Yes", "No"], placeholder="All")
    sleep_sel = st.multiselect("Sleep hours", SLEEP_ORDER, placeholder="All")
    has_sel = st.multiselect(
        "Has condition", list(CONDITIONS.values()), placeholder="Any",
        help="Keep only people who reported ALL the chosen conditions.")
    no_sel = st.multiselect(
        "Does NOT have condition", list(CONDITIONS.values()), placeholder="Any",
        help="Keep only people who did not report the chosen conditions.")
    st.caption("Source: CDC BRFSS 2022 survey, cleaned in analysis.ipynb. "
               "Prevalence = share answering 'Yes' to ever having had a heart attack.")

keep_age_na = df["AgeCategory"].isna() & (len(age_sel) == len(AGE_ORDER))
mask = df["Sex"].isin(sex_sel) & (df["AgeCategory"].isin(age_sel) | keep_age_na)
# Respondents with no smoking answer are kept only while every status is selected
keep_missing = df["SmokerStatus"].isna() & (len(smoke_sel) == len(SMOKE_ORDER))
mask &= df["SmokerStatus"].isin(smoke_sel) | keep_missing
if state_sel:
    mask &= df["State"].isin(state_sel)
for col_, sel_ in [("RaceEthnicityCategory", race_sel), ("BMICategory", bmi_sel),
                   ("PhysicalActivities", act_sel), ("AlcoholDrinkers", alc_sel),
                   ("SleepGroup", sleep_sel)]:
    if sel_:
        mask &= df[col_].isin(sel_)
INV = {v: k for k, v in CONDITIONS.items()}
for name_ in has_sel:
    mask &= df[INV[name_]] == "Yes"
for name_ in no_sel:
    mask &= df[INV[name_]] == "No"
d = df[mask]

# --------------------------------------------------------------------------
# Header + empty-filter guard
# --------------------------------------------------------------------------
st.title("Who reports a heart attack?")
st.caption("A US health survey of adults: how the share who ever had a heart attack "
           "changes with age, habits, body size and other conditions.")

if d.empty:
    st.warning("No respondents match these filters. Add a sex, add more age groups "
               "or clear the state filter in the sidebar.")
    st.stop()

sel = d["HeartAttackFlag"].mean() * 100
k1, k2, k3, k4 = st.columns(4)
k1.metric("Respondents", f"{len(d):,}")
k2.metric("Reported a heart attack", f"{int(d['HeartAttackFlag'].sum()):,}")
k3.metric("Prevalence", f"{sel:.1f}%", f"{sel - OVERALL:+.1f} pp vs all respondents",
          delta_color="off")
k4.metric("Share of the survey", f"{len(d) / len(df):.0%}")
if len(d) < 1000:
    st.info("Fewer than 1,000 respondents are selected, so percentages below can swing a lot.")


# --------------------------------------------------------------------------
# Chart helpers
# --------------------------------------------------------------------------
def prevalence(data, by, min_n=MIN_CELL):
    g = (data.groupby(by, observed=True)["HeartAttackFlag"]
             .agg(cases="sum", n="size").reset_index())
    g["Prevalence (%)"] = g["cases"] / g["n"] * 100
    return g[g["n"] >= min_n]


def wrap(text, width=48):
    import textwrap
    return "<br>".join(textwrap.wrap(text, width))


def finish(fig, title, baseline=None, legend=False):
    fig.update_layout(
        title=dict(text=wrap(title), x=0, xanchor="left", y=0.97, yanchor="top",
                   font=dict(size=15)),
        font=dict(family=FONT, color=INK, size=12),
        margin=dict(l=10, r=10, t=100, b=60 if legend else 20),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        showlegend=legend,
        legend=dict(orientation="h", y=-0.3, x=0, title=None),
        hoverlabel=dict(font_family=FONT),
    )
    fig.update_xaxes(showgrid=False, title_standoff=12, automargin=True)
    fig.update_yaxes(gridcolor="#E1E8EA", zeroline=False)
    if baseline is not None:
        fig.add_hline(y=baseline, line_dash="dot", line_color=MUTED,
                      annotation_text=f"All respondents {baseline:.1f}%",
                      annotation_position="top left", annotation_bgcolor="rgba(255,255,255,0.85)",
                      annotation_font_color=MUTED)
    return fig


def finding(p, col, unit="Prevalence (%)"):
    """Chart title that states the finding for the current selection."""
    if len(p) < 2:
        return "Not enough respondents per group to compare"
    hi, lo = p.loc[p[unit].idxmax()], p.loc[p[unit].idxmin()]
    return (f"{hi[col]}: highest prevalence ({hi[unit]:.1f}%); "
            f"{lo[col]}: lowest ({lo[unit]:.1f}%)")


def bar_chart(data, col, order, xlabel):
    p = prevalence(data, col)
    if p.empty:
        st.info(f"Not enough respondents per {xlabel.lower()} group for this chart.")
        return
    order = [o for o in order if o in set(p[col])]  # only categories still selected
    fig = px.bar(p, x=col, y="Prevalence (%)", category_orders={col: order},
                 text=p["Prevalence (%)"].round(1).astype(str) + "%",
                 hover_data={"n": ":,", "cases": ":,", "Prevalence (%)": ":.2f"},
                 color_discrete_sequence=[TEAL])
    fig.update_traces(textposition="outside", cliponaxis=False)
    fig.update_yaxes(range=[0, max(p["Prevalence (%)"].max(), OVERALL) * 1.25])
    fig.update_xaxes(title=xlabel, tickangle=-30)
    st.plotly_chart(finish(fig, finding(p, col), baseline=OVERALL),
                    width="stretch")


def age_lines(data, col, order, title):
    p = prevalence(data, ["AgeCategory", col])
    if p.empty:
        st.info("Not enough respondents per age group for this chart.")
        return
    ages_shown = [a for a in AGE_ORDER if a in set(p["AgeCategory"])]
    order = [o for o in order if o in set(p[col])]
    fig = px.line(p, x="AgeCategory", y="Prevalence (%)", color=col, markers=True,
                  category_orders={"AgeCategory": ages_shown, col: order},
                  hover_data={"n": ":,"}, color_discrete_sequence=PALETTE)
    fig.update_xaxes(title="Age group", tickangle=-30)
    if title is None:  # recomputed from the data actually shown
        wide = p.pivot(index="AgeCategory", columns=col, values="Prevalence (%)")
        if wide.shape[1] < 2:
            title = "Only one group is selected, so there is nothing to compare"
        else:
            top = wide.idxmax(axis=1).value_counts()
            title = (f"{top.index[0]} has the highest prevalence in {top.iloc[0]} of "
                     f"{len(wide)} age groups shown")
    st.plotly_chart(finish(fig, title, legend=True), width="stretch")


# --------------------------------------------------------------------------
# Tabs
# --------------------------------------------------------------------------
tab_age, tab_life, tab_body, tab_state, tab_about = st.tabs(
    ["Age, sex & race", "Lifestyle", "Body and conditions", "States", "Findings & About"])

with tab_age:
    c1, c2 = st.columns(2)
    with c1:
        bar_chart(d, "AgeCategory", AGE_ORDER, "Age group")
        st.caption("Prevalence rises with age because the question asks about *ever* "
                   "having had a heart attack, so it accumulates over a lifetime.")
    with c2:
        age_lines(d, "Sex", sexes, None)
        st.caption("Each line is computed inside each age group, so differences are not an age effect.")

    st.divider()
    r1, r2 = st.columns(2)
    with r1:
        bar_chart(d, "RaceEthnicityCategory", RACE_ORDER, "Race / ethnicity")
        st.caption("Crude rates mix race with age (White respondents are older on average, "
                   "Hispanic younger).")
    with r2:
        age_lines(d, "RaceEthnicityCategory", RACE_ORDER, None)
        st.caption(f"Within the same age band, differences shift (groups under {MIN_CELL} hidden).")

with tab_life:
    factor = st.radio("Compare by", ["Smoking", "Physical activity", "Sleep", "Alcohol"],
                      horizontal=True)
    cfg = {
        "Smoking": ("SmokerStatus", SMOKE_ORDER, "Smoking status",
                    "Former smokers look as high as current smokers only because they are older; "
                    "some quit after a heart attack."),
        "Physical activity": ("PhysicalActivities", ["Yes", "No"], "Any physical activity, past 30 days",
                              "A yes/no answer with no amount or intensity; people who already "
                              "had a heart attack may exercise less."),
        "Sleep": ("SleepGroup", SLEEP_ORDER, "Usual hours of sleep",
                  "Both short and long sleep are higher; long sleep is more likely a sign of "
                  "existing illness than a cause."),
        "Alcohol": ("AlcoholDrinkers", ["Yes", "No"], "Drank alcohol, past 30 days",
                    "Non-drinkers include people who stopped after becoming ill, so this does "
                    "not show that drinking protects the heart."),
    }[factor]
    col, order, label, note = cfg
    c1, c2 = st.columns(2)
    with c1:
        bar_chart(d, col, order, label)
        st.caption(note)
    with c2:
        age_lines(d, col, order, None)
        st.caption(f"Groups with fewer than {MIN_CELL} respondents are hidden.")

with tab_body:
    c1, c2 = st.columns(2)
    with c1:
        bar_chart(d, "BMICategory", BMI_ORDER, "BMI category")
        st.caption("BMI does not separate muscle from fat. Narrow the age range to see the "
                   "pattern within similar ages.")
    with c2:
        bar_chart(d, "ConditionCountGroup", COUNT_ORDER, "Number of reported conditions")
        st.caption("Counts nine conditions, including angina and stroke, which belong to the "
                   "same disease process as a heart attack.")

    rows = []
    for c, name in CONDITIONS.items():
        w = d.loc[d[c] == "Yes", "HeartAttackFlag"]
        wo = d.loc[d[c] == "No", "HeartAttackFlag"]
        if len(w) >= MIN_CELL and len(wo) >= MIN_CELL and wo.mean() > 0:
            rows.append({"Condition": name, "With (%)": w.mean() * 100,
                         "Without (%)": wo.mean() * 100, "Ratio": w.mean() / wo.mean()})
    if rows:
        cond = pd.DataFrame(rows).sort_values("Ratio")
        top = cond.iloc[-1]
        fig = px.bar(cond, x="Ratio", y="Condition", orientation="h",
                     text=cond["Ratio"].round(1).astype(str) + "x",
                     hover_data={"With (%)": ":.1f", "Without (%)": ":.1f", "Ratio": ":.2f"},
                     color_discrete_sequence=[ACCENT])
        fig.update_traces(textposition="outside", cliponaxis=False)
        fig.add_vline(x=1, line_dash="dot", line_color=MUTED)
        fig.update_xaxes(title="Prevalence with the condition / without it")
        fig.update_yaxes(title=None)
        st.plotly_chart(finish(fig, f"{top['Condition']} has the strongest link "
                                    f"({top['Ratio']:.1f}x the prevalence of people without it)"),
                        width="stretch")
        st.caption("Crude ratios, not adjusted for age. Use the age filter to compare within a "
                   "narrow age band.")
    else:
        st.info(f"Not enough respondents (minimum {MIN_CELL} per group) to compare "
                "individual conditions under these filters.")

with tab_state:
    s = prevalence(d, "State", min_n=MIN_STATE)
    s["Code"] = s["State"].map(US_ABBR)
    s = s.dropna(subset=["Code"])
    if s.empty:
        st.info(f"No state has at least {MIN_STATE} respondents under these filters.")
    else:
        hi = s.loc[s["Prevalence (%)"].idxmax()]
        fig = px.choropleth(s, locations="Code", locationmode="USA-states", scope="usa",
                            color="Prevalence (%)", color_continuous_scale="Reds",
                            hover_name="State", hover_data={"Code": False, "n": ":,"})
        fig.update_layout(coloraxis_colorbar=dict(title="%", thickness=12))
        fig.update_geos(bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(finish(fig, f"{hi['State']} has the highest prevalence ({hi['Prevalence (%)']:.1f}%)"),
                        width="stretch")
        st.caption(f"Crude prevalence for the selected respondents; states with fewer than "
                   f"{MIN_STATE} are left blank. Older states look worse partly because of age, "
                   f"so set the age range to compare fairly. The notebook gives age-adjusted rates.")

with tab_about:
    st.markdown(
        """
        **Key findings**
        - **Age is the dominant factor:** prevalence climbs from **0.5%** (18-24) to **14.1%** (80+), and men report higher rates than women (**7.4% vs 4.1%** overall).
        - **Geography vs age:** Appalachian and South-Central states (West Virginia, Kentucky, Arkansas) stay highest even after age adjustment, while Florida drops from 3rd (crude) to 8th once age is equalised.
        - **Lifestyle & BMI:** crude smoking, alcohol, activity, sleep and BMI patterns are heavily shaped by age and reverse causation (*sick-quitter* effect), so compare them inside age groups.
        - **Conditions & multimorbidity:** angina (**~15.7x**; **13.3** age-standardised) and stroke (**~5.5x**; **4.8**) have the strongest links, and prevalence rises from **1.3%** (0 conditions) to **36.2%** (5+ conditions).
        - **Race & ethnicity:** crude rates rank Multi Racial (6.2%) and White (6.1%) highest, but after age standardisation Multi Racial (8.7%), Other Race (6.8%) and Hispanic (6.1%) sit above White (5.6%) and Black (5.3%); these reflect group differences without income or healthcare-access controls.

        **What this is.** An exploratory look at the CDC's 2022 health survey. Each row is one
        adult; the target is whether they were ever told they had a heart attack.

        **What it cannot tell you**
        - It shows associations, not causes: the data are self-reported and cross-sectional.
        - People who died of a heart attack are not in the survey.
        - Alcohol and activity are yes/no only, so heavy drinking cannot be studied.
        - Small groups give noisy percentages, which is why groups under 100 are hidden.

        The full cleaning decisions and age-adjusted results are in `analysis.ipynb`.
        """
    )
