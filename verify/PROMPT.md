# Blind re-coding task

You are an independent second coder for a review of time-series foundation models (TSFMs) versus locally trained baselines on ELECTRIC LOAD forecasting. You have NOT seen the original coding and must not try to find it. Work only from the papers.

Your assignment file lists papers (reference number plus citation with DOI, arXiv id or URL). For each paper, open the full text (arXiv HTML or PDF, publisher page, Zenodo, repository; use the fetch, search and scrape tools you have, including OpenAlex, alphaXiv, Firecrawl, Exa, Tavily). Record how deeply you read it: "full" (results tables read), "partial" (some sections), "abstract" or "none".

Definitions:
- TSFM: a model pretrained on a multi-series time-series corpus and applied with no or light adaptation (Chronos, Chronos-Bolt, Chronos-2, TimesFM, Moirai, TTM, Lag-Llama, TimeGPT, Time-MoE, TiRex, Timer, Sundial, MOMENT and similar). Not TSFMs: TabPFN-TS, language models without time-series pretraining.
- Baseline: any model fitted to the target data without external pretraining (naive, ETS, ARIMA, regression, tree ensembles, neural networks, kernel methods).
- Regimes, coded separately when the paper reports them: ZS-uni (zero-shot, no covariates), ZS-cov (zero-shot with covariates given at inference, no weight updates), FT (any fine-tuning, including LoRA, head tuning, adapters).
- For each regime compare the BEST TSFM with the BEST baseline on the study's primary error metric, ignoring any proposed method the authors present as their own contribution only if it is not a TSFM. If several datasets or horizons are reported, combine them as the paper's headline or by geometric mean of error ratios, and say which.
- error_ratio = TSFM error / baseline error (below 1 means TSFM better).
- verdict: W if the ratio is below 0.98, L if above 1.02, T if between, M (mixed) if wins and losses are split across datasets or horizons with no clear majority.
- Baseline tuning: "budget" (search budget or tuning procedure reported), "fixed" (fixed or default or recommended configuration), "not_reported".
- Pretraining overlap: using /mnt/project-files/journal/revision/verify/pretraining_overlap.md, state whether any test dataset is documented in the pretraining corpus of any evaluated TSFM ("documented", "none_documented"), and name the dataset.
- Count candidates: n_tsfm = number of distinct TSFMs (model families or sizes counted as the paper lists them, state the list) evaluated on load; n_baseline = number of distinct non-pretrained baselines evaluated.
- same_conditions: for papers that report both a zero-shot and an adapted result, say whether dataset, horizon, forecast origin, test period, metric and context length are identical across them ("yes", "no", "unclear").

If a paper is not about electric load, say so and stop. If you cannot access the full text, give what the abstract supports and set access accordingly; never guess numbers.

Output: write ONE JSON file at the path given in your task, a list with one object per paper:
{"ref": int, "access": "full|partial|abstract|none", "is_load": bool, "n_tsfm": int|null, "tsfm_list": [..], "n_baseline": int|null, "baseline_list": [..], "tuning": "budget|fixed|not_reported", "overlap": "documented|none_documented|unknown", "overlap_dataset": str|null, "regimes": {"ZS-uni": {"best_tsfm": str, "best_baseline": str, "metric": str, "tsfm_value": num|null, "baseline_value": num|null, "error_ratio": num|null, "verdict": "W|T|M|L"}, ... only regimes reported}, "same_conditions": "yes|no|unclear|na", "notes": str}
The folder /mnt/project-files is a network mount: write the file once at the end, then read it back after about ten seconds to confirm it parsed. Return only a two-line summary (papers done, papers inaccessible).
