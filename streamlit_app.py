"""streamlit_app.py - AI Content Generator UI.   Run: streamlit run streamlit_app.py"""
import streamlit as st

from generator import DEFAULT_MODEL, GenerationError, count_stats, generate, get_api_key, refine
from prompts import DEFAULT_WORDS, TEMPLATES, TONES

st.set_page_config(page_title="AI Content Generator", page_icon="✍️", layout="wide")

st.markdown("""
<style>
  .block-container { padding-top: 1rem; max-width: 1000px; }
  .hero { background: linear-gradient(135deg,#0f2a5c,#1e3a8a); color:#fff; padding:34px 20px;
          border-radius:16px; text-align:center; margin-bottom:22px; }
  .hero h1 { margin:0 0 6px; font-size:32px; color:#fff; } .hero p { margin:0; opacity:.9; color:#fff; }
  .out { background:#fff; border-radius:16px; padding:22px; box-shadow:0 6px 24px rgba(31,41,55,.08);
         border-left:6px solid #1e3a8a; color:#1f2937; font-size:17px; line-height:1.7; }
  .stButton > button { border-radius:10px; font-weight:600; transition:.2s; }
  .stButton > button:hover { transform:translateY(-2px); box-shadow:0 4px 12px rgba(30,58,138,.35); }
  [data-testid="stMetric"] { background:#f8fafc; border-radius:12px; padding:14px;
                             box-shadow:0 2px 10px rgba(0,0,0,.06); text-align:center; }
  [data-testid="stMetric"] * { color:#1f2937 !important; }
</style>
<div class="hero"><h1>✍️ AI Content Generator</h1>
<p>Create blog posts, social media captions and summaries in seconds.</p></div>
""", unsafe_allow_html=True)

# ---------- Sidebar: API settings ----------
with st.sidebar:
    st.header("Settings")
    try:  # key comes from .streamlit/secrets.toml (local) or Secrets (Streamlit Cloud)
        secret_key = st.secrets.get("OPENROUTER_API_KEY", "")
    except Exception:
        secret_key = ""
    api_key = get_api_key(secret_key)
    model = DEFAULT_MODEL   # fixed model, users cannot change it
    st.caption(f"Model: {model}")
    temperature = st.slider("Creativity", 0.0, 1.5, 0.7, 0.1)
    st.caption("Key found ✅" if api_key else "Key missing ❌ (see README)")

# ---------- Input form ----------
col1, col2 = st.columns(2)
ICONS = {"Blog post": "📝 Blog post", "Social media caption": "📱 Social media caption", "Text summary": "📄 Text summary"}
content_type = col1.selectbox("Content type", list(TEMPLATES), format_func=lambda x: ICONS[x])
tone = col2.selectbox("Tone", list(TONES))
topic = st.text_area("Topic", height=100, placeholder="e.g. The benefits of learning Python in 2026")
words = 0
if content_type != "Social media caption":
    words = st.slider("Approximate length (words)", 50, 800, DEFAULT_WORDS[content_type], 10)

state = st.session_state
state.setdefault("output", "")
state.setdefault("params", None)


def run(action):
    """Call the generator and store the result, showing friendly errors."""
    try:
        with st.spinner("Writing..."):
            if action == "refine":
                state.output = refine(state.output, state.get("refine_text", ""), api_key, model)
            else:
                state.output = generate(content_type, topic, tone, api_key, model, words, temperature)
                state.params = (content_type, topic, tone, words)
    except GenerationError as e:
        st.error(str(e))


c1, c2 = st.columns([1, 1])
if c1.button("Generate", type="primary", use_container_width=True):
    run("generate")
if c2.button("🔄 Regenerate", use_container_width=True, disabled=not state.output):
    # Regenerate repeats the last request with the same settings but a new random result.
    if state.params:
        content_type, topic, tone, words = state.params
    run("generate")

# ---------- Output ----------
if state.output:
    stats = count_stats(state.output)
    m1, m2, m3 = st.columns(3)
    m1.metric("Words", stats["words"])
    m2.metric("Characters", stats["chars"])
    m3.metric("Characters (no spaces)", stats["chars_no_spaces"])

    tab_preview, tab_copy = st.tabs(["Preview", "Copy text"])
    with tab_preview:
        st.markdown('<div class="out">', unsafe_allow_html=True)
        st.markdown(state.output)
        st.markdown("</div>", unsafe_allow_html=True)
    with tab_copy:
        st.caption("Use the copy icon at the top right of the box.")
        st.code(state.output, language=None, wrap_lines=True)  # built-in copy-to-clipboard button
    st.download_button("⬇ Download as .txt", state.output, "content.txt", "text/plain")

    st.divider()
    st.subheader("Refine")
    st.text_input("What should change?", key="refine_text",
                  placeholder="e.g. make it shorter, add more humour, use simpler words")
    if st.button("Apply change"):
        run("refine")
        st.rerun()
