# 🌌 AetherVisuals — AI-Powered 3D Data Architect

> **Cyberpunk Edition** · Streamlit · Pandas · Gemini 1.5 Flash · Plotly 3D

---

## ✨ What is AetherVisuals?

AetherVisuals is a premium, dark-mode Streamlit application that transforms messy CSV data into stunning
3D interactive visualizations — powered entirely by Google Gemini AI.

---

## 🚀 Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Run the App
```bash
streamlit run app.py
```

### 3. Get a FREE Gemini API Key
1. Go to [Google AI Studio](https://aistudio.google.com/app/apikey)
2. Sign in with your Google account
3. Click **"Create API Key"** — it's **free**, no credit card needed
4. Copy the key and paste it into the AetherVisuals sidebar

---

## 🎯 Core Features

| Feature | Description |
|---------|-------------|
| **🔑 Secure API Key Input** | Password-masked sidebar input, session-only storage |
| **📂 Smart Uploader** | Drag-and-drop CSV with instant Data Health Report |
| **🧹 Janitor Console** | Type cleaning commands in plain English — AI generates & runs Pandas code |
| **🔁 Self-Healing** | If AI code fails, it feeds the error back to Gemini for auto-correction |
| **🌐 3D Viz Engine** | Gemini proposes & generates 3 hyper-realistic Plotly 3D charts |
| **⬇️ Export** | One-click download of your cleaned dataset as CSV |

---

## 🧹 Example Cleaning Commands

```
"Remove outliers in the Sales column using the IQR method"
"Fill missing Price values with the column median"
"Drop all duplicate rows"
"Convert the Date column to datetime format"
"Remove rows where Units is null"
"Normalize the Profit column to a 0-1 scale"
"Create a new column 'Revenue' = Price * Units"
```

---

## 🗂 Sample Data

A sample `sample_data.csv` is included with intentional messiness:
- Missing values in Sales, Price, Profit, Product, CustomerAge
- One outlier row (Sales = 99999)
- Duplicate rows

Use it to explore all AetherVisuals features right away.

---

## 🛠 Technical Stack

- **Framework**: [Streamlit](https://streamlit.io/) ≥ 1.35
- **Data**: [Pandas](https://pandas.pydata.org/) ≥ 2.0 + [NumPy](https://numpy.org/)
- **AI**: [Google Generative AI](https://ai.google.dev/) — Gemini 1.5 Flash (free tier)
- **3D Viz**: [Plotly](https://plotly.com/python/) ≥ 5.18

---

## 🔐 Security Notes

- Your API key is stored only in `st.session_state` (in-memory, never on disk)
- AI-generated code runs inside an isolated `exec()` with a scoped namespace
- Two-attempt self-healing loop prevents infinite retries

---

## 📁 File Structure

```
aether_visuals/
├── app.py              # Main application
├── requirements.txt    # Python dependencies
├── sample_data.csv     # Sample messy dataset for testing
└── README.md           # This file
```

---

## 🎨 UI Design

- **Dark Mode** throughout with `plotly_dark` chart template
- **Cyberpunk / Glassmorphism** aesthetics with glowing neon accents
- **Orbitron** display font + **Share Tech Mono** for code blocks
- Grid-line background, animated pulse indicators, gradient text

---

*Built with ⚡ by AetherVisuals — Where data meets hyperspace.*
