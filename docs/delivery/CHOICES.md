# Choices made while finishing the project

On 2026-12-28 the owner approved F01 to F04, then lifted the phase gates: the remaining features are built to the end without waiting, and the details are decided along the way. Every such choice is listed here for the owner's final review. Anything that spends money, leaves the computer or goes online still needs an explicit yes.

## Whole project

- The Anthropic key comes last. Until then every AI feature runs with fake answers, says so on the page, and its real quality is unknown.
- Imported recipes wait in the review queue until the owner publishes them.
- Finished features are marked "built" in [PROGRESS](../PROGRESS.md). Only the owner's review ticks them.

## Photos (F06)

- One photo per recipe version. Its description, its author and its license belong to the version, so the administrator approves them together with the text.
- The file is the body of one request, with no upload form or signed address. The API reads the type in the file itself and stops at 10 MB. This replaces the three addresses sketched in [API.md](../architecture/API.md).
- The worker keeps only the pixels: three WebP copies, without place, camera or comments. The original is deleted.
- A photo is public only while a public recipe shows it. The browser asks again each time (`no-cache` with an ETag), so a withdrawn photo disappears at once.
- A photo that no recipe uses is deleted after 7 days.
- On the page, the photo is served in the well of the drawn plate. A recipe without a photo keeps the drawing.
