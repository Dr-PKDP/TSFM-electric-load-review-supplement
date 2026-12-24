# Search log: time-series foundation models versus locally trained forecasters in electric load forecasting

Revised 23 December 2026. This file replaces the log of 18 December 2026. The corrections are listed at the end.

## Database and primary query

- Database: OpenAlex (title, abstract and keywords field), searched through the OpenAlex query language (OQL).
- Run date: 18 December 2026. A repeat on 19 December 2026 returned the same 571 records.
- Date limit: published since 2024.

```
works where title-abstract-keywords has (("time series foundation model*" or "time-series foundation model*" or Chronos or TimesFM or Moirai or "Lag-Llama" or "Tiny Time Mixer*" or TiRex or Toto or Sundial or "TabPFN-TS" or "Timer-XL" or TimeGPT or "Time-MoE") and (forecast* or predict*) and (electricity or "electric load" or "load forecasting" or "energy" or photovoltaic or solar or wind or "heat demand" or "district heating" or "day-ahead")) and published since 2024
```

Reproduce URL (OpenAlex API):

https://api.openalex.org/?oql=get%20works%20since%202024%20about%20((%22time%20series%20foundation%20model*%22%20OR%20%22time-series%20foundation%20model*%22%20OR%20Chronos%20OR%20TimesFM%20OR%20Moirai%20OR%20%22Lag-Llama%22%20OR%20%22Tiny%20Time%20Mixer*%22%20OR%20TiRex%20OR%20Toto%20OR%20Sundial%20OR%20%22TabPFN-TS%22%20OR%20%22Timer-XL%22%20OR%20TimeGPT%20OR%20%22Time-MoE%22)%20AND%20(forecast*%20OR%20predict*)%20AND%20(electricity%20OR%20%22electric%20load%22%20OR%20%22load%20forecasting%22%20OR%20%22energy%22%20OR%20photovoltaic%20OR%20solar%20OR%20wind%20OR%20%22heat%20demand%22%20OR%20%22district%20heating%22%20OR%20%22day-ahead%22))

## Second query (sensitivity check, no model names)

- Run date: 19 December 2026. Date limit: published since 2024.

```
works where title-abstract-keywords has ((("foundation model*" or "pretrained" or "pre-trained" or "zero-shot" or "zero shot" or "few-shot" or "large language model*") and ("load forecasting" or "load prediction" or "electric load" or "electricity load" or "electricity demand" or "energy demand" or "energy consumption") and (forecast* or predict*)) and ("time series" or "time-series")) and published since 2024
```

- Records returned: 260. Also returned by the primary query: 114 (112 by OpenAlex ID, 2 by normalized title). Not returned by the primary query: 146.
- Decisions for the 146, listed in `Supplementary_search_log.csv` (one row per record of the 260): E1 not load, price, solar, wind or heat, 50; E2 no pretrained TSFM or no locally trained baseline, 88; E3 no results, 1; eligible, 3; duplicate of an included study, 1; not assessable without full-text access, 3.
- Eligible new load studies: W4404649510 (arXiv 2411.14421; ComStock buildings; zero-shot univariate loss, fine-tuned win), W7220907881 (arXiv 2610.08538; SMART-DS customers and transformers; zero-shot univariate loss, LoRA fine-tuned tie), W7166830166 (arXiv 2606.31804; CKW smart meters; interval metric only; zero-shot univariate loss, no fine-tuning).
- W4413060389 (Lag-Llama, hypermarket load) is the same study as included study R025 (Szabados and Obadovics, manuscript reference [19]).
- Not assessable without full-text access: W7169765017 (appliance-level load, ISMIS 2026), W7128924986 (J. Clean. Prod. 2026) and W7214039764 (net-load fine-tuning under extreme weather).
- The three eligible studies are not added to the 45-study analysis. The effect of adding them is reported in Section V of the manuscript: zero-shot univariate baseline wins 15 of 45 (33%); fine-tuned wins 18 of 22.

## Selection counts (corrected)

| Step | n |
|---|---|
| Records retrieved | 571 |
| Distinct records after deduplication | 565 |
| Screened out | 382 (380 by both reviewers at title and abstract, plus 2 earlier studies retained: S15 load, S49 outside load scope) |
| Passed screening (include or maybe by either reviewer) | 183 |
| Matched by DOI to studies identified before the protocol | 45 (19 load studies included, 26 outside load scope) |
| Full-text stage (not coded before) | 138 |
| Not assessed | 62 (61 full text not retrievable; R270 assessed from its abstract only) |
| Assessed at full text | 76 |
| Not eligible | 21 |
| Eligible | 55 |
| Eligible, outside load scope (price 7, wind 5, solar 5, multi-task 5, heat 1) | 23 |
| Eligible, duplicate of earlier study S04 (R427) | 1 |
| Eligible, duplicate report of R329 (R439) | 1 |
| New load studies | 30 |
| Removed at reference verification: new studies R195 and R335 | 2 |
| Removed after coding: dissertation R093 (source quality) | 1 |
| Removed after coding: R026 (model and baselines scored on different test windows) | 1 |
| New load studies retained | 26 |
| Earlier load studies | 21 (19 matched by DOI, S04 through R427, S15 screened out and retained) |
| Removed at reference verification: earlier study S34 | 1 |
| Removed at the source check: earlier study S19 (load tables repeat R015) | 1 |
| Earlier load studies retained | 19 |
| Included studies | 45 |

