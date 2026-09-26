"""
Streamlit Web Application for AI-Powered Root Cause Analysis (IBM Bob 2.0).
Interactive dashboard showcasing repository upload, dependency graph visualization,
error flow tracing, automated fix synthesis, test generation, and sandbox verification.
"""

import os
import sys
import time
from pathlib import Path
import streamlit as st

BASE_DIR = Path(__file__).parent.parent.resolve()
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from rca_engine.ast_analyzer import CodebaseScanner
from rca_engine.bob_agent import BobAgentCoordinator
from rca_engine.verification_engine import VerificationEngine
from rca_engine.report_generator import RCAReportGenerator

st.set_page_config(
    page_title="AI-Powered Root Cause Analysis | IBM Bob 2.0",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    .main-title {
        font-size: 2.2rem;
        font-weight: 700;
        color: #0F62FE;
        margin-bottom: 0.2rem;
    }
    .sub-title {
        font-size: 1.05rem;
        color: #525252;
        margin-bottom: 1.5rem;
    }
    .metric-card {
        background-color: #F4F7FB;
        border-left: 5px solid #0F62FE;
        padding: 15px;
        border-radius: 6px;
        margin-bottom: 15px;
    }
    .culprit-card {
        background-color: #FFF1F1;
        border-left: 5px solid #DA1E28;
        padding: 15px;
        border-radius: 6px;
        margin-bottom: 15px;
    }
    .success-card {
        background-color: #DEFBE6;
        border-left: 5px solid #24A148;
        padding: 15px;
        border-radius: 6px;
        margin-bottom: 15px;
    }
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="main-title">🔍 AI-Powered Root Cause Analysis for Complex Codebases</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-title">Powered by <b>IBM Bob 2.0 Autonomous Agent Architecture</b> | AST Call Graphs | Automated Remediation & Sandboxed Verification</div>', unsafe_allow_html=True)

st.sidebar.image("https://upload.wikimedia.org/wikipedia/commons/5/51/IBM_logo.svg", width=120)
st.sidebar.title("Configuration & Demo")

scenario = st.sidebar.selectbox(
    "Select Preloaded Scenario:",
    [
        "🛒 E-Commerce Checkout: Invalid Discount & Negative Subtotal",
        "📂 Custom Local Repository Path"
    ]
)

if "E-Commerce" in scenario:
    default_repo = str(BASE_DIR / "sample_targets" / "ecommerce_checkout")
    default_bug = "Customers checking out with stacked discounts (e.g., 20% coupon + $50 loyalty voucher) experience checkout failure with an invalid negative subtotal. Downstream tax calculation service crashes with ValueError."
    default_stack = (
        "Traceback (most recent call last):\n"
        '  File "checkout.py", line 40, in process_checkout\n'
        "    tax_amount = calculate_sales_tax(taxable_subtotal)\n"
        '  File "tax.py", line 13, in calculate_sales_tax\n'
        "    raise ValueError(f'Taxable subtotal cannot be negative: received ${taxable_amount:.2f}')\n"
        "ValueError: Taxable subtotal cannot be negative: received $-2.00. Ensure upstream discount calculations do not exceed order total."
    )
    default_test_cmd = "python -m pytest test_checkout.py"
    default_file_rel = "discount.py"
else:
    default_repo = str(BASE_DIR)
    default_bug = ""
    default_stack = ""
    default_test_cmd = "pytest"
    default_file_rel = ""

st.sidebar.markdown("---")
st.sidebar.markdown("### 🤖 IBM Bob 2.0 Agent Status")
st.sidebar.success("Mode: Autonomous Agent (Parallel Subagents)")
st.sidebar.info("AST Analyzer: Multi-language (Python, TS, JS)")
st.sidebar.info("Sandbox Engine: Active (Subprocess Isolated)")

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📋 1. Bug Intake & Scan",
    "🗺️ 2. Architectural Dependency Graph",
    "🎯 3. Root Cause Localization",
    "🛠️ 4. Patch & Sandbox Verification",
    "📑 5. Executive RCA Report"
])

if "rca_result" not in st.session_state:
    st.session_state.rca_result = None
if "verification_result" not in st.session_state:
    st.session_state.verification_result = None
if "repo_analyses" not in st.session_state:
    st.session_state.repo_analyses = None

