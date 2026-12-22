import joblib
import pandas as pd
import tensorflow as tf
from fastapi import FastAPI, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from backend.nlp.report_analyzer import extract_text_from_pdf, analyze_medical_report

app = FastAPI(title='AI Medical Diagnosis Support API')

app.add_middleware(
    CORSMiddleware,
    allow_origins=['*'],
    allow_methods=['*'],
    allow_headers=['*'],
)

model = tf.keras.models.load_model('backend/models/clinical_risk_model.keras')
prep = joblib.load('backend/models/preprocessor.joblib')
scaler = prep['scaler']
feature_names = prep['feature_names']
feature_medians = prep['feature_medians']

def compute_patient_drivers(patient_row: pd.DataFrame, base_prob: float) -> list[dict]:
    batch_df = pd.concat([patient_row] * len(feature_names), ignore_index=True)
    for idx, feat in enumerate(feature_names):
        batch_df.loc[idx, feat] = feature_medians[feat]
    baseline_probs = model.predict(scaler.transform(batch_df), verbose=0).ravel()
    drivers = [
        {
            'feature': feat,
            'patient_value': round(float(patient_row[feat].iloc[0]), 3),
            'baseline_median': round(float(feature_medians[feat]), 3),
            'risk_impact_pct': round((base_prob - float(baseline_probs[idx])) * 100, 2)
        }
        for idx, feat in enumerate(feature_names)
    ]
    drivers.sort(key=lambda x: abs(x['risk_impact_pct']), reverse=True)
    return drivers[:8]

@app.get('/')
def root():
    return {'status': 'online'}

@app.post('/api/analyze-report')
async def analyze_uploaded_report(
    patient_id: str = Form('ANON-001'),
    symptoms: str = Form(''),
    report_text: str = Form(''),
    file: UploadFile | None = File(None)
):
    extracted_text = report_text
    if file is not None and file.filename:
        extracted_text += '\n' + extract_text_from_pdf(await file.read())
    symptom_list = [s.strip() for s in symptoms.split(',') if s.strip()]
    nlp_result = analyze_medical_report(extracted_text, symptom_list, feature_names)

    full_features = feature_medians.copy()
    full_features.update(nlp_result['extracted_biomarkers'])
    input_df = pd.DataFrame([full_features])[feature_names]

    ml_prob = float(model.predict(scaler.transform(input_df), verbose=0)[0][0])
    combined_risk = min(ml_prob + (nlp_result['symptom_risk_modifier'] * (1.0 - ml_prob)), 0.995)
    risk_pct = round(combined_risk * 100, 1)

    if risk_pct >= 70.0:
        triage_level, rec = 'HIGH RISK', 'Urgent specialist consultation and confirmatory diagnostic workup.'
    elif risk_pct >= 40.0:
        triage_level, rec = 'MODERATE RISK', 'Schedule targeted follow-up screening within 2 weeks.'
    else:
        triage_level, rec = 'LOW RISK', 'Continue routine preventive care.'

    return {
        'patient_id': patient_id,
        'risk_score_pct': risk_pct,
        'ml_baseline_prob_pct': round(ml_prob * 100, 1),
        'triage_level': triage_level,
        'clinical_recommendation': rec,
        'nlp_analysis': nlp_result,
        'top_risk_drivers': compute_patient_drivers(input_df, ml_prob),
        'disclaimer': 'Clinical decision support output only. Verify with a licensed clinician.'
    }
