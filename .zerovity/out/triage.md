# Triage: ZF-31 Insurance-POC

## Summary

The requested artifact is now available, but `project-architecture.md` is an unfilled architecture template rather than an implementation request or acceptance criterion. ZF-31 therefore still does not define who needs a change, what behavior should change, or how success is measured.

## Evidence

- `.zerovity/context/CONTEXT.md`: contains the payments security policy, the `Payout` glossary, and `project-architecture.md` with placeholders such as "Project Name", "Purpose of the project", "Who uses it", and blank technology fields.
- `.zerovity/run/INSTRUCTIONS.md`: identifies ZF-31 as "Insurance-POC" but provides no ticket or acceptance criteria.
- `README.md`: describes the existing portal, claim submission, document upload, authentication, and Redis confirmation tasks.
- `backend/services/claims-service/app/routers/claims.py`: claim submission, document validation/storage, and event publication entry point.
- `frontend/src/pages/SubmitClaim.tsx`: claim form and document upload UI.
- `backend/services/notification-service/app/consumer.py`: receives claim-submitted events.
- No separate ticket file, completed architecture document, code-graph brief, or defect reproduction target was found under `.zerovity/` or the repository. No test suite files were found.
- Graph tools for the code-graph workflow were not available; repository reading was used as the fallback.

## Complexity and risk

- **Complexity: M (provisional).** The existing POC has several connected modules, and the likely claim flow spans the frontend, claims service, database, and notification service; however, the exact change is unavailable.
- **Risk: high (provisional).** The claims domain involves personal data and money/amount fields, and refund or payout changes would require audit trails under `.zerovity/context/CONTEXT.md`; the exact change may trigger these policies.

## Gaps

- The actual requested behavior is missing; ZF-31 is not described beyond the title "Insurance-POC."
- The architecture attachment is only a template, so project purpose, users, stack, repository structure, infrastructure, CI/CD, monitoring, and ownership are unresolved.
- No acceptance criteria, edge cases, success measure, owner, or target scope are supplied.
- It is unclear whether claim amounts are estimates or regulated payouts/refunds, and which audit requirements apply.

## Recommendation

Stop in `needs_input` and obtain the complete ZF-31 requirement plus a completed architecture document or implementation target. Re-run repository and graph analysis once they are supplied; do not create a spec or change production code until the requested behavior is known.
