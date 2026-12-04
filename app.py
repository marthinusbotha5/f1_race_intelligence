"""F1 Race Intelligence | interactive Monza 2024 research dashboard.

Run from the project root:
    streamlit run app.py

The dashboard loads the genuine saved OLS coefficients and processed data.
It does not train models or modify data at runtime.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import streamlit as st

from src.model import LapTimeModel, RACE_LAPS
from src.simulation import simulate_race, Stint
from src.optimisation import optimise_strategies, sensitivity_curve

ROOT = Path(__file__).resolve().parent
MODEL_PATH = ROOT / "data" / "processed" / "advanced_model.npz"
DATA_PATH = ROOT / "data" / "processed" / "monza_2024_regression.pk1"

C = {
    "bg": "#0A0E16", "panel": "#141D2A", "line": "#293548",
    "white": "#F4F5F7", "muted": "#9BA8BA", "red": "#FF425D",
    "hard": "#A3AEC2", "medium": "#F2B64F", "positive": "#6EE7B7",
    "purple": "#A78BFA",
}
COMPOUND_COLOURS = {"HARD": C["hard"], "MEDIUM": C["medium"], "SOFT": C["red"]}

st.set_page_config(
    page_title="F1 Race Intelligence | Monza 2024",
    page_icon="🏎️",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    :root { color-scheme:dark; }
    html,body,[data-testid="stAppViewContainer"] {
        background: #0A0E16 !important;
    }
    [data-testid="stSidebar"] {
        background:#101724 !important;
        border-right:1px solid #283346;
    }
    [data-testid="stHeader"] { background:rgba(10,14,22,.92); }
    .block-container {
        padding-top: 1.1rem;
        padding-bottom: 4rem;
        max-width: 1550px;
    }
    html, p, li { color:#c9d1de; }
    h1,h2,h3,h4 { color:#F4F5F7 !important; letter-spacing:-.025em; }
    h1 { font-size:2.8rem !important; }
    [data-testid="stMetric"] {
        background:linear-gradient(160deg,#172231,#101925);
        border:1px solid #29364a; border-radius:16px;
        padding:18px 18px 14px 18px;
    }
    [data-testid="stMetricLabel"] {color:#a5b1c2}
    [data-testid="stMetricValue"] {color:#f9f9fb;letter-spacing:-.045em;font-weight:750}
    div[data-testid="stTabs"] button {
        font-weight:650;
        letter-spacing:.03em;
    }
    div[data-testid="stTabs"] button[aria-selected="true"] {
        color:#ff6078 !important;
    }
    div[data-testid="stVerticalBlockBorderWrapper"] {
        border-color:#28374a !important;
        border-radius:15px !important;
    }
    .hero {
        padding:40px 42px 34px;
        margin-bottom:24px;
        border-radius:22px;
        background: radial-gradient(circle at 96% 14%,rgba(255,66,93,.19),transparent 30%),
                    linear-gradient(115deg,#192334 0%,#0F1724 70%);
        border:1px solid #314057;
        position:relative; overflow:hidden;
    }
    .hero:before {
        position:absolute;content:"";height:5px;width:155px;top:0;left:42px;
        background:#ff425d;border-radius:0 0 4px 4px;
    }
    .eyebrow {
        font-size:.73rem;color:#ff7186;letter-spacing:.17em;
        font-weight:750;text-transform:uppercase;
    }
    .hero h1 {font-size:3.05rem !important;line-height:1.03;max-width:850px;
        margin:12px 0 14px !important;}
    .hero p {font-size:1.03rem;max-width:760px;line-height:1.7;margin:0;color:#a9b8cb;}
    .hero-bottom {display:flex;gap:9px;margin-top:21px;flex-wrap:wrap}
    .chip {border:1px solid #3c485a;background:#182335;border-radius:99px;
        color:#c5ced9;font-size:.73rem;padding:6px 11px;font-weight:600;}
    .section-label {text-transform:uppercase;letter-spacing:.16em;
        font-size:.72rem;color:#ff6078;font-weight:700;margin:15px 0 0}
    .note {padding:13px 17px;border-left:3px solid #ff425d;
        background:#172130;border-radius:5px 12px 12px 5px;
        color:#b6c2d1;font-size:.84rem;line-height:1.65;margin:8px 0 18px}
    .strategy-label {font-size:.75rem;color:#a5b1c1;font-weight:700;letter-spacing:.09em}
    .legend-dot {width:9px;height:9px;border-radius:50%;display:inline-block;margin-right:7px}
    .report-link {font-size:.85rem;color:#b9c4d4 !important;text-decoration:none;}
    [data-testid="stDataFrame"] { border:1px solid #28374a;border-radius:10px; }
    .small-foot {font-size:.74rem;color:#8795aa;margin-top:2rem;line-height:1.65}
    @media(max-width:850px){
       .hero{padding:28px 22px}
       .hero h1{font-size:2.35rem !important}
    }
    </style>
    """,
    unsafe_allow_html=True
)


