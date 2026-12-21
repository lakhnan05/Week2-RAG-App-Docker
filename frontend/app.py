import html
import requests
import streamlit as st
import os

SERVER_URL = os.getenv("SERVER_URL", "http://127.0.0.1:8000").rstrip("/")

PAGE_TITLE = "Spotify Architecture Q&A"
PAGE_ICON = "📄"
APP_HEADING = "Spotify Architecture Q&A"
APP_CAPTION = "Ask your question about the Spotify Architecture."
QUESTION_LABEL = "Question"
QUESTION_PLACEHOLDER = "Ask your question..."
SUBMIT_LABEL = "Submit question"
CLEAR_LABEL = "Clear"


def inject_macos_styles() -> None:
    st.markdown(
        """
        <style>
        /* ---------- macOS design tokens (light) ---------- */
        :root {
            --font-ui: -apple-system, BlinkMacSystemFont, "SF Pro Text", "SF Pro Display",
                       "Helvetica Neue", Helvetica, Arial, sans-serif;
            --font-mono: ui-monospace, "SF Mono", SFMono-Regular, Menlo, Monaco, monospace;

            color-scheme: light;
            --accent: #007aff;
            --accent-hover: #0a84ff;
            --accent-soft: rgba(0, 122, 255, 0.10);
            --accent-ring: rgba(0, 122, 255, 0.35);

            --window-bg: #ececec;
            --content-bg: #f5f5f7;
            --surface: #ffffff;
            --surface-2: #f2f2f7;
            --separator: rgba(60, 60, 67, 0.16);
            --separator-strong: rgba(60, 60, 67, 0.29);

            --label: #1d1d1f;
            --label-secondary: #6e6e73;
            --label-tertiary: #8e8e93;

            --btn-bg: linear-gradient(#ffffff, #f4f4f5);
            --btn-border: rgba(0, 0, 0, 0.14);

            --radius-card: 12px;
            --radius-control: 7px;

            --shadow-card: 0 0 0 0.5px rgba(0, 0, 0, 0.08), 0 1px 3px rgba(0, 0, 0, 0.06),
                           0 8px 24px rgba(0, 0, 0, 0.04);
            --shadow-btn: 0 0.5px 1px rgba(0, 0, 0, 0.18);
        }

        /* ---------- Base ---------- */
        html, body, [data-testid="stAppViewContainer"], .stApp {
            font-family: var(--font-ui) !important;
            -webkit-font-smoothing: antialiased;
        }

        [data-testid="stAppViewContainer"] {
            background: var(--content-bg);
            color: var(--label);
        }

        [data-testid="stHeader"],
        [data-testid="stToolbar"],
        [data-testid="stSidebar"],
        [data-testid="collapsedControl"] {
            display: none;
        }

        [data-testid="stMainBlockContainer"] {
            max-width: 820px;
            padding-top: 2.5rem;
            padding-bottom: 4rem;
        }

        /* ---------- Typography ---------- */
        h1 {
            color: var(--label) !important;
            font-family: var(--font-ui) !important;
            font-size: 1.9rem !important;
            font-weight: 700 !important;
            letter-spacing: -0.022em;
            margin-bottom: 0.15rem !important;
        }
        [data-testid="stCaptionContainer"] p,
        [data-testid="stCaptionContainer"] * {
            color: var(--label-secondary) !important;
            font-size: 0.95rem;
        }

        /* ---------- Cards / grouped surfaces ---------- */
        [data-testid="stVerticalBlockBorderWrapper"] {
            background: var(--surface);
            border: none !important;
            border-radius: var(--radius-card);
            box-shadow: var(--shadow-card);
            padding: 0.5rem 0.6rem;
        }
        .ui-card {
            background: var(--surface);
            border: none;
            border-radius: var(--radius-card);
            box-shadow: var(--shadow-card);
            padding: 1.1rem 1.3rem;
            margin-top: 1rem;
        }
        .ui-card-label {
            color: var(--label-tertiary);
            font-size: 0.72rem;
            font-weight: 600;
            letter-spacing: 0.06em;
            margin-bottom: 0.45rem;
            text-transform: uppercase;
        }
        .ui-card-question {
            color: var(--label);
            font-size: 1.05rem;
            font-weight: 600;
            line-height: 1.45;
        }
        .ui-card-body {
            color: var(--label);
            font-size: 0.97rem;
            line-height: 1.6;
        }
        .ui-card-sources,
        .ui-card-sources strong {
            color: var(--label-secondary) !important;
            -webkit-text-fill-color: var(--label-secondary) !important;
        }
        .ui-card-sources {
            background: var(--accent-soft);
            border-radius: var(--radius-control);
            font-size: 0.85rem;
            margin-top: 1rem;
            padding: 0.55rem 0.8rem;
        }
        .ui-card-sources strong {
            color: var(--accent) !important;
            -webkit-text-fill-color: var(--accent) !important;
        }

        /* ---------- Text area (macOS text field + focus ring) ---------- */
        [data-testid="stTextArea"] label,
        [data-testid="stTextArea"] label p {
            color: var(--label) !important;
            font-weight: 600;
            font-size: 0.88rem;
        }
        [data-testid="stTextArea"] [data-baseweb="textarea"],
        [data-testid="stTextArea"] [data-baseweb="base-input"] {
            background: var(--surface) !important;
            border-radius: var(--radius-control) !important;
        }
        [data-testid="stTextArea"] textarea {
            background: var(--surface) !important;
            border: 0.5px solid var(--separator-strong) !important;
            border-radius: var(--radius-control) !important;
            box-shadow: inset 0 0.5px 1px rgba(0, 0, 0, 0.08);
            color: var(--label) !important;
            -webkit-text-fill-color: var(--label) !important;
            font-family: var(--font-ui) !important;
            transition: box-shadow 0.15s ease, border-color 0.15s ease;
        }
        [data-testid="stTextArea"] textarea:focus {
            border-color: var(--accent) !important;
            box-shadow: 0 0 0 3px var(--accent-ring) !important;
            outline: none !important;
        }
        [data-testid="stTextArea"] textarea::placeholder {
            color: var(--label-tertiary) !important;
            -webkit-text-fill-color: var(--label-tertiary) !important;
            opacity: 1;
        }

        /* ---------- Buttons ---------- */
        .stButton > button[kind="primary"] {
            background: var(--accent) !important;
            border: none !important;
            border-radius: var(--radius-control) !important;
            box-shadow: var(--shadow-btn);
            color: #ffffff !important;
            -webkit-text-fill-color: #ffffff !important;
            font-family: var(--font-ui) !important;
            font-weight: 500;
            transition: background 0.12s ease, transform 0.05s ease;
        }
        .stButton > button[kind="primary"]:hover {
            background: var(--accent-hover) !important;
        }
        .stButton > button[kind="primary"]:active {
            transform: scale(0.985);
        }

        .stButton > button[kind="secondary"] {
            background: var(--btn-bg) !important;
            border: 0.5px solid var(--btn-border) !important;
            border-radius: var(--radius-control) !important;
            box-shadow: var(--shadow-btn);
            color: var(--label) !important;
            -webkit-text-fill-color: var(--label) !important;
            font-family: var(--font-ui) !important;
            font-weight: 500;
        }
        .stButton > button[kind="secondary"]:hover {
            filter: brightness(0.97);
        }

        /* ---------- Alerts ---------- */
        [data-testid="stAlert"] {
            border-radius: var(--radius-card) !important;
            border: none !important;
            box-shadow: var(--shadow-card);
        }
        .empty-question-warning {
            background: var(--surface) !important;
            border: 0.5px solid var(--separator);
            border-radius: var(--radius-card);
            box-shadow: var(--shadow-card);
            color: var(--label) !important;
            margin-top: 1rem;
            padding: 0.8rem 1rem;
        }

        /* ---------- Disclosure group (expander) ---------- */
        [data-testid="stExpander"],
        [data-testid="stExpander"] details,
        [data-testid="stExpander"] [data-testid="stExpanderDetails"] {
            background: var(--surface) !important;
            border: none !important;
            border-radius: var(--radius-card) !important;
            color: var(--label) !important;
        }
        [data-testid="stExpander"] {
            box-shadow: var(--shadow-card);
            margin-top: 1rem;
            overflow: hidden;
        }
        [data-testid="stExpander"] summary,
        [data-testid="stExpander"] summary span,
        [data-testid="stExpander"] summary p {
            color: var(--label) !important;
            -webkit-text-fill-color: var(--label) !important;
            font-weight: 600;
            font-size: 0.92rem;
        }

        .citation-snippet {
            background: var(--surface-2);
            border: 0.5px solid var(--separator);
            border-radius: 8px;
            color: var(--label) !important;
            -webkit-text-fill-color: var(--label) !important;
            font-family: var(--font-mono);
            font-size: 0.8rem;
            line-height: 1.5;
            margin: 0.35rem 0 0.9rem;
            padding: 0.7rem 0.85rem;
            white-space: pre-wrap;
        }

        /* ---------- Scrollbars ---------- */
        ::-webkit-scrollbar { width: 10px; height: 10px; }
        ::-webkit-scrollbar-thumb {
            background: rgba(128, 128, 128, 0.4);
            border-radius: 10px;
            border: 2px solid transparent;
            background-clip: padding-box;
        }
        ::-webkit-scrollbar-track { background: transparent; }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_card(label: str, body_html: str, extra_html: str = "") -> None:
    st.markdown(
        f"""
        <section class="ui-card">
            <div class="ui-card-label">{html.escape(label)}</div>
            {body_html}
            {extra_html}
        </section>
        """,
        unsafe_allow_html=True,
    )


def main() -> None:
    st.set_page_config(
        page_title=PAGE_TITLE,
        page_icon=PAGE_ICON,
        layout="wide",
        initial_sidebar_state="collapsed",
    )
    inject_macos_styles()

    st.title(APP_HEADING)
    st.caption(APP_CAPTION)

    st.session_state.setdefault("latest_result", None)
    st.session_state.setdefault("show_empty_question_warning", False)

    if st.session_state.pop("clear_requested", False):
        st.session_state.latest_result = None
        st.session_state.question_input = ""
        st.session_state.show_empty_question_warning = False

    try:
        health_resp = requests.get(f"{SERVER_URL}/health", timeout=5)
        health_resp.raise_for_status()
        ready = health_resp.json().get("store_ready", False)
    except Exception as exc:
        st.error(f"Cannot reach backend server at `{SERVER_URL}`: {exc}")
        return

    if not ready:
        render_card(
            "Setup",
            '<div class="ui-card-body">No vector store index found yet. Click below to index the PDFs in <code>documents/</code>.</div>',
        )
        if st.button("Build Vector Store", type="primary"):
            with st.spinner("Indexing PDFs on backend..."):
                try:
                    idx_resp = requests.post(f"{SERVER_URL}/index", timeout=300)
                    idx_resp.raise_for_status()
                    stats = idx_resp.json()
                    st.success(f"Indexed {stats['pdfs']} PDFs into {stats['chunks']} chunks.")
                    st.rerun()
                except Exception as exc:
                    st.error(f"Indexing failed: {exc}")
        return

    with st.container(border=True):
        question = st.text_area(
            QUESTION_LABEL,
            placeholder=QUESTION_PLACEHOLDER,
            height=110,
            key="question_input",
        )
        col_submit, col_clear = st.columns([4, 1])
        with col_submit:
            submitted = st.button(SUBMIT_LABEL, type="primary", use_container_width=True)
        with col_clear:
            cleared = st.button(CLEAR_LABEL, use_container_width=True)

    if cleared:
        st.session_state.clear_requested = True
        st.session_state.show_empty_question_warning = False
        st.rerun()

    if submitted:
        cleaned_question = question.strip()
        if not cleaned_question:
            st.session_state.show_empty_question_warning = True
        else:
            st.session_state.show_empty_question_warning = False
            with st.spinner("Searching documents and generating answer..."):
                try:
                    resp = requests.post(
                        f"{SERVER_URL}/ask",
                        json={"question": cleaned_question},
                        timeout=120,
                    )
                    resp.raise_for_status()
                    st.session_state.latest_result = resp.json()
                except Exception as exc:
                    st.error(f"Request failed: {exc}")

    if st.session_state.show_empty_question_warning:
        st.markdown(
            '<div class="empty-question-warning">Enter a question before submitting.</div>',
            unsafe_allow_html=True,
        )

    result = st.session_state.latest_result
    if result:
        render_card(
            "Question",
            f'<div class="ui-card-question">{html.escape(result["question"])}</div>',
        )

        sources_html = ""
        if result.get("sources"):
            sources_html = (
                f'<div class="ui-card-sources"><strong>Sources:</strong> '
                f'{html.escape(result["sources"])}</div>'
            )

        render_card(
            "Answer",
            f'<div class="ui-card-body">{html.escape(result["answer"]).replace(chr(10), "<br>")}</div>',
            extra_html=sources_html,
        )

        if result.get("citations"):
            with st.expander("References"):
                for item in result["citations"]:
                    st.markdown(
                        f"**{item['rank']}. {html.escape(item['source'])} — "
                        f"{html.escape(item['page'])}**"
                    )
                    snippet = html.escape(item["snippet"][:600])
                    st.markdown(
                        f'<div class="citation-snippet">{snippet}</div>',
                        unsafe_allow_html=True,
                    )


if __name__ == "__main__":
    main()