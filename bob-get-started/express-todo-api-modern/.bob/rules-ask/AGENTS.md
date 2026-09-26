# AGENTS.md

This file provides guidance to agents when working with code in this repository.

## Non-Obvious Documentation Context

- **Folder is named `express-todo-api-modern` but uses Hono, not Express.** The migration from Express to Hono is the "modern" in the name.
- **`npm run dev` runs TypeScript directly** via Node.js 22 `--experimental-strip-types` — no `ts-node`, no `tsx`, no compile step needed in dev.
- **All Python RCA module files are empty stubs** (`rca_engine/`, `rca_backend/`, `rca_frontend/`). The only runnable Python code is in `sample_targets/ecommerce_checkout/`.
- **`reports/DEMO_RCA_REPORT.md` is a pre-generated reference output**, not produced by running any script — the runner scripts (`run_demo.py`, etc.) are also empty.
- **The canonical example of the RCA system's output** is in `reports/DEMO_RCA_REPORT.md`, including the mermaid fault propagation graph and the verified pytest output.