@st.cache_resource
def load_model() -> LapTimeModel:
    return LapTimeModel.load(MODEL_PATH)


@st.cache_data(show_spinner=False)
def load_observations() -> pd.DataFrame:
    return pd.read_pickle(DATA_PATH)


@st.cache_data(show_spinner=False)
def get_optimisation(pit_loss: float, min_stint: int):
    return optimise_strategies(load_model(), pit_loss, min_stint)


def human_time(seconds: float) -> str:
    minutes = int(seconds // 60)
    rest = seconds - 60 * minutes
    return f"{minutes:02d}:{rest:05.2f}"


def style_chart(fig: go.Figure, height=370) -> go.Figure:
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor=C["bg"],
        plot_bgcolor=C["panel"],
        font=dict(family="Arial, sans-serif",color="#C7D0DD",size=12),
        margin=dict(l=20,r=22,t=35,b=32),
        height=height,
        hoverlabel=dict(bgcolor="#1D2A3B",font_color="#ffffff"),
        legend=dict(orientation="h",y=1.13,x=0,font_size=11),
    )
    fig.update_xaxes(gridcolor="#29364A",linecolor="#354255",zeroline=False)
    fig.update_yaxes(gridcolor="#29364A",linecolor="#354255",zeroline=False)
    return fig


def strategy_timeline(scores) -> go.Figure:
    fig = go.Figure()
    for row, (label, score) in enumerate(scores):
        start = 0
        for stint in score.strategy:
            fig.add_trace(go.Bar(
                x=[stint.laps],y=[label],base=[start],orientation="h",
                marker_color=COMPOUND_COLOURS[stint.compound],
                marker_line=dict(color=C["panel"],width=2),
                text=[f"{stint.compound} · {stint.laps}L"],
                textposition="inside",
                textfont=dict(color="#131927",size=11),
                showlegend=False,
                hovertemplate=f"{label}<br>{stint.compound}: {stint.laps} laps"
                              f"<br>Race laps {start+1}–{start+stint.laps}<extra></extra>",
            ))
            start += stint.laps
    fig.update_layout(barmode="overlay",xaxis=dict(range=[0,53],title="Race lap"),
                      yaxis=dict(categoryorder="array",categoryarray=[a for a,_ in scores][::-1]))
    return style_chart(fig,height=245)


def laps_plot(one, two) -> go.Figure:
    fig=go.Figure()
    for lab,sim,color in [
        ("One stop",one,C["medium"]),("Two stops",two,C["purple"])
    ]:
        fig.add_trace(go.Scatter(
            x=sim.laps["race_lap"], y=sim.laps["predicted_lap_time"],
            mode="lines",name=lab,line=dict(color=color,width=2.5),
            hovertemplate=f"{lab}<br>Lap %{{x}}<br>%{{y:.3f}} s<extra></extra>",
        ))
    fig.update_layout(xaxis_title="Race lap",yaxis_title="Predicted lap time (s)")
    return style_chart(fig,350)


def gap_plot(one, two):
    difference=(two.laps["cumulative_seconds"]-one.laps["cumulative_seconds"])
    fig=go.Figure()
    fig.add_hline(y=0,line_dash="dash",line_color="#768298")
    fig.add_trace(go.Scatter(
        x=one.laps["race_lap"],y=difference,mode="lines",
        fill="tozeroy",fillcolor="rgba(255,66,93,.13)",
        line=dict(color=C["red"],width=3),
        name="Two-stop minus one-stop",
        hovertemplate="Lap %{x}<br>Gap %{y:+.2f} s<extra></extra>",
    ))
    fig.update_layout(xaxis_title="Race lap",yaxis_title="Cumulative difference (s)",
                      showlegend=False)
    return style_chart(fig,350)


