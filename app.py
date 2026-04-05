import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import io
import re
import traceback
import google.generativeai as genai

# ─────────────────────────────────────────────
#  PAGE CONFIG — must be first Streamlit call
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="AetherVisuals · AI 3D Data Architect",
    page_icon="🌌",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────
#  GLOBAL CSS — Cyberpunk / Glassmorphism
# ─────────────────────────────────────────────
CUSTOM_CSS = """
<style>
/* ── Google Font ─────────────────────────── */
@import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400;700;900&family=Share+Tech+Mono&family=Inter:wght@300;400;500&display=swap');

/* ── Root variables ──────────────────────── */
:root {
    --bg-primary:   #020510;
    --bg-glass:     rgba(5, 15, 40, 0.70);
    --border-glow:  rgba(0, 200, 255, 0.25);
    --accent-cyan:  #00d4ff;
    --accent-pink:  #ff2d78;
    --accent-lime:  #39ff14;
    --text-primary: #e0f4ff;
    --text-muted:   #5a7a9a;
    --font-display: 'Orbitron', monospace;
    --font-mono:    'Share Tech Mono', monospace;
    --font-body:    'Inter', sans-serif;
}

/* ── App background ──────────────────────── */
.stApp {
    background: var(--bg-primary);
    background-image:
        radial-gradient(ellipse 80% 50% at 20% 10%, rgba(0,80,160,0.15) 0%, transparent 60%),
        radial-gradient(ellipse 60% 40% at 80% 90%, rgba(100,0,140,0.12) 0%, transparent 60%),
        repeating-linear-gradient(
            0deg, transparent, transparent 39px,
            rgba(0,200,255,0.03) 39px, rgba(0,200,255,0.03) 40px
        ),
        repeating-linear-gradient(
            90deg, transparent, transparent 39px,
            rgba(0,200,255,0.03) 39px, rgba(0,200,255,0.03) 40px
        );
    font-family: var(--font-body);
    color: var(--text-primary);
}

/* ── Hide default Streamlit chrome ───────── */
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding: 1.5rem 2rem 2rem !important; }

/* ── Sidebar ─────────────────────────────── */
[data-testid="stSidebar"] {
    background: rgba(2, 8, 25, 0.95) !important;
    border-right: 1px solid var(--border-glow) !important;
}
[data-testid="stSidebar"] * { color: var(--text-primary) !important; }

/* ── Main title ──────────────────────────── */
.aether-title {
    font-family: var(--font-display);
    font-size: clamp(1.8rem, 3vw, 2.8rem);
    font-weight: 900;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    background: linear-gradient(135deg, var(--accent-cyan) 0%, #a78bfa 50%, var(--accent-pink) 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    text-shadow: none;
    margin: 0;
    line-height: 1.1;
}
.aether-sub {
    font-family: var(--font-mono);
    font-size: 0.78rem;
    color: var(--accent-cyan);
    letter-spacing: 0.25em;
    text-transform: uppercase;
    margin-top: 0.3rem;
    opacity: 0.7;
}
.aether-header-bar {
    display: flex;
    align-items: center;
    gap: 1.2rem;
    padding: 1rem 0 1.4rem;
    border-bottom: 1px solid var(--border-glow);
    margin-bottom: 1.6rem;
}

/* ── Glass card ──────────────────────────── */
.glass-card {
    background: var(--bg-glass);
    border: 1px solid var(--border-glow);
    border-radius: 12px;
    padding: 1.2rem 1.4rem;
    backdrop-filter: blur(14px);
    -webkit-backdrop-filter: blur(14px);
    margin-bottom: 1rem;
    box-shadow: 0 0 30px rgba(0,180,255,0.05), inset 0 1px 0 rgba(255,255,255,0.05);
}

/* ── Section labels ──────────────────────── */
.section-label {
    font-family: var(--font-display);
    font-size: 0.65rem;
    letter-spacing: 0.3em;
    text-transform: uppercase;
    color: var(--accent-cyan);
    margin-bottom: 0.6rem;
    opacity: 0.8;
}

/* ── Metric badge ────────────────────────── */
.metric-row { display: flex; gap: 0.8rem; flex-wrap: wrap; margin-top: 0.4rem; }
.metric-badge {
    font-family: var(--font-mono);
    font-size: 0.78rem;
    padding: 0.35rem 0.75rem;
    border-radius: 6px;
    border: 1px solid;
    white-space: nowrap;
}
.badge-ok   { border-color: var(--accent-lime);  color: var(--accent-lime);  background: rgba(57,255,20,0.08); }
.badge-warn { border-color: #ffb800;              color: #ffb800;             background: rgba(255,184,0,0.08); }
.badge-crit { border-color: var(--accent-pink);   color: var(--accent-pink);  background: rgba(255,45,120,0.08); }
.badge-info { border-color: var(--accent-cyan);   color: var(--accent-cyan);  background: rgba(0,212,255,0.08); }

/* ── Code block ──────────────────────────── */
.code-block {
    background: rgba(0,0,0,0.6);
    border: 1px solid rgba(0,212,255,0.2);
    border-left: 3px solid var(--accent-cyan);
    border-radius: 8px;
    padding: 0.9rem 1.1rem;
    font-family: var(--font-mono);
    font-size: 0.78rem;
    color: #a8d8ff;
    overflow-x: auto;
    white-space: pre-wrap;
    word-break: break-word;
    margin: 0.5rem 0;
}

/* ── Status chip ─────────────────────────── */
.status-chip {
    display: inline-flex;
    align-items: center;
    gap: 0.4rem;
    font-family: var(--font-mono);
    font-size: 0.72rem;
    padding: 0.25rem 0.6rem;
    border-radius: 20px;
    border: 1px solid var(--accent-lime);
    color: var(--accent-lime);
    background: rgba(57,255,20,0.07);
    letter-spacing: 0.1em;
}
.dot-pulse {
    width: 6px; height: 6px;
    border-radius: 50%;
    background: var(--accent-lime);
    box-shadow: 0 0 6px var(--accent-lime);
    animation: pulse 1.5s infinite;
}
@keyframes pulse { 0%,100%{opacity:1;} 50%{opacity:0.3;} }

/* ── Streamlit widget overrides ──────────── */
div[data-baseweb="input"] > div,
div[data-baseweb="textarea"] > div {
    background: rgba(0,10,30,0.8) !important;
    border-color: rgba(0,200,255,0.3) !important;
    border-radius: 8px !important;
    color: var(--text-primary) !important;
    font-family: var(--font-mono) !important;
}
div[data-baseweb="input"] > div:focus-within,
div[data-baseweb="textarea"] > div:focus-within {
    border-color: var(--accent-cyan) !important;
    box-shadow: 0 0 12px rgba(0,212,255,0.2) !important;
}
.stButton > button {
    background: linear-gradient(135deg, rgba(0,100,180,0.5), rgba(80,0,140,0.5)) !important;
    border: 1px solid rgba(0,212,255,0.4) !important;
    border-radius: 8px !important;
    color: var(--text-primary) !important;
    font-family: var(--font-display) !important;
    font-size: 0.72rem !important;
    letter-spacing: 0.15em !important;
    text-transform: uppercase !important;
    padding: 0.5rem 1.2rem !important;
    transition: all 0.2s !important;
}
.stButton > button:hover {
    border-color: var(--accent-cyan) !important;
    box-shadow: 0 0 18px rgba(0,212,255,0.35) !important;
    transform: translateY(-1px) !important;
}
[data-testid="stFileUploader"] {
    border: 2px dashed rgba(0,212,255,0.3) !important;
    border-radius: 12px !important;
    background: rgba(0,10,30,0.5) !important;
    padding: 0.5rem !important;
    transition: border-color 0.2s !important;
}
[data-testid="stFileUploader"]:hover {
    border-color: var(--accent-cyan) !important;
}
.stDataFrame { border-radius: 8px; overflow: hidden; }
.stAlert { border-radius: 8px !important; font-family: var(--font-mono) !important; font-size: 0.82rem !important; }

/* ── Tab style ───────────────────────────── */
[data-baseweb="tab-list"] {
    background: rgba(0,10,30,0.6) !important;
    border-radius: 8px !important;
    padding: 4px !important;
    gap: 4px !important;
}
[data-baseweb="tab"] {
    font-family: var(--font-display) !important;
    font-size: 0.65rem !important;
    letter-spacing: 0.12em !important;
}
[aria-selected="true"][data-baseweb="tab"] {
    background: linear-gradient(135deg, rgba(0,150,255,0.25), rgba(120,0,200,0.25)) !important;
    border-bottom: 2px solid var(--accent-cyan) !important;
}

/* ── Divider ─────────────────────────────── */
.cyber-divider {
    height: 1px;
    background: linear-gradient(90deg, transparent, var(--accent-cyan), transparent);
    margin: 1.2rem 0;
    opacity: 0.4;
}

/* ── Sidebar section title ───────────────── */
.sidebar-title {
    font-family: var(--font-display);
    font-size: 0.6rem;
    letter-spacing: 0.3em;
    color: var(--accent-cyan);
    text-transform: uppercase;
    margin-bottom: 0.5rem;
}

/* ── Scrollbar ───────────────────────────── */
::-webkit-scrollbar { width: 6px; height: 6px; }
::-webkit-scrollbar-track { background: rgba(0,0,0,0.3); }
::-webkit-scrollbar-thumb { background: rgba(0,180,255,0.3); border-radius: 3px; }
</style>
"""

