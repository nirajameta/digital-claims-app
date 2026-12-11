# Triage: ZF-31 Insurance-POC

## Summary

The repository is an insurance claims POC spanning React, a gateway, and claims, auth, and notification FastAPI services, but no implementable work item or linked ticket/attachment is present. Therefore, the requested outcome and acceptance criteria cannot be determined without guessing.

## Evidence

- `.zerovity/context/CONTEXT.md`: only contains an unrelated payments security policy and a `Payout` glossary entry.
- `.zerovity/run/INSTRUCTIONS.md`: identifies ZF-31 as "Insurance-POC" but provides no ticket or acceptance criteria.
- `README.md`: describes the existing portal, claim submission, document upload, authentication, and Redis confirmation tasks.
- `backend/services/claims-service/app/routers/claims.py`: claim submission, document validation/storage, and event publication entry point.
- `frontend/src/pages/SubmitClaim.tsx`: claim form and document upload UI.
- `backend/services/notification-service/app/consumer.py`: receives claim-submitted events.
- No linked ticket, attachment, code-graph brief, or defect reproduction target was found under `.zerovity/` or the repository. No test suite files were found in the top-level repository search.

## Complexity and risk

- **Complexity: M (provisional).** The existing POC has several connected modules, but the exact requested change is unavailable, so the true blast radius is unknown.
- **Risk: high (provisional).** The claims domain involves personal data and money/amount fields, and refund or payout changes would require audit trails under `.zerovity/context/CONTEXT.md`; the exact change may trigger these policies.

## Gaps

- The actual requested behavior is missing; it is unclear whether ZF-31 asks for a feature, defect fix, UI change, integration, or deployment work.
- No acceptance criteria, target users, edge cases, limits, or success measure are supplied.
- No linked tickets or attachments are available to reconcile requirements.
- It is unclear whether claim amounts are regulated payouts/refunds or merely estimates, and which audit requirements apply.

## Recommendation

Stop in `needs_input` and obtain the ticket body or attachment first. Once supplied, re-run the repository search and assess the exact modules, tests, complexity, and security/audit impact; do not create a spec or change production code until the outcome is known.