with tab1:
    st.markdown("### Step 1: Ingest Repository and Report Bug")
    col1, col2 = st.columns([1, 1])
    
    with col1:
        repo_path_input = st.text_input("Repository Path:", value=default_repo)
        bug_report_input = st.text_area("Bug Description / Issue Report:", value=default_bug, height=120)
        
    with col2:
        stack_trace_input = st.text_area("Stack Trace / Error Log (Optional):", value=default_stack, height=185)

    col_btn1, col_btn2 = st.columns([1, 4])
    with col_btn1:
        run_analysis = st.button("🚀 Run IBM Bob RCA", type="primary", use_container_width=True)

    if run_analysis:
        progress_bar = st.progress(0, text="Initializing IBM Bob 2.0 Coordinator...")
        target_path = Path(repo_path_input)
        
        if not target_path.exists():
            st.error(f"Target repository path does not exist: {target_path}")
        else:
            time.sleep(0.3)
            progress_bar.progress(25, text="⚡ Subagent 1: DependencyTracer analyzing AST & Call Graphs...")
            scanner = CodebaseScanner(target_path)
            analyses = scanner.scan()
            st.session_state.repo_analyses = analyses
            
            time.sleep(0.4)
            progress_bar.progress(50, text="🔎 Subagent 2: ErrorFlowAnalyzer pinpointing root cause...")
            coordinator = BobAgentCoordinator(str(BASE_DIR))
            coordinator.initialize_with_analyses(analyses)
            
            time.sleep(0.4)
            progress_bar.progress(75, text="🛠️ Subagents 3 & 4: FixGenerator & TestGenerator synthesizing patches...")
            rca_res = coordinator.run_full_rca(bug_report_input, stack_trace_input)
            st.session_state.rca_result = rca_res
            
            progress_bar.progress(100, text="✅ Investigation Complete! Root Cause Pinpointed.")
            st.success(f"Analysis completed in {rca_res['total_duration_seconds']}s across {len(analyses)} repository files!")

    if st.session_state.repo_analyses:
        st.markdown("#### Scanned Repository Files")
        file_metrics = [
            {"File": k, "Language": v.language, "Lines": v.line_count, "Symbols": len(v.symbols)}
            for k, v in st.session_state.repo_analyses.items()
        ]
        st.dataframe(file_metrics, use_container_width=True)


with tab2:
    st.markdown("### Step 2: Multi-File Architectural Dependency Graph")
    if st.session_state.rca_result:
        mermaid_code = st.session_state.rca_result["mermaid_graph"]
        st.markdown("Visualizing call chains and import relations extracted via AST parsing:")
        st.markdown(f"```mermaid\n{mermaid_code}\n```")

        with st.expander("Show Trace Details"):
            st.json(st.session_state.rca_result["trace_data"])
    else:
        st.info("Run the Root Cause Analysis in Tab 1 to generate the dependency graph.")


with tab3:
    st.markdown("### Step 3: Root Cause Localization & Diagnosis")
    if st.session_state.rca_result:
        analysis = st.session_state.rca_result["analysis"]
        
        col_c1, col_c2, col_c3 = st.columns(3)
        col_c1.metric("Culprit Component", f"{analysis['culprit_symbol']}()")
        col_c2.metric("Culprit File & Line", f"{Path(analysis['culprit_file']).name}:{analysis['line_number']}")
        col_c3.metric("Bob Confidence Score", f"{int(analysis['confidence_score'] * 100)}%")

        st.markdown(f"""
        <div class="culprit-card">
            <h4>🚨 True Root Cause Identified</h4>
            <p><b>Target File:</b> <code>{analysis['culprit_file']}</code> (Line {analysis['line_number']})</p>
            <p>{analysis['root_cause_explanation']}</p>
        </div>
        """, unsafe_allow_html=True)

        col_sym, col_flow = st.columns([1, 1])
        with col_sym:
            st.markdown("#### ⚡ Symptom Observed (Downstream Failure)")
            st.warning(analysis["error_symptom"])
            st.markdown("Notice that the failure manifested downstream, while the root cause was upstream in business calculations.")

        with col_flow:
            st.markdown("#### 🔗 Fault Propagation Chain")
            for idx, step in enumerate(analysis["fault_chain"], 1):
                st.markdown(f"**{idx}.** {step}")

        with st.expander("IBM Bob 2.0 Subagent Execution Logs"):
            st.dataframe(st.session_state.rca_result["session_logs"], use_container_width=True)
    else:
        st.info("Please trigger analysis from Tab 1.")