st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

# ─────────────────────────────────────────────
#  SESSION STATE
# ─────────────────────────────────────────────
for key, default in {
    "df_raw": None,
    "df_clean": None,
    "cleaning_history": [],
    "viz_code": [],
    "viz_figs": [],
    "model": None,
}.items():
    if key not in st.session_state:
        st.session_state[key] = default


# ─────────────────────────────────────────────
#  HELPERS
# ─────────────────────────────────────────────
def extract_code(text: str) -> str:
    """Pull first Python code block from LLM response."""
    pattern = r"```(?:python)?\s*([\s\S]*?)```"
    match = re.search(pattern, text)
    if match:
        return match.group(1).strip()
    # fallback: return stripped text
    return text.strip()


def safe_exec_cleaning(code: str, df: pd.DataFrame):
    """
    Execute AI-generated cleaning code.
    The code must assign to `df` to return the modified DataFrame.
    """
    local_ns = {"df": df.copy(), "pd": pd, "np": np}
    exec(compile(code, "<cleaning_code>", "exec"), local_ns)  # noqa: S102
    return local_ns["df"]


def safe_exec_viz(code: str, df: pd.DataFrame):
    """
    Execute AI-generated visualisation code.
    The code must define a function `create_figure(df)` that returns a go.Figure.
    """
    local_ns = {"df": df, "pd": pd, "np": np, "go": go, "px": px}
    exec(compile(code, "<viz_code>", "exec"), local_ns)  # noqa: S102
    fig = local_ns["create_figure"](df)
    return fig


