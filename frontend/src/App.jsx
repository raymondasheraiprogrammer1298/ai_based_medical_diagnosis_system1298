import CohortAnalyticsTab from "./components/CohortAnalyticsTab";
﻿import { useState } from "react";
import {
  BarChart, Bar, XAxis, YAxis, Tooltip, ReferenceLine, ResponsiveContainer, Cell
} from "recharts";
import { Activity, FileText, AlertTriangle, CheckCircle, Printer, Upload } from "lucide-react";
import "./App.css";

const API_BASE = "http://127.0.0.1:62256";

const COMMON_SYMPTOMS = [
  "chest pain", "shortness of breath", "palpable lump",
  "unexplained weight loss", "persistent fever", "night sweats", "fatigue", "dizziness"
];

export default function App() {
  const [activeTab, setActiveTab] = useState("diagnosis");
  const [triageHistory, setTriageHistory] = useState([]);

  const [patientId, setPatientId] = useState("SGH-PT-2026");
  const [reportText, setReportText] = useState(
    "Clinical Lab Summary: mean radius: 18.4, mean texture: 22.1, mean area: 1050.0. Patient reports progressive fatigue."
  );
  const [selectedSymptoms, setSelectedSymptoms] = useState(["palpable lump", "fatigue"]);
  const [pdfFile, setPdfFile] = useState(null);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");

  const toggleSymptom = (sym) => {
    setSelectedSymptoms((prev) =>
      prev.includes(sym) ? prev.filter((s) => s !== sym) : [...prev, sym]
    );
  };

  const handleAnalyze = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError("");
    try {
      const formData = new FormData();
      formData.append("patient_id", patientId);
      formData.append("report_text", reportText);
      formData.append("symptoms", selectedSymptoms.join(", "));
      if (pdfFile) {
        formData.append("file", pdfFile);
      }

      const res = await fetch(`${API_BASE}/api/analyze-report`, {
        method: "POST",
        body: formData,
      });
      if (!res.ok) throw new Error(`Server error (${res.status})`);
      const data = await res.json();
      setResult(data);
    } catch (err) {
      setError(`Connection failed (${err.message}). Verify http://127.0.0.1:62256 is running.`);
    } finally {
      setLoading(false);
    }
  };

  const getBadgeStyle = (level) => {
    if (level === "HIGH RISK") return { background: "#fee2e2", color: "#991b1b", border: "1px solid #f87171" };
    if (level === "MODERATE RISK") return { background: "#fef3c7", color: "#92400e", border: "1px solid #fbbf24" };
    return { background: "#dcfce7", color: "#166534", border: "1px solid #4ade80" };
  };

  return (
    <div className="container">
      <div className="flex gap-2 mb-6">
        <button
          type="button"
          onClick={() => setActiveTab("diagnosis")}
          className={`px-4 py-2 rounded-lg text-sm font-medium border ${
            activeTab === "diagnosis" ? "bg-slate-900 text-white" : "bg-white"
          }`}
        >
          Diagnosis
        </button>
        <button
          type="button"
          onClick={() => setActiveTab("cohort")}
          className={`px-4 py-2 rounded-lg text-sm font-medium border ${
            activeTab === "cohort" ? "bg-slate-900 text-white" : "bg-white"
          }`}
        >
          Cohort Analytics ({triageHistory.length})
        </button>
      </div>
      {activeTab === "cohort" && <CohortAnalyticsTab history={triageHistory} />}
      <div className={activeTab === "cohort" ? "hidden" : "block"}>

      <header className="topbar">
        <div className="brand">
          <Activity size={28} color="#0284c7" />
          <div>
            <h1>AI Medical Diagnosis Support System</h1>
            <p>TensorFlow Clinical Risk Engine • NLP Report Parser • Visual Decision Support</p>
          </div>
        </div>
        {result && (
          <button className="print-btn" onClick={() => window.print()}>
            <Printer size={16} /> Export / Print Clinical Report
          </button>
        )}
      </header>

      <div className="grid">
        <form className="card input-panel" onSubmit={handleAnalyze}>
          <h2><FileText size={18} /> Patient Report & Symptoms</h2>

          <label>De-identified Patient Token</label>
          <input type="text" value={patientId} onChange={(e) => setPatientId(e.target.value)} required />

          <label>Upload Medical Report (PDF)</label>
          <div className="file-box">
            <Upload size={16} />
            <input type="file" accept=".pdf" onChange={(e) => setPdfFile(e.target.files[0] || null)} />
          </div>

          <label>Clinical Notes / Lab Values</label>
          <textarea
            rows={4}
            value={reportText}
            onChange={(e) => setReportText(e.target.value)}
            placeholder="Paste clinical notes or lab values (e.g., mean radius: 17.5, mean area: 980)..."
          />

          <label>Reported Symptoms</label>
          <div className="chips">
            {COMMON_SYMPTOMS.map((sym) => (
              <button
                type="button"
                key={sym}
                className={`chip ${selectedSymptoms.includes(sym) ? "active" : ""}`}
                onClick={() => toggleSymptom(sym)}
              >
                {sym}
              </button>
            ))}
          </div>

          <button type="submit" className="submit-btn" disabled={loading}>
            {loading ? "Analyzing Clinical Data..." : "Run Diagnostic Risk Assessment"}
          </button>
          {error && <p className="error-msg">{error}</p>}
        </form>

        <div className="card report-panel">
          {!result ? (
            <div className="empty-state">
              <Activity size={48} color="#94a3b8" />
              <h3>Ready for Clinical Analysis</h3>
              <p>Upload a medical report or enter symptoms on the left to generate a visual diagnostic risk report.</p>
            </div>
          ) : (
            <div className="report-content">
              <div className="report-header">
                <div>
                  <span className="meta">PATIENT ID: {result.patient_id}</span>
                  <h2>Clinical Diagnostic Summary</h2>
                </div>
                <span className="badge" style={getBadgeStyle(result.triage_level)}>
                  {result.triage_level === "LOW RISK" ? <CheckCircle size={16} /> : <AlertTriangle size={16} />}
                  {result.triage_level}
                </span>
              </div>

              <div className="metrics-row">
                <div className="metric-box">
                  <span>Composite Health Risk</span>
                  <strong>{result.risk_score_pct}%</strong>
                </div>
                <div className="metric-box">
                  <span>TensorFlow Model Score</span>
                  <strong>{result.ml_baseline_prob_pct}%</strong>
                </div>
                <div className="metric-box">
                  <span>Biomarkers Extracted</span>
                  <strong>{result.nlp_analysis.extracted_count}</strong>
                </div>
              </div>

              <div className="recommendation-box">
                <strong>Recommended Clinical Action:</strong>
                <p>{result.clinical_recommendation}</p>
              </div>

              <h3>Top Biomarker Risk Drivers (% Risk Shift vs. Baseline)</h3>
              <div className="chart-box">
                <ResponsiveContainer width="100%" height={250}>
                  <BarChart data={result.top_risk_drivers} layout="vertical" margin={{ left: 30, right: 20 }}>
                    <XAxis type="number" unit="%" />
                    <YAxis type="category" dataKey="feature" width={130} tick={{ fontSize: 12 }} />
                    <Tooltip formatter={(val) => [`${val}%`, "Risk Impact"]} />
                    <ReferenceLine x={0} stroke="#64748b" />
                    <Bar dataKey="risk_impact_pct" radius={[4, 4, 4, 4]}>
                      {result.top_risk_drivers.map((entry, idx) => (
                        <Cell key={idx} fill={entry.risk_impact_pct >= 0 ? "#ef4444" : "#10b981"} />
                      ))}
                    </Bar>
                  </BarChart>
                </ResponsiveContainer>
              </div>

              <h3>Detected Symptoms & Clinical Findings</h3>
              {result.nlp_analysis.detected_symptoms.length === 0 ? (
                <p className="meta">No red-flag symptoms flagged in text.</p>
              ) : (
                <table className="findings-table">
                  <thead>
                    <tr>
                      <th>Symptom</th>
                      <th>Clinical Specialty</th>
                      <th>Urgency</th>
                    </tr>
                  </thead>
                  <tbody>
                    {result.nlp_analysis.detected_symptoms.map((s, i) => (
                      <tr key={i}>
                        <td>{s.symptom}</td>
                        <td>{s.category}</td>
                        <td><strong>{s.urgency}</strong></td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              )}

              <p className="disclaimer">{result.disclaimer}</p>
            </div>
          )}
        </div>
      </div>
          </div>
    </div>
  );
}
