# Supplementary material: TSFM versus locally trained forecasters in electric load forecasting

Supplement to "Do Time-Series Foundation Models Outperform Locally Trained Forecasters in Electric Load Forecasting? A Review of Head-to-Head Evidence". Reference numbers in the workbook and in `Hand_check_priority.csv` follow the manuscript. The workbook sheet `Reference_map` links them to the earlier-draft numbers used in `verify/` and to study IDs.

| File | Content |
|---|---|
| Search_log.md | Both OpenAlex queries with run dates, reproduce URL, counts, corrected funnel and corrections |
| Screening_log_corrected.csv | 565 distinct records: both reviewers' decisions and codes, earlier-study match, stage outcome, final status |
| Supplementary_search_log.csv | 260 records of the second query with primary-set match and decision for each |
| Hand_check_priority.csv | Every comparison, for human adjudication: priority items first (verdict disagreements, mixed verdicts, extreme ratios, values from a figure or second reading), then all others; the last column is for the decision |
| Supplementary_data_load_review.xlsx | Eligibility audit and coding, study-to-outcome mapping, regime and stratum results, tie thresholds, within-study contrasts, sensitivity analyses, removed studies, second reading and agreement, unassessed records, funnel, reference map (sheet list in its README) |
| code/analysis_regime_stats.py | Shares, medians, contrasts, strata, thresholds, within-study and sensitivity analyses with the study-cluster bootstrap (20,000 resamples, seed 20261218) |
| code/tuning_shares.py | Win shares by three-level tuning category under both codings |
| data/ | Input tables read by the scripts; `eligibility_audit.csv` is the per-comparison audit and coding; `first_coding.csv` holds the coding as first made |
| verify/ | Recoding prompt, reader assignments and outputs, agreement and sensitivity scripts (earlier-draft reference numbering) |

## Terms and counts

- **Comparison**: one study-by-regime pair, best TSFM against the strongest locally trained baseline scored on the same test data, whatever inputs it uses. The analyses use 76 comparisons from 44 studies. The two zero-shot rows of study R015, which differ in overlap status, are combined into one tie.
- **Regimes**: ZS-uni (zero-shot univariate), ZS-cov (zero-shot with covariates), FT (fine-tuned). ZS-cov + FT is a descriptive pool; some sheets call it "adapted".
- **Codings**: a first coding and a blind second reading, both by language models, were checked against the source texts and resolved. Agreement between them measures reproducibility, not accuracy. No human has validated the coding.
- **Overlap**: documented, none documented or unverifiable, from the dataset lists of model papers and cards. None of these confirms an uncontaminated evaluation.
- **Unassessed records**: 62 passed screening without full-text assessment; 27 plausibly concern load, and four abstracts state a direction. Keeping those four, the zero-shot univariate baseline-win share lies between 13/67 (19%) and 36/67 (54%). This is a scenario, not a confidence interval.
- **Second query** (no model names): three records are eligible and are not among the 44. Adding them gives 22 wins and 14 baseline wins for zero-shot univariate TSFMs.

## Removed studies

Seven studies were removed (workbook sheet `Removed_studies`): S34, R195, R335, R093, R026, S19 and R244. The R244 rows stay in `data/` and in sheet `Extraction`, marked as not eligible, and every script skips them. The files in `verify/` keep the reader outputs as produced.

## Reproduction

Run the scripts from this folder in this order: `python3 verify/agree.py` (agreement statistics), `python3 verify/sens.py` (sensitivity of the main results to the recoding), `python3 code/analysis_regime_stats.py` (regime tables, contrasts, subset results and zero-shot sensitivity analyses, written to `regime_stats_output.json`) and `python3 code/tuning_shares.py` (tuning-category win shares). Inputs are in `data/` and `verify/`. The scripts reproduce the values in the manuscript.

The language-model names and versions and the screening and first-extraction prompts were not logged; `verify/PROMPT.md` is the recoding prompt. `Hand_check_priority.csv` is the starting point for a human check.
