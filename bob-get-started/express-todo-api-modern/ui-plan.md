# 🎨 UI Architecture & Implementation Plan (`ui-plan.md`)
## Project: AI-Powered Root Cause Analysis for Complex Codebases
**Framework:** Streamlit + Python  
**AI Core:** IBM Bob 2.0 Autonomous Agent Architecture  
**Target Location:** `bob-get-started/express-todo-api-modern/rca_frontend/app.py`

---

## 1. Executive Summary & Objectives

The UI serves as the developer control center for the Root Cause Analysis (RCA) platform. It transforms complex, multi-file code investigation into a seamless, visual, and interactive 5-step workflow.

### Key Goals for Hackathon Judges
1. **Explainable AI:** Clearly differentiate between the **downstream symptom** (where the exception exploded) and the **upstream root cause** (where logic actually broke).
2. **Execution Transparency:** Visually display the parallel IBM Bob 2.0 subagents (`DependencyTracer`, `ErrorFlowAnalyzer`, `FixGenerator`, `TestGenerator`) at work.
3. **Deterministic Verification:** Provide a sandboxed test runner showing undeniable **Before (FAIL)** vs. **After (PASS)** evidence.
4. **Audit Artifacts:** Generate ready-to-download executive RCA reports with zero friction.

---

## 2. High-Level User Journey

```mermaid
flowchart LR
    A["1. Bug Intake\n(Repo + Bug Report)"] --> B["2. Multi-Agent Run\n(Progress Tracker)"]
    B --> C["3. Dependency Graph\n(Mermaid Call Flow)"]
    C --> D["4. RCA Diagnosis\n(Culprit & Confidence)"]
    D --> E["5. Patch & Sandbox\n(Live Verification)"]
    E --> F["6. Executive Report\n(Export MD/HTML)"]
```

---

## 3. UI Layout & Wireframe Architecture

The application uses a wide-layout Streamlit dashboard with a persistent control sidebar and a 5-tab workspace.

### Wireframe Structure

```
+---------------------------------------------------------------------------------------+
|  🔍 AI-Powered Root Cause Analysis | IBM Bob 2.0 Autonomous Agent Architecture         |
+---------------------------------------------------------------------------------------+
| SIDEBAR                 | MAIN CONTENT TABS                                           |
|                         | [Tab 1: Bug Intake] [Tab 2: Call Graph] [Tab 3: Diagnosis]  |
| 🌐 Scenario Selector:   | [Tab 4: Patch & Verification] [Tab 5: Executive Report]     |
| [E-Commerce Demo    v]  +-------------------------------------------------------------+
| [Express Todo Modern v] | TAB 1: BUG INTAKE & REPOSITORY SCAN                         |
| [Custom Path         v] |                                                             |
|                         | [ Left: Repo Path & Bug Desc ]  [ Right: Stack Trace Log ]  |
| ⚙️ Agent Status:        |                                                             |
| - Mode: Bob 2.0 Agent   | [ 🚀 Launch IBM Bob 2.0 Root Cause Analysis Button ]        |
| - Subagents: 4 Active   |                                                             |
| - Sandbox: Ready        | Live Progress: [==========>                    ] 50%        |
|                         | ⚡ DependencyTracer -> 🔎 ErrorFlowAnalyzer...               |
+-------------------------+-------------------------------------------------------------+
```

---

## 4. Detailed Tab Specifications

### Tab 1: 📋 Bug Intake & Repository Context
- **Inputs:**
  - `Repository Path`: File input or prefilled path (e.g. `sample_targets/ecommerce_checkout`).
  - `Bug Description`: Text area explaining the customer-facing defect (e.g., stacked discount vouchers causing checkout 500 error).
  - `Stack Trace / Error Log`: Text area for runtime crash logs (e.g., `ValueError` in `tax.py:13`).
- **Action:** Primary button `🚀 Run IBM Bob RCA`.
- **Feedback:** Real-time multi-step progress bar showing:
  - `25%` — `⚡ Subagent 1: DependencyTracer analyzing AST & Call Graphs...`
  - `50%` — `🔎 Subagent 2: ErrorFlowAnalyzer pinpointing root cause...`
  - `75%` — `🛠️ Subagent 3: FixGenerator synthesizing non-breaking patch...`
  - `100%` — `🧪 Subagent 4: TestGenerator crafting regression tests...`
- **Output:** Scanned file inventory table (file paths, languages, lines of code, extracted symbols).

---

