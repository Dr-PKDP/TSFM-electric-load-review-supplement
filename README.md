# Supplementary material: TSFM versus locally trained forecasters in electric load forecasting

Supplement to "Do Time-Series Foundation Models Outperform Locally Trained Forecasters in Electric Load Forecasting? A Review of Head-to-Head Evidence". Reference numbers in the workbook and in `Hand_check_priority.csv` follow the manuscript. The workbook sheet `Reference_map` links them to the earlier-draft numbers used in `verify/` and to study IDs.

| File | Content |
|---|---|
| Search_log.md | Both OpenAlex queries with run dates, reproduce URL, counts, corrected funnel and corrections |
| Screening_log_corrected.csv | 565 distinct records: both reviewers' decisions and codes, earlier-study match, stage outcome, final status |
| Supplementary_search_log.csv | 260 records of the second query with primary-set match and decision for each |
| Hand_check_priority.csv | Items for human adjudication (verdict disagreements, mixed verdicts, extreme ratios, partial-text studies); the last column is for the decision |
| Supplementary_data_load_review.xlsx | 78-comparison extraction, regime summaries and contrasts, recoding units, studies and agreement, second-query candidates, unassessed records, funnel reconciliation, tuning shares, reference map |
| code/analysis_regime_stats.py | Shares, medians and contrasts with the study-cluster bootstrap (20,000 resamples, seed 20261218) |
| code/tuning_shares.py | Tuning-category win shares under both codings |
| data/ | Input tables read by the scripts |
| verify/ | Recoding prompt, reader assignments and outputs, agreement and sensitivity scripts (earlier-draft reference numbering) |

## Terms and counts

- **Comparison**: one study-by-regime pair, best TSFM against best baseline. The original coding has 78 comparisons from 49 studies. The two rows of one study and regime that differ only in overlap status (study [16], zero-shot univariate) are kept apart in the main analysis and merged in the agreement analysis, which gives 77 original units. The second recoding has 79 units, and 74 units exist in both codings. Merging lowers zero-shot univariate ties from 3 to 2 and leaves the 21 TSFM wins unchanged.
- **Regimes**: ZS-uni (zero-shot univariate), ZS-cov (zero-shot with covariates), FT (fine-tuned). The manuscript's pooled group ZS-cov + FT is a descriptive grouping of the last two; some sheet names and headers read "adapted" for it.
- **Codings**: "original" is the primary coding. "Recoding only" uses the second recoding alone. "Recoding with original fallback" keeps the original where the recoding has no unit. The recoding is a second language-model coding, not a human validation.
- **Overlap**: "documented" means a model paper documents that a test series is in the pretraining corpus. "Potential, unverified" means no documented overlap, but the study evaluated Chronos-2 or TTM, whose corpora were not checked systematically.
- **Unassessed records**: 62 passed screening without full-text assessment (61 not retrievable, one thesis read from its abstract). 27 are plausibly load studies, and four have abstract-level directions. Keeping those four, the baseline-win share would lie between 13/67 (19%) and 36/67 (54%).
- **Second query** (no model names): three records are eligible and are not part of the 49. Adding all three gives ZS-uni 14/43 baseline wins (33%) and FT 18/22 TSFM wins. Study [62] reports interval metrics only and is classified as a baseline win by its Winkler score; without it the share is 13/42 (31%).

## Reference verification

Two studies were removed after their references were checked: S34, a self-archived manuscript without peer review (record R142), and R195, an undergraduate project whose full text is restricted. Their rows are dropped from `data/` and from every analysis sheet. The files in `verify/` keep the reader outputs as produced, and `verify/sens.py` skips the two studies. Studies S47, R093 and R479 were recoded from their full texts. Studies S41, S43, S50 and S54 are marked as coded from abstracts or partial text.

## Reproduction

Run each script from this folder: `python3 code/analysis_regime_stats.py` (regime tables, contrasts and subset results, written to `regime_stats_output.json`), `python3 verify/sens.py` (sensitivity of the main results to the recoding), `python3 verify/agree.py` (agreement statistics) and `python3 code/tuning_shares.py` (tuning-category win shares). Inputs are in `data/` and `verify/`. The scripts reproduce the values in the manuscript.

Coding was done by language-model agents. No human has validated the coding; `Hand_check_priority.csv` is the starting point for that check.