def ask_gemini(prompt: str, model) -> str:
    response = model.generate_content(prompt)
    return response.text


def health_report(df: pd.DataFrame) -> dict:
    total_cells = df.shape[0] * df.shape[1]
    missing = int(df.isnull().sum().sum())
    duplicates = int(df.duplicated().sum())
    return {
        "rows": df.shape[0],
        "cols": df.shape[1],
        "missing": missing,
        "missing_pct": round(missing / total_cells * 100, 1) if total_cells else 0,
        "duplicates": duplicates,
        "dtypes": df.dtypes.value_counts().to_dict(),
    }


def badge_html(label: str, cls: str) -> str:
    return f'<span class="metric-badge {cls}">{label}</span>'


# ─────────────────────────────────────────────
#  SIDEBAR
# ─────────────────────────────────────────────
with st.sidebar:
    st.markdown('<p class="sidebar-title">⬡ System Config</p>', unsafe_allow_html=True)
    st.markdown(
        '<div class="status-chip"><span class="dot-pulse"></span>AETHERVISUALS v1.0</div>',
        unsafe_allow_html=True,
    )
    st.markdown("<br>", unsafe_allow_html=True)

    st.markdown('<p class="sidebar-title">🔑 Gemini API Access</p>', unsafe_allow_html=True)
    st.info(
        "🚀 **Get a FREE key** at [Google AI Studio](https://aistudio.google.com/app/apikey)  \n"
        "Select **Gemini 1.5 Flash** — free tier, no credit card needed.",
        icon="💡",
    )
    api_key = st.text_input(
        "API Key",
        type="password",
        placeholder="AIza...",
        label_visibility="collapsed",
    )

    if api_key:
        try:
            genai.configure(api_key=api_key)
            st.session_state.model = genai.GenerativeModel("gemini-1.5-flash")
            st.success("✅ Gemini linked — AI online")
        except Exception as e:
            st.error(f"⛔ {e}")
            st.session_state.model = None
    else:
        st.session_state.model = None
        st.caption("⚠️ Paste your API key to enable AI features.")

    st.markdown('<div class="cyber-divider"></div>', unsafe_allow_html=True)
    st.markdown('<p class="sidebar-title">📡 Pipeline Status</p>', unsafe_allow_html=True)

    steps = [
        ("API Key", bool(st.session_state.model)),
        ("Data Loaded", st.session_state.df_raw is not None),
        ("Data Cleaned", st.session_state.df_clean is not None),
        ("Viz Generated", bool(st.session_state.viz_figs)),
    ]
    for label, done in steps:
        icon = "🟢" if done else "⬜"
        st.markdown(f"{icon} `{label}`")

    st.markdown('<div class="cyber-divider"></div>', unsafe_allow_html=True)
    st.markdown(
        '<p style="font-family:var(--font-mono);font-size:0.65rem;color:#3a5a7a;">'
        "Built with Streamlit · Pandas · Gemini · Plotly</p>",
        unsafe_allow_html=True,
    )


