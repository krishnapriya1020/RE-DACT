import streamlit as st
import spacy
import re
import PyPDF2
from docx import Document
from PIL import Image
import pytesseract


# ---------- Load NLP Model ----------
nlp = spacy.load("en_core_web_sm")


# ---------- Regex PII Rules ----------
pii_patterns = {
    "PHONE": r"\b[6-9]\d{9}\b",
    "EMAIL": r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-z]{2,}",
    "AADHAAR": r"\b\d{4}\s\d{4}\s\d{4}\b",
    "PAN": r"[A-Z]{5}\d{4}[A-Z]",
    "CREDIT_CARD": r"\b(?:\d[ -]*?){13,16}\b"
}


st.title("RE-DACT — PII Detection & Redaction Tool")


# ---------- Redaction Levels ----------
redaction_level = st.selectbox(
    " Select Redaction Level",
    [
        "Level 1 – Basic Masking",
        "Level 2 – Name Replacement",
        "Level 3 – Full Anonymization"
    ]
)


# ---------- File Upload ----------
file = st.file_uploader(
    "📂 Upload PDF / Word / Text / Image",
    type=["pdf", "docx", "txt", "png", "jpg", "jpeg"]
)

text_input = st.text_area("Or enter text manually:")


# ---------- Text Extract Functions ----------
def extract_pdf_text(file):
    reader = PyPDF2.PdfReader(file)
    return "\n".join([page.extract_text() for page in reader.pages])


def extract_docx_text(file):
    doc = Document(file)
    return "\n".join([p.text for p in doc.paragraphs])


def extract_txt_text(file):
    return file.read().decode("utf-8")


def extract_image_text(file):
    img = Image.open(file)
    return pytesseract.image_to_string(img)


# ---------- Load Text ----------
text = ""

if file:
    if file.type == "application/pdf":
        text = extract_pdf_text(file)
        st.success("PDF loaded ✔")

    elif file.type == "application/vnd.openxmlformats-officedocument.wordprocessingml.document":
        text = extract_docx_text(file)
        st.success("Word document loaded ✔")

    elif file.type == "text/plain":
        text = extract_txt_text(file)
        st.success("Text file loaded ✔")

    else:   # image
        text = extract_image_text(file)
        st.success("Image processed using OCR ✔")

    st.text_area("Extracted Content", text, height=220)

else:
    text = text_input


# ---------- REDACTION LOGIC ----------
if st.button("Run Redaction") and text:

    doc = nlp(text)
    redacted_text = text   # fresh copy every run

    name_map = {}
    entity_counters = {"PERSON": 1, "GPE": 1, "ORG": 1}

    def get_placeholder(label):
        c = entity_counters[label]
        entity_counters[label] += 1
        return f"{label}_{c}"

    st.subheader("🧠 Detected Entities")
    for ent in doc.ents:
        st.write(f"• {ent.text} → {ent.label_}")


    # ---------- LEVEL 1 ----------
    if redaction_level == "Level 1 – Basic Masking":
        for ent in doc.ents:
            if ent.label_ == "PERSON":
                redacted_text = redacted_text.replace(ent.text, "*****")

        for _, pattern in pii_patterns.items():
            for match in re.findall(pattern, text):
                redacted_text = redacted_text.replace(match, "*****")


    # ---------- LEVEL 2 ----------
    elif redaction_level == "Level 2 – Name Replacement":
        for ent in doc.ents:
            if ent.label_ == "PERSON":
                if ent.text not in name_map:
                    name_map[ent.text] = f"PERSON_{len(name_map)+1}"
                redacted_text = redacted_text.replace(ent.text, name_map[ent.text])

        for _, pattern in pii_patterns.items():
            for match in re.findall(pattern, text):
                redacted_text = redacted_text.replace(match, "*****")


    # ---------- LEVEL 3 ----------
    elif redaction_level == "Level 3 – Full Anonymization":
        for ent in doc.ents:
            if ent.label_ in ["PERSON", "GPE", "ORG"]:
                placeholder = get_placeholder(ent.label_)
                redacted_text = redacted_text.replace(ent.text, placeholder)

        for label, pattern in pii_patterns.items():
            for match in re.findall(pattern, text):
                redacted_text = redacted_text.replace(
                    match, f"{label}_REDACTED"
                )


    # ---------- OUTPUT ----------
    st.subheader("🛡️ Redacted Output")
    st.text_area("Result", redacted_text, height=220)

    st.download_button(
        "⬇ Download Redacted Text",
        data=redacted_text,
        file_name="redacted_output.txt",
        mime="text/plain"
    )
