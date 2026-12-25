import os
import pandas as pd
import streamlit as st
from dotenv import load_dotenv

import database as db
import utils
import ai_engine

load_dotenv()
db.init_db()

st.set_page_config(
    page_title="AcadAI Pro",
    page_icon="A",
    layout="wide",
    initial_sidebar_state="expanded"
)

SUPPORTED_LANGUAGES = [
    "English", "Urdu", "Arabic", "Spanish", "French",
    "German", "Chinese (Simplified)", "Hindi", "Turkish", "Persian",
    "Russian", "Portuguese", "Italian", "Japanese", "Korean", "Bengali"
]

# 10 High-Contrast Themes (distinct separation between bars, cards, and text)
THEMES = {
    "Dark Navy Gold":    {"bg": "#0F172A", "side": "#1E293B", "card": "#1E293B", "text": "#F8FAFC", "border": "#334155", "accent": "#D4AF37", "accent_text": "#0F172A"},
    "Midnight Blue":     {"bg": "#0B1120", "side": "#172554", "card": "#1E3A8A", "text": "#F8FAFC", "border": "#2563EB", "accent": "#38BDF8", "accent_text": "#0B1120"},
    "Emerald Dark":      {"bg": "#022C22", "side": "#064E3B", "card": "#065F46", "text": "#ECFDF5", "border": "#047857", "accent": "#34D399", "accent_text": "#022C22"},
    "Royal Purple":      {"bg": "#1E1B4B", "side": "#2E1065", "card": "#3B0764", "text": "#FAF5FF", "border": "#6D28D9", "accent": "#C084FC", "accent_text": "#1E1B4B"},
    "Crimson Night":     {"bg": "#1F1014", "side": "#3B131E", "card": "#4C1D24", "text": "#FFF1F2", "border": "#9F1239", "accent": "#FB7185", "accent_text": "#1F1014"},
    "Charcoal Gold":     {"bg": "#18181B", "side": "#27272A", "card": "#27272A", "text": "#FAFAFA", "border": "#3F3F46", "accent": "#FACC15", "accent_text": "#18181B"},
    "Ocean Teal":        {"bg": "#083344", "side": "#164E63", "card": "#155E75", "text": "#ECFEFF", "border": "#0891B2", "accent": "#22D3EE", "accent_text": "#083344"},
    "Crisp Light":       {"bg": "#F8FAFC", "side": "#E2E8F0", "card": "#FFFFFF", "text": "#0F172A", "border": "#CBD5E1", "accent": "#D4AF37", "accent_text": "#0F172A"},
    "Warm Sepia":        {"bg": "#FDF8F0", "side": "#EFE6D5", "card": "#FFFFFF", "text": "#292524", "border": "#D6C7AE", "accent": "#B45309", "accent_text": "#FFFFFF"},
    "Slate Gray Light":  {"bg": "#F1F5F9", "side": "#CBD5E1", "card": "#FFFFFF", "text": "#0F172A", "border": "#94A3B8", "accent": "#2563EB", "accent_text": "#FFFFFF"},
}

GOLD_LOGO_HTML = """
<div style="display:flex; align-items:center; gap:12px; margin-bottom:8px;">
  <svg width="42" height="42" viewBox="0 0 100 100" fill="none" xmlns="http://www.w3.org/2000/svg">
    <rect width="100" height="100" rx="20" fill="#1E293B" stroke="#D4AF37" stroke-width="4"/>
    <path d="M50 18L78 78H65L58 62H42L35 78H22L50 18ZM46 51H54L50 38L46 51Z" fill="#D4AF37"/>
    <circle cx="76" cy="24" r="6" fill="#38BDF8"/>
  </svg>
  <div>
    <div style="font-size:24px; font-weight:800; color:#D4AF37; letter-spacing:0.5px; line-height:1.1;">AcadAI Pro</div>
    <div style="font-size:12px; color:#94A3B8; letter-spacing:0.4px;">Multi-Modal Academic Intelligence</div>
  </div>
</div>
"""


