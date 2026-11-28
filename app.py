import json, math, os
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Beacon", layout="wide")

NAVY, TEAL, SLATE = "#0B2545", "#0F766E", "#64748B"
RED, YELLOW, GREEN = "#D64545", "#F2A33A", "#3BA776"
LIGHT_NAME = {"High": "Red", "Medium": "Yellow", "Low": "Green"}
LIGHT_COLOR = {"Red": RED, "Yellow": YELLOW, "Green": GREEN}
LIGHT_EMOJI = {"Red": "🔴", "Yellow": "🟡", "Green": "🟢"}

st.markdown(f"""
<style>
.hero {{background: linear-gradient(90deg, {NAVY}, {TEAL}); padding: 1.2rem 1.5rem;
        border-radius: 14px; margin-bottom: 1rem;}}
.hero h1 {{margin: 0; color: white; font-size: 2.2rem;}}
.hero p {{margin: .4rem 0 0; color: #E2E8F0; font-size: 1.1rem;}}
.card {{border-radius: 12px; padding: .8rem 1rem; color: white; margin-bottom: .5rem;}}
.card b {{font-size: 1.8rem;}}
div[data-testid="stMetric"] {{background: #F1F5F9; border-left: 5px solid {TEAL};
        padding: .7rem 1rem; border-radius: 10px;}}
</style>
<div class="hero"><h1>Beacon</h1>
<p>A traffic light for countries. It shows where teenagers are missing from secondary school, so help can go there first.</p></div>
""", unsafe_allow_html=True)

res = pd.read_csv("beacon_results.csv")
res["Light"] = res["band"].map(LIGHT_NAME)
gains = pd.read_csv("gains.csv")
m = json.load(open("metrics.json"))


# ---------- plain-language helpers ----------
def fmt_children(n):
    n = float(n)
    return f"{n / 1e6:.1f} million" if n >= 1e6 else f"{n:,.0f}"


FRIENDLY = [
    (["attend-but-not"], "Children go to school but learn little"),
    (["learning shortfall"], "Children learn less than they should"),
    (["learning-adjusted"], "How much children really learn (years of real learning)"),
    (["no formal"], "Adults who never went to school"),
    (["some formal"], "Adults who went to school"),
    (["female share"], "Girls as a share of children out of school"),
    (["log of total"], "Children out of school"),
    (["gender gap"], "Gap between girls and boys in school"),
    (["tertiary"], "Young people in university"),
    (["primary", "female"], "Girls in primary school"),
    (["primary", "male"], "Boys in primary school"),
    (["primary"], "Children in primary school"),
]


def friendly_factor(item):
    label, _, val = item.rpartition(" = ")
    if val.strip() == "missing":
        return None
    low = label.lower()
    name = label
    for keys, nice in FRIENDLY:
        if all(k in low for k in keys):
            name = nice
            break
    try:
        v = float(val)
        if "female share" in low or "learning shortfall" in low or "attend-but-not" in low:
            val = f"{v:.0%}"
        elif "log of total" in low:
            val = fmt_children(math.exp(v) - 1)
        elif "no formal" in low or "some formal" in low or "enrolment" in low or "enrollment" in low:
            val = f"{v:.0f} out of 100"
        else:
            val = f"{v:.1f}"
    except ValueError:
        pass
    return f"{name}: {val}"


GENERIC = "Targeted education support (review this factor)"
GENERIC_NICE = "Plan extra support here, because many children are affected"


def reasons(text):
    items = [friendly_factor(x) for x in str(text).split(" | ") if x]
    items = [i for i in items if i]
    return "; ".join(items) if items else "Not enough information to explain"


def nice_actions(text):
    return str(text).replace(GENERIC, GENERIC_NICE)


def pretty(df):
    return pd.DataFrame({
        "Country": df["Country"],
        "Year": df["Year"],
        "Light": df["Light"],
        "Worry score (0 to 100)": (df["risk"] * 100).round(0).astype(int),
        "Teenagers not in secondary school (out of 100)": df["sec_oos_rate"].round(0).astype(int),
        "Children out of school": df["out_of_school"].map(lambda n: f"{n:,}"),
        "Why": df["top_factors"].map(reasons),
        "What could help": df["actions"].map(nice_actions).str.replace(" | ", "; ", regex=False),
    })


def style_light(df, col="Light"):
    def paint(v):
        text = "#1F2937" if v == "Yellow" else "white"
        return f"background-color:{LIGHT_COLOR.get(v, 'white')};color:{text};font-weight:700"
    s = df.style
    return (s.map if hasattr(s, "map") else s.applymap)(paint, subset=[col])