### Tab 2: 🗺️ Architectural Dependency Graph
- **Visualization:** Interactive Mermaid flowchart rendered directly in the dashboard.
- **Node Classification:**
  - 📄 **File Nodes:** Blue/Neutral boxes representing source files (`cart.py`, `checkout.py`, `tax.py`, `discount.py`).
  - ⚙️ **Symbol Nodes:** Internal functions and route handlers.
- **Edge Classification:**
  - `-.->|imports|` (File-level imports)
  - `==>|calls|` (Function execution call paths)
- **Culprit Highlighting:** Culprit node automatically highlighted in red/warning border.
- **Call Chain Inspector:** Expandable JSON viewer for raw trace relationships.

---

### Tab 3: 🎯 Root Cause Localization & Diagnosis
- **Header Metrics (3 Columns):**
  - **Culprit Component:** e.g., `calculate_discount()`
  - **Culprit Location:** `discount.py:46`
  - **Confidence Score:** `96%`
- **Visual Alert Card:**
  - Red-bordered card explaining the exact invariant failure:
    > *"In discount calculation logic, total discount is accumulated additively without clamping against the cart subtotal ($62 > $60), passing -$2.00 downstream to tax and payment services."*
- **Symptom vs. Cause Contrast (Side-by-Side):**
  - Left: Downstream Crash Site (`tax.py:13` - `ValueError`)
  - Right: Upstream Root Cause Site (`discount.py:46` - Unclamped Accumulator)
- **Fault Propagation Flow:** Numbered sequence diagram of the error cascade.
- **Agent Audit Trail:** Chronological log of subagent thoughts and execution steps.

---

### Tab 4: 🛠️ Patch & Live Sandboxed Verification
- **Code Patch Viewer:**
  - Unified diff with syntax highlighting (`--- a/discount.py`, `+++ b/discount.py`).
  - Plain English explanation of the fix rationale.
  - Side-effects & safety assessment.
- **Live Verification Sandbox:**
  - Configurable test command (e.g. `pytest test_checkout.py`).
  - Action Button: `▶️ Execute Sandboxed Verification`.
  - **Split Results Comparison:**
    - **Before Patch:** Red banner: `❌ FAILED (Exit Code 1)` — displays stderr showing bug reproduction.
    - **After Patch:** Green banner: `✅ PASSED (Exit Code 0)` — 100% test pass confirmation.
- **Synthesized Regression Tests:** Python test code generated by Bob's `TestGenerator` subagent covering zero balances, stacked vouchers, and edge cases.

---

### Tab 5: 📑 Executive RCA Report & Export
- **Report Preview:** Full GitHub-flavored Markdown rendering of the formal RCA document.
- **Actions:**
  - `📥 Download Markdown Report` (`.md` file export).
  - `💾 Save to reports/ Directory` (persists report to project repository).

---

## 5. State Management (`st.session_state`)

```python
st.session_state = {
    "repo_analyses": Dict[str, FileAnalysis],    # Scanned AST metadata
    "rca_result": {                             # Output of BobAgentCoordinator
        "session_id": str,
        "total_duration_seconds": float,
        "trace_data": dict,
        "analysis": AnalysisResult,
        "patch": PatchProposal,
        "test_cases": str,
        "mermaid_graph": str,
        "session_logs": list
    },
    "verification_result": {                    # Output of VerificationEngine
        "status": "VERIFIED_SUCCESS" | "STILL_FAILING",
        "duration_total": float,
        "file_modified": str,
        "pre_patch": TestRunResult,
        "post_patch": TestRunResult
    }
}
```

---

## 6. Design System & Theming
- **Palette (IBM Carbon Design Aligned):**
  - Primary Accent: IBM Blue `#0F62FE`
  - Success Green: `#24A148` (Light bg: `#DEFBE6`)
  - Error / Culprit Red: `#DA1E28` (Light bg: `#FFF1F1`)
  - Neutral Backgrounds: `#F4F7FB`
- **Typography:** Sans-serif clean corporate font (`IBM Plex Sans` / System default).

---

## 7. Implementation Checklist

- [x] Wireframe design & layout blueprint finalized (`ui-plan.md`)
- [x] Multi-file AST integration (`rca_engine/ast_analyzer.py`)
- [x] Call Graph & Mermaid export (`rca_engine/dependency_graph.py`)
- [x] Bob Agent & Subagents (`rca_engine/bob_agent.py`)
- [x] Sandboxed Verification Engine (`rca_engine/verification_engine.py`)
- [x] Streamlit Frontend implementation (`rca_frontend/app.py`)
- [x] Preloaded Golden Demo scenario (E-commerce discount bug)
- [x] One-click CLI & Web launchers (`run_demo.py`, `run_frontend.py`)
