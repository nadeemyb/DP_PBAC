# Publication checklist

Complete these author-owned items before making the repository public or citing it in the paper.

## Required metadata

- [ ] Replace the repository name and description with the final paper title or artifact title.
- [ ] Add all authors, affiliations, and ORCID identifiers to `CITATION.cff` after the author order is final.
- [ ] Add the paper DOI, venue, year, and preferred citation after acceptance/publication.
- [ ] Choose and add a `LICENSE` file for code and state a separate license for datasets/results if needed.
- [ ] Confirm that every co-author and data owner permits public release.

## Data and privacy

- [ ] Resolve the missing source citation and transformation history for `data/diabetes.csv` documented in `data/README.md`.
- [ ] Document how the consent-policy dataset was generated.
- [ ] Confirm that all included records are public, synthetic, or properly de-identified and releasable.
- [ ] Do not publish any `results/**/keys/` directory or real credentials.
- [ ] Confirm that local usernames, absolute paths, email addresses, tokens, and unintended personal information are absent.

## Reproducibility

- [ ] Run `scripts/verify_package.ps1` or `scripts/verify_package.sh` from a clean clone.
- [ ] Run the Python unit tests and the live functional/smoke sequence on the documented environment.
- [ ] Confirm that the 27 full-run directories and 81 stage summaries match the manuscript tables.
- [ ] Regenerate every published table and figure from the committed or archived machine-readable results.
- [ ] State the exact OS, CPU, RAM, Docker, Besu, Solidity, and Python versions used for the reported experiments.
- [ ] Create an immutable release tag matching the paper version.
- [ ] Record the Git commit hash and release/archive checksum in the paper.

## Raw evidence and citation

- [ ] Deposit the transaction-level and CPU evidence needed for the paper in a stable archive without local encryption keys.
- [ ] Add the archive DOI/URL and SHA-256 checksum to `results/README.md`.
- [ ] Enable a DOI integration for the tagged GitHub release if desired.
- [ ] Add a brief citation section to `README.md` using the finalized bibliographic metadata.

## Suggested GitHub description

> Reproducibility artifact for consent-aware PBAC and request-bound differential privacy on Hyperledger Besu, including Solidity contracts, an off-chain DP engine, experiment automation, and compact results for Clique, IBFT2, and QBFT.
