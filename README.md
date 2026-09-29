# DP_PBAC
# Consent-Aware PBAC and Differential Privacy on Hyperledger Besu

Research artifact for an end-to-end healthcare data-sharing workflow combining dynamic consent, blockchain-based Policy-Based Access Control (PBAC), and a trusted off-chain Differential Privacy (DP) engine.

## Architecture and trust boundary

The implemented workflow is:

```text
consent + healthcare record
  -> on-chain PBAC authorization
  -> request-bound epsilon derived on-chain
  -> bounded aggregate query and DP perturbation off-chain
  -> privacy-safe IPFS payload
  -> on-chain release commitment, budget deduction, and read-back
```

The Solidity contract controls requester authorization, consent state, epsilon derivation, cumulative per-patient epsilon-budget enforcement, duplicate-release prevention, and release auditing. Python performs Laplace, Gaussian, and Exponential sampling because the statistical DP mechanism is not executed on-chain. The contract commits and validates release metadata, but it does not provide a cryptographic proof that the off-chain noise was sampled correctly.

## Repository contents

- `contracts/` -- canonical Solidity contracts.
- `benchmark/` -- experiment runner, DP engine, comparators, and tests.
- `network/` -- four-validator Besu Clique, IBFT2, and QBFT definitions.
- `scripts/` -- compile, deploy, reset, smoke-test, functional-test, and campaign helpers.
- `data/` -- experiment datasets and their current provenance notes.
- `docs/` -- implemented equations, runbook, provenance, parameters, and validation protocols.
- `abi/` and `artifacts/` -- contract interfaces and compiled artifacts.
- `results/` -- compact paper-result evidence and derived comparison outputs.
- `EXPERIMENT_MATRIX.csv` -- planned experimental matrix.

## Requirements

- Windows 10/11 with PowerShell 7, or Linux/macOS with Bash
- Docker Desktop or Docker Engine with Compose
- Python 3.10 or newer
- Enough resources for four Besu validators, IPFS, and the benchmark client

The experiments pin Hyperledger Besu 25.10.0 and Solidity 0.8.19 through their container images. Python dependencies are listed in `requirements.txt`.

## Quick verification

Create a virtual environment and install the Python dependencies:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
.\scripts\verify_package.ps1
```

Linux/macOS equivalents:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
./scripts/verify_package.sh
```

For a live end-to-end validation, run compilation, functional tests, and the staged smoke suite before any large campaign:

```powershell
.\scripts\compile_contract.ps1
.\scripts\run_functional_tests.ps1 -Consensus QBFT
.\scripts\run_smoke_suite.ps1 -Mechanism Laplace
```

Run the repeated matched consensus campaign only after every smoke gate passes:

```powershell
.\scripts\run_consensus_set.ps1 `
  -N 1000 `
  -Workers 128 `
  -Mechanism Laplace `
  -Repetitions 3 `
  -CampaignId reproduction_n1000
```

See `docs/03_RUNBOOK.md` and `RUN_ON_HIGH_RESOURCE_WINDOWS_PC.md` before running the full matrix.

## Published result evidence

The Git-friendly result subset contains:

- 27 full configurations: 3 consensus protocols x 3 DP mechanisms x 3 repetitions;
- three consent stages (`E1`, `E2`, and `E3`) per configuration, for 81 stage summaries;
- per-stage `summary.json` files and run manifests;
- aggregate comparison CSV files, plots, and plot-generation code;
- dynamic functional-test evidence; and
- the earlier matched Laplace consensus comparison retained for traceability.

This compact subset is sufficient to inspect the reported aggregate metrics and configuration fingerprints. It intentionally excludes bulky transaction journals, checkpoint rows, CPU time series, local-only DP audit records, failed/recovery runs, and approximately 80,000 per-record encryption keys. See `results/README.md` for the evidence policy and recommended raw-data archive layout.

## Reproducibility controls

Matched consensus experiments use four validators, chain ID 1337, a 2-second block period, a 30-million block gas limit, identical input data, contract bytecode, DP query, seeds, worker settings, and fresh chain/IPFS state for every independent repetition. Comparators reject incompatible fingerprints. The exact workflow and metric provenance are documented in `docs/01_WORKFLOW_AND_EQUATIONS.md` and `docs/02_RESULTS_PROVENANCE.md`.

## Important limitations

- The DP engine is trusted and off-chain; on-chain commitments do not prove correct random sampling.
- The benchmark uses deterministic 25-record cohorts for controlled comparison, not a production cohort-authorization design.
- Embedded Besu validator/account keys are development-only keys for an isolated private network. Never fund or reuse them on a public network.
- The authoritative bibliographic source and transformation history of `data/diabetes.csv` must be completed before archival publication; see `data/README.md`.

## Citation, license, and archival release

Before making the repository public, replace the citation placeholder in `PUBLICATION_CHECKLIST.md` with the final paper metadata and choose a software/data license that you are authorized to grant. No license is included in this prepared package because repository ownership and third-party dataset rights must be confirmed by the authors.

For long-term paper reproducibility, create an immutable tagged release and archive that release plus the excluded raw evidence in a DOI-granting repository. Record the release tag, commit hash, DOI, dataset citation, and SHA-256 archive checksum in the paper and repository.
