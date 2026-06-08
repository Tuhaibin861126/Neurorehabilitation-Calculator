from __future__ import annotations

import json
import math
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st


ROOT = Path(__file__).resolve().parent
MODEL_PATH = ROOT / "model_coefficients.json"
ASSETS = ROOT / "assets"


st.set_page_config(
    page_title="Precision Physiotherapy Calculator",
    layout="wide",
)


@st.cache_data
def load_model() -> dict:
    with MODEL_PATH.open("r", encoding="utf-8") as f:
        return json.load(f)


@st.cache_data
def load_csv(name: str) -> pd.DataFrame:
    path = ASSETS / name
    if not path.exists():
        return pd.DataFrame()
    return pd.read_csv(path)


def sigmoid(x: float) -> float:
    return 1.0 / (1.0 + math.exp(-x))


def linear_predictor(values: dict, coefficients: dict, override_group: int | None = None) -> float:
    group = values["group"] if override_group is None else override_group
    phenotype = values["phenotype"]
    lp = coefficients["intercept"]
    lp += coefficients["group"] * group
    lp += coefficients["ndi_t0"] * values["ndi_t0"]
    lp += coefficients["arm_nprs_t0"] * values["arm_nprs_t0"]
    lp += coefficients["csi_t0"] * values["csi_t0"]
    lp += coefficients["cpm_t0"] * values["cpm_t0"]
    lp += coefficients["paindetect_t0"] * values["paindetect_t0"]
    lp += coefficients["tsk_t0"] * values["tsk_t0"]
    lp += coefficients["jpe_t0"] * values["jpe_t0"]
    lp += coefficients["home_adherence_pct"] * values["home_adherence_pct"]
    lp += coefficients["irritability_high"] * int(values["irritability_high"])
    lp += coefficients["phenotype_mixed"] * int(phenotype == "Mixed")
    lp += coefficients["phenotype_peripheral"] * int(phenotype == "Peripheral")
    return lp


def probability(values: dict, coefficients: dict, override_group: int | None = None) -> float:
    return sigmoid(linear_predictor(values, coefficients, override_group))


def pct(x: float) -> str:
    return f"{x * 100:.0f}%"


def tier(prob: float) -> str:
    if prob >= 0.70:
        return "High probability"
    if prob >= 0.40:
        return "Intermediate probability"
    return "Low probability"


def driver_list(values: dict, guided_prob: float, usual_prob: float) -> list[str]:
    items: list[str] = []
    if guided_prob - usual_prob >= 0.25:
        items.append("The model favors phenotype-guided precision physiotherapy for this profile.")
    if values["phenotype"] == "Central":
        items.append("Central sensitization / modulation impairment is prominent; CSI and CPM are priority follow-up markers.")
    if values["phenotype"] == "Mixed":
        items.append("Mixed phenotype: both mechanical sensitivity and pain-modulation markers matter.")
    if values["irritability_high"]:
        items.append("High irritability supports careful dose selection and slower progression.")
    if values["csi_t0"] >= 40:
        items.append("CSI is elevated and contributes to the mechanistic burden profile.")
    if values["paindetect_t0"] >= 19:
        items.append("painDETECT is high, supporting a neuropathic-pain component.")
    if values["cpm_t0"] < 0.10:
        items.append("CPM is impaired and may be a useful treatment-response marker.")
    if values["home_adherence_pct"] >= 80:
        items.append("High home-exercise adherence contributes favorably to the probability estimate.")
    return items[:5] or ["No dominant high-weight signal is present in the current input profile."]


st.markdown(
    """
    <style>
    .block-container {max-width: 1180px; padding-top: 2rem;}
    .stMetric {background: #f7fafc; border: 1px solid #dbe5ee; border-radius: 8px; padding: 14px 16px;}
    h1, h2, h3 {letter-spacing: 0;}
    </style>
    """,
    unsafe_allow_html=True,
)

model = load_model()
coef = model["coefficients"]

st.title("Precision Physiotherapy Probability Calculator")
st.caption("Endpoint: 12-week combined clinical success after treatment for chronic cervical radicular pain.")

with st.sidebar:
    st.header("Treatment and Stratification")
    strategy_label = st.radio(
        "Treatment strategy",
        ["Phenotype-guided precision physiotherapy", "Usual guideline care"],
        index=0,
    )
    phenotype = st.selectbox("Mechanistic phenotype", ["Central", "Mixed", "Peripheral"], index=1)
    irritability_high = st.radio("High irritability", ["No", "Yes"], index=0)
    home_adherence_pct = st.slider("Home-exercise adherence (%)", 40, 100, 82, 1)

    st.header("Baseline Clinical Measures")
    ndi_t0 = st.slider("NDI baseline (0-100)", 10, 90, 54, 1)
    arm_nprs_t0 = st.slider("Arm pain NPRS baseline (0-10)", 0.0, 10.0, 6.0, 0.1)
    csi_t0 = st.slider("CSI baseline", 0, 100, 42, 1)
    paindetect_t0 = st.slider("painDETECT baseline", 0, 38, 18, 1)
    tsk_t0 = st.slider("TSK baseline", 17, 68, 39, 1)
    jpe_t0 = st.slider("Joint-position error baseline (degrees)", 1.0, 12.0, 5.8, 0.1)
    cpm_t0 = st.slider("CPM baseline", -0.20, 0.40, 0.10, 0.01)