def get_api_key() -> str:
    """Fetches Gemini API key securely from secrets.toml, environment, or current session."""
    if st.session_state.get("custom_api_key"):
        return st.session_state["custom_api_key"].strip()
    try:
        if "GEMINI_API_KEY" in st.secrets:
            return str(st.secrets["GEMINI_API_KEY"]).strip()
    except Exception:
        pass
    return os.getenv("GEMINI_API_KEY", "").strip()


def apply_custom_css(theme_name: str = "Dark Navy Gold", font_size: int = 16):
    t = THEMES.get(theme_name, THEMES["Dark Navy Gold"])
    st.markdown(f"""
    <style>
        .stApp {{
            background-color: {t['bg']};
            color: {t['text']};
            font-size: {font_size}px;
        }}
        section[data-testid="stSidebar"] {{
            background-color: {t['side']} !important;
            border-right: 1px solid {t['border']};
        }}
        section[data-testid="stSidebar"] * {{
            color: {t['text']} !important;
        }}
        h1, h2, h3, h4, p, li, label, span {{
            color: {t['text']};
        }}
        .stTextInput input, .stTextArea textarea, .stSelectbox div[data-baseweb="select"] > div {{
            background-color: {t['card']} !important;
            color: {t['text']} !important;
            border: 1px solid {t['border']} !important;
            border-radius: 8px !important;
        }}
        .stButton > button {{
            background-color: {t['accent']} !important;
            color: {t['accent_text']} !important;
            font-weight: 700 !important;
            border: none !important;
            border-radius: 8px !important;
            padding: 0.45rem 1.1rem !important;
        }}
        .stDownloadButton > button {{
            background-color: #2563EB !important;
            color: #FFFFFF !important;
            font-weight: 600 !important;
            border-radius: 8px !important;
            border: none !important;
        }}
    </style>
    """, unsafe_allow_html=True)


def render_export_controls(title: str, content: str, key_prefix: str):
    """PDF, Word (.docx), PowerPoint (.pptx), and Copy/Share controls."""
    st.markdown("#### Export, Share & Save")
    c1, c2, c3, c4 = st.columns([1, 1, 1, 1.5])
    with c1:
        st.download_button(
            "Download PDF",
            data=utils.generate_pdf_bytes(title, content),
            file_name=f"{title.replace(' ', '_')}.pdf",
            mime="application/pdf",
            key=f"{key_prefix}_pdf"
        )
    with c2:
        st.download_button(
            "Download Word",
            data=utils.generate_docx_bytes(title, content),
            file_name=f"{title.replace(' ', '_')}.docx",
            mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            key=f"{key_prefix}_docx"
        )
    with c3:
        st.download_button(
            "Download PPTX",
            data=utils.generate_pptx_bytes(title, content),
            file_name=f"{title.replace(' ', '_')}.pptx",
            mime="application/vnd.openxmlformats-officedocument.presentationml.presentation",
            key=f"{key_prefix}_pptx"
        )
    with c4:
        with st.expander("Copy / Share Text"):
            st.code(content, language="markdown")


def render_universal_input_bar(key_prefix: str):
    """Provides + (Multiple Upload), Chrome URL, Camera, and Mic inputs in one clean row."""
    c_plus, c_chrome, c_cam, c_mic = st.columns(4)
    uploaded_files = []
    chrome_url = ""
    camera_pic = None
    mic_audio = None

    with c_plus:
        with st.popover("+ Upload Files / Photos", use_container_width=True):
            uploaded_files = st.file_uploader(
                "Select one or multiple files",
                type=["png", "jpg", "jpeg", "pdf", "txt"],
                accept_multiple_files=True,
                key=f"{key_prefix}_multi"
            )
    with c_chrome:
        with st.popover("Chrome / Web URL", use_container_width=True):
            chrome_url = st.text_input(
                "Paste web page URL",
                placeholder="https://example.com/article",
                key=f"{key_prefix}_url"
            )
    with c_cam:
        with st.popover("Camera Scan", use_container_width=True):
            camera_pic = st.camera_input("Take a photo", key=f"{key_prefix}_cam")
    with c_mic:
        with st.popover("Mic (Voice)", use_container_width=True):
            mic_audio = st.audio_input("Record voice note", key=f"{key_prefix}_mic")

    return uploaded_files, chrome_url, camera_pic, mic_audio
