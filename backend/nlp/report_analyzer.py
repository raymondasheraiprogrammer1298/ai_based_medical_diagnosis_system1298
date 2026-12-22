import re
from io import BytesIO
from pypdf import PdfReader

# Clinical red-flag symptoms mapped to specialty & urgency weight
SYMPTOM_LEXICON = {
    "chest pain": {"category": "Cardiopulmonary", "urgency": "HIGH", "weight": 0.25},
    "shortness of breath": {"category": "Cardiopulmonary", "urgency": "HIGH", "weight": 0.25},
    "dyspnea": {"category": "Cardiopulmonary", "urgency": "HIGH", "weight": 0.25},
    "palpable lump": {"category": "Oncology / Surgical", "urgency": "HIGH", "weight": 0.20},
    "unexplained weight loss": {"category": "Systemic / Oncology", "urgency": "HIGH", "weight": 0.20},
    "persistent fever": {"category": "Infectious / Inflammatory", "urgency": "MODERATE", "weight": 0.15},
    "night sweats": {"category": "Systemic / Hematologic", "urgency": "MODERATE", "weight": 0.15},
    "fatigue": {"category": "General / Metabolic", "urgency": "LOW", "weight": 0.05},
    "dizziness": {"category": "Neurologic / Cardiovascular", "urgency": "MODERATE", "weight": 0.10},
    "headache": {"category": "Neurologic", "urgency": "LOW", "weight": 0.05},
}

def extract_text_from_pdf(file_bytes: bytes) -> str:
    """Extracts plain text from an uploaded PDF medical report."""
    reader = PdfReader(BytesIO(file_bytes))
    pages = [page.extract_text() or "" for page in reader.pages]
    return "\n".join(pages).strip()

def extract_biomarkers_from_text(text: str, expected_features: list[str]) -> dict[str, float]:
    """
    Scans clinical report text for key-value biomarker readings matching the ML model's feature names.
    Example matches in report: 'mean radius: 17.99' or 'mean area = 1001.0'
    """
    extracted = {}
    lower_text = text.lower()
    for feat in expected_features:
        # Match patterns like "mean radius: 17.99" or "mean_radius = 17.99"
        pattern = rf"{re.escape(feat.lower()).replace('_', '[_ ]')}\s*[:=]\s*([-+]?\d*\.?\d+)"
        match = re.search(pattern, lower_text)
        if match:
            extracted[feat] = float(match.group(1))
    return extracted

def analyze_medical_report(
    report_text: str,
    reported_symptoms: list[str],
    expected_features: list[str]
) -> dict:
    """
    Combines unstructured report text + patient symptoms into structured clinical insights
    and extracted numeric features for the TensorFlow risk model.
    """
    combined_text = (report_text + " " + " ".join(reported_symptoms)).lower()

    detected_symptoms = []
    symptom_risk_boost = 0.0

    for symptom, meta in SYMPTOM_LEXICON.items():
        if symptom in combined_text:
            detected_symptoms.append({
                "symptom": symptom.title(),
                "category": meta["category"],
                "urgency": meta["urgency"]
            })
            symptom_risk_boost += meta["weight"]

    extracted_features = extract_biomarkers_from_text(report_text, expected_features)

    return {
        "detected_symptoms": detected_symptoms,
        "symptom_risk_modifier": round(min(symptom_risk_boost, 0.35), 3),
        "extracted_biomarkers": extracted_features,
        "extracted_count": len(extracted_features),
        "report_summary": (
            f"Identified {len(detected_symptoms)} clinical symptom(s) and "
            f"{len(extracted_features)} quantitative biomarker(s) from report."
        )
    }