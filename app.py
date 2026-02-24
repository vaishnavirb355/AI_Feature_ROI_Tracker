import streamlit as st
import pandas as pd
import json
import requests
from datetime import datetime, timedelta
import random

# ─────────────────────────────────────────────
# Page Config
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="AI ROI Tracker",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ─────────────────────────────────────────────
# Custom CSS
# ─────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Mono:wght@400;700&family=DM+Sans:wght@300;400;500;600&display=swap');

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}

h1, h2, h3 {
    font-family: 'Space Mono', monospace;
}

.stApp {
    background: #0a0e1a;
    color: #e0e6f0;
}

.metric-card {
    background: linear-gradient(135deg, #111827 0%, #1a2235 100%);
    border: 1px solid #1e3a5f;
    border-radius: 12px;
    padding: 20px;
    margin: 8px 0;
}

.roi-positive { color: #00e5a0; font-weight: 600; }
.roi-negative { color: #ff4d6d; font-weight: 600; }
.roi-neutral  { color: #f5a623; font-weight: 600; }

.badge {
    display: inline-block;
    padding: 3px 10px;
    border-radius: 20px;
    font-size: 12px;
    font-weight: 600;
}
.badge-live    { background: #003d26; color: #00e5a0; border: 1px solid #00e5a0; }
.badge-pilot   { background: #3d2a00; color: #f5a623; border: 1px solid #f5a623; }
.badge-planned { background: #1a1a3d; color: #818cf8; border: 1px solid #818cf8; }

.insight-box {
    background: linear-gradient(135deg, #0f172a 0%, #1e1b4b 100%);
    border-left: 3px solid #818cf8;
    border-radius: 0 12px 12px 0;
    padding: 16px 20px;
    margin: 12px 0;
    font-size: 14px;
    line-height: 1.7;
}

.header-tag {
    font-family: 'Space Mono', monospace;
    font-size: 11px;
    color: #818cf8;
    letter-spacing: 3px;
    text-transform: uppercase;
    margin-bottom: 4px;
}

.big-number {
    font-family: 'Space Mono', monospace;
    font-size: 36px;
    font-weight: 700;
    color: #00e5a0;
}

div[data-testid="stSidebar"] {
    background: #080c16;
    border-right: 1px solid #1e3a5f;
}

.stButton > button {
    background: linear-gradient(135deg, #4f46e5, #7c3aed);
    color: white;
    border: none;
    border-radius: 8px;
    font-family: 'Space Mono', monospace;
    font-size: 13px;
    padding: 10px 20px;
    width: 100%;
}

.stButton > button:hover {
    background: linear-gradient(135deg, #6366f1, #9333ea);
    transform: translateY(-1px);
}

.stSelectbox > div, .stTextInput > div {
    background: #111827;
    border: 1px solid #1e3a5f;
    border-radius: 8px;
    color: #e0e6f0;
}

hr {
    border-color: #1e3a5f;
}
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# Mock Data
# ─────────────────────────────────────────────
PRODUCTS = {
    "REA Group – PropTrack AI": {
        "description": "AI-powered property valuation and recommendation platform",
        "features": [
            {"name": "AI Property Valuation", "status": "Live", "launched": "2024-03-01",
             "cost_monthly": 12000, "revenue_impact": 85000, "time_saved_hrs": 320,
             "adoption_rate": 78, "satisfaction": 4.3, "category": "Core AI"},
            {"name": "Smart Search Ranking", "status": "Live", "launched": "2024-05-15",
             "cost_monthly": 8000, "revenue_impact": 62000, "time_saved_hrs": 0,
             "adoption_rate": 91, "satisfaction": 4.6, "category": "Discovery"},
            {"name": "AI Suburb Insights", "status": "Pilot", "launched": "2024-10-01",
             "cost_monthly": 5000, "revenue_impact": 18000, "time_saved_hrs": 140,
             "adoption_rate": 34, "satisfaction": 4.1, "category": "Analytics"},
            {"name": "Chatbot Agent", "status": "Pilot", "launched": "2024-11-01",
             "cost_monthly": 7500, "revenue_impact": 9000, "time_saved_hrs": 600,
             "adoption_rate": 22, "satisfaction": 3.7, "category": "Engagement"},
            {"name": "Automated Listing Description", "status": "Live", "launched": "2024-01-10",
             "cost_monthly": 3500, "revenue_impact": 28000, "time_saved_hrs": 480,
             "adoption_rate": 65, "satisfaction": 4.4, "category": "Content AI"},
            {"name": "Predictive Lead Scoring", "status": "Planned", "launched": None,
             "cost_monthly": 9000, "revenue_impact": 0, "time_saved_hrs": 0,
             "adoption_rate": 0, "satisfaction": 0, "category": "Sales AI"},
        ]
    },
    "NAB – Virtual Banking Assistant": {
        "description": "AI-powered customer support and financial advisory assistant",
        "features": [
            {"name": "Intent Classification Engine", "status": "Live", "launched": "2023-11-01",
             "cost_monthly": 15000, "revenue_impact": 95000, "time_saved_hrs": 800,
             "adoption_rate": 82, "satisfaction": 4.2, "category": "Core AI"},
            {"name": "Fraud Detection AI", "status": "Live", "launched": "2024-02-01",
             "cost_monthly": 22000, "revenue_impact": 180000, "time_saved_hrs": 200,
             "adoption_rate": 100, "satisfaction": 4.8, "category": "Risk AI"},
            {"name": "Document OCR + Extraction", "status": "Live", "launched": "2024-06-01",
             "cost_monthly": 11000, "revenue_impact": 44000, "time_saved_hrs": 560,
             "adoption_rate": 71, "satisfaction": 4.0, "category": "Document AI"},
            {"name": "Personalised Nudges", "status": "Pilot", "launched": "2024-09-15",
             "cost_monthly": 6000, "revenue_impact": 12000, "time_saved_hrs": 0,
             "adoption_rate": 29, "satisfaction": 3.9, "category": "Personalisation"},
        ]
    },
    "Qantas – Travel Intelligence Platform": {
        "description": "AI features across booking, loyalty, and customer experience",
        "features": [
            {"name": "Dynamic Pricing AI", "status": "Live", "launched": "2023-08-01",
             "cost_monthly": 28000, "revenue_impact": 320000, "time_saved_hrs": 0,
             "adoption_rate": 100, "satisfaction": 4.5, "category": "Revenue AI"},
            {"name": "AI Disruption Manager", "status": "Live", "launched": "2024-04-01",
             "cost_monthly": 14000, "revenue_impact": 75000, "time_saved_hrs": 1200,
             "adoption_rate": 95, "satisfaction": 4.4, "category": "Ops AI"},
            {"name": "Loyalty Recommendation Engine", "status": "Pilot", "launched": "2024-08-01",
             "cost_monthly": 9000, "revenue_impact": 22000, "time_saved_hrs": 0,
             "adoption_rate": 41, "satisfaction": 4.0, "category": "Personalisation"},
            {"name": "AI Cabin Crew Assistant", "status": "Planned", "launched": None,
             "cost_monthly": 18000, "revenue_impact": 0, "time_saved_hrs": 0,
             "adoption_rate": 0, "satisfaction": 0, "category": "Ops AI"},
        ]
    }
}

# ─────────────────────────────────────────────
# Ollama Helper
# ─────────────────────────────────────────────
def ask_ollama(prompt: str, model: str = "llama3.2:latest") -> str:
    try:
        response = requests.post(
            "http://localhost:11434/api/generate",
            json={"model": model, "prompt": prompt, "stream": False},
            timeout=60
        )
        if response.status_code == 200:
            return response.json().get("response", "No response from model.")
        return f"⚠️ Ollama returned status {response.status_code}"
    except requests.exceptions.ConnectionError:
        return "⚠️ Cannot connect to Ollama. Make sure it's running with: `ollama serve`"
    except Exception as e:
        return f"⚠️ Error: {str(e)}"

# ─────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────
def compute_roi(cost, revenue, time_saved):
    value = revenue + (time_saved * 80)  # $80/hr blended rate
    if cost == 0:
        return 0
    return round(((value - cost) / cost) * 100, 1)

def status_badge(status):
    cls = {"Live": "badge-live", "Pilot": "badge-pilot", "Planned": "badge-planned"}.get(status, "badge-pilot")
    return f'<span class="badge {cls}">{status}</span>'

# ─────────────────────────────────────────────
# Sidebar
# ─────────────────────────────────────────────
with st.sidebar:
    st.markdown('<div class="header-tag">// AI ROI TRACKER</div>', unsafe_allow_html=True)
    st.markdown("## 📊 Navigation")
    
    view = st.radio("Select View", [
        "🏠 Portfolio Overview",
        "🔍 Product Deep Dive",
        "✨ Feature-Level Analysis",
        "🤖 AI Insights (Ollama)"
    ])
    
    st.markdown("---")
    st.markdown("**Ollama Model**")
    ollama_model = st.text_input("Model name", value="llama3.2:latest")
    
    st.markdown("---")
    st.markdown("**About**")
    st.caption("Built with Streamlit + Ollama (llama3.2). Demonstrates AI PM thinking: feature ROI, adoption tracking, and AI-generated product insights.")

# ─────────────────────────────────────────────
# View 1: Portfolio Overview
# ─────────────────────────────────────────────
if view == "🏠 Portfolio Overview":
    st.markdown('<div class="header-tag">// PORTFOLIO OVERVIEW</div>', unsafe_allow_html=True)
    st.markdown("# AI Feature ROI Tracker")
    st.markdown("*Track the business impact of AI features across your product portfolio*")
    st.markdown("---")

    # Summary metrics
    all_features = []
    for product, data in PRODUCTS.items():
        for f in data["features"]:
            f["product"] = product
            all_features.append(f)

    df = pd.DataFrame(all_features)
    live = df[df["status"] == "Live"]
    pilot = df[df["status"] == "Pilot"]
    planned = df[df["status"] == "Planned"]

    total_revenue = live["revenue_impact"].sum()
    total_cost = live["cost_monthly"].sum()
    total_time = live["time_saved_hrs"].sum()
    total_value = total_revenue + (total_time * 80)
    portfolio_roi = round(((total_value - total_cost) / total_cost) * 100, 1) if total_cost else 0

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown(f'<div class="metric-card"><div class="header-tag">MONTHLY REVENUE IMPACT</div><div class="big-number">${total_revenue/1000:.0f}K</div><div style="color:#6b7280;font-size:13px">across live features</div></div>', unsafe_allow_html=True)
    with col2:
        st.markdown(f'<div class="metric-card"><div class="header-tag">PORTFOLIO ROI</div><div class="big-number">{portfolio_roi}%</div><div style="color:#6b7280;font-size:13px">value vs cost</div></div>', unsafe_allow_html=True)
    with col3:
        st.markdown(f'<div class="metric-card"><div class="header-tag">HOURS SAVED / MONTH</div><div class="big-number">{total_time:,}</div><div style="color:#6b7280;font-size:13px">operational efficiency</div></div>', unsafe_allow_html=True)
    with col4:
        st.markdown(f'<div class="metric-card"><div class="header-tag">FEATURES TRACKED</div><div class="big-number">{len(df)}</div><div style="color:#6b7280;font-size:13px">{len(live)} live · {len(pilot)} pilot · {len(planned)} planned</div></div>', unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("### Product Portfolio Summary")

    for product, data in PRODUCTS.items():
        feats = pd.DataFrame(data["features"])
        live_feats = feats[feats["status"] == "Live"]
        p_revenue = live_feats["revenue_impact"].sum()
        p_cost = live_feats["cost_monthly"].sum()
        p_time = live_feats["time_saved_hrs"].sum()
        p_roi = compute_roi(p_cost, p_revenue, p_time)
        roi_class = "roi-positive" if p_roi > 0 else "roi-negative"

        with st.expander(f"**{product}** — {data['description']}", expanded=False):
            c1, c2, c3 = st.columns(3)
            c1.metric("Monthly Revenue Impact", f"${p_revenue/1000:.0f}K")
            c2.metric("Portfolio ROI", f"{p_roi}%")
            c3.metric("Features", f"{len(feats)} total · {len(live_feats)} live")

            rows = []
            for _, f in feats.iterrows():
                roi = compute_roi(f["cost_monthly"], f["revenue_impact"], f["time_saved_hrs"])
                rows.append({
                    "Feature": f["name"],
                    "Status": f["status"],
                    "Category": f["category"],
                    "Monthly Cost": f"${f['cost_monthly']:,}",
                    "Revenue Impact": f"${f['revenue_impact']:,}",
                    "ROI %": f"{roi}%" if f["status"] != "Planned" else "—",
                    "Adoption %": f"{f['adoption_rate']}%" if f["adoption_rate"] > 0 else "—",
                    "CSAT": f"⭐ {f['satisfaction']}" if f["satisfaction"] > 0 else "—",
                })
            st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)

# ─────────────────────────────────────────────
# View 2: Product Deep Dive
# ─────────────────────────────────────────────
elif view == "🔍 Product Deep Dive":
    st.markdown('<div class="header-tag">// PRODUCT DEEP DIVE</div>', unsafe_allow_html=True)
    st.markdown("# Product-Level Analysis")
    st.markdown("---")

    selected_product = st.selectbox("Select a Product", list(PRODUCTS.keys()))
    data = PRODUCTS[selected_product]
    feats = pd.DataFrame(data["features"])

    live_f = feats[feats["status"] == "Live"]
    pilot_f = feats[feats["status"] == "Pilot"]

    st.markdown(f"### {selected_product}")
    st.caption(data["description"])

    col1, col2, col3, col4 = st.columns(4)
    total_rev = live_f["revenue_impact"].sum()
    total_cost = live_f["cost_monthly"].sum()
    total_hrs = live_f["time_saved_hrs"].sum()
    roi = compute_roi(total_cost, total_rev, total_hrs)
    avg_adopt = live_f["adoption_rate"].mean() if len(live_f) > 0 else 0
    avg_csat = live_f[live_f["satisfaction"] > 0]["satisfaction"].mean() if len(live_f) > 0 else 0

    col1.metric("Revenue Impact", f"${total_rev/1000:.0f}K/mo")
    col2.metric("ROI", f"{roi}%")
    col3.metric("Avg Adoption", f"{avg_adopt:.0f}%")
    col4.metric("Avg CSAT", f"{avg_csat:.1f} / 5.0")

    st.markdown("---")
    st.markdown("### Feature Performance Matrix")

    for _, f in feats.iterrows():
        roi_val = compute_roi(f["cost_monthly"], f["revenue_impact"], f["time_saved_hrs"])
        roi_color = "#00e5a0" if roi_val > 200 else "#f5a623" if roi_val > 0 else "#ff4d6d"
        badge = status_badge(f["status"])

        with st.container():
            st.markdown(f"""
            <div class="metric-card">
                <div style="display:flex; justify-content:space-between; align-items:center;">
                    <div>
                        <span style="font-size:16px; font-weight:600; font-family:'Space Mono',monospace">{f['name']}</span>
                        &nbsp;&nbsp;{badge}
                        &nbsp;<span style="font-size:12px; color:#6b7280; background:#1e2a3a; padding:2px 8px; border-radius:10px">{f['category']}</span>
                    </div>
                    <div style="text-align:right; font-family:'Space Mono',monospace">
                        <span style="font-size:22px; color:{roi_color}; font-weight:700">
                            {"—" if f['status'] == 'Planned' else f"{roi_val}% ROI"}
                        </span>
                    </div>
                </div>
                <div style="display:flex; gap:40px; margin-top:12px; font-size:13px; color:#9ca3af">
                    <div>💰 Cost: <b style="color:#e0e6f0">${f['cost_monthly']:,}/mo</b></div>
                    <div>📈 Revenue: <b style="color:#e0e6f0">${f['revenue_impact']:,}/mo</b></div>
                    <div>⏱ Time Saved: <b style="color:#e0e6f0">{f['time_saved_hrs']} hrs/mo</b></div>
                    <div>👥 Adoption: <b style="color:#e0e6f0">{f['adoption_rate']}%</b></div>
                    <div>⭐ CSAT: <b style="color:#e0e6f0">{f['satisfaction'] if f['satisfaction'] > 0 else "—"}</b></div>
                </div>
            </div>
            """, unsafe_allow_html=True)

# ─────────────────────────────────────────────
# View 3: Feature-Level Analysis
# ─────────────────────────────────────────────
elif view == "✨ Feature-Level Analysis":
    st.markdown('<div class="header-tag">// FEATURE-LEVEL ANALYSIS</div>', unsafe_allow_html=True)
    st.markdown("# Add & Track a Feature")
    st.markdown("---")

    st.markdown("### Log a New AI Feature")
    with st.form("add_feature"):
        c1, c2 = st.columns(2)
        with c1:
            feat_name = st.text_input("Feature Name", placeholder="e.g. Smart Search Ranking")
            product_name = st.selectbox("Product", list(PRODUCTS.keys()))
            category = st.selectbox("Category", ["Core AI", "Discovery", "Analytics", "Content AI", "Risk AI", "Document AI", "Personalisation", "Revenue AI", "Ops AI", "Sales AI"])
            status = st.selectbox("Status", ["Live", "Pilot", "Planned"])
        with c2:
            cost = st.number_input("Monthly Cost (AUD $)", min_value=0, value=5000, step=500)
            revenue = st.number_input("Monthly Revenue Impact (AUD $)", min_value=0, value=0, step=1000)
            time_saved = st.number_input("Hours Saved per Month", min_value=0, value=0, step=10)
            adoption = st.slider("Adoption Rate (%)", 0, 100, 0)
            csat = st.slider("User Satisfaction (CSAT)", 0.0, 5.0, 0.0, 0.1)

        submitted = st.form_submit_button("➕ Add Feature to Tracker")
        if submitted and feat_name:
            roi_val = compute_roi(cost, revenue, time_saved)
            st.success(f"✅ Feature **{feat_name}** logged!")
            st.markdown(f"""
            <div class="insight-box">
            <b>Computed ROI:</b> {roi_val}% &nbsp;|&nbsp;
            <b>Value Generated:</b> ${revenue + time_saved*80:,}/mo &nbsp;|&nbsp;
            <b>Net Gain:</b> ${revenue + time_saved*80 - cost:,}/mo
            </div>
            """, unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("### ROI Benchmark — All Live Features")

    all_features = []
    for product, data in PRODUCTS.items():
        for f in data["features"]:
            if f["status"] == "Live":
                roi_val = compute_roi(f["cost_monthly"], f["revenue_impact"], f["time_saved_hrs"])
                all_features.append({
                    "Feature": f["name"],
                    "Product": product.split("–")[0].strip(),
                    "ROI %": roi_val,
                    "Adoption %": f["adoption_rate"],
                    "CSAT": f["satisfaction"],
                    "Monthly Cost": f["cost_monthly"],
                    "Revenue Impact": f["revenue_impact"],
                })

    bench_df = pd.DataFrame(all_features).sort_values("ROI %", ascending=False)
    st.dataframe(bench_df, use_container_width=True, hide_index=True)

# ─────────────────────────────────────────────
# View 4: AI Insights via Ollama
# ─────────────────────────────────────────────
elif view == "🤖 AI Insights (Ollama)":
    st.markdown('<div class="header-tag">// AI INSIGHTS — POWERED BY OLLAMA</div>', unsafe_allow_html=True)
    st.markdown("# AI Product Analyst")
    st.markdown("*Ask strategic questions about your AI feature portfolio. Powered by llama3.2 running locally.*")
    st.markdown("---")

    selected_product = st.selectbox("Select a Product to Analyse", list(PRODUCTS.keys()))
    data = PRODUCTS[selected_product]
    feats = data["features"]

    # Build context
    context_lines = [f"Product: {selected_product}", f"Description: {data['description']}", "", "Features:"]
    for f in feats:
        roi = compute_roi(f["cost_monthly"], f["revenue_impact"], f["time_saved_hrs"])
        context_lines.append(
            f"- {f['name']} | Status: {f['status']} | Category: {f['category']} | "
            f"Cost: ${f['cost_monthly']}/mo | Revenue: ${f['revenue_impact']}/mo | "
            f"Time Saved: {f['time_saved_hrs']} hrs/mo | Adoption: {f['adoption_rate']}% | "
            f"CSAT: {f['satisfaction']} | ROI: {roi}%"
        )
    context = "\n".join(context_lines)

    st.markdown("### Quick Analysis Prompts")
    quick_prompts = {
        "🏆 Which features have highest ROI?": f"Based on this data:\n{context}\n\nWhich AI features have the highest ROI and why? Give a concise PM-style analysis in 3-4 bullet points.",
        "⚠️ Which features are underperforming?": f"Based on this data:\n{context}\n\nWhich features are underperforming based on ROI, adoption, or CSAT? What actions should the product team take? Answer as a senior AI PM.",
        "📋 Recommend a roadmap priority": f"Based on this data:\n{context}\n\nAs an AI product manager, recommend the top 3 priorities for the next quarter. Focus on balancing quick wins vs strategic bets.",
        "💡 Suggest a new AI feature": f"Based on this product:\n{context}\n\nSuggest one new AI feature that would likely have high ROI for this product. Include estimated impact and implementation considerations.",
    }

    selected_prompt = st.selectbox("Choose a quick prompt", list(quick_prompts.keys()))

    col1, col2 = st.columns([3, 1])
    with col1:
        custom_question = st.text_area("Or write your own question", placeholder="e.g. What's the risk of over-investing in AI features with low adoption?", height=80)
    with col2:
        st.markdown("<br>", unsafe_allow_html=True)
        run_quick = st.button("▶ Run Quick Prompt")
        run_custom = st.button("▶ Run Custom Question")

    if run_quick:
        prompt = quick_prompts[selected_prompt]
        with st.spinner(f"🤖 Asking {ollama_model}..."):
            response = ask_ollama(prompt, ollama_model)
        st.markdown("### 🤖 AI Analysis")
        st.markdown(f'<div class="insight-box">{response}</div>', unsafe_allow_html=True)

    if run_custom and custom_question.strip():
        prompt = f"Context about an AI product portfolio:\n{context}\n\nQuestion from the product manager: {custom_question}\n\nAnswer as a senior AI product manager with data-driven reasoning."
        with st.spinner(f"🤖 Asking {ollama_model}..."):
            response = ask_ollama(prompt, ollama_model)
        st.markdown("### 🤖 AI Analysis")
        st.markdown(f'<div class="insight-box">{response}</div>', unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("### 💬 Free Chat with AI Analyst")
    st.caption("Have a back-and-forth conversation about your product portfolio")

    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []

    for msg in st.session_state.chat_history:
        role_icon = "🧑" if msg["role"] == "user" else "🤖"
        st.markdown(f"**{role_icon} {msg['role'].capitalize()}:** {msg['content']}")

    chat_input = st.text_input("Ask a follow-up question...", key="chat_input")
    if st.button("Send") and chat_input.strip():
        history_text = "\n".join([f"{m['role']}: {m['content']}" for m in st.session_state.chat_history[-6:]])
        prompt = f"You are an AI product management analyst. Here is the product data:\n{context}\n\nConversation so far:\n{history_text}\n\nUser: {chat_input}\n\nAssistant:"
        with st.spinner("Thinking..."):
            reply = ask_ollama(prompt, ollama_model)
        st.session_state.chat_history.append({"role": "user", "content": chat_input})
        st.session_state.chat_history.append({"role": "assistant", "content": reply})
        st.rerun()

    if st.session_state.chat_history and st.button("🗑 Clear Chat"):
        st.session_state.chat_history = []
        st.rerun()