def render_auth_screen():
    apply_custom_css("Dark Navy Gold", 16)
    _, center, _ = st.columns([1, 1.8, 1])
    with center:
        st.markdown(GOLD_LOGO_HTML, unsafe_allow_html=True)
        st.markdown(
            "<p style='color:#CBD5E1; margin-bottom:20px;'>"
            "Scan messy notes, generate PDF/Word/PPTX slides, build CVs, "
            "summarize videos/PDFs, and grade class assignments.</p>",
            unsafe_allow_html=True
        )
        tab_login, tab_signup = st.tabs(["Login", "Create Account"])

        with tab_login:
            username = st.text_input("Username", key="login_user")
            password = st.text_input("Password", type="password", key="login_pass")
            c1, c2 = st.columns(2)
            with c1:
                if st.button("Sign In", use_container_width=True):
                    user = db.verify_user(username, password)
                    if user:
                        st.session_state["user"] = user
                        st.session_state["settings"] = db.get_user_settings(user["username"])
                        st.rerun()
                    else:
                        st.error("Invalid username or password.")
            with c2:
                if st.button("Continue as Demo", use_container_width=True):
                    demo_user = db.verify_user("demo", "demo123")
                    if demo_user:
                        st.session_state["user"] = demo_user
                        st.session_state["settings"] = db.get_user_settings("demo")
                        st.rerun()

        with tab_signup:
            new_user = st.text_input("Choose Username", key="reg_user")
            new_email = st.text_input("Email Address", key="reg_email")
            new_pass = st.text_input("Create Password", type="password", key="reg_pass")
            new_role = st.selectbox("Account Role", ["student", "teacher"], key="reg_role")
            if st.button("Register Account", use_container_width=True):
                if not new_user or not new_pass:
                    st.warning("Username and password are required.")
                else:
                    ok, msg = db.create_user(new_user, new_email, new_pass, new_role)
                    if ok:
                        st.success(msg + " Please sign in.")
                    else:
                        st.error(msg)


