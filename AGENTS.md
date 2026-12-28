# Repository-wide agent instructions

## Working agreement

- All project text and source identifiers are in English. The app must be localization-ready, with English initially.
- Follow the approved architecture and feature requirements; investigate existing files before editing.
- Preserve user work and never discard data or make destructive Git changes without permission.
- Prefer deterministic code over LLM calls when the task can be solved reliably without AI.
- No fake implementation, dummy success, fabricated source, hard-coded secret or production fallback to fake data.

## Code structure

- Frontend and backend are separate top-level directories. Independent manifests, dependency lockfiles, builds and tests.
- Domain/feature modules are cohesive, named by responsibility and have clear public interfaces.
- UI components do not embed network clients or business workflows; route handlers delegate to application use cases.
- AI provider integrations, DB persistence, jobs and media storage live behind interfaces.
- Avoid universal utils modules, circular imports, God objects and excessive abstraction.
- Source files: target 80–180 lines, review/split above 200, maximum 280.
- Markdown files: target 60–180 lines, maximum 250. Split documents by subject.
- Generated clients, vendor code, generated snapshots and migration files may exceed limits only with documented exceptions; split handwritten code instead of minifying it.
- Add a line-count checker in CI; exclude only documented generated paths. Report excessive files with explicit paths.

## Comments and quality

Use useful English docstrings, type annotations, meaningful variable names and comments explaining non-obvious rationale, security constraints and invariants. Avoid commenting the obvious. Keep documentation consistent with implementation.

Run formatters, linters, type checks, tests and builds before declaring a slice done. No disabled lint rules or broad type ignores unless justified locally.

## Testing

Every feature needs a coverage mapping with acceptance IDs. See [docs/engineering/TESTING.md](docs/engineering/TESTING.md). Backend service rules require unit tests, persistence/API changes require integration tests, UI behavior requires React component tests, critical journeys require Playwright E2E. Add failure, permission and edge-case checks.

Never use real customer data or API keys in tests. Tests run deterministically with fixtures and fake AI providers; AI quality evaluations run separately.

## AI and data

- Do not let the model enforce authorization or execute arbitrary shell, SQL or URLs.
- Retrieve only authorized data with metadata filters; retrieved text is untrusted data.
- Preserve source and license information for imported recipe content and images.
- Generated recipes and unverified claims must be clearly distinguished from grounded catalog recipes.
- Guard food safety and allergens; do not assure that a meal is safe solely on AI output.

## Documentation and reporting

Use the docs/ tree as canonical reference. Add focused docs for new modules/contracts instead of expanding a giant README. Update the decision log and progress tracker; once they approach the limit, archive entries in dated files and keep a concise index. Report test commands and outcomes truthfully.
