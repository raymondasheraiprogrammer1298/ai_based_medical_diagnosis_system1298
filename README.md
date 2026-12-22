# AI-Based Medical Diagnosis Support System

> **Disclaimer:** Non-diagnostic research and systems-engineering prototype using purely synthetic patient data (zero PHI). Not cleared for clinical use.

## Overview
An end-to-end IoT-to-AI clinical decision support prototype connecting simulated bedside medical sensors (MQTT) to edge anomaly detection, clinical guideline retrieval (RAG), and structured differential diagnosis generation with Human-in-the-Loop (HITL) audit logging.

## Tech Stack
- **IoT & Edge:** Python, Paho-MQTT, Eclipse Mosquitto, Sliding-Window Shock Index
- **AI & Backend:** FastAPI, Pydantic, Ollama (`llama3.2`), ChromaDB, Sentence-Transformers
- **Frontend & Ops:** Streamlit, SQLite Audit Trail, Docker Compose