def stop_sensitivity(one_score, two_score, pit_loss):
    curve,threshold=sensitivity_curve(
        one_score,two_score,np.linspace(5,35,121)
    )
    fig=go.Figure()
    fig.add_trace(go.Scatter(
        x=curve["pit_loss"], y=curve["one_stop_total"],
        mode="lines",name="One stop",line=dict(color=C["medium"],width=3)
    ))
    fig.add_trace(go.Scatter(
        x=curve["pit_loss"], y=curve["two_stop_total"],
        mode="lines",name="Two stops",line=dict(color=C["purple"],width=3)
    ))
    fig.add_vline(x=threshold,line_color=C["red"],line_dash="dash",
                  annotation_text=f"Break-even {threshold:.2f}s",
                  annotation_position="top left")
    fig.add_vline(x=pit_loss,line_color="#74859d",line_dash="dot")
    fig.update_layout(xaxis_title="Effective pit-stop loss (s)",
                      yaxis_title="Predicted race time (s)")
    return style_chart(fig,365),curve,threshold


def summary_table(opt):
    rows=[]
    for stop,score in sorted(opt.by_stops.items()):
        rows.append({
            "Strategy": f"{stop} stop{'s' if stop > 1 else ''}",
            "Stints":score.label,
            "Lap total (s)":round(score.lap_seconds,2),
            "Pit total (s)":round(stop*opt.pit_loss,2),
            "Race total (s)":round(score.total_seconds,2)
        })
    return pd.DataFrame(rows)


try:
    model=load_model()
except (FileNotFoundError, ValueError, KeyError) as exc:
    st.error(f"Could not load the saved research model: {exc}")
    st.stop()

with st.sidebar:
    st.markdown("<div class='eyebrow'>CONTROL ROOM / 01</div>", unsafe_allow_html=True)
    st.header("Race parameters")
    pit_loss=st.slider(
        "Effective pit-stop loss",min_value=5.0,max_value=35.0,
        value=22.0,step=0.5,format="%.1f s",
        help="Additional elapsed race time per pit stop; 22s is illustrative."
    )
    min_stint=st.slider(
        "Minimum stint length",5,10,5,
        help="A modelling constraint, not an official race rule."
    )
    st.divider()
    st.markdown("**Reference race**")
    st.caption("2024 Italian Grand Prix · Monza")
    st.caption("53 laps · HARD + MEDIUM · dry-race prototype")
    st.markdown(
        "<div class='note'>Research prototype. Predictions are "
        "model-based, not official race strategy advice. "
        "SOFT is excluded: only one training observation.</div>",
        unsafe_allow_html=True,
    )
    st.caption("Model: Chapter 5 advanced OLS · trained on 744 laps")
    st.caption("Source: OpenF1 historical race data")

optimisation=get_optimisation(float(pit_loss),int(min_stint))
best1=optimisation.by_stops[1]
best2=optimisation.by_stops[2]
sim1=simulate_race(model,best1.strategy,pit_loss,min_stint=min_stint)
sim2=simulate_race(model,best2.strategy,pit_loss,min_stint=min_stint)
advantage=best2.total_seconds-best1.total_seconds

st.markdown(
    """<div class='hero'>
      <div class='eyebrow'>Monza 2024 // Strategy intelligence prototype</div>
      <h1>RACE INTELLIGENCE<br>DRIVEN BY DATA.</h1>
      <p>From regression mathematics to lap-time forecasts and exhaustive
      pit-stop strategy search. Explore what the model predicts, why it
      predicts it, and where its assumptions matter.</p>
      <div class='hero-bottom'>
       <span class='chip'>53 LAP RACE</span>
       <span class='chip'>HARD + MEDIUM</span>
       <span class='chip'>4,768 CANDIDATES AT DEFAULT SETTINGS</span>
       <span class='chip'>INDEPENDENT ML PROJECT</span>
      </div>
    </div>""",
    unsafe_allow_html=True,
)

st.markdown("<div class='section-label'>01 // Optimal strategy overview</div>", unsafe_allow_html=True)
k1,k2,k3,k4=st.columns(4)
k1.metric("Fastest strategy",f"{optimisation.best.stops} STOP")
k2.metric("Predicted total",human_time(optimisation.best.total_seconds))
k3.metric("One-stop advantage",f"{advantage:+.2f} s",
          help="Positive = one stop faster; negative = two stops faster.")
k4.metric("Strategies searched",f"{optimisation.count:,}")

