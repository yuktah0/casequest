import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import time

st.set_page_config(page_title="Playwell | Fulfilment Intelligence", page_icon="◈", layout="wide")

# CaseQuest dashboard palette
NAVY, NAVY2 = "#0F2537", "#1B3B5A"
SLATE, MUTED, BG = "#334155", "#64748B", "#F1F5F9"
BLUE, TEAL, AMBER, RED, GREEN = "#1D4ED8", "#0D9488", "#D97706", "#DC2626", "#16A34A"
BORDER = "#E2E8F0"

st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&display=swap');
html,body,[class*="css"]{{font-family:'DM Sans',sans-serif}}
.stApp{{background:{BG};color:#0F172A}}
.block-container{{padding-top:1.2rem;max-width:1500px}}
section[data-testid="stSidebar"]{{background:white;border-right:1px solid {BORDER}}}
.hero{{background:{NAVY};color:white;padding:24px 28px;border-radius:11px;border-bottom:4px solid {BLUE};margin-bottom:18px}}
.hero h1{{font-size:25px;margin:0 0 5px;font-weight:800}}
.hero p{{color:#CBD5E1;margin:0;font-size:13px}}
.kicker{{color:{MUTED};font-size:11px;font-weight:800;letter-spacing:1px;text-transform:uppercase;margin:18px 0 9px}}
.tile{{background:white;border:1px solid {BORDER};border-top:3px solid {NAVY2};border-radius:9px;padding:14px 16px;min-height:98px}}
.tlabel{{color:{MUTED};font-size:10px;font-weight:800;letter-spacing:.6px;text-transform:uppercase}}
.tvalue{{color:{NAVY};font-size:24px;font-weight:800;margin-top:5px}}
.tnote{{color:{MUTED};font-size:11px;margin-top:2px}}
.panel{{background:white;border:1px solid {BORDER};border-radius:10px;padding:17px 19px;margin-bottom:14px}}
.panel h3{{color:{NAVY};font-size:16px;margin:0 0 10px}}
.alert{{background:#EFF6FF;border:1px solid #BFDBFE;border-radius:8px;padding:14px;color:{NAVY};font-size:13px;line-height:1.55}}
.stButton>button{{background:{NAVY};color:white;border:1px solid {NAVY};border-radius:7px;font-weight:700}}
.stButton>button:hover{{background:{NAVY2};color:white}}
</style>
""", unsafe_allow_html=True)

# Verified historical aggregates from Stage 4/5 analysis
H = {
 "First Class": {"orders":9602,"late":100.00,"scheduled":1.00,"actual":2.00,"variance":1.00,"recommend":2},
 "Second Class":{"orders":12256,"late":79.99,"scheduled":2.00,"actual":4.00,"variance":2.00,"recommend":4},
 "Same Day":{"orders":3407,"late":48.37,"scheduled":0.00,"actual":0.48,"variance":0.48,"recommend":None},
 "Standard Class":{"orders":37630,"late":39.85,"scheduled":4.00,"actual":3.99,"variance":-0.01,"recommend":4}
}
MODES = list(H.keys())

def assess(mode, placed):
    x = H[mode]
    if mode == "Same Day":
        if placed.hour < 12:
            days, reason, flag, level = 0, "Before-noon orders historically followed a same-day fulfilment pattern.", "Historical pattern broadly aligned", "Normal"
        else:
            days, reason, flag, level = 1, "Afternoon and evening orders historically took 1 day, while the scheduled commitment was 0 days.", "Post-noon cutoff exception", "Review"
    else:
        days = x["recommend"]
        reason = f"Historical average actual duration was {x['actual']:.2f} days against a scheduled commitment of {x['scheduled']:.2f} days."
        if mode == "First Class":
            flag, level = "Significant promise mismatch", "High"
        elif mode == "Second Class":
            flag, level = "Promise mismatch identified", "Review"
        else:
            flag, level = "Historical baseline broadly aligned", "Normal"
    return days, reason, flag, level

def tile(label, value, note, accent=NAVY2):
    st.markdown(f'<div class="tile" style="border-top-color:{accent}"><div class="tlabel">{label}</div><div class="tvalue">{value}</div><div class="tnote">{note}</div></div>', unsafe_allow_html=True)

# Sidebar order simulator
st.sidebar.markdown(f"<h2 style='color:{NAVY};margin-bottom:0'>Order assessment</h2>", unsafe_allow_html=True)
st.sidebar.caption("Assess a hypothetical order using historical fulfilment patterns.")
mode = st.sidebar.selectbox("Shipping mode", MODES)
placed = st.sidebar.time_input("Order placement time", value=time(10,30), step=900)
order_id = st.sidebar.text_input("Order reference (optional)", "PW-DEMO-001")
st.sidebar.markdown("---")
st.sidebar.caption("Historical decision-support prototype. Not connected to live fulfilment systems.")

days, reason, flag, level = assess(mode, placed)
promise = "Same day (0 days)" if days == 0 else f"{days} day(s)"
x = H[mode]

st.markdown(f"""<div class="hero"><h1>PLAYWELL | Fulfilment Intelligence</h1>
<p>Technology-enabled decision support · Historical SLA patterns · Promise recommendation & exception monitoring</p></div>""", unsafe_allow_html=True)

st.markdown('<div class="kicker">Decision overview</div>', unsafe_allow_html=True)
cols = st.columns(4)
with cols[0]: tile("Selected shipping mode",mode,f"{x['orders']:,} evaluated orders",BLUE)
with cols[1]: tile("Historical late rate",f"{x['late']:.2f}%","Mode-level order late rate",RED if x["late"]>=70 else AMBER)
with cols[2]: tile("Historical actual duration",f"{x['actual']:.2f} days",f"Scheduled: {x['scheduled']:.2f} days",TEAL)
with cols[3]: tile("Recommended commitment",promise,"Historical-pattern recommendation",GREEN)

st.markdown('<div class="kicker">Order-level recommendation</div>', unsafe_allow_html=True)
left,right = st.columns([1.2,1])
with left:
    st.markdown('<div class="panel"><h3>Recommendation engine output</h3>',unsafe_allow_html=True)
    st.markdown(f'<div class="alert"><b>{flag.upper()}</b><br><span style="font-size:21px;font-weight:800">{promise} recommended</span><br>{reason}</div>',unsafe_allow_html=True)
    st.write("")
    st.write(f"**Order reference:** `{order_id or 'Not supplied'}`")
    st.write(f"**Shipping mode:** {mode}")
    st.write(f"**Placement time:** {placed.strftime('%H:%M')}")
    st.write(f"**Exception classification:** {level}")
    st.markdown('</div>',unsafe_allow_html=True)
with right:
    st.markdown('<div class="panel"><h3>Promise comparison</h3>',unsafe_allow_html=True)
    compare = pd.DataFrame({"Measure":["Scheduled promise","Recommended promise","Historical actual"],"Days":[x["scheduled"],days,x["actual"]]})
    fig = px.bar(compare,x="Measure",y="Days",color="Measure",text="Days",color_discrete_sequence=[BLUE,TEAL,AMBER])
    fig.update_traces(texttemplate="%{text:.2f}",textposition="outside",cliponaxis=False)
    fig.update_layout(height=270,margin=dict(l=5,r=5,t=15,b=5),showlegend=False,plot_bgcolor="white",paper_bgcolor="white",font=dict(family="DM Sans",color=SLATE,size=11),yaxis=dict(title="Days",rangemode="tozero",gridcolor=BORDER),xaxis_title="")
    st.plotly_chart(fig,use_container_width=True)
    st.markdown('</div>',unsafe_allow_html=True)

st.markdown('<div class="kicker">Historical fulfilment intelligence</div>',unsafe_allow_html=True)
hist = pd.DataFrame([{"Shipping mode":m,"Orders":H[m]["orders"],"Late rate (%)":H[m]["late"],"Scheduled days":H[m]["scheduled"],"Actual days":H[m]["actual"],"SLA variance (days)":H[m]["variance"]} for m in MODES])
a,b = st.columns([1.05,1])
with a:
    st.markdown('<div class="panel"><h3>Late-delivery rate by shipping mode</h3>',unsafe_allow_html=True)
    f = px.bar(hist,x="Shipping mode",y="Late rate (%)",color="Late rate (%)",text="Late rate (%)",color_continuous_scale=["#BFD8D5","#F2C879","#C96B68"])
    f.update_traces(texttemplate="%{text:.2f}%",textposition="outside",cliponaxis=False)
    f.update_layout(height=330,margin=dict(l=5,r=5,t=15,b=5),coloraxis_showscale=False,plot_bgcolor="white",paper_bgcolor="white",font=dict(family="DM Sans",color=SLATE,size=11),yaxis=dict(range=[0,115],title="Late orders (%)",gridcolor=BORDER),xaxis_title="")
    st.plotly_chart(f,use_container_width=True)
    st.markdown('</div>',unsafe_allow_html=True)
with b:
    st.markdown('<div class="panel"><h3>Mode-level performance table</h3>',unsafe_allow_html=True)
    st.dataframe(hist.style.format({"Late rate (%)":"{:.2f}%","Scheduled days":"{:.2f}","Actual days":"{:.2f}","SLA variance (days)":"{:+.2f}"}),use_container_width=True,hide_index=True,height=300)
    st.markdown('</div>',unsafe_allow_html=True)

st.markdown('<div class="kicker">Exception management</div>',unsafe_allow_html=True)
exceptions = [
 ("First Class","100.00% late against a 1-day promise; actual duration averaged 2 days.","High",RED),
 ("Second Class","79.99% late against a 2-day promise; actual duration averaged 4 days.","Review",AMBER),
 ("Same Day · Post-noon","Afternoon/evening orders historically took 1 day against a 0-day commitment.","Review",AMBER),
 ("Standard Class","39.85% late; actual duration averaged 3.99 days against 4 scheduled days.","Monitor",TEAL)
]
cs=st.columns(4)
for col,(name,detail,label,color) in zip(cs,exceptions):
    with col:
        st.markdown(f'<div class="panel" style="height:175px;border-top:3px solid {color}"><div style="font-size:10px;font-weight:800;color:{color};letter-spacing:.7px">{label.upper()}</div><h3 style="margin-top:8px">{name}</h3><div style="font-size:12px;color:{SLATE};line-height:1.5">{detail}</div></div>',unsafe_allow_html=True)

st.markdown('<div class="kicker">Governance & pilot recommendation</div>',unsafe_allow_html=True)
p,q=st.columns(2)
with p:
    st.markdown(f'<div class="panel"><h3>Suggested low-risk pilot</h3><ol style="padding-left:18px;color:{SLATE};font-size:13px;line-height:1.8"><li>Run recommendations in shadow mode before changing customer-facing promises.</li><li>Compare recommended promises with actual delivery outcomes on a defined sample.</li><li>Use a controlled holdout pilot before wider rollout.</li><li>Review promise accuracy and breach rates by shipping mode regularly.</li></ol></div>',unsafe_allow_html=True)
with q:
    st.markdown(f'<div class="panel"><h3>Scope and limitations</h3><ul style="padding-left:18px;color:{SLATE};font-size:13px;line-height:1.8"><li>Uses historical aggregates, not live order-level prediction.</li><li>No live inventory, warehouse capacity, dispatch timestamps or carrier tracking.</li><li>Promise recalibration does not itself shorten physical transit time.</li><li>Business impact must be measured through a pilot; savings and conversion gains are not assumed.</li></ul></div>',unsafe_allow_html=True)

st.markdown(f'<div style="border-top:1px solid {BORDER};padding-top:12px;margin-top:10px;display:flex;justify-content:space-between;color:{MUTED};font-size:10px;flex-wrap:wrap"><span>PLAYWELL FULFILMENT INTELLIGENCE · CASEQUEST STAGE 7</span><span>Historical basis: 62,895 evaluated orders · 180,519 order-item records</span></div>',unsafe_allow_html=True)
