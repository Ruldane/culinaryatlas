# Architecture decision log

All decisions below are proposed defaults, not final approvals. Claude must review them with the owner in Phase 0. Keep completed ADRs in docs/architecture/adr/ as separate small files if needed; this index stays concise.

| ADR | Proposed decision | Reason / alternative | Status |
|---|---|---|---|
| 001 | React + TypeScript + Vite | React required; Vite for independent SPA build | Proposed |
| 002 | FastAPI + Python modular monolith | Required stack; less complexity than immediate microservices | Proposed |
| 003 | PostgreSQL + pgvector + FTS | One transactional source of truth and hybrid RAG; dedicated search later if measured need | Proposed |
| 004 | Celery + Redis, isolated job/cache namespaces | Durable background processing with idempotent jobs; consider simpler queue if justified | Proposed |
| 005 | S3-compatible media storage | Local Docker and deployable abstraction; approve exact implementation and licensing | Proposed |
| 006 | Cookie sessions + CSRF; scoped MCP tokens | Browser security and separate client identity; confirm login/email provider and recovery | Proposed |
| 007 | Typed workflow orchestration instead of autonomous multi-agent swarm | Predictable costs, security, testability; evaluate framework only if warranted | Proposed |
| 008 | Generation and embedding adapters | Choose approved model API/local embeddings independently; benchmark cost and multilingual relevance | Proposed |
| 009 | Product MCP + developer Playwright MCP | User requires MCP; controlled product access and visual dev workflow | Proposed |
| 010 | English project and initial UI, localization-ready | Owner preference; possible translations later | Proposed |
| 011 | Living Culinary Atlas visual concept | Distinct original design; confirm tokens and motion with owner | Proposed |
| 012 | Follower + recipient policy for DMs, text-only initially | Prevent harassment; confirm unfollow/history policy | Proposed |
| 013 | Original/licensed corpus + review and provenance | Avoid unauthorized copying and untraceable generated claims | Proposed |
| 014 | ≤280 source lines / ≤250 Markdown lines | Small focused files; documented generated exceptions | Proposed |
| 015 | Full test matrix and owner phase gates | Reliable incremental implementation, transparent validation | Proposed |
| 016 | No mandatory paid non-AI services for local MVP | Minimize operational cost; external provider or production hosting needs approval | Proposed |
| 017 | Polling initially for messaging, real-time later | Simpler reliable MVP; evaluate UX need | Proposed |

## Owner decisions still needed

- Product/brand name and final visual identity.
- Initial corpus countries, recipe counts, available licensed datasets and partner permissions.
- AI provider, embedding model, budget and evaluation benchmarks.
- Public registration/moderation model and production deployment region/hosting.
- Exact messaging opt-in policy and retention.
- Initial MVP boundary: whether advanced household features belong in first launch.

## ADR template

ID, date, status, context, decision, alternatives, consequences, approval, validation evidence. Do not mark accepted until the owner actually approves the material choice.