lab,strat_lab,model_lab=st.tabs([
    "STRATEGY LAB","LAP INTELLIGENCE","MODEL RESEARCH"
])
with lab:
    st.markdown("### The strategy decision")
    st.markdown(
        "<div class='note'>Predicted optimum under the selected pit-loss "
        "and minimum-stint assumptions. Multiple compound orders can be "
        "mathematically tied because the fitted model does not include "
        "traffic or changing track position.</div>",
        unsafe_allow_html=True
    )
    st.plotly_chart(
        strategy_timeline([("BEST ONE STOP",best1),("BEST TWO STOPS",best2)]),
        width="stretch",key="stints"
    )
    st.dataframe(summary_table(optimisation),hide_index=True,width="stretch")
    v1,v2=st.columns(2)
    with v1:
        st.markdown("#### Predicted lap evolution")
        st.plotly_chart(laps_plot(sim1,sim2),width="stretch",key="laps")
    with v2:
        st.markdown("#### Cumulative time gap")
        st.plotly_chart(gap_plot(sim1,sim2),width="stretch",key="gap")
        st.caption("Positive gap = one-stop ahead, including pit losses after the corresponding laps.")
    st.markdown("### Strategy sensitivity")
    sensfig, sensdf, threshold=stop_sensitivity(best1,best2,pit_loss)
    st.plotly_chart(sensfig,width="stretch",key="sensitivity")
    st.caption(
        f"Break-even pit penalty: **{threshold:.2f} s**. "
        "Below it the two-stop option wins; above it the one-stop option wins."
    )
    st.download_button(
        "Export sensitivity data · CSV",
        data=sensdf.to_csv(index=False),file_name="f1_pit_loss_sensitivity.csv",
        mime="text/csv",width="content"
    )
    st.divider()
    st.markdown("### Build a custom strategy")
    st.caption("Compare your own pit-stop choice with the optimal plan.")
    manual_stops=st.radio("Number of stops",options=[1,2],
                          horizontal=True,key="manual_stops")
    if manual_stops==1:
        pit_after=st.slider("Pit after race lap",min_stint,53-min_stint,28)
        lengths=[pit_after,53-pit_after]
    else:
        a,b=st.columns(2)
        with a:
            pit_after_1=st.slider("First pit after lap",min_stint,53-2*min_stint,15)
        with b:
            pit_after_2=st.slider(
                "Second pit after lap",
                pit_after_1+min_stint,53-min_stint,
                max(pit_after_1+min_stint,min(34,53-min_stint))
            )
        lengths=[pit_after_1,pit_after_2-pit_after_1,53-pit_after_2]
    stcols=st.columns(len(lengths))
    strategy=[]
    for i,(col,length) in enumerate(zip(stcols,lengths)):
        with col:
            compound=st.selectbox(
                f"Stint {i+1} · {length} laps",
                ("HARD","MEDIUM"),
                index=i%2,
                key=f"compound_{manual_stops}_{i}"
            )
            strategy.append(Stint(compound,length))
    if len({s.compound for s in strategy})<2:
        st.warning("Dry-weather strategies must use both HARD and MEDIUM.")
    else:
        custom=simulate_race(model,strategy,pit_loss,min_stint=min_stint)
        st.markdown(
            f"**Your strategy:** {human_time(custom.total_seconds)} "
            f"({custom.total_seconds-optimisation.best.total_seconds:+.2f} s "
            "relative to the model optimum)"
        )
        table=custom.laps.copy()
        st.download_button(
            "Export custom strategy laps · CSV",
            data=table.to_csv(index=False),
            file_name="f1_custom_strategy_laps.csv",mime="text/csv"
        )

with strat_lab:
    st.markdown("### Inspect the lap-time model")
    st.caption(
        "Hold race lap fixed to examine the modelled effect of tyre age "
        "and compound. This is not a simulation of a complete stint."
    )
    col1,col2=st.columns(2)
    with col1:
        analysis_lap=st.slider("Race lap to inspect",1,53,35,key="analysis_lap")
    max_age = min(42, analysis_lap - 1)
    with col2:
        if max_age == 0:
            analysis_age = 0
            st.caption("Tyre age at start of lap is 0.")
        else:
            analysis_age = st.slider(
                "Tyre age at start of lap", 0, max_age, min(10, max_age),
                key="analysis_age",
            )
    pred_h=model.predict_lap(analysis_lap,analysis_age,"HARD")
    pred_m=model.predict_lap(analysis_lap,analysis_age,"MEDIUM")
    h1,h2,h3=st.columns(3)
    h1.metric("HARD predicted",f"{pred_h:.3f} s")
    h2.metric("MEDIUM predicted",f"{pred_m:.3f} s")
    h3.metric("MEDIUM - HARD",f"{pred_m-pred_h:+.3f} s")
    ages=np.arange(max_age+1)
    fig=go.Figure()
    for compound,color in [("HARD",C["hard"]),("MEDIUM",C["medium"])]:
        times=model.predict_many(
            np.full(ages.shape,analysis_lap),
            ages,compound
        )
        fig.add_trace(go.Scatter(
            x=ages,y=times,mode="lines",
            line=dict(color=color,width=3),name=compound
        ))
    fig.update_layout(xaxis_title="Tyre age at start of lap",
                      yaxis_title="Predicted lap duration (s)")
    st.plotly_chart(style_chart(fig,430),width="stretch",key="forecast")
    st.markdown("#### What the regression is estimating")
    st.latex(
        r"\hat{t}=\beta_0+\beta_1 A+\beta_2 R+\beta_3 M"
        r"+\beta_4 S+\beta_5 A^2+\beta_6(AM)"
    )
    st.markdown(
        "<div class='note'>The plotted differences are observational "
        "model associations, not controlled estimates of tyre compound "
        "performance. All plots use the saved seven-feature model.</div>",
        unsafe_allow_html=True
    )

