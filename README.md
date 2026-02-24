# AI_Feature_ROI_Tracker

# 📊 AI Feature ROI Tracker

A Streamlit portfolio app that tracks the business impact of AI features across products — powered by **Ollama (llama3.2)** for AI-generated product insights.

Built to demonstrate AI Product Manager skills: feature prioritisation, ROI measurement, adoption tracking, and AI-assisted strategic analysis.

---

## 🚀 Getting Started

### Prerequisites
- Python 3.9+
- [Ollama](https://ollama.com) installed and running locally
- llama3.2 model pulled

### 1. Pull the model
```bash
ollama pull llama3.2:latest
```

### 2. Start Ollama
```bash
ollama serve
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Run the app
```bash
streamlit run app.py
```

App opens at: **http://localhost:8501**

---

## 🗂 Views

| View | What it shows |
|------|--------------|
| 🏠 Portfolio Overview | Cross-product summary — revenue impact, ROI, feature pipeline |
| 🔍 Product Deep Dive | Per-product feature performance matrix |
| ✨ Feature-Level Analysis | Log new features, benchmark ROI across all live features |
| 🤖 AI Insights (Ollama) | Ask strategic PM questions, get AI-generated analysis |

---

## 💡 PM Skills Demonstrated

- Defining and computing **Feature ROI** (revenue impact + time saved vs cost)
- Tracking **adoption rate** and **CSAT** as health indicators
- Balancing **quick wins** (high ROI, high adoption) vs **strategic bets** (pilot stage)
- Using **LLMs as a PM thinking tool** — roadmap prioritisation, risk identification, feature ideation
- Framing AI investment in **business value language** for stakeholders

---

## 🛠 Tech Stack

- **Frontend**: Streamlit
- **AI Model**: Ollama (llama3.2:latest) running locally
- **Data**: Mock data based on real Australian product contexts (REA Group, NAB, Qantas)
- **No external API calls** — fully offline capable

---

*Built by Vaishnavi — AI Engineer transitioning into AI Product Management*