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
LIGHT_TEXT = {"Red": "needs a lot of help", "Yellow": "keep an eye on it", "Green": "doing fairly well"}

res = pd.read_csv("beacon_results.csv")
res["Light"] = res["band"].map(LIGHT_NAME)
gains = pd.read_csv("gains.csv")
m = json.load(open("metrics.json"))

n_red = int((res["Light"] == "Red").sum())
n_yel = int((res["Light"] == "Yellow").sum())
n_grn = int((res["Light"] == "Green").sum())

st.markdown(f"""
<style>
.hero {{background: linear-gradient(90deg, {NAVY}, {TEAL}); padding: 1rem 1.3rem;
        border-radius: 14px; margin-bottom: .8rem;}}
.hero h1 {{margin: 0; color: white; font-size: 2rem;}}
.hero p {{margin: .3rem 0 0; color: #E2E8F0; font-size: 1.05rem;}}
.lights {{display: flex; gap: .5rem; margin-bottom: .5rem;}}
.light {{flex: 1; border-radius: 12px; padding: .6rem .3rem; text-align: center; color: white;}}
.light b {{font-size: 1.9rem; display: block; line-height: 1.1;}}
.light span {{font-size: .95rem;}}
.big {{border-radius: 14px; padding: .9rem 1.1rem; color: white; margin: .4rem 0 .8rem 0;}}
.big h3 {{margin: 0; color: inherit;}}
</style>
<div class="hero"><h1>Beacon</h1>
<p>A traffic light for countries. It shows where teenagers are missing from secondary school, so help can go there first.</p></div>
<div class="lights">
<div class="light" style="background:{RED}"><b>{n_red}</b><span>🔴 Red</span></div>
<div class="light" style="background:{YELLOW};color:#1F2937"><b>{n_yel}</b><span>🟡 Yellow</span></div>
<div class="light" style="background:{GREEN}"><b>{n_grn}</b><span>🟢 Green</span></div>
</div>
""", unsafe_allow_html=True)
st.caption("🔴 needs a lot of help   |   🟡 keep an eye on it   |   🟢 doing fairly well")
st.write("Beacon works like a **doctor's check-up for a country's schools**. Follow the steps in the tabs below.")


# ---------- plain-language helpers ----------
def fmt_children(n):
    n = float(n)
    return f"{n / 1e6:.1f} million" if n >= 1e6 else f"{n:,.0f}"


