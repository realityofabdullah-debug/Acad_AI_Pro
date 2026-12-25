import io
import os
import re
import tempfile
from PIL import Image
from google import genai

DEFAULT_MODEL = "gemini-3.5-flash-lite"


def get_gemini_client(api_key: str) -> genai.Client:
    """Initializes and returns a Google GenAI client using the provided API key."""
    if not api_key or not api_key.strip():
        raise ValueError("Gemini API key is missing. Add GEMINI_API_KEY in .streamlit/secrets.toml or Streamlit Cloud Secrets.")
    return genai.Client(api_key=api_key.strip())


def scan_messy_notes_multiple(
    api_key: str,
    images_bytes_list: list[bytes],
    mode: str = "Exact Cleanup",
    target_language: str = "English",
    output_style: str = "Structured Notes",
    extra_instructions: str = ""
) -> str:
    """Extracts and cleans text from one or multiple handwritten note images."""
    client = get_gemini_client(api_key)
    images = [Image.open(io.BytesIO(b)) for b in images_bytes_list]

    style_guides = {
        "Structured Notes": "Organize cleanly with headings, subheadings, and key terms.",
        "Comprehensive Detail": "Transcribe accurately, fix errors, expand with deep explanations and examples, and add a summary.",
        "Short Questions & Answers": "Convert all content into concise exam-ready short questions with answers.",
        "Long Questions & Answers": "Convert the material into detailed long exam questions with full structured answers.",
        "MCQs & Quiz": "Generate 10 high-quality MCQs with 4 options, correct answers, and brief explanations.",
        "Summarize & Bullet Points": "Provide an executive summary followed by clear A-to-Z bullet points.",
        "Translate & Simplify": "Translate and rewrite everything in very simple, easy-to-understand language.",
        "Assignment Solution": "Format the output as a complete, well-structured academic assignment solution.",
        "Exam Paper Solution": "Format the output as a clean solved exam paper with step-by-step answers.",
        "PowerPoint Slide Outline": "Structure the content into clear slides using # Slide Title followed by 4-6 concise bullet points per slide."
    }

    guide = style_guides.get(output_style, style_guides["Structured Notes"])

    prompt = f"""
You are AcadAI Pro, an expert academic OCR and document formatting assistant.
Analyze all {len(images)} uploaded page(s) in order.

Mode: {mode}
Output Style: {output_style}
Style Instructions: {guide}
Extra User Instructions: {extra_instructions if extra_instructions else "None"}
Output Language: {target_language}

Use clean Markdown formatting (# headings, ## subheadings, bullet points, bold key terms).
"""
    response = client.models.generate_content(
        model=DEFAULT_MODEL,
        contents=[prompt, *images]
    )
    return response.text or "No text could be extracted from the uploaded image(s)."


def build_professional_cv(
    api_key: str,
    raw_text: str = "",
    images_bytes_list: list[bytes] | None = None,
    target_language: str = "English"
) -> str:
    """Generates a polished, ATS-friendly professional CV from text, voice transcript, or image(s)."""
    client = get_gemini_client(api_key)

    prompt = f"""
You are an expert executive resume writer and career coach.
Create a clean, modern, ATS-friendly professional CV from the provided information.

Requirements:
- Include clear sections: Full Name & Contact Information, Professional Summary, Education, Technical/Core Skills, Projects / Experience, Certifications / Achievements (include sections supported by the input).
- Use strong action verbs and crisp bullet points.
- Output Language: {target_language}
- Output clean Markdown ready for PDF, Word, and PowerPoint export.

User Provided Information:
{raw_text if raw_text else "See attached image(s) for candidate details."}
"""
    contents = [prompt]
    if images_bytes_list:
        for b in images_bytes_list:
            contents.append(Image.open(io.BytesIO(b)))

    response = client.models.generate_content(
        model=DEFAULT_MODEL,
        contents=contents
    )
    return response.text or "Unable to generate CV from the provided input."


