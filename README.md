# Supplementary material: TSFM versus locally trained forecasters in electric load forecasting

Supplement to "Do Time-Series Foundation Models Outperform Locally Trained Forecasters in Electric Load Forecasting? A Review of Head-to-Head Evidence". Reference numbers in the workbook and in `Hand_check_priority.csv` follow the manuscript. The workbook sheet `Reference_map` links them to the earlier-draft numbers used in `verify/` and to study IDs.

| File | Content |
|---|---|
| Search_log.md | Both OpenAlex queries with run dates, reproduce URL, counts, corrected funnel and corrections |
| Screening_log_corrected.csv | 565 distinct records: both reviewers' decisions and codes, earlier-study match, stage outcome, final status |
| Supplementary_search_log.csv | 260 records of the second query with primary-set match and decision for each |
| Hand_check_priority.csv | Items for human adjudication (verdict disagreements, mixed verdicts, extreme ratios, values read from a figure or a second reading); the last column is for the decision |
| Supplementary_data_load_review.xlsx | 79-comparison extraction, regime summaries and contrasts, recoding units, studies and agreement, second-query candidates, unassessed records, funnel reconciliation, tuning shares, reference map |
| code/analysis_regime_stats.py | Shares, medians, contrasts, tuning shares and sensitivity analyses with the study-cluster bootstrap (20,000 resamples, seed 20261218) |
| code/tuning_shares.py | Tuning-category win shares under both codings |
| data/ | Input tables read by the scripts; `first_coding.csv` holds the coding as first made, for the agreement statistics |
| verify/ | Recoding prompt, reader assignments and outputs, agreement and sensitivity scripts (earlier-draft reference numbering) |

## Terms and counts

- **Comparison**: one study-by-regime pair, best TSFM against best baseline. The best baseline is the strongest locally trained baseline scored on the same test data, whatever inputs it uses. The analyses use 79 comparisons from 45 studies. The two rows of one study and regime that differ only in overlap status (study [16], zero-shot univariate) are kept apart in the main analysis and merged in the recoding analyses. The first coding has 71 units and the second recoding 74, and 69 units exist in both.
- **Regimes**: ZS-uni (zero-shot univariate), ZS-cov (zero-shot with covariates), FT (fine-tuned). The manuscript's pooled group ZS-cov + FT is a descriptive grouping of the last two; some sheet names and headers read "adapted" for it.
- **Codings**: the "first coding" was compared with a blind second recoding. It was then checked against the source texts and corrected, and the "corrected coding" is the primary one. "Recoding only" uses the second recoding alone, and the fallback variant keeps the corrected coding where the recoding has no unit. Both codings and the check were done by language models, not by a human.
- **Overlap**: "documented" means a model paper documents that a test series is in the pretraining corpus. All other comparisons are coded "none documented", which does not establish an uncontaminated evaluation.
- **Unassessed records**: 62 passed screening without full-text assessment (61 not retrievable, one thesis read from its abstract). 27 are plausibly load studies, and four have abstract-level directions. Keeping those four, the baseline-win share would lie between 14/69 (20%) and 37/69 (54%).
- **Second query** (no model names): three records are eligible and are not part of the 45. Adding all three gives ZS-uni 15/45 baseline wins (33%) and FT 18/22 TSFM wins. Study [58] reports interval metrics only and is classified as a baseline win by its Winkler score; without it the share is 14/44 (32%).

## Removed studies and source check

Six studies were removed: S34, a self-archived manuscript without peer review (record R142); R195, an undergraduate project whose full text is restricted; R335, a bachelor capstone project; R093, a doctoral dissertation whose load chapter has no peer-reviewed version that we found and reports inconsistent error values (a judgment made after coding, and `Zero_shot_sensitivity` gives the result with it); R026, whose model and baselines are scored on different test windows; and S19 (record R143), whose load tables repeat those of R015 and whose covariate comparison concerns indoor temperature. Their rows are dropped from `data/` and from every analysis sheet, and `verify/sens.py` skips them. The files in `verify/` keep the reader outputs as produced.

The coded values were checked against the source texts, which changed verdicts, ratios, regimes and tuning codes. The sheet `Recoding_units` shows each unit in the first coding, the recoding and the corrected coding. 44 of the 45 studies are coded from full texts. For R171 the results table was only partly readable, and its univariate zero-shot tie rests on the article text. `Hand_check_priority.csv` lists the items for a human to adjudicate.

## Reproduction

Run the scripts from this folder in this order: `python3 verify/agree.py` (agreement statistics), `python3 verify/sens.py` (sensitivity of the main results to the recoding), `python3 code/analysis_regime_stats.py` (regime tables, contrasts, subset results and zero-shot sensitivity analyses, written to `regime_stats_output.json`) and `python3 code/tuning_shares.py` (tuning-category win shares). Inputs are in `data/` and `verify/`. The scripts reproduce the values in the manuscript.

Coding was done by language-model agents. No human has validated the coding; `Hand_check_priority.csv` is the starting point for that check.
