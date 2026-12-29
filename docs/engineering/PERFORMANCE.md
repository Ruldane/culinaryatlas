# How fast it answers

Measured on 2026-12-28 on a developer's computer, with 10,000 invented recipes, 20 readers who ask without a pause, and 2 processes of the API. The readers and the site shared the same processor. A real server was never measured.

```bash
docker compose -f compose.test.yaml run --rm --no-deps backend-tools python -m tests.load.measure
```

| Page | Half under (ms) | 95% under (ms) | Answers each second |
|---|---|---|---|
| Newest recipes | 85 | 177 | 202 |
| Filter on time and difficulty | 108 | 156 | 175 |
| Common word | 126 | 162 | 157 |
| Rare word | 113 | 164 | 175 |
| Misspelled word | 245 | 412 | 78 |
| Word that no recipe has | 102 | 132 | 194 |
| Recipes of a country | 98 | 131 | 202 |
| Two ingredients | 127 | 178 | 150 |
| One recipe | 112 | 150 | 175 |
| Map | 76 | 112 | 257 |
| One country | 74 | 108 | 258 |
| Names of ingredients | 57 | 71 | 348 |
| What can I cook | 277 | 552 | 64 |

With one reader at a time, the database part of the search by meaning takes 82 ms. Turning the question into a vector takes 21 ms more.

## What the measure changed

- A misspelled word took 1.3 seconds, because the close spellings were compared with every recipe. An index on the names (migration 0018) brings it to 0.25.
- "What can I cook" took 1.2 seconds and only looked at recent recipes. The database now ranks them first by the share of foods at hand, then the code reads 60. The best recipe is found even behind many newer ones.
- These two are the heaviest public questions. One address can search with words 240 times a minute, and ask what to cook 60 times a minute.
- The health check of the worker started Celery again each time, and used a whole processor on the test site. It now reads the age of a file.

## Known limits

- The search by meaning compares the question with every vector. That is exact, and fast enough here. Think about an approximate index beyond about 50,000 recipes, and measure the quality again if you add one.
- The first page is about 200 KB of scripts and 10 KB of styles, compressed. The map (74 KB) and the French texts (18 KB) come only when they are needed.
- A real question costs about 0.03 dollars, a written recipe 0.04 to 0.10, a translation 0.01 ([measures](../delivery/reports/2026-12-29-real-answers.md)). `AI_DAILY_BUDGET` is the ceiling, `/admin/status` shows what was spent, and `evaluate-assistant` prints the cost of 17 requests.
