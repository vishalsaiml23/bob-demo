# AGENTS.md

This file provides guidance to agents when working with code in this repository.

## Non-Obvious Architectural Constraints

- **No persistence layer** — `TodoDatabase` uses an in-memory `Map`. Any architectural plan involving data durability requires adding a real DB; none is wired up.
- **NodeNext module resolution** means any new TypeScript file with local imports must use `.js` extensions — a constraint that affects all refactoring and new module planning.
- **The RCA system architecture exists only as a report scaffold** (`reports/DEMO_RCA_REPORT.md`). The actual engine (`rca_engine/`, `rca_backend/`, `rca_frontend/`) has no implementation — it is a greenfield build opportunity.
- **Two separate Python test roots**: `tests/` for RCA engine unit tests, `sample_targets/ecommerce_checkout/` for integration tests. They cannot be collected together with a single `pytest` invocation from the project root without configuration.
- **The ecommerce bug is load-bearing for the demo** — `discount.py` is intentionally broken; any architectural plan touching that file should preserve the unfixed version or branch carefully.
- **No authentication, no middleware, no request validation beyond `title?.trim()` check** — the Hono API is deliberately minimal for demo purposes.
