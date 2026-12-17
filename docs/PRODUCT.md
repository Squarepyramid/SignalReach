# Product definition

## User promise

SignalReach identifies relevant buying opportunities for a business and prepares evidence-backed conversations for the owner to review.

## First customer workflow

1. A business creates a workspace and provides its website and offer.
2. SignalReach extracts a structured business profile and proposes customer segments.
3. The owner confirms target segments and approved discovery sources.
4. Discovery connectors collect permitted public or authorized signals.
5. Qualification ranks prospects using transparent, explainable criteria.
6. Every prospect record stores source URL, observed timestamp, evidence, fit rationale, score, and duplicate key.
7. Outreach generation creates a draft tied to the signal and the business's offer.
8. The owner edits, approves, or rejects. Approval is recorded separately from sending.
9. A future authorized delivery integration sends only when channel permissions and applicable compliance requirements are satisfied.

## Non-negotiable safeguards

- No scraping behind login walls or bypassing technical restrictions.
- Respect source terms, API limits, robots policies where applicable, privacy obligations, and anti-spam laws.
- Avoid collecting sensitive personal data.
- Prefer organization-level buying signals and role-based business contacts.
- Keep a suppression/opt-out list and immutable decision history before enabling outbound delivery.
- Never imply a prospect has intent without dated evidence.
- Scores are decision support, not facts.

## MVP acceptance criteria

- Workspace creation and isolation.
- Prospect records require evidence and source metadata.
- Prospect inbox displays score, evidence, rationale, and draft.
- Owner can approve or reject a draft.
- Approval does not send a message.
- API and web build checks run in CI.

## Explicitly out of scope for the first milestone

- Autonomous sending.
- Unrestricted web crawling.
- Paid data broker integrations.
- CRM synchronization.
- Revenue attribution.