FRIENDLY = [
    (["attend-but-not"], "Children go to school but learn little"),
    (["learning shortfall"], "Children learn less than they should"),
    (["learning-adjusted"], "How much children really learn"),
    (["no formal"], "Adults who never went to school"),
    (["some formal"], "Adults who went to school"),
    (["female share"], "Share of out-of-school children who are girls"),
    (["log of total"], "Number of children out of school"),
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


def nice_actions(text):
    return str(text).replace(GENERIC, GENERIC_NICE)


def style_light(df, col="Light"):
    def paint(v):
        text = "#1F2937" if v == "Yellow" else "white"
        return f"background-color:{LIGHT_COLOR.get(v, 'white')};color:{text};font-weight:700"
    s = df.style
    return (s.map if hasattr(s, "map") else s.applymap)(paint, subset=[col])


t1, t2, t3, t4 = st.tabs(["1. The lights", "2. Pick a country", "3. Share the money", "More details"])

# ---------- Step 1 ----------
with t1:
    pick = st.radio("Which light do you want to see?", ["Red", "Yellow", "Green"], horizontal=True)
    sub = res[res["Light"] == pick].sort_values("sec_oos_rate", ascending=False).head(15)
    st.write(f"**{LIGHT_EMOJI[pick]} {pick}: {LIGHT_TEXT[pick]}.** Here are the 15 countries with the most teenagers out of secondary school.")
    tbl = pd.DataFrame({
        "Country": sub["Country"],
        "Light": sub["Light"],
        "Teenagers out of secondary school (out of 100)": sub["sec_oos_rate"].round(0).astype(int),
        "Children out of school": sub["out_of_school"].map(lambda n: f"{n:,}"),
    })
    st.dataframe(style_light(tbl), use_container_width=True, hide_index=True)
    st.caption("Want another country? Go to step 2.")

# ---------- Step 2 ----------
with t2:
    country = st.selectbox("Pick a country", sorted(res["Country"].dropna().tolist()))
    r = res[res["Country"] == country].iloc[0]
    color = LIGHT_COLOR[r["Light"]]
    tcolor = "#1F2937" if r["Light"] == "Yellow" else "white"
    st.markdown(
        f'<div class="big" style="background:{color};color:{tcolor}"><h3>{LIGHT_EMOJI[r["Light"]]} {country}: {r["Light"]} light</h3>'
        f'About <b>{r["sec_oos_rate"]:.0f} in every 100</b> teenagers were not in secondary school '
        f'(year {int(r["Year"])}). About <b>{fmt_children(r["out_of_school"])}</b> children were out of school.</div>',
        unsafe_allow_html=True)
    st.markdown("**Why?**")
    shown = [friendly_factor(f) for f in str(r["top_factors"]).split(" | ") if f]
    shown = [s for s in shown if s][:3]
    if not shown:
        st.write("- Not enough information to explain")
    for s in shown:
        st.write("- " + s)
    st.markdown("**What could help?**")
    for a in [x for x in nice_actions(r["actions"]).split(" | ") if x][:3]:
        st.write("- " + a)
    st.caption("These are ideas for people to review, not orders.")

# ---------- Step 3 ----------
with t3:
    st.write("Type in how much money is available. Beacon suggests how to share it.")
    budget = st.number_input("Money available (USD millions)", 1.0, 100000.0, 100.0)
    n = st.slider("How many countries to help", 3, 20, 10)
    pool = res.copy()
    pool["weight"] = pool["risk"] * pool["out_of_school"]
    pool = pool.sort_values("weight", ascending=False).head(n)
    pool["Money (USD millions)"] = (budget * pool["weight"] / pool["weight"].sum()).round(1)
    show = pool[["Country", "Light", "Money (USD millions)"]]
    st.plotly_chart(px.bar(pool, x="Country", y="Money (USD millions)", color_discrete_sequence=[TEAL]),
                    use_container_width=True)
    st.dataframe(style_light(show), use_container_width=True, hide_index=True)
    st.caption("Countries with more worried signs and more children out of school get more. This is a planning aid, not a final decision.")

# ---------- More details ----------
with t4:
    st.write("Extra information for people who want to dig deeper.")
    with st.expander("How reliable is this?"):
        mm = m["main"]
        k = max(1, int(len(res) * 0.2))
        top = res.head(k)
        st.write(
            "Like a weather forecast, Beacon can be wrong sometimes. To test it, we hid some countries from it "
            f"and asked it to guess. It put the more worried country ahead about **{mm['roc_auc'] * 100:.0f} times out of 100**."
        )
        st.write(
            f"If help reached only the 20% of countries with the highest scores, it would still reach about "
            f"**{top['out_of_school'].sum() / res['out_of_school'].sum():.0%} of all children out of school**."
        )
    with st.expander("Where would lessons about caring for the planet help most?"):
        a = res.sort_values("curriculum_priority", ascending=False).head(10)[["Country", "curriculum_priority"]]
        a.columns = ["Country", "How much it would help (0 to 100)"]
        st.dataframe(a, use_container_width=True, hide_index=True)
    with st.expander("Where would reusing school books and equipment help most?"):
        b = res.sort_values("materials_priority", ascending=False).head(10)[["Country", "materials_priority"]]
        b.columns = ["Country", "How much it would help (0 to 100)"]
        st.dataframe(b, use_container_width=True, hide_index=True)
    with st.expander("What facts matter most to Beacon?"):
        st.write("Facts near the top of this picture matter most when Beacon chooses a light.")
        if os.path.exists("shap_summary.png"):
            st.image("shap_summary.png")
    with st.expander("For experts"):
        names = {"roc_auc": "ROC-AUC", "recall": "Recall", "f1": "F1", "catch_top20": "Catch rate, top 20%"}
        st.dataframe(pd.DataFrame({"Logistic regression": m["baseline"], "LightGBM": m["main"]}).rename(index=names).round(2))
        g = gains.melt("frac", var_name="model", value_name="catch_rate")
        g["model"] = g["model"].map({"main": "Beacon", "baseline": "Simple method", "random": "Picking at random"})
        st.plotly_chart(px.line(g, x="frac", y="catch_rate", color="model",
                                color_discrete_map={"Beacon": TEAL, "Simple method": SLATE, "Picking at random": "#CBD5E1"},
                                labels={"frac": "Share of countries helped", "catch_rate": "Worried countries found", "model": ""}),
                        use_container_width=True)
        st.caption(f"{m['cv']} | {m['n_rows']} rows | {m['n_countries']} countries | Target: {m['target']}")

st.caption("Beacon is a guide, not a judge. People make the final decisions.")