def analyze_video_content(
    api_key: str,
    video_bytes: bytes,
    filename: str = "uploaded_video.mp4",
    target_language: str = "English"
) -> str:
    """Uploads a video temporarily to Gemini File API and generates an A-to-Z bullet-point summary."""
    client = get_gemini_client(api_key)
    suffix = os.path.splitext(filename)[1] or ".mp4"
    temp_path = None

    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            tmp.write(video_bytes)
            temp_path = tmp.name

        uploaded_file = client.files.upload(file=temp_path)

        prompt = f"""
Analyze this video from start to finish (A-to-Z).
Provide a thorough, structured breakdown in {target_language}:

## 1. Executive Summary
A concise overview of what the video is about.

## 2. Complete A-to-Z Bullet Points
Chronological, detailed bullet points covering every important topic, explanation, or step discussed.

## 3. Key Takeaways
The top actionable insights or exam-relevant facts.

## 4. Suggested Quiz Questions
3 quick review questions based on the video content.
"""
        response = client.models.generate_content(
            model=DEFAULT_MODEL,
            contents=[uploaded_file, prompt]
        )

        try:
            client.files.delete(name=uploaded_file.name)
        except Exception:
            pass

        return response.text or "No summary could be generated from the video."
    finally:
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)


def process_pdf_intelligence(
    api_key: str,
    content_text: str,
    action: str = "Summarize & Bullet Points",
    target_language: str = "English",
    extra_instructions: str = ""
) -> str:
    """Processes extracted PDF or web text with 10+ academic output options."""
    client = get_gemini_client(api_key)

    action_prompts = {
        "Summarize & Bullet Points": "Create a comprehensive summary followed by clear A-to-Z bullet points.",
        "Short Questions": "Generate 10 clear short conceptual questions with concise answers.",
        "Long Questions": "Generate 5 detailed long exam questions with structured answer outlines.",
        "MCQs & Quiz": "Generate 10 high-quality MCQs with 4 options (A-D), the correct answer, and a brief explanation for each.",
        "Translate & Simplify": "Translate and explain the entire content clearly in simple, easy-to-understand language.",
        "Assignment Solution": "Write a complete, polished academic assignment solution based on the content.",
        "Exam Paper Solution": "Provide a step-by-step solved exam paper format with clear headings.",
        "Key Formulas & Definitions": "Extract and clearly explain all important formulas, terms, and definitions.",
        "Mind-Map Outline": "Create a hierarchical text-based mind-map outline showing core concepts and sub-branches.",
        "PowerPoint Slide Outline": "Convert the document into clean presentation slides using # Slide Title followed by 4-6 crisp bullet points per slide."
    }

    instruction = action_prompts.get(action, action_prompts["Summarize & Bullet Points"])

    prompt = f"""
You are AcadAI Pro, an academic document analyst.
Perform the following task on the provided document/web text.

Task: {instruction}
Extra Instructions: {extra_instructions if extra_instructions else "None"}
Output Language: {target_language}

Content:
{content_text[:30000]}
"""
    response = client.models.generate_content(
        model=DEFAULT_MODEL,
        contents=[prompt]
    )
    return response.text or "Unable to process the document."


def evaluate_assignment(
    api_key: str,
    assignment_text: str,
    criteria: str,
    total_marks: int = 100,
    target_language: str = "English"
) -> dict:
    """Evaluates a student assignment/lab submission against teacher criteria and checks AI indicators."""
    client = get_gemini_client(api_key)

    prompt = f"""
You are an experienced university professor and lab evaluator.
Grade the following student assignment strictly based on the instructor's criteria.

Instructor Criteria / Rubric:
{criteria}

Total Marks: {total_marks}
Output Language: {target_language}

Required Output Format (strictly follow these exact headings):
## Score
Provide only the numeric score out of {total_marks} (e.g., 82/{total_marks}).

## AI-Generation Check
State one status: [Likely Human-Written / Mixed or Edited / Likely AI-Generated] followed by a short 2-sentence explanation.

## Question-by-Question Analysis
Detail what is correct, what is missing, and exact mistakes or code/logic errors found.

## Strengths
Bullet points of well-done sections.

## Areas for Improvement
Clear, constructive steps for the student to improve.

Student Submission:
{assignment_text[:30000]}
"""
    response = client.models.generate_content(
        model=DEFAULT_MODEL,
        contents=[prompt]
    )
    full_text = response.text or "Evaluation could not be completed."

    score_val = 0.0
    score_match = re.search(r"## Score\s*[\n\r]*([0-9]+(?:\.[0-9]+)?)", full_text)
    if score_match:
        score_val = float(score_match.group(1))

    ai_status = "Unknown"
    if "Likely AI-Generated" in full_text:
        ai_status = "Likely AI-Generated"
    elif "Mixed or Edited" in full_text:
        ai_status = "Mixed or Edited"
    elif "Likely Human-Written" in full_text:
        ai_status = "Likely Human-Written"

    return {
        "score": score_val,
        "ai_status": ai_status,
        "feedback": full_text
    }
