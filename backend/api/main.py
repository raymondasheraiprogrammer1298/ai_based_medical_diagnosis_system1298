import joblib
import numpy as np
import pandas as pd
import tensorflow as tf
from fastapi import FastAPI, UploadFile, File, Form 
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from backend.nlp.report_analyzer import extract_text_from_pdf, analyze_medical_report

app = FastAPI(title="AI Medical Diagnosis Support API", version="1.0.0")

# Enable CORS for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
# Load TensorFlow model and preprocessing artifacts on startup
MODEL_PATH = "backend/models/clinical_risk_model.keras"
PREP_PATH = "backend/models/preprocessor.joblib"

model = tf.keras.models.load_model(MODEL_PATH)
prep = joblib.load(PREP_PATH)
scaler = prep["scaler"]
feature_names: list[str] = prep["feature_names"]
feature_medians: dict[str, float] = prep["feature_medians"]

class DiagnosisRequest(BaseModel):
    patient_id: str = "ANON-001"
    report_text: str = ""
    symptoms: list[str] = []
    biomarkers: dict[str, float] = {}

def compute_patient_drivers(patient_row: pd.DataFrame, base_prob: float) -> list[dict]:
    """
    Computes per-patient feature attribution by measuring risk change when each biomarker
    is replaced with the population median baseline.
    """
    drivers = []
    for feat in feature_names:
        baseline_row = patient_row.copy()
        baseline_row[feat] = feature_medians[feat]
        baseline_scaled = scaler.transform(baseline_row)
        baseline_prob = float(model.predict(baseline_scaled, verbose=0)[0][0])
        impact = round((base_prob - baseline_prob) * 100, 2)
        drivers.append({
            "feature": feat,
            "patient_value": round(float(patient_row[feat].iloc[0]), 3),
            "baseline_median": round(float(feature_medians[feat]), 3),
            "risk_impact_pct": impact
        })

    drivers.sort(key=lambda x: abs(x["risk_impact_pct"]), reverse=True)
    return drivers[:8]

def run_clinical_pipeline(patient_id: str, report_text: str, symptoms: list[str], manual_biomarkers: dict[str, float]) -> dict:
    # 1. Analyze unstructured report text & symptoms
    nlp_result = analyze_medical_report(report_text, symptoms, feature_names)

    # 2. Merge population medians -> report-extracted biomarkers -> explicit manual overrides
    full_features = feature_medians.copy()
    full_features.update(nlp_result["extracted_biomarkers"])
    full_features.update(manual_biomarkers)

    input_df = pd.DataFrame([full_features])[feature_names]
    input_scaled = scaler.transform(input_df)

    # 3. TensorFlow neural network prediction
    ml_prob = float(model.predict(input_scaled, verbose=0)[0][0])

    # 4. Combine ML probability with red-flag symptom modifier (capped at 99.5%)
    combined_risk = min(ml_prob + (nlp_result["symptom_risk_modifier"] * (1.0 - ml_prob)), 0.995)
    risk_pct = round(combined_risk * 100, 1)

    if risk_pct >= 70.0:
        triage_level = "HIGH RISK"
        recommendation = "Urgent specialist consultation, confirmatory diagnostic imaging/biopsy, and comprehensive metabolic panel."
    elif risk_pct >= 40.0:
        triage_level = "MODERATE RISK"
        recommendation = "Schedule targeted follow-up screening within 2 weeks and monitor flagged symptoms closely."
    else:
        triage_level = "LOW RISK"
        recommendation = "Continue routine preventive care and annual clinical check-up."

    top_drivers = compute_patient_drivers(input_df, ml_prob)

    return {
        "patient_id": patient_id,
        "risk_score_pct": risk_pct,
        "ml_baseline_prob_pct": round(ml_prob * 100, 1),
        "triage_level": triage_level,
        "clinical_recommendation": recommendation,
        "nlp_analysis": nlp_result,
        "top_risk_drivers": top_drivers,
        "disclaimer": "Clinical decision support output only. Must be verified by a licensed healthcare professional."
    }

@app.get("/api/health")
def health_check():
    return {"status": "online", "model_loaded": True, "features_count": len(feature_names)}

@app.get("/api/sample-patient")
def get_sample_patient():
    """Returns default feature medians so the React UI can pre-populate sliders/forms."""
    return {"feature_names": feature_names[:10], "defaults": {k: round(feature_medians[k], 3) for k in feature_names[:10]}}

@app.post("/api/diagnose")
def diagnose_patient(req: DiagnosisRequest):
    return run_clinical_pipeline(req.patient_id, req.report_text, req.symptoms, req.biomarkers)

@app.post("/api/analyze-report")
async def analyze_uploaded_report(
    patient_id: str = Form("ANON-001"),
    symptoms: str = Form(""),
    report_text: str = Form(""),
    file: UploadFile | None = File(None)
):
    extracted_text = report_text
    if file is not None:
        pdf_bytes = await file.read()
        extracted_text += "\n" + extract_text_from_pdf(pdf_bytes)

    symptom_list = [s.strip() for s in symptoms.split(",") if s.strip()]
    return run_clinical_pipeline(patient_id, extracted_text, symptom_list, {})
@app.get("/")
def root():
    return {"message": "AI Medical Diagnosis Support API is running", "docs": "/docs"}