Arithmetic: 565 - 382 = 183; 183 - 45 = 138; 138 = 62 + 76; 76 = 21 + 55; 55 = 23 + 1 + 1 + 30; 30 - 2 - 1 - 1 = 26; 21 - 2 = 19; 26 + 19 = 45.

Query recall of the 19 retained earlier load studies: 19 of 19 retrieved (S43 as R423 and S54 as R500); 18 of 19 passed screening.

Full-text exclusion codes: E1 not load, price, solar, wind or heat (7); E3 software record or no results (4); E4 no non-pretrained baseline against a TSFM (3); E2 no pretrained TSFM (3); E6 TSFM not used as forecaster (3); E5 language-pretrained GPT-2 only (1).

## Screening and coding method

- Screening: two language-model reviewers (A and B) judged each of the 565 records independently from title and abstract, blind to each other. Cohen's kappa on the include-or-maybe versus exclude decision was 0.955. Reviewer A: 72 include, 106 maybe, 387 exclude. Reviewer B: 57 include, 120 maybe, 388 exclude. A record passed if either reviewer marked include or maybe.
- Eligibility: numeric results for at least one pretrained TSFM and at least one baseline fitted on the target data without external pretraining, on electric load forecasting (system level or end use).
- Coding: language-model agents read retrievable full texts and recorded, per study and regime, the best TSFM, the best baseline, the primary metric, both values, the verdict, baseline tuning, overlap with pretraining data and reading depth.
- Validation, first check: two further language-model readers re-extracted 20 comparisons drawn at random from the new full-text studies (seed 20261218). All 20 verdicts matched; error ratios agreed within 0.05 in 15 of 20 pairs.
- Validation, second recoding: six language-model readers, blind to the coded values, re-extracted all 51 studies coded at that time (prompt and outputs in `verify/`). For the 45 retained studies, verdicts of the first coding and the recoding agreed in 59 of 69 common units (kappa 0.74); error ratios agreed within 0.05 in 44 of 60 pairs; tuning category in 33 of 45 studies (kappa 0.60); documented overlap in 39 of 45. Results are in the workbook sheets Recoding_units, Recoding_studies, Recoding_agreement and Recoding_sensitivity. The coded values were afterwards checked against the source texts by a language model and corrected. No human has checked these decisions; `Hand_check_priority.csv` lists the items to adjudicate.

## Disclosures

- 62 records that passed screening were not assessed at full text (final status "Not assessed" in `Screening_log_corrected.csv`): 61 without retrievable full text and R270, a thesis assessed from its abstract only. About 27 of them plausibly concern electric load (sheet Unassessed_62).
- The 19 retained load studies identified before the protocol came from arXiv, Consensus, IEEE Xplore and web searches. Those query strings were not retained.
- Only OpenAlex was searched under this protocol. IEEE Xplore, Scopus and Web of Science were not searched.

## Reference verification of 23 December 2026

- S34 (record R142, a Zenodo upload without peer review) and R195 (an undergraduate project with restricted full text) were removed.
- S47, R093 and R479 were recoded from full texts. S41, S43, S50 and S54 had been listed as full-text coded and were then listed as abstract or partial text.
- Source check of 24 December 2026: S41, S43, S50 and S54 were recoded from full texts. S19 (record R143) was removed because its load tables repeat R015 and its covariate comparison concerns indoor temperature. R335 (a bachelor capstone project) was removed. R093 (a doctoral dissertation) was removed on source quality: no peer-reviewed version of its load chapter was found, and its error values are inconsistent. R479 (zero-shot with covariates) now uses the run with weather and calendar inputs, which the source labels exploratory. One baseline rule now applies to every study: the strongest locally trained baseline scored on the same test data, whatever inputs it uses. `code/analysis_regime_stats.py` also reports the result with only the baselines that are not reported to use extra inputs.

## Corrections to the log of 18 December 2026

- R500 (Akyol, ASYU 2026) is earlier study S54 and R423 (Kniazev, RusAutoCon 2026) is earlier study S43. Both are retrieved by the query, passed screening and are included. They were listed as "Not assessed".
- R270 (Blekinge thesis on pulp-mill load) was matched to S43 in error. It is a distinct record, assessed from its abstract only, and is counted among the 62 not assessed.
- Records not retrieved in full text: 61, not 63. The earlier claim that the query missed S54 is withdrawn: 21 of 21 earlier load studies were retrieved.
- Full-text stage: 138 records, not 139; matched earlier studies: 45, not 44.
- Records R329 and R439 duplicate one study; R015 contributes two zero-shot rows.
