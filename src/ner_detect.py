import spacy
import re

nlp = spacy.load("en_core_web_sm")

pii_patterns = {
    "PHONE": r"\b[6-9]\d{9}\b",
    "EMAIL": r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-z]{2,}",
    "AADHAAR": r"\b\d{4}\s\d{4}\s\d{4}\b",
    "PAN": r"[A-Z]{5}\d{4}[A-Z]",
    "CREDIT_CARD": r"\b(?:\d[ -]*?){13,16}\b"
}

text = input("\nEnter text to scan for sensitive information:\n")

doc = nlp(text)

print("\n🔎 NER Entities:")
for ent in doc.ents:
    print(f"{ent.text}  --->  {ent.label_}")

print("\n🔐 Regex PII Matches:")
redacted_text = text
for label, pattern in pii_patterns.items():
    for match in re.findall(pattern, text):
        print(f"{match}  --->  {label}")
        redacted_text = redacted_text.replace(match, "*****")

print("\n🛡️ Redacted Output:")
print(redacted_text)

