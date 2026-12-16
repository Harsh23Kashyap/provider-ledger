# Provider Ledger

A prospective accounting audit inspired by Habib, Ruth, Akiwate and Durumeric’s *Formalizing Dependence of Web Infrastructure*, SIGCOMM2025.

This repository preserves the protocol and implementation before the first full-source run. No measured result, successful replication or hosted application is claimed yet.

The question is how concentration summaries change when counting released CSV observations, distinct origin/provider relationships or equal mass per origin. The three policies use different observational units. None is labelled ground truth, and fractional allocation does not establish traffic probabilities or failover behavior.

The primary comparison uses unadjusted HHI. An authored one-origin/two-provider example rejected the initial draft’s direct fractional use of the paper’s finite-count correction before any full-data aggregation. The superseded draft is retained in `design-history/`.

## Source and cohort

- Paper: https://doi.org/10.1145/3718958.3750492
- Data: https://doi.org/10.5281/zenodo.15733582, Rumaisa Habib, CC-BY-4.0.
- Full hosting CSV required: 8,211,180,688 bytes, MD5 `6f92b7f9f4d9f47b51a10fff3ec40ad1`.
- Fixed target inventory: the paper’s 150 countries.
- Cohort: positive released rank magnitude at most 10,000. This bucket-based cohort is not asserted to be the paper’s exact top 10,000 sites.

The source describes historical last-leg content providers, not necessarily origin hosts. Raw paper PDFs and header-sample domains are not redistributed. No live website probing is performed.

## Gates

`FREEZE.json` binds the protocol, runner, schema, country inventory and authored checks. The workflow rechecks those bytes before one full HTTPS transfer. It requires the complete byte count and checksum before aggregation, enforces disk/time limits, retains first failures and has no automatic retry or prefix fallback.

The separate verifier uses Decimal arithmetic on saved per-origin projections. It is independent aggregation of the same projected cohort, not a second source measurement or independently implemented ingestion. The full SQLite working store is transient; the artifact retains derived per-origin evidence, aggregates, transfer receipts and terminal/failure records.

Independent work by Harsh Kashyap. No affiliation, endorsement or recruiting availability is implied. No outreach is sent by this project.
