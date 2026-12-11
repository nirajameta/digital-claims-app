# Triage: ZF-31 Insurance-POC

## Summary

ZF-31 provides an insurance POC repository and a project-name mismatch in its second attachment: `project-architecture copy.md` describes "Zerovity Researcher," not the Insurance Claim App. The resulting context still has no ticket, desired behavior, or acceptance criteria, so no checked story can be produced.

## Evidence

- `.zerovity/context/CONTEXT.md`: contains the payments security policy, the `Payout` glossary, an unfilled `project-architecture.md`, and a completed `project-architecture copy.md` for "Zerovity Researcher."
- `.zerovity/run/INSTRUCTIONS.md`: identifies ZF-31 as "Insurance-POC" but provides no ticket or acceptance criteria.
- `README.md`: describes the existing Insurance Claim App, including claim submission, document upload, authentication, and Redis confirmation tasks.
- `backend/services/claims-service/app/routers/claims.py`: claim submission, document validation/storage, and event publication entry point.
- `frontend/src/pages/SubmitClaim.tsx`: claim form and document upload UI.
- `backend/services/notification-service/app/consumer.py`: receives claim-submitted events.
- No ZF-31 ticket or completed Insurance-POC architecture document was found. No code-graph brief, defect reproduction target, or test suite files were found.
- Graph tools for the code-graph workflow were not available; repository reading was used as the fallback.

## Complexity and risk

- **Complexity: M (provisional).** The existing POC has several connected modules, and the likely claim flow spans the frontend, claims service, database, and notification service; however, the exact change is unavailable.
- **Risk: high (provisional).** The claims domain involves personal data and money/amount fields, and refund or payout changes would require audit trails under `.zerovity/context/CONTEXT.md`; the exact change may trigger these policies.

## Gaps

- The actual requested behavior is missing; ZF-31 is not described beyond the title "Insurance-POC."
- The completed attachment is for Zerovity Researcher, a different project, and conflicts with ZF-31 and `README.md`.
- No acceptance criteria, edge cases, success measure, owner, or target scope are supplied.
- It is unclear whether claim amounts are estimates or regulated payouts/refunds, and which audit requirements apply.

## Recommendation

Blocked: a person must supply the actual ZF-31 ticket and a completed Insurance-POC architecture document or other implementation target. Do not infer requirements from the unrelated Zerovity Researcher attachment.