def render_main_app():
    user = st.session_state["user"]
    settings = st.session_state.get("settings", db.get_user_settings(user["username"]))
    apply_custom_css(settings.get("theme", "Dark Navy Gold"), settings.get("font_size", 16))

    with st.sidebar:
        st.markdown(GOLD_LOGO_HTML, unsafe_allow_html=True)
        st.markdown(f"**User:** `{user['username']}`  |  **Plan:** `{settings.get('subscription', 'Free')}`")
        st.divider()

        page = st.radio(
            "Navigation",
            [
                "Notes Scanner & Slides Maker",
                "CV / Resume Builder",
                "Video Summarizer",
                "PDF Intelligence (10+ Modes)",
                "Teacher Bulk Checker",
                "History (Rename & Export)",
                "Settings (10 Themes)"
            ],
            index=0
        )

        st.divider()
        if st.button("Logout", use_container_width=True):
            for k in ["user", "settings"]:
                st.session_state.pop(k, None)
            st.rerun()

    api_key = get_api_key()
    target_lang = settings.get("language", "English")

    # --- MODULE 1: NOTES SCANNER & SLIDES MAKER ---
    if page == "Notes Scanner & Slides Maker":
        st.title("Smart Notes Scanner & PDF/Word/PPTX Maker")
        st.write("Upload 1 to 10+ messy note photos, scan with camera, or paste Chrome URL instructions to generate clean PDF, Word, or PowerPoint slides.")

        files, url, cam_pic, _ = render_universal_input_bar("notes")
        mode = st.selectbox("Processing Mode", ["Exact Cleanup", "Comprehensive Detail"])
        output_style = st.selectbox(
            "Output Style (10 Options)",
            [
                "Structured Notes", "Comprehensive Detail", "Short Questions & Answers",
                "Long Questions & Answers", "MCQs & Quiz", "Summarize & Bullet Points",
                "Translate & Simplify", "Assignment Solution", "Exam Paper Solution",
                "PowerPoint Slide Outline"
            ]
        )
        extra_inst = st.text_input("Extra Instructions (Optional)", placeholder="e.g., Make 6 clean presentation slides with key definitions")

        if st.button("Generate Output"):
            if not api_key:
                st.error("API key missing. Configure GEMINI_API_KEY in .streamlit/secrets.toml or Streamlit Cloud Secrets.")
            else:
                img_bytes = []
                if files:
                    for f in files:
                        if f.type.startswith("image/"):
                            img_bytes.append(f.getvalue())
                if cam_pic:
                    img_bytes.append(cam_pic.getvalue())

                with st.spinner("Processing pages and building structured output..."):
                    try:
                        if img_bytes:
                            res = ai_engine.scan_messy_notes_multiple(
                                api_key, img_bytes, mode, target_lang, output_style, extra_inst
                            )
                        elif url.strip():
                            web_txt = utils.fetch_text_from_url(url)
                            res = ai_engine.process_pdf_intelligence(api_key, web_txt, output_style, target_lang, extra_inst)
                        else:
                            st.warning("Please upload image(s), use Camera, or provide a Chrome URL.")
                            res = None

                        if res:
                            st.session_state["last_notes"] = res
                            db.save_history(user["username"], "Notes & Slides", f"{output_style}", res)
                    except Exception as e:
                        st.error(f"Error: {str(e)}")

        if st.session_state.get("last_notes"):
            st.markdown(st.session_state["last_notes"])
            render_export_controls("AcadAI_Notes", st.session_state["last_notes"], "notes_exp")

    # --- MODULE 2: CV / RESUME BUILDER ---
    elif page == "CV / Resume Builder":
        st.title("Professional CV / Resume Builder")
        st.write("Enter text, upload rough page photos, use camera, or paste a web profile link.")

        files, url, cam_pic, _ = render_universal_input_bar("cv")
        raw_info = st.text_area("Enter Details (Name, Contact, Education, Skills, Projects, Experience)", height=160)

        if st.button("Generate Professional CV"):
            if not api_key:
                st.error("API key missing. Configure GEMINI_API_KEY in secrets.toml.")
            else:
                img_bytes = [f.getvalue() for f in files if f.type.startswith("image/")] if files else []
                if cam_pic:
                    img_bytes.append(cam_pic.getvalue())
                combined_text = raw_info
                if url.strip():
                    combined_text += "\n\nWeb Info:\n" + utils.fetch_text_from_url(url)

                if not combined_text.strip() and not img_bytes:
                    st.warning("Please provide text or upload an image.")
                else:
                    with st.spinner("Creating professional ATS-friendly CV..."):
                        try:
                            cv_out = ai_engine.build_professional_cv(api_key, combined_text, img_bytes, target_lang)
                            st.session_state["last_cv"] = cv_out
                            db.save_history(user["username"], "CV Builder", "Professional CV", cv_out)
                        except Exception as e:
                            st.error(f"Error: {str(e)}")

        if st.session_state.get("last_cv"):
            st.markdown(st.session_state["last_cv"])
            render_export_controls("Professional_CV", st.session_state["last_cv"], "cv_exp")
            # --- MODULE 3: VIDEO SUMMARIZER ---
    elif page == "Video Summarizer":
        st.title("A-to-Z Video Summarizer")
        video_file = st.file_uploader("Upload Video (MP4, MOV, AVI, WEBM)", type=["mp4", "mov", "avi", "webm"])
        if video_file and st.button("Analyze Video A-to-Z"):
            if not api_key:
                st.error("API key missing. Configure GEMINI_API_KEY in secrets.toml.")
            else:
                with st.spinner("Analyzing video A-to-Z..."):
                    try:
                        vid_sum = ai_engine.analyze_video_content(api_key, video_file.getvalue(), video_file.name, target_lang)
                        st.session_state["last_vid"] = vid_sum
                        db.save_history(user["username"], "Video Summarizer", video_file.name, vid_sum)
                    except Exception as e:
                        st.error(f"Error: {str(e)}")

        if st.session_state.get("last_vid"):
            st.markdown(st.session_state["last_vid"])
            render_export_controls("Video_Summary", st.session_state["last_vid"], "vid_exp")

    # --- MODULE 4: PDF INTELLIGENCE (10+ MODES) ---
    elif page == "PDF Intelligence (10+ Modes)":
        st.title("PDF & Web Intelligence")
        files, url, _, _ = render_universal_input_bar("pdf_ai")
        action = st.selectbox(
            "Choose Analysis Mode",
            [
                "Summarize & Bullet Points", "Short Questions", "Long Questions",
                "MCQs & Quiz", "Translate & Simplify", "Assignment Solution",
                "Exam Paper Solution", "Key Formulas & Definitions",
                "Mind-Map Outline", "PowerPoint Slide Outline"
            ]
        )
        extra_inst = st.text_input("Custom Instructions (Optional)", key="pdf_extra")

        if st.button("Run Analysis"):
            if not api_key:
                st.error("API key missing. Configure GEMINI_API_KEY in secrets.toml.")
            else:
                combined_txt = ""
                if files:
                    for f in files:
                        if f.name.lower().endswith(".pdf"):
                            combined_txt += f"\n\n=== {f.name} ===\n" + utils.extract_text_from_pdf(f)
                        elif f.name.lower().endswith(".txt"):
                            combined_txt += f"\n\n=== {f.name} ===\n" + f.getvalue().decode("utf-8", "ignore")
                if url.strip():
                    combined_txt += f"\n\n=== {url} ===\n" + utils.fetch_text_from_url(url)

                if not combined_txt.strip():
                    st.warning("Upload at least one PDF/TXT file or paste a Chrome URL.")
                else:
                    with st.spinner("Processing document(s)..."):
                        try:
                            out = ai_engine.process_pdf_intelligence(api_key, combined_txt, action, target_lang, extra_inst)
                            st.session_state["last_pdf"] = out
                            db.save_history(user["username"], "PDF Intelligence", action, out)
                        except Exception as e:
                            st.error(f"Error: {str(e)}")

        if st.session_state.get("last_pdf"):
            st.markdown(st.session_state["last_pdf"])
            render_export_controls("PDF_Analysis", st.session_state["last_pdf"], "pdf_exp")

    # --- MODULE 5: TEACHER BULK ASSIGNMENT CHECKER ---
    elif page == "Teacher Bulk Checker":
        st.title("Teacher Bulk Assignment & Plagiarism Checker")
        st.write("Upload up to 40-50 student PDFs collectively to check AI-generation status, grade submissions, and detect matching assignments across the class.")

        c1, c2 = st.columns([2, 1])
        with c1:
            assign_title = st.text_input("Assignment Title", value="Lab Assignment")
            criteria = st.text_area("Marking Criteria & Instructions", height=100, placeholder="Check logic accuracy, code syntax, output screenshots, and completeness.")
        with c2:
            total_marks = st.number_input("Total Marks", min_value=5, max_value=200, value=100)
            bulk_pdfs = st.file_uploader("Upload Student PDFs (Multiple Allowed)", type=["pdf"], accept_multiple_files=True)

        if bulk_pdfs and st.button("Evaluate All & Check Class Matching"):
            if not api_key:
                st.error("API key missing. Configure GEMINI_API_KEY in secrets.toml.")
            else:
                submissions = []
                eval_rows = []
                progress = st.progress(0)
                total = len(bulk_pdfs)

                for idx, pf in enumerate(bulk_pdfs):
                    sub_txt = utils.extract_text_from_pdf(pf)
                    submissions.append((pf.name, sub_txt))
                    res = ai_engine.evaluate_assignment(
                        api_key, sub_txt, criteria or "Standard academic accuracy.", int(total_marks), target_lang
                    )
                    eval_rows.append({
                        "Student File": pf.name,
                        "Score": res["score"],
                        "AI Check": res["ai_status"],
                        "Feedback": res["feedback"]
                    })
                    db.save_assignment_record(
                        user["username"], assign_title, pf.name, criteria, sub_txt[:4000],
                        res["score"], res["ai_status"], "Checked in batch", res["feedback"]
                    )
                    progress.progress((idx + 1) / total)

                st.session_state["bulk_results"] = eval_rows
                if len(submissions) >= 2:
                    st.session_state["similarity_matrix"] = utils.compute_class_similarity_matrix(submissions)

        if st.session_state.get("bulk_results"):
            st.markdown("### Grading & AI-Detection Summary")
            df_eval = pd.DataFrame(st.session_state["bulk_results"])
            st.dataframe(df_eval[["Student File", "Score", "AI Check"]], use_container_width=True)
            st.download_button(
                "Export Grades CSV",
                data=df_eval.to_csv(index=False).encode("utf-8"),
                file_name=utils.format_csv_filename("grades"),
                mime="text/csv"
            )

        if st.session_state.get("similarity_matrix"):
            st.markdown("### Class Matching / Plagiarism Report")
            df_sim = pd.DataFrame(st.session_state["similarity_matrix"])
            st.dataframe(df_sim, use_container_width=True)

    # --- MODULE 6: HISTORY (RENAME, DELETE & EXPORT) ---
    elif page == "History (Rename & Export)":
        st.title("Saved History")
        items = db.get_user_history(user["username"])
        if not items:
            st.info("No saved work yet.")
        else:
            for item in items:
                with st.expander(f"[{item['module']}] {item['title']} — {item['created_at']}"):
                    c1, c2, c3 = st.columns([3, 1, 1])
                    with c1:
                        new_t = st.text_input("Rename Entry", value=item["title"], key=f"ren_{item['id']}")
                    with c2:
                        if st.button("Save Name", key=f"btn_ren_{item['id']}"):
                            db.rename_history_item(item["id"], new_t)
                            st.rerun()
                    with c3:
                        if st.button("Delete", key=f"btn_del_{item['id']}"):
                            db.delete_history_item(item["id"])
                            st.rerun()
                    st.markdown(item["content"])
                    render_export_controls(item["title"], item["content"], f"hist_{item['id']}")

    # --- MODULE 7: SETTINGS (10 THEMES) ---
    elif page == "Settings (10 Themes)":
        st.title("Settings & Appearance")
        with st.form("settings_form"):
            theme_names = list(THEMES.keys())
            cur_theme = settings.get("theme", "Dark Navy Gold")
            t_idx = theme_names.index(cur_theme) if cur_theme in theme_names else 0
            new_theme = st.selectbox("Select Theme (10 Options)", theme_names, index=t_idx)

            cur_lang = settings.get("language", "English")
            l_idx = SUPPORTED_LANGUAGES.index(cur_lang) if cur_lang in SUPPORTED_LANGUAGES else 0
            new_lang = st.selectbox("Output Language", SUPPORTED_LANGUAGES, index=l_idx)

            new_font = st.slider("Font Size (px)", 14, 22, int(settings.get("font_size", 16)))
            api_input = st.text_input(
                "Optional Session API Key Override (Leave blank to use secrets.toml)",
                value=st.session_state.get("custom_api_key", ""),
                type="password"
            )
            if st.form_submit_button("Save Settings"):
                db.update_user_settings(user["username"], new_theme, new_lang, new_font)
                st.session_state["settings"] = db.get_user_settings(user["username"])
                if api_input.strip():
                    st.session_state["custom_api_key"] = api_input.strip()
                st.success("Settings saved!")
                st.rerun()


if "user" not in st.session_state:
    render_auth_screen()
else:
    render_main_app()