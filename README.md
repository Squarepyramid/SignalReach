# SignalReach

**Your AI customer acquisition agent.**

SignalReach helps a business understand its offer, discover relevant prospects from permitted sources, qualify buying signals, and prepare individualized outreach for human approval.

## Product principles

- Evidence before scoring: every prospect must include a source, timestamp, and supporting evidence.
- Human approval before contact: SignalReach does not send messages autonomously.
- Permission-aware discovery: use only sources and methods permitted by their terms and applicable privacy/anti-spam laws.
- Separate discovery from outreach: prospect research and communication integrations are independent.
- Tenant isolation: every business's data is scoped to its workspace.
- No secrets in source control.

## MVP scope

1. Create a workspace and business profile.
2. Store target customer segments.
3. Ingest prospects with source evidence and qualification rationale.
4. Review, approve, edit, or reject prospect outreach drafts.
5. Record approved outreach as an authorization event. Actual delivery is disabled until a compliant, authorized channel is configured.

## Architecture

- `apps/api`: FastAPI service and domain API.
- `apps/web`: React + TypeScript application.
- `infra`: local development services and deployment notes.
- SQLAlchemy persistence with SQLite for local development and PostgreSQL support for hosted environments.
- S3-compatible object storage for source documents (later milestone).
- Amazon Bedrock behind a provider abstraction (later milestone).
- Queue-backed discovery jobs (later milestone).

## Local development

See [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md).

## Security

Do not commit API keys, AWS credentials, customer data, or prospect personal data. Configure secrets through environment variables or a managed secret store. The MVP intentionally has no outbound messaging integration.
