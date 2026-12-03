# Dev comparison runs that do not need DINOv3 (Windows / PowerShell), unattended and resumable.
#   powershell -ExecutionPolicy Bypass -File scripts/run_dev_dinov2.ps1 *> outputs/logs/run_dev_dinov2.log
# Needs Ollama serving with OLLAMA_CONTEXT_LENGTH=8192, and Peter's dev states unpacked in outputs/:
#   tar -xJf results/runs/2026-11-17_dev_full_S/states.tar.xz -C outputs
#
# 1. S on all dev (835 images) with the DINOv2 expert (configs/2026-11-29_dev_dinov2.env on top of the frozen config).
# 2. CPU re-aggregations of that run: same variants as scripts/run_test.sh.
# 3. CPU re-aggregations of Peter's DINOv3 dev run with the frozen settings (the reference S / B1 / B2).
# 4. "Qwen alone" on dev (no hint, no crop, no expert vote): reuses Peter's expert pass only as a cache.
# 5. Comparison table, official metric, shareable copies of the runs in results/.
# Not "Stop": Windows PowerShell 5.1 turns any stderr line of a native exe (e.g. a transformers warning) into a
# terminating error. Failures are caught from python's exit code instead (Invoke-Py / Invoke-PyLog).
$ErrorActionPreference = "Continue"
Set-Location (Split-Path $PSScriptRoot -Parent)
$env:PYTHONPATH = "src;scripts"; $env:PYDANTIC_AI_NO_BANNER = "1"; $env:PYTHONIOENCODING = "utf-8"
$PY = ".venv\Scripts\python.exe"
$V2 = "outputs/dev_S_dinov2"; $QA = "outputs/dev_qwen_alone"
$R2 = "outputs/reagg/dev_S_dinov2"; $R3 = "outputs/reagg/dev_full_S_frozen"
$OUT = "results/compare/2026-11-29_dev_dinov2"
New-Item -ItemType Directory -Force outputs/logs, $OUT | Out-Null

function Clear-OneRefEnv { Get-ChildItem env: | Where-Object Name -like "ONEREF_*" | ForEach-Object { Remove-Item "env:$($_.Name)" } }
function Import-EnvFile([string[]]$files) {
    foreach ($f in $files) {
        Get-Content $f | Where-Object { $_ -match '^\s*ONEREF_\w+=' } | ForEach-Object {
            $k, $v = $_ -split '=', 2; Set-Item "env:$($k.Trim())" $v.Trim().Trim("'")
        }
    }
}
function Write-Stamp([string]$msg) { "{0} {1}" -f (Get-Date -Format "yyyy-MM-dd HH:mm:ss"), $msg }
# Windows PowerShell 5.1 strips embedded double quotes when calling a native exe: escape them (JSON variants).
function Invoke-Py { $a = $args | ForEach-Object { "$_" -replace '"', '\"' }; & $PY @a; if ($LASTEXITCODE -ne 0) { throw "python failed ($LASTEXITCODE): $args" } }
# Long pipeline runs: stdout + stderr go to a plain-text log through cmd (no PowerShell error records).
function Invoke-PyLog([string]$log) {
    $cmdline = "`"$PY`" " + (($args | ForEach-Object { "$_" }) -join " ") + " > `"$log`" 2>&1"
    cmd /c $cmdline; if ($LASTEXITCODE -ne 0) { throw "python failed ($LASTEXITCODE), see $log" }
}

# 1. S with DINOv2 on dev.
Write-Stamp "dev S DINOv2: start"
Clear-OneRefEnv; Import-EnvFile @("configs/2026-11-19_frozen.env", "configs/2026-11-29_dev_dinov2.env")
Invoke-PyLog outputs/logs/dev_S_dinov2.log -m inspector.main --split dev --run-name dev_S_dinov2
Write-Stamp "dev S DINOv2: done"

