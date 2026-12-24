# Documented pretraining overlap (from model papers, fetch-tool account of full text)

Chronos (Ansari et al., arXiv 2403.07815), Appendix B / Table 3:
- pretraining-only: Solar (5 min, hourly), Spanish Energy and Weather, Wind Farms (daily, hourly)
- Benchmark I (in-domain; training portion in pretraining): Electricity (15 min, hourly, weekly), London Smart Meters
- Benchmark II (zero-shot): Australian Electricity, ERCOT Load, ETT (15 min, hourly)

Moirai / LOTSA (Woo et al., arXiv 2402.02592), Appendix A:
- BuildingsBench: BDG-2 Panther/Fox/Rat/Bear, Low Carbon London, SMART, IDEAL, Sceaux, Borealis, Buildings-900K
- Monash: London Smart Meters, Wind Farms, Wind Power, Solar Power, Elecdemand, Australian Electricity Demand, KDD Cup 2018
- ProEnFo: Covid19 Energy, GEF12, GEF14, GEF17, PDB, Spanish, BDG-2 Hog/Bull/Cockatoo, ELF
- Others: KDD Cup 2022, Residential Load Power, Residential PV Power
- Electricity (UCI) excluded from LOTSA; used as OOD eval

TimesFM (Das et al., arXiv 2310.10688): pretraining includes Electricity (hourly 321 series, 15-min), Traffic, Weather; ETT held out.

Chronos-2 (Ansari et al., arXiv 2510.15821), Table 6 (real pretraining datasets), energy entries:
- Electricity, Solar, Wind Farms, London Smart Meters, Buildings-900K

The BuildingsBench "SMART" set (7 homes, in LOTSA) is not the UMass Smart* apartment data (114 flats) used by R015 and R038, so those rows are coded "none documented".

The overlap flag of every comparison is in the `pretraining_overlap` column of the workbook. The list below gives examples from earlier-coded studies.

# Overlaps with included benchmark studies
- S20 Meyer 2025 (household STLF): uses IDEAL -> in LOTSA (Moirai evaluated) 
- S25 Dube 2026: uses LCL (Low Carbon London / London Smart Meters) -> in LOTSA (Moirai) and Chronos Benchmark I (Chronos)
- S03 2610.28200: uses BDG2 buildings -> BDG-2 in LOTSA (MOIRAI evaluated)
- S15 2607.15705: Electricity-287 is in Chronos-2 pretraining (authors state); UCI Electricity also in TimesFM pretraining
- S10 2607.02623: GEFCom2014-P (price); LOTSA has GEF14 under ProEnFo (load track) -> price-track overlap NOT established
- S01 2602.10848 ERCOT: ERCOT Load was a zero-shot benchmark for Chronos v1; no documented overlap for Chronos-Bolt/2 checked
