# AGENTS.md

This file provides guidance to agents when working with code in this repository.

## Project Overview

Two co-located sub-projects:
1. **Hono REST API** (`src/`) — TypeScript/Node.js 22 todo API (folder name says "express" but uses [Hono](https://hono.dev/))
2. **RCA Demo System** (`rca_engine/`, `rca_backend/`, `rca_frontend/`, `sample_targets/`) — Python pytest-based root cause analysis demo

## Commands

### Node.js API
```bash
npm run dev      # Run without compiling (Node 22 strips types natively)
npm run build    # tsc → dist/
npm start        # Run compiled dist/index.js
```
> `npm test` is a no-op stub — it always exits 0. Do not rely on it.

### Python (RCA / ecommerce sample)
```bash
# Run all RCA engine unit tests (from project root):
pytest tests/

# Run a single test file:
pytest tests/test_ast_analyzer.py

# Run a single test by name:
pytest tests/test_ast_analyzer.py::test_function_name

# Run ecommerce checkout tests (must run from sample dir):
cd sample_targets/ecommerce_checkout && pytest
# or a single test:
cd sample_targets/ecommerce_checkout && pytest test_checkout.py::test_standard_checkout_without_discount
```

## Critical: TypeScript Import Extensions

`tsconfig.json` uses `"module": "NodeNext"` + `"moduleResolution": "NodeNext"`. All local imports **must use `.js` extensions** even though source files are `.ts`:
```ts
import { db } from '../db.js';          // ✅ correct
import { db } from '../db';             // ❌ will fail at runtime
```

## Code Style

- **TypeScript strict mode** is enabled (`"strict": true`). No implicit `any`.
- No ESLint or Prettier config present — follow existing file conventions.
- Route handlers use inline lambdas directly on the Hono router (no separate controller layer).
- In-memory `Map` is the only data store — no database. The `TodoDatabase` class in `src/db.ts` is a singleton (`export const db`).
- Error responses: `c.json({ error: 'message' }, statusCode)` — always an `error` key, never `message`.
- `204 No Content` on delete uses `new Response(null, { status: 204 })`, not `c.json()`.

## Architecture Notes

- `rca_engine/`, `rca_backend/`, `rca_frontend/` Python modules are **empty stubs** — only `sample_targets/ecommerce_checkout/` contains runnable Python code.
- The canonical RCA output is `reports/DEMO_RCA_REPORT.md` — a pre-generated example report.
- The ecommerce checkout bug (unclamped discount in `discount.py` line 46) is **intentional** — it is the demo target.