# ─────────────────────────────────────────────
#  HEADER
# ─────────────────────────────────────────────
st.markdown(
    """
    <div class="aether-header-bar">
        <span style="font-size:2.4rem;">🌌</span>
        <div>
            <h1 class="aether-title">AetherVisuals</h1>
            <p class="aether-sub">AI-Powered · 3D Data Architect · Cyberpunk Edition</p>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# ─────────────────────────────────────────────
#  SECTION 1 — UPLOAD & HEALTH REPORT
# ─────────────────────────────────────────────
col_upload, col_health = st.columns([1, 1.4], gap="medium")

with col_upload:
    st.markdown('<p class="section-label">◈ Data Ingestion Portal</p>', unsafe_allow_html=True)
    uploaded = st.file_uploader(
        "Drop your CSV here",
        type=["csv"],
        label_visibility="collapsed",
        help="Upload any messy CSV — AetherVisuals will handle it.",
    )
    if uploaded:
        try:
            df_in = pd.read_csv(uploaded)
            st.session_state.df_raw = df_in.copy()
            if st.session_state.df_clean is None:
                st.session_state.df_clean = df_in.copy()
            st.success(f"✅ `{uploaded.name}` ingested — {df_in.shape[0]:,} rows × {df_in.shape[1]} cols")
        except Exception as e:
            st.error(f"Parse error: {e}")

with col_health:
    st.markdown('<p class="section-label">◈ Data Health Report</p>', unsafe_allow_html=True)
    if st.session_state.df_raw is not None:
        rpt = health_report(st.session_state.df_clean)

        miss_cls = "badge-ok" if rpt["missing"] == 0 else ("badge-warn" if rpt["missing_pct"] < 10 else "badge-crit")
        dup_cls  = "badge-ok" if rpt["duplicates"] == 0 else "badge-warn"

        badges_html = (
            '<div class="metric-row">'
            + badge_html(f"📐 {rpt['rows']:,} rows", "badge-info")
            + badge_html(f"🗂 {rpt['cols']} cols", "badge-info")
            + badge_html(f"❓ {rpt['missing']} missing ({rpt['missing_pct']}%)", miss_cls)
            + badge_html(f"♻️ {rpt['duplicates']} duplicates", dup_cls)
            + "</div>"
        )
        st.markdown(badges_html, unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        # Per-column missing
        miss_col = st.session_state.df_clean.isnull().sum()
        miss_col = miss_col[miss_col > 0]
        if not miss_col.empty:
            st.markdown("**Missing values per column:**")
            miss_df = miss_col.reset_index()
            miss_df.columns = ["Column", "Missing"]
            miss_df["% Missing"] = (miss_df["Missing"] / rpt["rows"] * 100).round(1)
            st.dataframe(miss_df, use_container_width=True, hide_index=True)
        else:
            st.markdown(
                '<span class="metric-badge badge-ok">✓ No missing values detected</span>',
                unsafe_allow_html=True,
            )

        # dtype summary
        dtype_str = " · ".join([f"`{str(k).split('.')[-1]}` ×{v}" for k, v in rpt["dtypes"].items()])
        st.caption(f"Column types: {dtype_str}")
    else:
        st.markdown(
            '<div class="glass-card" style="text-align:center;padding:2rem;">'
            '<span style="font-size:2rem;">📂</span><br>'
            '<span style="font-family:var(--font-mono);font-size:0.8rem;color:#3a5a7a;">'
            "Upload a CSV to begin analysis</span></div>",
            unsafe_allow_html=True,
        )

# ─────────────────────────────────────────────
#  SECTION 2 — DATA PREVIEW
# ─────────────────────────────────────────────
if st.session_state.df_clean is not None:
    with st.expander("🔬 Data Preview & Statistics", expanded=False):
        tab1, tab2, tab3 = st.tabs(["📋 Raw View", "📊 Describe", "🔭 Cleaned Head"])
        with tab1:
            st.dataframe(st.session_state.df_clean.head(50), use_container_width=True)
        with tab2:
            st.dataframe(st.session_state.df_clean.describe(include="all").T, use_container_width=True)
        with tab3:
            st.dataframe(st.session_state.df_clean.head(10), use_container_width=True)

    st.markdown('<div class="cyber-divider"></div>', unsafe_allow_html=True)

# ─────────────────────────────────────────────
#  SECTION 3 — THE JANITOR CONSOLE
# ─────────────────────────────────────────────
if st.session_state.df_clean is not None:
    st.markdown('<p class="section-label">◈ The Janitor Console — Natural Language Data Cleaning</p>', unsafe_allow_html=True)

    col_janitor, col_history = st.columns([1.3, 1], gap="medium")

    with col_janitor:
        cleaning_cmd = st.text_area(
            "Cleaning Command",
            placeholder=(
                "e.g.  'Remove outliers in the Price column using IQR'\n"
                "      'Fill missing Age values with the median'\n"
                "      'Drop duplicate rows'\n"
                "      'Convert the Date column to datetime'"
            ),
            height=120,
            label_visibility="collapsed",
        )

        col_btn1, col_btn2 = st.columns(2)
        run_clean = col_btn1.button("⚡ Execute Command", use_container_width=True)
        reset_btn = col_btn2.button("🔄 Reset to Raw", use_container_width=True)

        if reset_btn and st.session_state.df_raw is not None:
            st.session_state.df_clean = st.session_state.df_raw.copy()
            st.session_state.cleaning_history = []
            st.success("Dataset reset to original.")

        if run_clean and cleaning_cmd.strip():
            if not st.session_state.model:
                st.error("⛔ Please add your Gemini API key in the sidebar.")
            else:
                with st.spinner("🤖 Generating Pandas code..."):
                    df_sample = st.session_state.df_clean.head(5).to_string()
                    dtypes_str = str(st.session_state.df_clean.dtypes.to_dict())

                    prompt = f"""You are a senior data-cleaning engineer.
Given the following Pandas DataFrame info:
- Columns & dtypes: {dtypes_str}
- Sample rows:
{df_sample}

User command: "{cleaning_cmd}"

Generate ONLY the Python code block (no explanations, no markdown outside the block) that:
1. Operates on a variable named `df` (already loaded as a Pandas DataFrame).
2. Modifies `df` in-place or reassigns `df = ...` so that `df` holds the result.
3. Uses only pandas and numpy (imported as pd, np).
4. Is robust — use try/except inside if needed.
5. Does NOT include import statements.

Return ONLY a ```python ... ``` block."""

                    raw_response = ask_gemini(prompt, st.session_state.model)
                    code = extract_code(raw_response)

                    st.markdown('<p class="section-label">Generated Code</p>', unsafe_allow_html=True)
                    st.markdown(f'<div class="code-block">{code}</div>', unsafe_allow_html=True)

                    # Execute with self-healing
                    attempt = 0
                    success = False
                    last_error = None
                    exec_code = code
                    while attempt < 2 and not success:
                        try:
                            new_df = safe_exec_cleaning(exec_code, st.session_state.df_clean)
                            st.session_state.df_clean = new_df
                            st.session_state.cleaning_history.append(
                                {"command": cleaning_cmd, "code": exec_code, "status": "✅ success"}
                            )
                            success = True
                        except Exception as e:
                            last_error = str(e)
                            attempt += 1
                            if attempt < 2:
                                st.warning(f"⚠️ Error on attempt {attempt}: {last_error}  \n🔁 Self-healing...")
                                heal_prompt = f"""The following Python code caused an error when run on a Pandas DataFrame called `df`:

```python
{exec_code}
```

Error: {last_error}

Fix the code. Return ONLY the corrected ```python ... ``` block. No explanations."""
                                raw_healed = ask_gemini(heal_prompt, st.session_state.model)
                                exec_code = extract_code(raw_healed)

                    if success:
                        st.success(f"✅ Applied! DataFrame is now {st.session_state.df_clean.shape[0]:,} × {st.session_state.df_clean.shape[1]}")
                        st.rerun()
                    else:
                        st.error(f"❌ Self-healing failed after 2 attempts.\nLast error: {last_error}")
                        st.session_state.cleaning_history.append(
                            {"command": cleaning_cmd, "code": exec_code, "status": f"❌ {last_error}"}
                        )

    with col_history:
        st.markdown('<p class="section-label">⟳ Cleaning History</p>', unsafe_allow_html=True)
        if st.session_state.cleaning_history:
            for i, entry in enumerate(reversed(st.session_state.cleaning_history[-8:])):
                with st.container():
                    st.markdown(
                        f'<div class="glass-card" style="padding:0.7rem 1rem;margin-bottom:0.5rem;">'
                        f'<span style="font-family:var(--font-mono);font-size:0.7rem;color:#5a7a9a;">#{len(st.session_state.cleaning_history)-i}</span> '
                        f'{entry["status"]}<br>'
                        f'<span style="font-size:0.78rem;">{entry["command"]}</span>'
                        f"</div>",
                        unsafe_allow_html=True,
                    )
        else:
            st.caption("No cleaning operations yet.")

    # Download button
    csv_bytes = st.session_state.df_clean.to_csv(index=False).encode()
    st.download_button(
        label="⬇️ Download Cleaned CSV",
        data=csv_bytes,
        file_name="aether_cleaned_data.csv",
        mime="text/csv",
        use_container_width=False,
    )

    st.markdown('<div class="cyber-divider"></div>', unsafe_allow_html=True)

# ─────────────────────────────────────────────
#  SECTION 4 — AI VISUALIZER ENGINE
# ─────────────────────────────────────────────
if st.session_state.df_clean is not None:
    st.markdown('<p class="section-label">◈ AI Visualizer Engine — 3D Holographic Renderer</p>', unsafe_allow_html=True)

    col_engine_l, col_engine_r = st.columns([1, 2], gap="medium")

    with col_engine_l:
        st.markdown(
            '<div class="glass-card">'
            '<span style="font-family:var(--font-mono);font-size:0.78rem;color:#5a7a9a;">'
            "AetherVisuals will analyse your dataset and ask Gemini to propose the 3 most "
            "impactful 3D visualisations. Each suggestion will be rendered as a full "
            "interactive holographic chart.</span></div>",
            unsafe_allow_html=True,
        )
        generate_viz = st.button("🚀 Generate 3D Visualizations", use_container_width=True)

        if st.session_state.viz_figs:
            st.markdown(
                f'<div class="glass-card"><span class="metric-badge badge-ok">✓ {len(st.session_state.viz_figs)} Viz Ready</span></div>',
                unsafe_allow_html=True,
            )

    with col_engine_r:
        if generate_viz:
            if not st.session_state.model:
                st.error("⛔ Please add your Gemini API key in the sidebar.")
            else:
                df = st.session_state.df_clean
                head_str = df.head(8).to_string()
                desc_str = df.describe(include="all").to_string()
                cols_str = str(df.dtypes.to_dict())

                with st.spinner("🌌 Consulting Gemini for 3D visualization blueprints..."):
                    master_prompt = f"""You are a world-class data visualization expert and Python engineer.

Dataset info:
- Columns & dtypes: {cols_str}
- Head:
{head_str}
- Statistics:
{desc_str}

Your job: Propose exactly 3 highly impactful 3D visualisations for this data.
For each visualisation, output a self-contained Python code block that:
1. Defines a function: `def create_figure(df):` that takes a Pandas DataFrame and returns a plotly.graph_objects.Figure.
2. Uses ONLY `plotly.graph_objects` (imported as `go`) and `pandas` (imported as `pd`) and `numpy` (imported as `np`).
3. Always uses 3D axes (scene with xaxis, yaxis, zaxis). No 2D charts.
4. Uses `template="plotly_dark"`.
5. Uses `colorscale="Viridis"` or `colorscale="Electric"` for colour mapping.
6. Sets `paper_bgcolor="rgba(0,0,0,0)"` and `plot_bgcolor="rgba(0,0,0,0)"` for transparency.
7. Adds rich lighting: `lighting=dict(ambient=0.4, diffuse=0.6, specular=0.8, roughness=0.5, fresnel=0.8)` where supported.
8. Sets a descriptive title on the figure.
9. Is fully self-contained (no external files, all preprocessing inside the function).
10. Handles potential errors (missing columns, wrong types) gracefully with try/except.

When generating Plotly code, always use 3D axes (x, y, z). Focus on depth and lighting. Return ONLY the python code block, no conversational text.

Separate each of the 3 code blocks clearly. Do not number them — just output 3 ```python ... ``` blocks one after another."""

                    raw = ask_gemini(master_prompt, st.session_state.model)

                # parse out all code blocks
                all_blocks = re.findall(r"```(?:python)?\s*([\s\S]*?)```", raw)
                # filter to only blocks that contain create_figure
                viz_blocks = [b.strip() for b in all_blocks if "create_figure" in b]

                if not viz_blocks:
                    # fallback: try entire response
                    viz_blocks = [raw.strip()]

                st.session_state.viz_code = viz_blocks
                st.session_state.viz_figs = []

                for i, block in enumerate(viz_blocks[:3]):
                    attempt = 0
                    fig = None
                    exec_block = block
                    while attempt < 2 and fig is None:
                        try:
                            fig = safe_exec_viz(exec_block, df)
                            # Apply consistent dark/transparent styling overrides
                            fig.update_layout(
                                paper_bgcolor="rgba(0,0,0,0)",
                                plot_bgcolor="rgba(0,0,0,0)",
                                font=dict(family="Share Tech Mono, monospace", color="#c0e0ff"),
                                margin=dict(l=20, r=20, t=50, b=20),
                                scene=dict(
                                    bgcolor="rgba(0,0,0,0)",
                                    xaxis=dict(
                                        backgroundcolor="rgba(0,10,30,0.6)",
                                        gridcolor="rgba(0,180,255,0.15)",
                                        showbackground=True,
                                        zerolinecolor="rgba(0,200,255,0.2)",
                                        tickfont=dict(size=9),
                                    ),
                                    yaxis=dict(
                                        backgroundcolor="rgba(5,0,20,0.6)",
                                        gridcolor="rgba(150,0,255,0.15)",
                                        showbackground=True,
                                        zerolinecolor="rgba(150,0,255,0.2)",
                                        tickfont=dict(size=9),
                                    ),
                                    zaxis=dict(
                                        backgroundcolor="rgba(0,5,20,0.6)",
                                        gridcolor="rgba(0,100,200,0.15)",
                                        showbackground=True,
                                        zerolinecolor="rgba(0,150,255,0.2)",
                                        tickfont=dict(size=9),
                                    ),
                                ),
                            )
                            st.session_state.viz_figs.append(fig)
                        except Exception as e:
                            attempt += 1
                            if attempt < 2 and st.session_state.model:
                                heal_prompt = f"""This Plotly visualisation code raised an error:

```python
{exec_block}
```

Error: {e}

Fix the code. The function signature must be `def create_figure(df):` returning a go.Figure.
Return ONLY the corrected ```python ... ``` block."""
                                healed_raw = ask_gemini(heal_prompt, st.session_state.model)
                                exec_block = extract_code(healed_raw)
                            else:
                                st.warning(f"⚠️ Visualization {i+1} could not be rendered: {e}")

                st.rerun()

    # ─── Render charts ───────────────────────
    if st.session_state.viz_figs:
        viz_tabs_labels = [f"🌐 Viz {i+1}" for i in range(len(st.session_state.viz_figs))]
        tabs = st.tabs(viz_tabs_labels)
        for i, (tab, fig) in enumerate(zip(tabs, st.session_state.viz_figs)):
            with tab:
                st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": True})
                with st.expander(f"🧬 Source Code — Visualization {i+1}"):
                    if i < len(st.session_state.viz_code):
                        st.markdown(
                            f'<div class="code-block">{st.session_state.viz_code[i]}</div>',
                            unsafe_allow_html=True,
                        )

# ─────────────────────────────────────────────
#  EMPTY STATE
# ─────────────────────────────────────────────
if st.session_state.df_raw is None:
    st.markdown(
        """
        <div style="text-align:center;padding:4rem 2rem;">
            <div style="font-size:4rem;margin-bottom:1rem;">🌌</div>
            <div style="font-family:var(--font-display);font-size:1.1rem;letter-spacing:0.2em;
                        background:linear-gradient(135deg,#00d4ff,#a78bfa,#ff2d78);
                        -webkit-background-clip:text;-webkit-text-fill-color:transparent;">
                AWAITING DATA STREAM
            </div>
            <div style="font-family:var(--font-mono);font-size:0.78rem;color:#3a5a7a;margin-top:0.8rem;">
                Upload a CSV file to initialise the AetherVisuals pipeline
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
