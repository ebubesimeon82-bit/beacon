import base64, io, json, math, os
import pandas as pd
from PIL import Image
import plotly.express as px
import streamlit as st

# Beacon logo (embedded, so no extra file is needed)
LOGO_B64 = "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"

st.set_page_config(page_title="Beacon", page_icon=Image.open(io.BytesIO(base64.b64decode(LOGO_B64))), layout="wide")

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
        border-radius: 14px; margin-bottom: .8rem; display: flex; align-items: center; gap: 1rem;}}
.logo {{width: 72px; height: 72px; flex-shrink: 0; border-radius: 16px; border: 2px solid rgba(255,255,255,.35);}}
.hero h1 {{margin: 0; color: white; font-size: 2rem;}}
.hero p {{margin: .3rem 0 0; color: #E2E8F0; font-size: 1.05rem;}}
.lights {{display: flex; gap: .5rem; margin-bottom: .5rem;}}
.light {{flex: 1; border-radius: 12px; padding: .6rem .3rem; text-align: center; color: white;}}
.light b {{font-size: 1.9rem; display: block; line-height: 1.1;}}
.light span {{font-size: .95rem;}}
.big {{border-radius: 14px; padding: .9rem 1.1rem; color: white; margin: .4rem 0 .8rem 0;}}
.big h3 {{margin: 0; color: inherit;}}
</style>
<div class="hero"><img class="logo" src="data:image/png;base64,{LOGO_B64}" alt="Beacon logo"/>
<div><h1>Beacon</h1>
<p>A traffic light for countries. It shows where teenagers are missing from secondary school, so help can go there first.</p></div></div>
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
