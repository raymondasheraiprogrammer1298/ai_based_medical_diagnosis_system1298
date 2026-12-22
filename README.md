# AI-Based Medical Diagnosis Support System

**Disclaimer:** Clinical decision support prototype using de-identified synthetic data. Not cleared for standalone medical diagnosis.

## Overview
An end-to-end full-stack clinical decision support system that parses unstructured medical reports (PDF/text) and patient symptoms, predicts health risk probabilities using a **TensorFlow** neural network, computes per-patient biomarker attribution drivers, and generates printable visual diagnostic reports for healthcare professionals via **FastAPI** and **React**.

## Tech Stack
- **Machine Learning & NLP:** Python, TensorFlow / Keras, Scikit-Learn, PyPDF, Regex Biomarker & Symptom Lexicon
- **Backend API:** FastAPI, Uvicorn, Pydantic
- **Frontend Dashboard:** React (Vite), Recharts, Lucide Icons

## Quick Start

### 1. Start the FastAPI + TensorFlow Backend
```powershell
conda activate med-ai-tf
uvicorn backend.api.main:app --reload --port 8001
```

### 2. Start the React Clinician Dashboard
```powershell
cd frontend
npm install
npm run dev
```
Open `http://localhost:5173` in your browser.
