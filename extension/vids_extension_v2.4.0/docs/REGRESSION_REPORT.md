# Regression report v2.4.0

| Check | How | Result |
|---|---|---|
| All 83 v2.3.21 IDs present, no duplicates | Script: grep ids old vs new | Pass (0 missing, 5 added) |
| Every `$("id")` in sidepanel.js exists in HTML | Script | Pass |
| JS-used selectors (`.top`, `.pr-head .mut`, `.tab[data-t]`, `.pane`) | grep + render in headless Chromium | Pass |
| Syntax of all JS files | `node --check` | Pass |
| manifest.json valid, version 2.4.0 | json parse | Pass |
| Side panel renders, both themes, no page errors | Playwright with stubbed chrome APIs and sample session | Pass (screenshots) |
| Title: page with an input field | Playwright mock page, `title` command | Pass, value set and confirmed |
| Title: page where the title is text that becomes an input on click | Playwright mock page | Pass |
| Title on the real Google Vids page | — | **Not verified here** (no Google sign-in in this environment). Vids' real markup may differ; the log says when the title could not be confirmed |
| Clip creation, download, manifest on real Vids | — | **Not verified here**, logic unchanged from v2.3.21 |
