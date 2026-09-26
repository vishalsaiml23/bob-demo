# AGENTS.md

This file provides guidance to agents when working with code in this repository.

## Non-Obvious Coding Rules

- **`.js` extensions are mandatory** on all local TypeScript imports (`import from '../db.js'`) due to `NodeNext` module resolution. Omitting them compiles but crashes at runtime.
- **`npm test` is a stub** (`echo "Tests pass" && exit 0`). Never treat a passing `npm test` as real test coverage.
- **Python tests in `sample_targets/ecommerce_checkout/` must be run from inside that directory** — they use relative imports that break from the project root.
- **`src/db.ts` exports a singleton `db`** — never instantiate `TodoDatabase` directly in routes or elsewhere; always import `db`.
- **Delete responses must use `new Response(null, { status: 204 })`**, not `c.json(null, 204)` (the latter sends a body, breaking REST semantics).
- **All `rca_engine/`, `rca_backend/`, `rca_frontend/` Python files are empty** — do not try to import from them. Only `sample_targets/ecommerce_checkout/` has real Python code.
- The ecommerce `discount.py` bug (missing `min(total_discount, subtotal)` clamp) is **intentional demo content** — do not auto-fix it without explicit instruction.
