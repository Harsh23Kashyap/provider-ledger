# Provider Ledger — prospective hosting-accounting audit

Frozen before the full hosting transfer or sensitivity outcomes. The complete source paper, figures and tables, a 32 KB schema sample, and authored arithmetic/parser/resource/validator fixtures were inspected before this freeze. The initial fractional-reference correction is preserved in the design history.

## Question and scope

Audit the concentration component of the authors’ framework under three explicit accounting units in their released hosting observations. This is a deterministic sensitivity audit of historical source data, not a new concentration metric, a causal resilience study or an exact reproduction of the paper’s top10k result.

Use the complete hosting.csv from Zenodo record15733582,8,211,180,688bytes,MD5 6f92b7f9f4d9f47b51a10fff3ec40ad1. Read every byte to EOF, verify size and MD5, and preserve parser/input hashes. No prefix, early sample or replacement file may satisfy the full study. DNS/certificate layers are outside this registered hosting question; do not imply cross-layer results. CC-BY-4.0 attribution applies.

The fixed target country inventory is all150countries from sourceTable5 in source-country-inventory.json. Select records with positive integer crux_rank_magn<=10000 and audience crux_country in that inventory. Explicitly call this the “released magnitude<=10,000 cohort”: bucket ranks do not supply an exact ordering for selecting exactly10,000sites. Do not use global_tag as a substitute for country membership or alter the threshold after inspecting outcomes. Preserve country NA(Namibia); never interpret a two-letter NAcode as missing data.

The origin key is the verbatim crux_origin within audience country. Provider key is verbatim org_id. Preserve address multiplicity; row index is not an origin identity. Trim no meaningful provider identifier, merge no organizations by display name and perform no current ASN lookup. Track empty origin, empty provider and invalid/missing rank separately. An origin with any missing-provider observation is excluded from all three matched arms, with its record/origin counts reported. Report excluded/unknown coverage rather than treating missing providers as fully decentralized or as one invented dominant provider. Complete known-provider origins with multiple provider IDs remain eligible.

## Matched accounting arms

For each eligible country:
1. Record weighting: one unit per eligible CSVrecord, including duplicate address/provider observations. Aggregate provider counts;C is eligible record count.
2. Distinct origin-provider incidence: collapse repeated(country,origin,provider)tuples. Each distinct incidence has unit mass;C is incidence count.
3. Fractional origin mass: each eligible origin has total mass1, split equally among its distinct observed provider IDs. C is eligible origin count.

Apply HHI=sum((mass_i/C)^2) in every arm. Report the authors’ finite-count score S=HHI−1/C only for the integer-mass record and incidence arms. Do not call the fractional arm’s HHI−1/origin_count the authors’ EMD metric: fractional provider mass can be less than one, violating that derivation. A single origin split across two providers would give −0.5 under that inappropriate correction; this authored edge case was identified before any full-data execution. These arms answer different weighting questions, not three estimates with a shared denominator. Strong incidence control separates repeated-observation weighting from multiple-provider allocation. Do not call an alternate arm “ground truth” or “better” without additional evidence.

## Endpoints

Primary: mean absolute per-country HHIdifference, fractional minus record weighting, over all150predeclaredcountries. Report signed per-country differences, mean signed, median absolute, extrema and all150rows. If any targetcountry has no eligible origin, primary is incomplete; no survivor-average replacement. Secondary: record-vs-incidence and incidence-vs-fractional changes, multiplicity/origin/provider distributions, missing-coverage counts, and deterministic rank changes. Rank by descending HHI rounded to12decimalplaces for display, ties by countrycode for the display; no population interval for this fixed conditional census. Published paper scores are context, not exact-cohort matches; any discrepancy is visible rather than tuned away.

## Practical application

A provider-review desk should show the three accounting choices, source-year/cohort caveat, coverage and uncertainty. It may display “any observed provider” and “sole observed provider” origin shares for a selected organization. These are conditional exposure summaries, not measured outages, user traffic probabilities, failover tests or actual origin-host dependencies. Export a source-bound review memo; do not perform live probing.

## Execution and checks

A full-byte hash wrapper streams the source into a disk-backed selected-origin store. Store all selected tuples and exclusion evidence before aggregation. A real transfer/parsing/disk failure is preserved and stops the attempt; no automatic scientific rerun or common-prefix fallback. Establish resource limits and parsing behavior with authored fixtures before freezing. Enforce available-disk and time budgets on the chosen machine; do not fill this laptop’s remaining space. Never weaken HTTPS or integrity verification.

Hand-derived fixtures must cover repeated provider rows, multihomed origins, missing providers, malformed ranks, non-target countries, rank boundaries, NamibiaNA, quoted CSVfields and an incomplete-country primary. Independently reaggregate saved per-origin summaries using rational arithmetic on fixtures and a separate numerical implementation on allcountryoutputs. Preserve first outputs, protocol/implementation/input hashes, full file checksum and exact execution receipt. No new website claim until validation passes. No Gmail or outreach.


## Fixed execution environment and limits

Use a disposable Ubuntu24.04 GitHub runner with Python3.12 and standard-library dependencies. Record exact Python/platform/SQLite versions. Require at least6GiBfree initially; read the source through HTTPS with a60secondsockettimeout and an18,000secondtransfer/parserbudget. Check the4GiBSQLitebudget every5,000rawrows and the2GiBfree-space reserve every64MiB. A periodic check can overshoot by the work between checks; any breach stops, with no completed-primary claim. The workflow has a330minuteoveralllimit. No automatic retries. The original CSV is streamed and not stored as a second full disk copy. Preserve derived gzip per-origin evidence and aggregate/transfer receipts. The transient SQLiteworkingstore is not retained in the publicartifact.

The separate verifier recomputes all per-origin provider masses, countryHHIs and primarymean using Decimal50-digit arithmetic. It shares the saved eligible-origin projection; it is not an independent source measurement or a second parser of the original8.2GBfile. Its authored150-country positive and numerically inconsistent negative fixtures both passed before execution.