# ---------- top: the three lights ----------
n_red = int((res["Light"] == "Red").sum())
n_yel = int((res["Light"] == "Yellow").sum())
n_grn = int((res["Light"] == "Green").sum())
red_kids = res.loc[res["Light"] == "Red", "out_of_school"].sum()

c1, c2, c3 = st.columns(3)
c1.markdown(f'<div class="card" style="background:{RED}"><b>{n_red}</b><br>🔴 Red<br>A lot of help is needed</div>', unsafe_allow_html=True)
c2.markdown(f'<div class="card" style="background:{YELLOW};color:#1F2937"><b>{n_yel}</b><br>🟡 Yellow<br>Keep an eye on it</div>', unsafe_allow_html=True)
c3.markdown(f'<div class="card" style="background:{GREEN}"><b>{n_grn}</b><br>🟢 Green<br>Doing fairly well</div>', unsafe_allow_html=True)
st.write(f"The red countries together have about **{fmt_children(red_kids)} children out of school**.")

with st.expander("New here? Read this first (1 minute)", expanded=True):
    st.markdown(
        "**Think of a doctor's check-up.** A doctor checks your temperature and blood pressure, "
        "then tells you if you might get sick. Beacon does the same for a country.\n\n"
        "- It looks at the country's school numbers: how many children go to school, how much they "
        "really learn, and whether girls get the same chance as boys.\n"
        "- Then it gives the country a **traffic light**: 🔴 red = a lot of help is needed, "
        "🟡 yellow = keep an eye on it, 🟢 green = doing fairly well.\n"
        "- Open **Country check-up** to see *why* a country has its light and *what could help*.\n"
        "- Open **Share the money** to see how a budget could be divided between countries.\n\n"
        "*Beacon is a guide, not a judge. People make the final decisions.*"
    )

t1, t2, t3, t4, t5, t6 = st.tabs(["Traffic lights", "Country check-up", "Sustainability help",
                                  "How reliable is this?", "Share the money", "What matters most"])

with t1:
    pick = st.multiselect("Which lights do you want to see?", ["Red", "Yellow", "Green"], default=["Red", "Yellow"])
    view = res[res["Light"].isin(pick)]
    st.metric("Countries shown", len(view))
    st.metric("Children out of school in these countries", fmt_children(view["out_of_school"].sum()))
    st.dataframe(style_light(pretty(view)), use_container_width=True, hide_index=True)
    st.plotly_chart(px.scatter(view, x="risk", y="out_of_school", color="Light", hover_name="Country",
                               color_discrete_map=LIGHT_COLOR, log_y=True,
                               labels={"risk": "Worry score (further right = more worried)",
                                       "out_of_school": "Children out of school (higher = more children)"}),
                    use_container_width=True)

with t2:
    country = st.selectbox("Pick a country", res["Country"].dropna().tolist())
    r = res[res["Country"] == country].iloc[0]
    st.subheader(f"{LIGHT_EMOJI[r['Light']]} {country}: {r['Light']} light")
    st.write(
        f"In {int(r['Year'])}, about **{r['sec_oos_rate']:.0f} in every 100** teenagers of secondary-school age "
        f"were not in secondary school. About **{fmt_children(r['out_of_school'])} children** were out of school."
    )
    st.markdown(f"**Why it is {r['Light'].lower()}**")
    shown = [friendly_factor(f) for f in str(r["top_factors"]).split(" | ") if f]
    shown = [s for s in shown if s]
    if not shown:
        st.write("- Not enough information to explain")
    for s in shown:
        st.write("- " + s)
    st.markdown("**What could help**")
    for a in nice_actions(r["actions"]).split(" | "):
        if a:
            st.write("- " + a)
    st.caption("These are ideas for people to review. They are not orders.")

