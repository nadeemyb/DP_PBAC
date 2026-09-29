# Run on a higher-resource Windows computer

## Requirements

- Windows 10/11 with PowerShell
- Docker Desktop using the WSL 2 backend
- Ubuntu enabled in Docker Desktop's WSL integration
- Python 3.11 or 3.12
- At least 16 GB RAM recommended; allocate at least 8 GB and 8 logical CPUs to Docker when available
- Sufficient free disk space for Docker images, blockchain volumes, IPFS data, and results

Keep the extracted package on a local drive. Avoid OneDrive/network folders during measurements.

## Initial setup

Open Windows PowerShell in the extracted package folder:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass

python --version
docker version
docker compose version
wsl -l -v
docker info --format '{{.NCPU}} Docker CPUs; {{.MemTotal}} bytes Docker memory'

python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

.\scripts\verify_package.ps1
.\scripts\compile_contract.ps1
.\scripts\run_functional_tests.ps1 -Consensus QBFT
```

Stop and correct the environment if any command fails. Never delete `results/` while diagnosing a failure.

## New-computer smoke validation

Run the complete staged smoke suite:

```powershell
$env:CPU_SAMPLE_INTERVAL_SECONDS = '2'
.\scripts\run_smoke_suite.ps1 -Mechanism Laplace -CampaignId high_resource_smoke_01
```

This runs N=5 QBFT with one worker, N=20 QBFT with four workers, and N=50 with eight workers on Clique, IBFT2, and QBFT. Review every generated `summary.json` and `cpu_usage.csv`. Proceed only when all validators pass, transaction failures and CPU sampling errors are zero, and each container has repeated CPU readings.

## Full N=1000 matched-consensus campaign

After the smoke suite passes:

```powershell
$env:CPU_SAMPLE_INTERVAL_SECONDS = '2'
.\scripts\run_consensus_set.ps1 -N 1000 -Workers 128 -Mechanism Laplace -Repetitions 3 -CampaignId full_n1000_cpu_01
```

The campaign performs nine fresh runs: three repetitions each for Clique, IBFT2, and QBFT. All outputs remain under `results/`. Completed runs are checkpointed; rerunning the identical command skips completed runs and restarts only an interrupted independent run.

Do not run another campaign concurrently. Keep Docker's CPU/memory allocation, power mode, background workload, N, worker count, DP mechanism, and sampling interval unchanged across all consensus runs.

## After completion

Preserve the complete `results/` directory. The main comparison outputs are written under `results/comparisons/`; per-run evidence remains in each campaign run folder. Record the computer model, CPU, RAM, Docker CPU/memory allocation, Windows version, Docker version, and Besu version with the archived results.