values = {
    "group": 1 if strategy_label.startswith("Phenotype") else 0,
    "phenotype": phenotype,
    "irritability_high": irritability_high == "Yes",
    "home_adherence_pct": home_adherence_pct,
    "ndi_t0": ndi_t0,
    "arm_nprs_t0": arm_nprs_t0,
    "csi_t0": csi_t0,
    "paindetect_t0": paindetect_t0,
    "tsk_t0": tsk_t0,
    "jpe_t0": jpe_t0,
    "cpm_t0": cpm_t0,
}

current_lp = linear_predictor(values, coef)
current_prob = probability(values, coef)
guided_prob = probability(values, coef, override_group=1)
usual_prob = probability(values, coef, override_group=0)
gain = guided_prob - usual_prob

metric_cols = st.columns(4)
metric_cols[0].metric("Current strategy probability", pct(current_prob), tier(current_prob))
metric_cols[1].metric("Phenotype-guided strategy", pct(guided_prob))
metric_cols[2].metric("Usual guideline care", pct(usual_prob))
metric_cols[3].metric("Individualized absolute gain", f"{gain * 100:+.0f}%")

st.progress(max(0.0, min(1.0, current_prob)), text=f"Current probability: {pct(current_prob)}")

left, right = st.columns([1.05, 0.95])

with left:
    st.subheader("Probability Comparison")
    comparison = pd.DataFrame(
        [
            {"Strategy": "Phenotype-guided", "Probability": guided_prob},
            {"Strategy": "Usual guideline care", "Probability": usual_prob},
            {"Strategy": "Absolute gain", "Probability": max(gain, 0)},
        ]
    )
    chart = (
        alt.Chart(comparison)
        .mark_bar(cornerRadius=4)
        .encode(
            x=alt.X("Probability:Q", axis=alt.Axis(format="%"), scale=alt.Scale(domain=[0, 1])),
            y=alt.Y("Strategy:N", sort=None, title=None),
            color=alt.Color("Strategy:N", legend=None, scale=alt.Scale(range=["#256f91", "#7f8b95", "#d8644d"])),
            tooltip=["Strategy:N", alt.Tooltip("Probability:Q", format=".1%")],
        )
        .properties(height=190)
    )
    st.altair_chart(chart, use_container_width=True)

    st.subheader("Current Signal Profile")
    for item in driver_list(values, guided_prob, usual_prob):
        st.write(f"- {item}")

with right:
    st.subheader("Model Summary")
    st.write(f"Model: {model['model_name']}")
    st.write(f"Formula: {model['formula']}")
    st.write(f"Linear predictor: `{current_lp:.3f}`")
    st.write(
        f"Apparent AUC `{model['apparent_auc']:.3f}`, cross-validated AUC "
        f"`{model['cross_validated_auc']:.3f}`, Brier score `{model['brier_score']:.3f}`."
    )

st.divider()

dca = load_csv("decision_curve_enhanced.csv")
calibration = load_csv("calibration_curve_groups.csv")

tab_dca, tab_cal, tab_coef = st.tabs(["Decision Curve", "Calibration", "Coefficients"])

with tab_dca:
    if dca.empty:
        st.info("Decision-curve data file was not found.")
    else:
        plot_df = pd.concat(
            [
                dca[["threshold", "model_net_benefit"]].rename(columns={"model_net_benefit": "net_benefit"}).assign(strategy="Prediction model"),
                dca[["threshold", "treat_all_net_benefit"]].rename(columns={"treat_all_net_benefit": "net_benefit"}).assign(strategy="Treat all"),
                dca[["threshold", "treat_none_net_benefit"]].rename(columns={"treat_none_net_benefit": "net_benefit"}).assign(strategy="Treat none"),
            ],
            ignore_index=True,
        )
        plot_df["net_benefit"] = plot_df["net_benefit"].clip(lower=-0.05, upper=0.32)
        dca_chart = (
            alt.Chart(plot_df)
            .mark_line(point=True)
            .encode(
                x=alt.X("threshold:Q", title="Threshold probability"),
                y=alt.Y("net_benefit:Q", title="Net benefit"),
                color=alt.Color("strategy:N", title=None, scale=alt.Scale(range=["#256f91", "#d8644d", "#37935b"])),
                tooltip=["strategy:N", alt.Tooltip("threshold:Q", format=".2f"), alt.Tooltip("net_benefit:Q", format=".3f")],
            )
            .properties(height=340)
        )
        st.altair_chart(dca_chart, use_container_width=True)

with tab_cal:
    if calibration.empty:
        st.info("Calibration data file was not found.")
    else:
        cal_chart = (
            alt.Chart(calibration)
            .mark_circle(size=110)
            .encode(
                x=alt.X("mean_predicted:Q", title="Mean predicted probability", axis=alt.Axis(format="%")),
                y=alt.Y("observed_rate:Q", title="Observed success rate", axis=alt.Axis(format="%")),
                size=alt.Size("n:Q", title="Participants"),
                tooltip=["bin:N", "n:Q", alt.Tooltip("mean_predicted:Q", format=".2%"), alt.Tooltip("observed_rate:Q", format=".2%")],
            )
            .properties(height=340)
        )
        diagonal = alt.Chart(pd.DataFrame({"x": [0, 1], "y": [0, 1]})).mark_line(strokeDash=[4, 4], color="#8c9aa6").encode(x="x:Q", y="y:Q")
        st.altair_chart(diagonal + cal_chart, use_container_width=True)

with tab_coef:
    coef_df = pd.DataFrame(
        [{"Term": key, "Coefficient": value} for key, value in coef.items()]
    )
    st.dataframe(coef_df, hide_index=True, use_container_width=True)

st.caption("This calculator is intended for research presentation and protocol communication, not for standalone medical decision-making.")
