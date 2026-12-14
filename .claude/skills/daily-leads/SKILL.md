---
name: daily-leads
description: Build today's Excel of at least 10 local businesses with no website around Sitges, verified on Google, with no repeats. Use for the morning run or whenever asked for new leads.
---

# Daily leads

Run from the project folder (the one holding `CLAUDE.md`).

## The rule that matters most
A business is listed only if it passes **every** check. **Any doubt removes it.** A short list is acceptable; a lead with a website is not. No search proves a site does not exist, so never call the list guaranteed.

## No duplicates, ever
A business that has been looked at once is never looked at again, whether it was accepted or rejected.
- `history.csv` holds every business checked. Read it **before** verifying anything.
- Same phone number, or same name in the same town, means same business. Skip it silently.
- Also skip everything in `do_not_call.csv`.
- `make_excel.py` refuses to build a file containing a repeat. If it does, remove that lead and find another. Never edit the CSVs to get past it.

## Steps
0. If `leads/leads-<today>.xlsx` already exists, **stop** and say so. Never overwrite it: it holds the owner's call notes.
1. **Read** `history.csv` and `do_not_call.csv`.
2. **Find candidates** with the Apify actor `kaix/google-maps-places-scraper` (about US$0.03 a run): `websiteFilter: "withoutWebsite"`, `skipClosedPlaces: true`, `language: "es"`, `location: "<town>, Spain"`, `radius: 9` (km), many niches in `searchTerms`, `maxResults: 300`, `maxTotalChargeUsd: 0.05`. Fetch only the fields you need (`title,primaryTypeDisplayName,city,phone,rating,reviewCount,website,shortAddress,googleMapsUri,businessStatus`).
   - Towns: Sitges, Vilanova i la Geltrú, Sant Pere de Ribes (with Les Roquetes), Cubelles, Castelldefels, Gavà. Rotate towns and niches daily; if most results are already in history, change both.
3. **Drop** repeats, chains, franchises and dealerships, listings with no phone, closed places, towns outside the list, and public or non-commercial places. Prefer 8+ reviews and 4+ stars. Take about 25 candidates.
4. **Domains first (free):** `uv run check_domains.py "Name|Town" ...`, including other trading names, Catalan spelling and social handles. For every hit, open it and decide whose it is. Unrelated company = fine. Theirs, same trading name, or will not load for a name specific to them = reject.
5. **Google** via Composio `SERPER_BATCH_SEARCH_WEB` (`country_code: "es"`, `language_code: "es"`, 10 queries per call, US$0.001 each), three per candidate: `name town`, `name town web oficial`, `"phone"`. Read every result, using the Composio workbench for the saved file. (Apify's Google actor refuses to run on the free credit.)
6. **Social links:** for each Instagram or Facebook profile found, read the bio and contact details with `SERPER_SCRAPE_WEBPAGE`, and read the search snippets. This has caught sites Maps did not show (`imperfectsalon.com`, `electrogarraf.com`, an old `business.site`).
   - Any own web address, even dead = reject.
   - Instagram exists but cannot be read after one retry = reject.
   - Facebook often blocks: allowed, but write "Facebook no leído" in `checks` and `notes`.
7. **Reject** on anything else unclear, or a failed Google or domain check. Booksy, Fresha, TheFork, Treatwell, Glovo, Just Eat, affiliate shop links and directory pages are not their own site; record them as online presence.
8. **Continue** until 10 pass. If area or budget runs out, deliver what passed and say how many. Never pad.
9. **Write** `leads/leads-YYYY-MM-DD.json`, then run `uv run --with openpyxl make_excel.py leads/leads-YYYY-MM-DD.json`.
10. **Record** every verified business, accepted or rejected, in `history.csv` (`date,name,town,phone,result,reason`), after the Excel is built. Candidates you never verified are not recorded.
11. **Sync to the repo:** commit `history.csv` and the new `leads/leads-YYYY-MM-DD.*` files and push them to `main` (`git pull --rebase origin main` first if rejected). This is the only way "never repeat a business" survives between cloud runs. Do this before uploading. `do_not_call.csv` lives in the repo and is edited by the owner; never change it.
12. **Upload to Google Drive:** find the folder "Morning leads" in My Drive (Google Drive connector `search_files`: `title = 'Morning leads' and mimeType = 'application/vnd.google-apps.folder' and trashed = false`); create it if missing. Upload `leads/leads-YYYY-MM-DD.xlsx` into it with `create_file` (keep the `.xlsx` name). Never overwrite or trash an existing file there: the owner keeps call notes in it. If a file with that name already exists, skip the upload and say so.
13. **Report** in a few lines: leads delivered, number rejected and why, repeats skipped, cost, and the Drive link.

**Budget:** at most US$1 per run (Apify plus Composio). If a service refuses for lack of credit, stop and say so.

## Lead JSON
A list. All fields required except `rating`, `reviews`, `notes`.

```json
{"business": "", "type": "", "town": "", "address": "", "phone": "", "maps_url": "",
 "rating": 4.6, "reviews": 32, "online_presence": "Instagram: ... or Nada encontrado",
 "checks": "Maps: sin web | Google: 3 búsquedas, sin web propia | Dominios: x.com/.es/.cat no existen | Redes: sin enlace",
 "opening_hook": "one Spanish sentence specific to this business", "notes": ""}
```

`checks` states what was actually run and found. Never write a check that was not run.
