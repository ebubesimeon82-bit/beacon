import json, os
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Beacon", layout="wide")
st.title("Beacon")
st.caption("Spot the risk. Keep them learning. Secondary-level retention and learning-quality early warning for education resources (SDG 12).")

res = pd.read_csv("beacon_results.csv")
gains = pd.read_csv("gains.csv")
m = json.load(open("metrics.json"))

t1, t2, t3, t4, t5, t6 = st.tabs(["Risk map", "Country detail", "SDG 12 targeting", "Model and impact", "Budget allocator", "Why (SHAP)"])

with t1:
    st.caption("Risk = chance that a country has a high secondary out-of-school rate (top quartile), predicted from primary enrolment, learning quality, education access, gender gaps and out-of-school counts.")
    bands = st.multiselect("Risk band", ["High", "Medium", "Low"], default=["High", "Medium"])
    view = res[res["band"].isin(bands)]
    c1, c2, c3 = st.columns(3)
    c1.metric("Countries shown", len(view))
    c2.metric("High risk", int((res["band"] == "High").sum()))
    c3.metric("Out-of-school children (shown)", f"{int(view['out_of_school'].sum()):,}")
    st.dataframe(view[["Country", "Year", "band", "risk", "sec_oos_rate", "out_of_school", "top_factors", "actions"]],
                 use_container_width=True, hide_index=True)
    fig = px.scatter(view, x="risk", y="out_of_school", color="band", hover_name="Country",
                     log_y=True, labels={"out_of_school": "Out-of-school children (log)"})
    st.plotly_chart(fig, use_container_width=True)

with t2:
    country = st.selectbox("Country", res["Country"].dropna().tolist())
    r = res[res["Country"] == country].iloc[0]
    st.subheader(f"{country}: {r['band']} risk ({r['risk']:.0%})")
    st.write(f"Latest year: {int(r['Year'])} | Out-of-school children: {int(r['out_of_school']):,} | "
             f"Secondary out-of-school rate: {r['sec_oos_rate']:.1f}%")
    st.write(f"Learning shortfall: {r['learning_shortfall']:.0%} | Attend-but-not-learning index: {r['attend_not_learn']:.2f}")
    st.markdown("**Top risk factors**")
    for f in str(r["top_factors"]).split(" | "):
        st.write("- " + f)
    st.markdown("**Suggested actions**")
    for a in str(r["actions"]).split(" | "):
        st.write("- " + a)
    st.caption("Suggestions are for review by education officers, not automatic decisions.")

with t3:
    st.write("Where should sustainability curricula and reusable learning materials go first?")
    st.markdown("**Sustainability curriculum priority** (retention risk + learning shortfall)")
    st.dataframe(res.sort_values("curriculum_priority", ascending=False).head(15)[
        ["Country", "curriculum_priority", "risk", "learning_shortfall"]],
        use_container_width=True, hide_index=True)
    st.markdown("**Reusable materials priority** (scale of out-of-school children + attend-but-not-learning)")
    st.dataframe(res.sort_values("materials_priority", ascending=False).head(15)[
        ["Country", "materials_priority", "out_of_school", "attend_not_learn"]],
        use_container_width=True, hide_index=True)
    st.plotly_chart(px.scatter(res, x="learning_shortfall", y="risk", size="out_of_school",
                               color="band", hover_name="Country",
                               labels={"learning_shortfall": "Learning shortfall", "risk": "Retention risk"}),
                    use_container_width=True)
    st.caption("Priority scores are transparent percentile blends, not ML outputs.")

with t4:
    b, mm = m["baseline"], m["main"]
    st.dataframe(pd.DataFrame({"Baseline (logistic)": b, "Beacon (LightGBM)": mm}).T)
    st.caption(f"{m['cv']} | {m['n_rows']} rows | {m['n_countries']} countries | target: {m['target']}")
    frac = st.slider("Share of countries targeted (by risk)", 5, 50, 20, 5) / 100
    k = max(1, int(len(res) * frac))
    top = res.head(k)
    st.metric("Share of out-of-school children covered",
              f"{top['out_of_school'].sum() / res['out_of_school'].sum():.0%}")
    st.metric("Share of truly high-risk countries caught",
              f"{top['actual_high_risk'].sum() / max(res['actual_high_risk'].sum(), 1):.0%}")
    g = gains.melt("frac", var_name="model", value_name="catch_rate")
    st.plotly_chart(px.line(g, x="frac", y="catch_rate", color="model",
                            labels={"frac": "Share targeted", "catch_rate": "High-risk caught"}),
                    use_container_width=True)

with t5:
    budget = st.number_input("Budget (USD millions)", 1.0, 100000.0, 100.0)
    n = st.slider("Number of countries to fund", 3, 40, 10)
    mode = st.radio("Allocate by", ["Retention risk x children", "Curriculum priority x children", "Materials priority"])
    pool = res.copy()
    if mode.startswith("Retention"):
        pool["weight"] = pool["risk"] * pool["out_of_school"]
    elif mode.startswith("Curriculum"):
        pool["weight"] = pool["curriculum_priority"] * pool["out_of_school"]
    else:
        pool["weight"] = pool["materials_priority"]
    pool = pool.sort_values("weight", ascending=False).head(n)
    pool["allocation_musd"] = (budget * pool["weight"] / pool["weight"].sum()).round(2)
    st.dataframe(pool[["Country", "band", "out_of_school", "allocation_musd", "actions"]],
                 use_container_width=True, hide_index=True)
    st.plotly_chart(px.bar(pool, x="Country", y="allocation_musd"), use_container_width=True)

with t6:
    if os.path.exists("shap_summary.png"):
        st.image("shap_summary.png")
    else:
        st.info("SHAP plot not available.")
