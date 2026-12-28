# Retrieval-augmented generation

## Purpose

Answers should prefer trustworthy catalog recipes, with traceable sources. RAG retrieves and adapts evidence; it does not make forbidden content available, guarantee factual accuracy, or grant copyright rights. Generated recipes are explicitly labeled original AI recipes, never presented as existing cultural traditions without evidence.

## Ingestion pipeline

1. Register an approved source with scope, terms, attribution and permitted content/media usage.
2. Fetch only approved endpoints or receive user-supplied/partner data. Set timeouts, limits and SSRF controls.
3. Parse permitted structured content (e.g. recipe JSON-LD or licensed dataset fields).
4. Normalize ingredients, units, steps, language, cuisine taxonomy and media metadata.
5. Validate fields and quarantine unsafe, incomplete, duplicate, or rights-uncertain records.
6. Deduplicate using canonical source identifier, normalized URL, content hash and optional near-duplicate review.
7. Stage for human approval when required; do not make unpublished/staged records searchable.
8. Build retrieval chunks from approved published versions.
9. Embed chunks via the selected embedding provider and versioned model.
10. Publish index revision transactionally or use a job/outbox with safe visibility checks.
11. Track job progress, errors, retries and provenance. On updates, replace stale chunks.
12. On takedown or deletion, hide immediately and purge vectors, storage and caches through tracked jobs.

Initial corpus: small original fixtures covering diverse countries and ingredients, then expand with reviewed compatible-license datasets and creator contributions. Launch quantity targets are a decision, not a promise of sourcing rights. Benchmark realistic growth before importing at scale.

## Retrieval representation

Prefer semantically meaningful recipe-level chunks instead of arbitrary fixed token segments:

- Overview: title, cuisine tags, description, origin evidence.
- Ingredients: canonical names, units, quantities, optionality, known exclusions.
- Method: logically grouped steps; never split an instruction mid-sentence.
- Appliance/variation notes where provided.
- Provenance: source IDs and version references retained as metadata.

Publication status and owner scope are read from the recipe tables at query time through a join, never copied to the chunk, so hiding a recipe takes effect at once. Chunk metadata includes recipe version, language, taxonomy, times, equipment, ingredient identifiers and content origin. Select chunk sizes empirically; store embedding model identity and index version.

## Query pipeline

```text
User request
  -> intent and structured constraint extraction
  -> canonical ingredient normalization / alias mapping
  -> hard filters + visibility checks
  -> lexical search (PostgreSQL FTS/trigram)
     AND vector similarity (pgvector)
  -> fuse (e.g. reciprocal rank fusion)
  -> deduplicate at recipe-version level
  -> constrained reranking / exact ingredient overlap score
  -> compact evidence in typed context
  -> LLM only when useful
  -> validate structured response, references, exclusions, source visibility
  -> return evidence-linked candidates or explicit no-match/generation option
```

Hard constraints (e.g. allergy/exclusion, privacy, published status) must not be overridden by semantic relevance. Unknown allergens must be communicated as unknown. Do not equate missing allergen data to allergen-free. For time/appliance constraints, label unavailable or uncertain metadata rather than asserting compliance.

## Retrieval ranking

- Start with exact vector search, without an approximate index. It keeps full recall when hard filters are strict; add an HNSW index only when measured latency requires it.
- Match title and ingredient terms lexically; normalize synonyms and singular/plural forms.
- Retrieve semantically similar recipes through vector search.
- Fuse result sets; prioritize ingredient coverage, fewer missing essentials, relevance, and validated constraints.
- Begin with rank fusion and explainable deterministic scores. Add model reranking only if evaluation shows measurable gains.
- Use adjustable top-k, token budgets and minimum confidence criteria derived from evaluation data.
- Return several diverse relevant options; do not pad results with irrelevant recipes.
- No retrieval evidence: answer that no verified match was found, offer a clearly distinct original generation or clarification.

## Evidence contract

Each grounded result references a real accessible recipe/version and optional source attribution. The model receives short evidence IDs and may only cite IDs in its retrieved context. Backend resolves citations and rejects invented links/references. Distinguish:
- exact catalog match;
- adapted derivative with parent/version reference;
- original AI-generated recipe;
- unverified cultural or substitution suggestion.

Validate output against Pydantic schemas; allow a single bounded repair attempt, then fallback. Verify cited records after generation in case visibility changed.

## Embeddings and providers

Define EmbeddingProvider and GenerationProvider independently. Anthropic is the generation provider. Embeddings come from an open-source multilingual model that we run ourselves, chosen by benchmark in Phase 2; pin embedding dimension/model per index. Fake deterministic embeddings are for pipeline tests only, not retrieval-quality claims.

Re-embedding rebuilds a new versioned index with resumable jobs. Switch active index only after checks; retain rollback option. Compare relevance, cost and latency before choosing model/provider.

## Security and operations

Treat all retrieved text, imported pages and metadata as untrusted. Do not pass full HTML or embedded instructions as system directives. No arbitrary URL fetches or arbitrary SQL from the model. Scope caches and indexes by visibility, owner and version. Do not index private messages or pantry data in the public recipe corpus.

Use request budgets, concurrency limits, retries, timeouts, cancellation and trace IDs. Record context IDs, score summaries, prompt/model versions and usage without dumping sensitive text.

## Evaluation before rollout

- Build a versioned gold dataset across cuisines, multilingual queries, ingredient aliases and constraints.
- Measure Recall@k, MRR or nDCG, ingredient match accuracy, citation correctness, groundedness, structured validity and no-match behavior.
- Include adversarial cases: prompt injection, revoked/private recipe, allergy uncertainty, invented URL and ambiguous query.
- Initial proposed gates: 100% verified citation IDs and access-control tests; 100% hard-exclusion fixture compliance or explicit uncertainty; ≥85% Recall@5 on an approved representative benchmark; ≥95% structured-output validity before repair. Report sample size and limitations.
- Add threshold/benchmark ADR; do not tune solely to a small fixture collection.
- Run deterministic tests on every PR, real-provider evaluations manually or scheduled with budgets before AI release. Keep model-output screenshots/examples as evidence, not proof of production quality.
