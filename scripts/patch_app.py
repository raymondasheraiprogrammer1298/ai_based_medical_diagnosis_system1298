from pathlib import Path
import shutil

app_path = Path("frontend/src/App.jsx")
backup_path = Path("frontend/src/App.jsx.bak")
shutil.copy2(app_path, backup_path)

src = app_path.read_text(encoding="utf-8")

import_line = 'import CohortAnalyticsTab from "./components/CohortAnalyticsTab";\n'
if "CohortAnalyticsTab" not in src:
    src = import_line + src

state_block = (
    '  const [activeTab, setActiveTab] = useState("diagnosis");\n'
    '  const [triageHistory, setTriageHistory] = useState([]);\n'
)
if "triageHistory" not in src:
    marker = "export default function App()"
    idx = src.find(marker)
    if idx != -1:
        brace = src.find("{", idx)
        if brace != -1:
            src = src[: brace + 1] + "\n" + state_block + src[brace + 1 :]

tab_bar = """      <div className="flex gap-2 mb-6">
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
"""
if "Cohort Analytics (" not in src and "return (" in src:
    ret_idx = src.find("return (")
    first_div = src.find(">", src.find("<div", ret_idx))
    if first_div != -1:
        src = src[: first_div + 1] + "\n" + tab_bar + src[first_div + 1 :]
        last_div = src.rfind("</div>")
        if last_div != -1:
            src = src[:last_div] + "      </div>\n    </div>" + src[last_div + 6 :]

app_path.write_text(src, encoding="utf-8")
print("Patched frontend/src/App.jsx")