with t3:
    st.write("Where would lessons about caring for the planet, and reusing school books and equipment, help most?")
    st.markdown("**Best places for lessons about caring for the planet** (many teenagers out of school and children learning little)")
    a = res.sort_values("curriculum_priority", ascending=False).head(15)[
        ["Country", "curriculum_priority", "learning_shortfall"]].copy()
    a["learning_shortfall"] = (a["learning_shortfall"] * 100).round(0).astype(int)
    a.columns = ["Country", "How much it would help (0 to 100)", "Children learn less than they should (out of 100)"]
    st.dataframe(a, use_container_width=True, hide_index=True)
    st.markdown("**Best places for reusing school books and equipment** (many children out of school, and school that does not lead to learning)")
    b = res.sort_values("materials_priority", ascending=False).head(15)[
        ["Country", "materials_priority", "out_of_school"]].copy()
    b["out_of_school"] = b["out_of_school"].map(lambda n: f"{n:,}")
    b.columns = ["Country", "How much it would help (0 to 100)", "Children out of school"]
    st.dataframe(b, use_container_width=True, hide_index=True)
    st.plotly_chart(px.scatter(res, x="learning_shortfall", y="risk", size="out_of_school",
                               color="Light", hover_name="Country", color_discrete_map=LIGHT_COLOR,
                               labels={"learning_shortfall": "Children learn less than they should (further right = less)",
                                       "risk": "Worry score"}),
                    use_container_width=True)
    st.caption("These rankings use simple, open rules. Nothing is hidden.")

with t4:
    b0, mm = m["baseline"], m["main"]
    st.markdown("### Like a weather forecast, it can be wrong sometimes")
    st.write(
        "To test Beacon, we hid some countries from it and asked it to guess. "
        f"It put the more worried country ahead of the less worried one about **{mm['roc_auc'] * 100:.0f} times out of 100**."
    )
    frac = st.slider("If help can only reach this share of countries (most worried first)", 5, 50, 20, 5) / 100
    k = max(1, int(len(res) * frac))
    top = res.head(k)
    st.metric("Share of out-of-school children reached",
              f"{top['out_of_school'].sum() / res['out_of_school'].sum():.0%}")
    st.metric("Share of the really worried countries found",
              f"{top['actual_high_risk'].sum() / max(res['actual_high_risk'].sum(), 1):.0%}")
    g = gains.melt("frac", var_name="model", value_name="catch_rate")
    g["model"] = g["model"].map({"main": "Beacon", "baseline": "Simple method", "random": "Picking at random"})
    st.plotly_chart(px.line(g, x="frac", y="catch_rate", color="model",
                            color_discrete_map={"Beacon": TEAL, "Simple method": SLATE, "Picking at random": "#CBD5E1"},
                            labels={"frac": "Share of countries helped", "catch_rate": "Worried countries found", "model": ""}),
                    use_container_width=True)
    with st.expander("For experts: the technical numbers"):
        names = {"roc_auc": "ROC-AUC", "recall": "Recall", "f1": "F1", "catch_top20": "Catch rate, top 20%"}
        st.dataframe(pd.DataFrame({"Logistic regression": b0, "LightGBM": mm}).rename(index=names).round(2))
        st.caption(f"{m['cv']} | {m['n_rows']} rows | {m['n_countries']} countries | Target: {m['target']}")

with t5:
    st.write("Type in a budget and Beacon suggests how to share it between countries.")
    budget = st.number_input("Money available (USD millions)", 1.0, 100000.0, 100.0)
    n = st.slider("How many countries to help", 3, 40, 10)
    mode = st.radio("Share the money by", ["How worried we are and how many children", "Best places for planet-care lessons", "Best places for reusing books and equipment"])
    pool = res.copy()
    if mode.startswith("How worried"):
        pool["weight"] = pool["risk"] * pool["out_of_school"]
    elif mode.startswith("Best places for planet"):
        pool["weight"] = pool["curriculum_priority"] * pool["out_of_school"]
    else:
        pool["weight"] = pool["materials_priority"]
    pool = pool.sort_values("weight", ascending=False).head(n)
    pool["Money (USD millions)"] = (budget * pool["weight"] / pool["weight"].sum()).round(2)
    show = pool[["Country", "Light", "out_of_school", "Money (USD millions)", "actions"]].copy()
    show["out_of_school"] = show["out_of_school"].map(lambda n_: f"{n_:,}")
    show.columns = ["Country", "Light", "Children out of school", "Money (USD millions)", "What could help"]
    show["What could help"] = show["What could help"].map(nice_actions).str.replace(" | ", "; ", regex=False)
    st.dataframe(style_light(show), use_container_width=True, hide_index=True)
    st.plotly_chart(px.bar(pool, x="Country", y="Money (USD millions)", color_discrete_sequence=[TEAL]),
                    use_container_width=True)
    st.caption("This is a planning aid, not a final decision.")

with t6:
    st.write("This picture shows which facts matter most when Beacon chooses a light. Facts near the top matter most.")
    if os.path.exists("shap_summary.png"):
        st.image("shap_summary.png")
    else:
        st.info("Picture not available.")
