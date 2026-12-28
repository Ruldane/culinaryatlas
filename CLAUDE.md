# Claude Code instructions

Read [AGENTS.md](AGENTS.md) for all shared rules. This file is Claude's entry point, not a duplicate of the specification.

## First session

1. Inspect the repository and current Git status without changing user work.
2. Read [MASTER_PLAN.md](MASTER_PLAN.md) and [docs/PROGRESS.md](docs/PROGRESS.md).
3. Read the relevant reference files for the upcoming phase.
4. Present a concise plan, architecture assumptions, risks, test plan and decisions requiring approval.
5. Wait for explicit owner approval before implementing the first phase or materially changing the agreed architecture.

## Every implementation slice

- Identify feature IDs and acceptance tests.
- Explain the intended file/module boundaries.
- Create or update tests alongside the feature; reproduce defects with a failing test first.
- Implement the smallest complete vertical slice.
- Run applicable checks, including backend/frontend and Playwright where required.
- Review changed files for readability, security, small-file limits and unused code.
- Record outcomes and decisions in docs/PROGRESS.md and docs/DECISIONS.md.
- Report actual commands, results, unresolved failures, screenshots if helpful, and next step.

Do not claim passing checks unless actually executed. Never silently skip a failing test, weaken an assertion to pass, or hide incomplete work. If the environment blocks a check, report the exact blocker.

## Approvals

Ask before changing the approved stack, data model incompatibly, public API contract, authorization model, AI provider policy, deployment target, paid services or deleting user data. Routine implementation details consistent with the accepted plan do not need repeated approval.

## Developer tools

Use local Docker Compose, repository scripts and the configured Playwright MCP for visual browser checks. Run real Playwright tests in the test suite as well; MCP inspection is not test evidence alone. Validate MCP configuration and installation with official documentation before enabling it. Do not add broad filesystem/shell MCP privileges or remote MCP endpoints without approval.

Keep this file brief. Put technical decisions in docs/ and link to them.
