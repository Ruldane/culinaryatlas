# Culinary AI Platform — Master Implementation Plan

**Status:** Architecture approved on 2026-12-28 with the amendments in [docs/DECISIONS.md](docs/DECISIONS.md)  
**Audience:** Claude Code or another implementation agent  
**Language:** English for the entire project, including UI defaults, source code, comments, commits, tests, documentation and prompts.

## 1. Product vision

Build an original AI-first culinary platform combining:

- A worldwide, searchable recipe atlas and original/authorized recipe catalog.
- A conversational cooking assistant grounded in real recipes.
- A pantry, recipe adaptation tools, collections and meal organization.
- A community of recipe creators, followers and private messaging.
- A visually distinctive, animated but accessible editorial experience.

The platform is not an exact reproduction of an existing recipe website. Design and implementation must be original.

## 2. Non-negotiable requirements

- React + TypeScript frontend, separated from a Python FastAPI backend.
- Modular monorepo with independent frontend/backend/worker/MCP responsibilities.
- PostgreSQL + pgvector for persistent data and retrieval; Redis for jobs and caching.
- RAG with hybrid retrieval, explicit metadata filters, source attribution and evaluations.
- Specialized AI capabilities orchestrated through a controlled, typed workflow.
- Docker Compose local environment, with repeatable setup and no mandatory paid non-AI services.
- A project MCP server and developer-side browser automation via Playwright MCP.
- A responsive, original visual design with intentional motion and reduced-motion support.
- Automated tests are required for every feature, including frontend, backend, integration and appropriate Playwright E2E coverage.
- Small, focused files. Source: target 80–180 lines; review/split above 200; hard maximum 280 lines. Docs: target 60–180 lines; hard maximum 250 lines. Only generated/vendor/migration exceptions explicitly documented.
- Clear English comments/docstrings for non-obvious decisions and public interfaces—not redundant line-by-line narration.
- No implementation shortcuts that bypass authentication, access control, data provenance, validation or tests.
- No secrets committed, no fabricated sources, no mass copying of copyrighted recipe text or images.

## 3. Read in this order

| Document | Purpose |
|---|---|
| [AGENTS.md](AGENTS.md) | Repository-wide engineering and working rules |
| [CLAUDE.md](CLAUDE.md) | Claude-specific entry point and workflow |
| [Product scope](docs/product/SCOPE.md) | Features, roles, priorities and requirements |
| [Design system](docs/product/DESIGN.md) | Original UI, motion and accessibility |
| [System architecture](docs/architecture/SYSTEM.md) | Services, stack, directory boundaries |
| [Data model](docs/architecture/DATA.md) | Entities, persistence, lifecycle |
| [API contracts](docs/architecture/API.md) | Versioned REST API, workflows and authorization |
| [RAG](docs/ai/RAG.md) | Ingestion, retrieval, generation, citations |
| [Agents](docs/ai/AGENTS.md) | AI orchestration, tools, safety and evaluation |
| [MCP](docs/ai/MCP.md) | Product MCP and developer tooling |
| [Testing](docs/engineering/TESTING.md) | Test strategy and feature test matrix |
| [Security](docs/engineering/SECURITY.md) | Privacy, safety, abuse prevention |
| [Docker and CI](docs/engineering/DEVOPS.md) | Local services, reproducibility, deployment |
| [Delivery roadmap](docs/delivery/ROADMAP.md) | Ordered implementation and gates |
| [Decision log](docs/DECISIONS.md) | Proposed choices and decisions to validate |
| [Progress tracker](docs/PROGRESS.md) | Phase and feature completion checklist |

These documents form the initial planning pack. They should be maintained as the canonical project references, not expanded into a single oversized specification.

## 4. Architecture at a glance

```text
Browser
  |
  +-- React application (frontend/)
           |
           +-- FastAPI /api/v1 (backend/)
                  |-- Domain services and application use cases
                  |-- PostgreSQL + pgvector
                  |-- Redis (queue/cache)
                  |-- S3-compatible media storage
                  |-- AI provider adapters
                  |
                  +-- Worker (background jobs, ingestion, embeddings)
                  |
                  +-- Controlled AI orchestration + RAG retrieval

Authorized MCP client --> Project MCP --> authenticated application API
Claude development --> Playwright MCP --> local frontend in test environment
```

All business rules remain in backend application/domain modules; external integrations and transport layers are replaceable.

## 5. Delivery sequence

1. Confirm assumptions, product scope, visual direction and architecture.
2. Scaffold the repository, documentation, Docker and test infrastructure.
3. Build authentication, recipes, country discovery, media and ingestion foundation.
4. Implement RAG and AI matching, generation and adaptation.
5. Add publishing, community, following, private messaging and moderation.
6. Add pantry, meal planning, shopping, cooking mode and advanced AI.
7. Harden performance, privacy, accessibility, observability and deployment.

Each phase is delivered as small vertical slices with working UI, API, persistence and appropriate tests.

## 6. Starting Claude

Provide this entire folder to Claude Code. Open it at the root and ask:

> Read CLAUDE.md, AGENTS.md, MASTER_PLAN.md and the referenced documents relevant to the next phase. Inspect the repository. Do not start implementation until you have presented the initial architecture, assumptions, first-phase tasks and validation checklist for approval. After approval, implement only the agreed phase in small tested increments, report evidence and update docs/PROGRESS.md and docs/DECISIONS.md.

## 7. Definition of completion

A feature is complete only if the behavior is implemented, validation and permissions are enforced server-side, required tests pass, errors/loading/empty states are handled, relevant documentation is updated, and the feature is demonstrated with reproducible commands or test evidence.

A phase is complete only when all of its acceptance criteria pass and the owner approves moving forward. Passing mock-provider tests does not establish real-world AI quality; real corpus evaluation is a separate release requirement.
