# 0003. Contract-first typed client over hand-written fetch types

## Status
Accepted

## Context
`apps/web` needs to call the FastAPI backend from Server Components. The request/response shapes (field names, required vs optional, path/query params) already exist as Pydantic schemas on the API side, and FastAPI exposes them as an OpenAPI document at `/openapi.json`. The question is how the frontend gets type safety for these calls: hand-write TypeScript interfaces matching the API by eye, or generate them mechanically from the OpenAPI document.

## Decision
Generate the client's types directly from the API's own OpenAPI schema, via `openapi-typescript` (codegen: OpenAPI document → a `schema.d.ts` of `paths`/`operations`/`components` types) paired with `openapi-fetch` (a thin typed wrapper around `fetch` that uses those generated types to type every call's params, body, and response). A root `pnpm gen:api` script re-runs the generator against the live API. The generated `schema.d.ts` is committed, not gitignored, so a type change is visible in a diff like any other code change.

## Alternatives considered
- **Hand-written `fetch` + manually declared TypeScript interfaces.** No tooling to set up, but the types are just an assertion with nothing checking they still match the real API. Stage 2's own Challenge demonstrated the actual risk directly: renaming `Student.email` to `email_address` broke nothing in a hand-written-types world until some runtime response didn't match what the frontend expected — with generated types, the exact same rename makes every stale call site fail to *compile*, before the code ever runs.
- **A heavier codegen tool (e.g. `openapi-generator-cli`).** Also contract-first, so it would have caught the same class of bug. Rejected here on fit for a small monorepo: it's a Java-based CLI with a larger dependency footprint and more generated boilerplate (full class-based SDKs, when this project only needs typed `fetch` calls from a handful of Server Components) — `openapi-typescript` + `openapi-fetch` stays entirely inside the existing `pnpm`/Node toolchain and produces a single types file plus a small runtime wrapper.

## Consequences
- Gain: a renamed or removed field is caught at build time on the frontend, at the exact call sites that use it — not discovered later from a broken page or a support ticket. Confirmed directly in this project: regenerating after the `email` rename produced no new frontend errors only because the one call site had already been updated by hand first; the backend's own test suite, which has no equivalent compile-time check, broke silently until the tests were actually run.
- Gain: no manual synchronization step between "the API changed" and "the frontend knows the API changed" beyond remembering to run `pnpm gen:api` — the types themselves are never hand-maintained.
- Cost: `pnpm gen:api` requires the API to actually be running and reachable at `http://localhost:8000` — there's no way to regenerate purely from source code, only from a live server's `/openapi.json`. This is a weak link in CI unless the pipeline spins up the API first.
- Cost: the generated `schema.d.ts` is a build artifact kept in version control, which adds a large, non-hand-editable file to diffs; this is an accepted tradeoff for the sake of making a contract change visible in code review.