# 2. Re-aggregations of the DINOv2 run (frozen settings in the environment).
Invoke-Py scripts/reaggregate.py $V2 --from-pass 3_reader_b --out "$R2/pre" `
    --variant 'B1_qwen={"aggregate_readers": ["reader_a"], "expert_weight_discrimination": 0}' `
    --variant 'B2_internvl={"aggregate_readers": ["reader_b"], "expert_weight_discrimination": 0}' `
    --variant 'AB_noverif={"judge_mode": "off"}'
Invoke-Py scripts/reaggregate.py $V2 --out "$R2/post" `
    --variant 'S={}' --variant 'S_nojudge={"judge_mode": "off"}' `
    --variant 'S_noexpertvote={"expert_weight_discrimination": 0, "expert_weight_by_source": {}}'

# 3. Peter's DINOv3 dev run, re-aggregated with the frozen settings (expert calibration does not enter the vote
#    here except through the cached expert scores, which are DINOv3's own).
Clear-OneRefEnv; Import-EnvFile @("configs/2026-11-19_frozen.env")
Invoke-Py scripts/reaggregate.py outputs/dev_full_S --from-pass 3_reader_b --out "$R3/pre" `
    --variant 'B1_qwen={"aggregate_readers": ["reader_a"], "expert_weight_discrimination": 0}' `
    --variant 'B2_internvl={"aggregate_readers": ["reader_b"], "expert_weight_discrimination": 0}'
Invoke-Py scripts/reaggregate.py outputs/dev_full_S_judge --out "$R3/post" `
    --variant 'S={}' --variant 'S_nojudge={"judge_mode": "off"}'
Write-Stamp "re-aggregations: done"

# 4. Qwen alone on dev. The expert pass is copied only so the pass list runs; its output never reaches the reader
#    (READER_HINT=none: no hint text, no crop; expert vote weight 0). Copied from the DINOv2 run of this machine,
#    not from Peter's states: those hold his absolute Linux image paths.
Write-Stamp "dev Qwen alone: start"
if (-not (Test-Path "$QA/1_expert")) { New-Item -ItemType Directory -Force $QA | Out-Null; Copy-Item -Recurse "$V2/1_expert" "$QA/" }
Clear-OneRefEnv; Import-EnvFile @("configs/2026-11-17_small_models.env", "configs/2026-11-25_single_model_nohint.env")
Invoke-PyLog outputs/logs/dev_qwen_alone.log -m inspector.main --split dev --steps 'expert,reader_a,aggregator' --run-name dev_qwen_alone
Write-Stamp "dev Qwen alone: done"

# 5. Tables. S_v3 first and S_v2 second, so "S_v3 vs S_v2" is the encoder comparison.
Clear-OneRefEnv; Import-EnvFile @("configs/2026-11-19_frozen.env")
Invoke-Py scripts/compare_runs.py S_v3="$R3/post/S" S_v2="$R2/post/S" `
    qwen_expert_v3="$R3/pre/B1_qwen" qwen_expert_v2="$R2/pre/B1_qwen" qwen_alone="$QA" `
    internvl_expert_v3="$R3/pre/B2_internvl" internvl_expert_v2="$R2/pre/B2_internvl" `
    S_nojudge_v3="$R3/post/S_nojudge" S_nojudge_v2="$R2/post/S_nojudge" `
    AB_noverif_v2="$R2/pre/AB_noverif" S_noexpertvote_v2="$R2/post/S_noexpertvote" --out $OUT
Invoke-Py scripts/official_summary.py S_v3="$R3/post/S" S_v2="$R2/post/S" qwen_alone="$QA" --out "$OUT/official"

# Shareable copies of the runs (states + telemetry, no heatmaps), as for Peter's dev run.
foreach ($run in @("dev_S_dinov2", "dev_qwen_alone")) {
    $dst = "results/runs/2026-11-29_$run"; New-Item -ItemType Directory -Force "$dst/logs" | Out-Null
    tar -cJf "$dst/states.tar.xz" -C outputs --exclude=expert_artifacts $run
    Copy-Item "outputs/logs/$run.log" "$dst/logs/"
}
Write-Stamp "done: $OUT"
