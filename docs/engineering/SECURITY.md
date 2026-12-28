# Security, privacy, food safety and abuse prevention

This is an engineering checklist, not legal or food-safety certification. Review actual launch jurisdictions and provider/content terms with appropriate expertise before deployment.

## Identity and authorization

- Password hashing using an approved modern algorithm (e.g. Argon2id), strong session tokens stored as hashes, expiration and revocation.
- HttpOnly, SameSite cookies and Secure in production; CSRF protection for state changes and explicit CORS origins.
- As built (F01): Argon2id, at most four hashes at once; sessions of 30 days, revoked by a password reset; CSRF token derived from the session token, plus an origin check. Session, link and invitation tokens hold 256 random bits and only their hash is stored. Link tokens stand after the `#` of the address, so they never reach a server log.
- Rate-limit sign-in, recovery, creation and expensive AI routes; prevent enumeration via generic errors.
- Verify emails and use time-limited, single-use recovery/verification tokens.
- Explicit RBAC and ownership checks on every backend use case, including signed media and AI run retrieval.
- MFA for admin accounts before production, or an approved equivalent strong identity solution. As built (Phase 5): codes of an authenticator application (TOTP, RFC 6238), each usable once, with 10 recovery codes stored as hashes. Everyone can turn it on. In production an administrator acts as a member until it is on. Changing it, or deleting the account, asks for the password again.
- Treat frontend access checks as UX only.

## Private messaging and community

- Enforce follower relationship plus recipient messaging policy; blocked users cannot send or bypass using another endpoint.
- Restrict reading to conversation members, and check send permission independently.
- Unfollow/opt-out stops new sends per policy; permitted historical access follows approved retention policy.
- Rate-limit new interactions, spam links and message payloads; text only initially, no unrestricted attachments.
- Report/block controls, admin review with limited access and audit trail.
- Escape user content; sanitize allowed rich text. No raw HTML injection.
- Do not use messages or household data for AI training/recommendations without separate, informed consent and appropriate controls.

## Media and ingestion

- Verify content type by inspecting bytes, cap size/pixels, re-encode supported images and strip EXIF metadata when appropriate.
- Use randomized storage keys, private buckets/signed access, safe image transformations; never expose storage credentials.
- Permit only approved source hosts and paths, restrict scheme/redirects/private IPs and DNS rebinding; enforce timeout/size.
- Use dedicated fetch adapter; AI must not choose arbitrary URLs or execute requests.
- Record author, license, permitted uses and attribution; review unknown rights before import.
- Hide revoked/disputed content promptly, then purge dependent vectors, thumbnails, caches and copies per retention obligations.
- Seed only original or appropriately licensed assets with recorded provenance.

## AI controls

- Treat user and retrieved text as potentially adversarial; never elevate it to developer/system instructions.
- Enforce typed tool allowlists, auth, scoped retrieval, validation and budgets outside the LLM.
- Minimize data sent to third-party model providers; do not send private messages, passwords, full profiles or unnecessary pantry details.
- Separate tenant-sensitive cache keys and prohibit cross-user leakage.
- Record prompt/model versions, operational metrics and request IDs without raw sensitive prompts in default logs.
- Protect against fabricated citations, hidden sources, unbounded tool loops and expensive requests.
- Require explicit user intent for writes; no automated publication or messaging.
- Analytics and evaluation datasets must be synthetic or appropriately consented/redacted.

## Food safety and allergen safeguards

- Treat exclusions as server-side requirements; communicate uncertain ingredients, trace exposure and missing allergen data.
- Never claim guaranteed allergen-free status based solely on a generated recipe or catalog labels.
- Treat raw/undercooked meat, egg, seafood, preservation, fermentation, canning and vulnerable household needs cautiously; source approved safety guidance before implementing rules.
- Appliance adaptation cannot guarantee safe doneness based solely on device time/temperature. Include verification guidance where relevant.
- Do not infer edibility or freshness from image alone; require user confirmation of extracted ingredients.
- Escalate unclear/inappropriate requests and do not provide medical diagnosis or unsafe dietary advice.

## Privacy and reliability

- Data export and deletion workflow, consent/preference tracking, retention schedule and backup purge policy. As built (Phase 5): [how long it is kept](../architecture/DATA.md#how-long-it-is-kept).
- Delete/retract indexed content across storage, search, embeddings and caches with tracked jobs.
- Secure secrets with environment/secret stores; no secrets in .env.example, .mcp.json, screenshots or logs.
- TLS, restricted network exposure, minimal container privileges, dependency scans, pinned dependencies and patch process.
- Audit admin changes; never store complete sensitive content in audit logs.
- Backup and restore drills; test access control, rate limiting, injection, malicious files and cross-user leakage before release.
