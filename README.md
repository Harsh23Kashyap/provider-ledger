# Provider Ledger

A denominator-sensitivity audit of historical hosting observations, with a country/provider review desk.

[Interactive review](https://harsh23kashyap.github.io/provider-ledger/) · [Protocol](PROTOCOL.md) · [Findings](FINDINGS.md) · [Full reading ledger](SOURCE_READING.md)

Across all 150 target countries, fractional-origin HHI is lower than record-weighted HHI. The registered mean absolute difference is **0.0662843**, with signed differences from −0.1141190 to −0.0238024. This is a change in accounting units, not evidence that the infrastructure became less dependent or safer. The distinct origin-provider incidence control remains alongside both arms.

The first run read all **8,211,180,688 bytes**, matching the frozen MD5, and parsed **44,284,242 rows**. The registered cohort selected 2,730,542 records before matched missing-provider exclusions. The resulting 1,481,427 country-origin records support all 150 countries. An origin may recur across audience countries; totals are not globally unique websites, traffic or people.

## What this adds

The source paper, Habib, Ruth, Akiwate and Durumeric, [Formalizing Dependence of Web Infrastructure](https://zakird.com/papers/centralization.pdf), SIGCOMM 2025, already studies concentration, regionalization and cross-layer dependence. This audit holds a declared released cohort fixed and makes the denominator sensitivity explicit: record weighting, deduplicated origin-provider incidence, and fractional origin mass. It does not introduce HHI or claim a matched reproduction of the paper’s top-list scores.

The application lets a reader inspect all 150 country codes, all three arms, coverage exclusions, all 87,882 country-provider entries, and conditional any-observed versus sole-observed provider shares. Search, ordering, pagination and source-bound exports support an actual denominator review. No current probing, outage forecast or failover simulation occurs. The source provider is the last content-serving organization, not necessarily the origin host.

## Scope and data attribution

[Released data, Zenodo 15733582](https://doi.org/10.5281/zenodo.15733582), Habib and collaborators, **CC BY 4.0**. [Attribution and transformation notice](site/DATA_ATTRIBUTION.txt). The website publishes derived country/provider summaries; it does not load the raw 8.21 GB CSV or redistribute paper figures. Organization identifiers and names remain as released, without current merges or lookups.

The cohort is positive rank magnitude ≤10,000 in 150 frozen audience countries, not an exact ordering of 10,000 websites. Country NA means Namibia. Any origin with missing-provider evidence is excluded from every matched arm; exclusions are reported. Fractional HHI has no source finite-count correction because the integer-mass derivation does not apply to fractional masses. Any/sole observed provider shares are not outage probabilities.

SOURCE_INTAKE.json retains early `paper_full_read:false` history alongside later `full_reading_complete:true` and complete range/figure coverage. SOURCE_READING.md and EXECUTION_RECEIPT.json also retain their pre-execution status. [SOURCE_STATUS.md](SOURCE_STATUS.md), first receipts and findings describe the completed run; these historical fields were not silently rewritten.

## Checks and local review

Python 3.12+ standard library; Node for syntax validation. No model API or GPU is needed.

```sh
python3 validate_release.py
node --check site/app.js
python3 scripts/build_site.py
python3 -m http.server 4719 --directory site
```

The cloud and separate local Decimal50 checker reaggregate all 1,481,427 saved origin projections and all country HHIs/primary results. They share the saved projection; neither is an independent second ingestion of the original CSV. First cloud outputs and the separate local validation are retained. To repeat the checker, copy the saved result files into a new directory excluding `independent-validation.json`, then run `python3 validate_results.py NEW_DIRECTORY`; the checker deliberately rejects overwriting the saved receipt.

The scientific workflow is manual and remains distinct from Pages publication. It has strict whole-source checksum, time/disk and all-country completion gates. Deployment checks immutable science and all runtime projections; it does not rerun the scientific transfer or change the original result.

Native checks cover search/empty recovery, provider ordering/pagination/selection, Namibia, the all-country filter, notes with Undo, actual JSON/Markdown export readback, responsive and large-text layouts, missing/corrupt evidence recovery and editor Cancel/rebind. Spoken screen reader, real device/full browser zoom, OS reduced motion, denied storage, comprehensive contrast and performance audits remain gaps. No audit scores are fabricated. No outreach is sent.
