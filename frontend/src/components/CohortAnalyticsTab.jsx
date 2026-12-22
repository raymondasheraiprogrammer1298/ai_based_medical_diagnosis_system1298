import React, { useMemo } from "react";
import { PieChart, Pie, Cell, Tooltip, ResponsiveContainer, Legend } from "recharts";
import { Activity, Users, ShieldAlert, Clock } from "lucide-react";

const RISK_COLORS = { Low: "#16a34a", Moderate: "#d97706", High: "#dc2626" };

function normalizeScore(score) {
  if (typeof score !== "number" || Number.isNaN(score)) return 0;
  return score <= 1 ? Math.round(score * 1000) / 10 : Math.round(score * 10) / 10;
}

function inferRiskTier(record) {
  const raw = (record.risk_level || record.tier || "").toLowerCase();
  if (raw.includes("high")) return "High";
  if (raw.includes("mod")) return "Moderate";
  if (raw.includes("low")) return "Low";
  const pct = normalizeScore(record.risk_score);
  if (pct >= 70) return "High";
  if (pct >= 40) return "Moderate";
  return "Low";
}

export default function CohortAnalyticsTab({ history = [] }) {
  const stats = useMemo(() => {
    const buckets = { Low: 0, Moderate: 0, High: 0 };
    let sum = 0;
    for (const item of history) {
      buckets[inferRiskTier(item)] += 1;
      sum += normalizeScore(item.risk_score);
    }
    const total = history.length;
    const avgRisk = total > 0 ? (sum / total).toFixed(1) : "0.0";
    const pieData = [
      { name: "Low", value: buckets.Low },
      { name: "Moderate", value: buckets.Moderate },
      { name: "High", value: buckets.High },
    ];
    return { total, avgRisk, buckets, pieData };
  }, [history]);

  return (
    <div className="space-y-6">
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div className="rounded-xl border p-4 bg-white shadow-sm flex items-center gap-3">
          <Users className="w-6 h-6 text-blue-600" />
          <div>
            <div className="text-xs text-slate-500">Patients Screened</div>
            <div className="text-2xl font-semibold">{stats.total}</div>
          </div>
        </div>
        <div className="rounded-xl border p-4 bg-white shadow-sm flex items-center gap-3">
          <Activity className="w-6 h-6 text-indigo-600" />
          <div>
            <div className="text-xs text-slate-500">Average Risk Score</div>
            <div className="text-2xl font-semibold">{stats.avgRisk}%</div>
          </div>
        </div>
        <div className="rounded-xl border p-4 bg-white shadow-sm flex items-center gap-3">
          <ShieldAlert className="w-6 h-6 text-red-600" />
          <div>
            <div className="text-xs text-slate-500">High-Risk Cases</div>
            <div className="text-2xl font-semibold">{stats.buckets.High}</div>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="rounded-xl border p-4 bg-white shadow-sm">
          <h3 className="text-sm font-semibold mb-3">Risk Tier Distribution</h3>
          <div className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie data={stats.pieData} dataKey="value" nameKey="name" cx="50%" cy="50%" outerRadius={95} label>
                  {stats.pieData.map((entry) => (
                    <Cell key={entry.name} fill={RISK_COLORS[entry.name]} />
                  ))}
                </Pie>
                <Tooltip />
                <Legend />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="rounded-xl border p-4 bg-white shadow-sm">
          <div className="flex items-center gap-2 mb-3">
            <Clock className="w-4 h-4 text-slate-600" />
            <h3 className="text-sm font-semibold">Live Triage History</h3>
          </div>
          {history.length === 0 ? (
            <p className="text-sm text-slate-500">No reports analyzed yet. Upload a PDF on the Diagnosis tab to populate the log.</p>
          ) : (
            <div className="max-h-72 overflow-y-auto divide-y">
              {history.map((entry, idx) => {
                const tier = inferRiskTier(entry);
                const pct = normalizeScore(entry.risk_score);
                return (
                  <div key={entry.id || idx} className="py-2.5 flex items-center justify-between text-sm">
                    <div>
                      <div className="font-medium">{entry.patient_label || entry.filename || `Case #${history.length - idx}`}</div>
                      <div className="text-xs text-slate-500">{entry.timestamp || "Just now"}</div>
                    </div>
                    <div className="text-right">
                      <span className="font-semibold mr-2">{pct}%</span>
                      <span className="px-2 py-0.5 rounded text-xs border">{tier}</span>
                    </div>
                  </div>
                );
              })}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
