# AcadAI Pro

AcadAI Pro is a practical, multi-modal academic assistant built with Python, Streamlit, and the Google Gemini API. I built this tool to bring everyday student and teacher workflows into one clean workspace—whether you are turning messy handwritten notes into readable study guides, breaking down dense PDFs, creating a CV, or checking student assignments in bulk.

## What It Does

* **Handwriting OCR & Cleanup:** Upload a photo or snap a picture of handwritten notes, and AcadAI Pro converts and organizes them into clean, structured text.
* **PDF & Web Intelligence:** Drop in multiple PDFs or paste a web URL to generate summaries, MCQs, short and long exam questions, translations, or PowerPoint slide outlines (10+ academic modes).
* **Multi-Modal CV Builder:** Build a tailored resume using text, voice input, an uploaded photo, or a live camera scan.
* **Video Summarizer:** Pull key takeaways, structured notes, and revision points from educational video content.
* **Bulk Assignment Checker (For Teachers):** Review multiple student submissions at once with grading feedback, AI-content indicators, and a class-wide similarity matrix.
* **Instant Document Exports:** Every output can be downloaded right away as a clean **PDF (`.pdf`)**, an editable **Word document (`.docx`)**, or a styled **PowerPoint deck (`.pptx`)**.
* **Universal Input & Languages:** Supports multiple file uploads, web links, camera scans, microphone input, and 15+ languages.
* **Accounts, Demo Mode & History:** Includes Login/Sign Up, a one-click **Continue as Demo** option, and full history management to rename, delete, or re-download past work.
* **10 High-Contrast Themes:** Designed with crisp, readable color themes so text, cards, and buttons always stay clear.

## Project Structure

```text
AcadAI Pro/
├── .streamlit/
│   ├── config.toml      # Streamlit layout and theme settings
│   └── secrets.toml     # Local API key (ignored by Git)
├── .gitignore           # Keeps secrets, databases, and cache files off GitHub
├── requirements.txt     # Required Python packages
├── database.py          # SQLite database for users and saved history
├── utils.py             # PDF/URL readers and PDF/DOCX/PPTX exporters
├── ai_engine.py         # Google Gemini API integration and prompts
├── app.py               # Main Streamlit interface and routing
└── README.md            # Project documentation