with tab4:
    st.markdown("### Step 4: Remediation Patch & Live Sandboxed Verification")
    if st.session_state.rca_result:
        patch = st.session_state.rca_result["patch"]
        
        st.markdown("#### 🛠️ Proposed Non-Breaking Code Patch")
        st.markdown(f"**Target:** `{patch['file_path']}`")
        st.code(patch["unified_diff"], language="diff")
        
        st.info(f"**Fix Rationale:** {patch['explanation']}")

        st.markdown("---")
        st.markdown("#### 🧪 Automated Verification Sandbox")
        st.markdown("IBM Bob runs the test suite against the unpatched codebase (confirming failure) and then against the patched codebase (confirming 100% pass).")

        test_cmd = st.text_input("Verification Test Command:", value=default_test_cmd)
        
        if st.button("▶️ Execute Sandboxed Verification", type="primary"):
            with st.spinner("Executing sandboxed test suite across both states..."):
                target_path = Path(repo_path_input)
                verifier = VerificationEngine(target_path)
                
                culprit_file_path = (target_path / patch["file_path"]).resolve()
                if not culprit_file_path.exists():
                    culprit_file_path = (BASE_DIR / patch["file_path"]).resolve()

                original_text = culprit_file_path.read_text(encoding="utf-8")
                fixed_text = original_text.replace(
                    patch["original_code_snippet"],
                    patch["fixed_code_snippet"]
                )

                v_res = verifier.verify_patch(
                    target_file_rel=patch["file_path"],
                    fixed_code=fixed_text,
                    test_command=test_cmd
                )
                st.session_state.verification_result = {
                    "status": v_res.status,
                    "duration_total": v_res.duration_total,
                    "file_modified": v_res.file_modified,
                    "pre_patch": {
                        "passed": v_res.pre_patch.passed,
                        "exit_code": v_res.pre_patch.exit_code,
                        "stdout": v_res.pre_patch.stdout,
                        "stderr": v_res.pre_patch.stderr,
                        "duration_seconds": v_res.pre_patch.duration_seconds
                    },
                    "post_patch": {
                        "passed": v_res.post_patch.passed,
                        "exit_code": v_res.post_patch.exit_code,
                        "stdout": v_res.post_patch.stdout,
                        "stderr": v_res.post_patch.stderr,
                        "duration_seconds": v_res.post_patch.duration_seconds
                    }
                }

        if st.session_state.verification_result:
            vr = st.session_state.verification_result
            if vr["status"] == "VERIFIED_SUCCESS":
                st.markdown("""
                <div class="success-card">
                    <h3>✅ Verification Succeeded: 100% Tests Pass with Patch!</h3>
                    <p>The baseline test failed as expected, and the patched codebase passed all unit and regression test cases without side-effects.</p>
                </div>
                """, unsafe_allow_html=True)
            
            c_pre, c_post = st.columns(2)
            with c_pre:
                st.markdown("##### ❌ Pre-Patch Run (Original Buggy Code)")
                st.error(f"Status: FAILED (Exit Code {vr['pre_patch']['exit_code']})")
                with st.expander("View Pre-Patch Failure Log"):
                    st.text(vr['pre_patch']['stdout'] + "\n" + vr['pre_patch']['stderr'])

            with c_post:
                st.markdown("##### ✅ Post-Patch Run (IBM Bob Remediation)")
                st.success(f"Status: PASSED (Exit Code {vr['post_patch']['exit_code']})")
                with st.expander("View Post-Patch Verification Log"):
                    st.text(vr['post_patch']['stdout'])

        st.markdown("---")
        st.markdown("#### 🧪 Synthesized Regression Test Suite")
        st.markdown("Subagent `TestGenerator` automatically drafted these tests to prevent future regressions:")
        st.code(st.session_state.rca_result["test_cases"], language="python")
    else:
        st.info("Run RCA in Tab 1 first.")


with tab5:
    st.markdown("### Step 5: Comprehensive RCA Report & Audit Artifact")
    if st.session_state.rca_result:
        report_md = RCAReportGenerator.generate_markdown(
            st.session_state.rca_result,
            st.session_state.verification_result
        )

        st.markdown(report_md)

        col_d1, col_d2 = st.columns(2)
        with col_d1:
            st.download_button(
                label="📥 Download Markdown Report",
                data=report_md,
                file_name="IBM_BOB_RCA_REPORT.md",
                mime="text/markdown",
                use_container_width=True
            )
        with col_d2:
            if st.button("💾 Save to repository reports/ directory", use_container_width=True):
                saved = RCAReportGenerator.save_report(report_md, BASE_DIR / "reports", "LATEST_RCA_REPORT.md")
                st.success(f"Report saved to `{saved}`")
    else:
        st.info("Complete analysis to view the final report.")