with model_lab:
    st.markdown("### From first principles to model validation")
    st.markdown(
        "The numerical results below come from the original project notebooks. "
        "Chapter 4 scores are **in-sample**; Chapter 5 scores use the "
        "driver-stint-grouped 744/183 split."
    )
    d1,d2,d3,d4=st.columns(4)
    d1.metric("Monza modelling laps","927")
    d2.metric("Drivers","20")
    d3.metric("Held-out test laps","183")
    d4.metric("Advanced test RMSE","0.9325 s")
    st.markdown("#### Model development — training-set fit")
    dev=pd.DataFrame([
        ["Simple regression",1.2479,0.0022,0.0011],
        ["Race progression",0.8970,0.4845,0.4833],
        ["Tyre compound",0.8876,0.4952,0.4930],
        ["Driver effects",0.5715,0.7907,0.7854],
        ["Polynomial",0.5698,0.7919,0.7864],
        ["Interaction",0.5682,0.7931,0.7874],
    ],columns=["Model","Training RMSE","R²","Adjusted R²"])
    st.dataframe(dev,hide_index=True,width="stretch")
    st.markdown("#### Stint-held-out evaluation")
    hold=pd.DataFrame([
        ["Tyre age only",1.1678,1.5318,0.0033,-0.0050],
        ["Advanced (no driver dummies)",0.8845,0.9325,0.4282,0.6275],
    ],columns=["Model","Train RMSE","Test RMSE","Train R²","Test R²"])
    st.dataframe(hold,hide_index=True,width="stretch")
    st.markdown("#### Actual processed race observations")
    try:
        data=load_observations()
        fig2=px.scatter(
            data,
            x="tyre_age",y="lap_duration",color="compound",
            color_discrete_map=COMPOUND_COLOURS,
            hover_data=["driver_number","lap_number"],
            opacity=0.42,
            labels={"tyre_age":"Tyre age (laps)",
                    "lap_duration":"Recorded lap duration (s)"},
        )
        st.plotly_chart(style_chart(fig2,425),width="stretch",key="actual_data")
        st.caption(
            "927 filtered laps: HARD 685, MEDIUM 241, SOFT 1. "
            "SOFT omitted from the simulator because it is unsupported."
        )
    except (OSError,ValueError) as exc:
        st.info(f"Processed data unavailable: {exc}")
    with st.expander("Methodology, limitations and responsible interpretation",expanded=True):
        st.markdown(
            """
            - **Source**: historical Monza 2024 race timing and stint
              records obtained via OpenF1.
            - **Research method**: manual OLS derivation and implementation,
              categorical variables, quadratic tyre age and interactions.
            - **Evaluation**: grouped holdout by driver + stint. Results
              represent unseen stints in **the same race**.
            - **Preprocessing caveat**: a global outlier threshold was
              calculated before splitting, so held-out metrics are preliminary.
            - **Pit-stop cost**: 22 seconds is an illustrative additional
              race-time cost, not an independently established Monza value.
            - **Physical limitations**: no traffic, weather, safety-car,
              tyre inventory, driver strategy response or variable pit loss.
            - **Statistical limitations**: tyre choice was observational,
              there is only one SOFT lap, and predicted strategy differences
              are not calibrated uncertainty intervals.
            """
        )

st.markdown(
    "<div class='small-foot'>F1 RACE INTELLIGENCE · INDEPENDENT RESEARCH PROJECT"
    "<br>Historical data: OpenF1 · Monza 2024 · Not affiliated with Formula 1 "
    "or its teams. Predictions are exploratory and depend on stated assumptions."
    "</div>",
    unsafe_allow_html=True
)
