# The single test run (Windows / PowerShell port of scripts/run_test.sh), unattended and resumable.
#   powershell -ExecutionPolicy Bypass -File scripts/run_test.ps1 *> outputs/logs/run_test.log
# Needs Ollama serving with OLLAMA_CONTEXT_LENGTH=8192 and the DINOv3 license accepted on Hugging Face.
# Every pass caches per image: re-running the script after a crash continues where it stopped.
#
# 0. Loads DINOv3 once: the script stops here instead of letting the expert fall back to DINOv2 silently.
# 1. S on the 2,000-image stratified test sample (configs/2026-11-19_frozen.env, never edited after this).
# 2. CPU re-aggregations of the test cache: B1, B2, AB vote without verifier, S without judge / expert vote.
# 3. B3 on the same images: reader A sampled k = 3 times (reuses S's expert pass).
# 4. "Qwen alone" (no hint, no crop, no expert vote; docs/reports/2026-11-25_test_protocol_change.md).
# 5. Comparison table (McNemar + bootstrap), official metric, error-analysis sheet, figures, shareable states.
# Differences from run_test.sh: no wait for dev B3 (already done), step 4 added, step 0 guard added.
$ErrorActionPreference = "Continue"
Set-Location (Split-Path $PSScriptRoot -Parent)
$env:PYTHONPATH = "src;scripts"; $env:PYDANTIC_AI_NO_BANNER = "1"; $env:PYTHONIOENCODING = "utf-8"
$PY = ".venv\Scripts\python.exe"
$N = 2000
$S = "outputs/test_S"; $B3 = "outputs/test_B3_k3"; $QA = "outputs/test_qwen_alone"
$R = "outputs/reagg/test_S"
$OUT = "results/test/frozen_2026-11-19"
$DINOV3 = "facebook/dinov3-vitb16-pretrain-lvd1689m"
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
function Invoke-Py { $a = $args | ForEach-Object { "$_" -replace '"', '\"' }; & $PY @a; if ($LASTEXITCODE -ne 0) { throw "python failed ($LASTEXITCODE): $args" } }
function Invoke-PyLog([string]$log) {
    $cmdline = "`"$PY`" " + (($args | ForEach-Object { "$_" }) -join " ") + " > `"$log`" 2>&1"
    cmd /c $cmdline; if ($LASTEXITCODE -ne 0) { throw "python failed ($LASTEXITCODE), see $log" }
}
# The frozen config leaves the expert at its default (DINOv3). The fallback is pointed at DINOv3 too, so a load
# failure stops the run instead of switching encoder; it changes nothing when DINOv3 loads.
function Set-ExpertGuard { $env:ONEREF_EXPERT_MODEL = $DINOV3; $env:ONEREF_EXPERT_FALLBACK_MODEL = $DINOV3 }

# 0. DINOv3 must load.
Write-Stamp "DINOv3 check"
Invoke-Py -c "from transformers import AutoModel; m = AutoModel.from_pretrained('$DINOV3'); print('DINOv3 OK', type(m).__name__)"

# 1. S, frozen config, once.
Write-Stamp "test S: start"
Clear-OneRefEnv; Import-EnvFile @("configs/2026-11-19_frozen.env"); Set-ExpertGuard
Invoke-PyLog outputs/logs/test_S.log -m inspector.main --split test --sample $N --frozen-config --run-name test_S
Write-Stamp "test S: done"

# 2. Baselines and ablations from the cache (CPU).
Invoke-Py scripts/reaggregate.py $S --from-pass 3_reader_b --out "$R/pre" `
    --variant 'B1_qwen={"aggregate_readers": ["reader_a"], "expert_weight_discrimination": 0}' `
    --variant 'B2_internvl={"aggregate_readers": ["reader_b"], "expert_weight_discrimination": 0}' `
    --variant 'AB_noverif={"judge_mode": "off"}'
Invoke-Py scripts/reaggregate.py $S --out "$R/post" `
    --variant 'S={}' --variant 'S_nojudge={"judge_mode": "off"}' `
    --variant 'S_noexpertvote={"expert_weight_discrimination": 0, "expert_weight_by_source": {}}'
Write-Stamp "re-aggregations: done"

# 3. B3, same test images, S's expert pass reused.
Write-Stamp "test B3: start"
if (-not (Test-Path "$B3/1_expert")) { New-Item -ItemType Directory -Force $B3 | Out-Null; Copy-Item -Recurse "$S/1_expert" "$B3/" }
Clear-OneRefEnv; Import-EnvFile @("configs/2026-11-17_small_models.env", "configs/2026-11-18_dev_B3_k3.env"); Set-ExpertGuard
Invoke-PyLog outputs/logs/test_B3_k3.log -m inspector.main --split test --sample $N --frozen-config --steps 'expert,reader_a,aggregator' --run-name test_B3_k3
Write-Stamp "test B3: done"

# 4. Qwen alone, same test images (the expert pass is only a cache: no hint, no crop, vote weight 0).
Write-Stamp "test Qwen alone: start"
if (-not (Test-Path "$QA/1_expert")) { New-Item -ItemType Directory -Force $QA | Out-Null; Copy-Item -Recurse "$S/1_expert" "$QA/" }
Clear-OneRefEnv; Import-EnvFile @("configs/2026-11-17_small_models.env", "configs/2026-11-25_single_model_nohint.env"); Set-ExpertGuard
Invoke-PyLog outputs/logs/test_qwen_alone.log -m inspector.main --split test --sample $N --frozen-config --steps 'expert,reader_a,aggregator' --run-name test_qwen_alone
Write-Stamp "test Qwen alone: done"

# 5. Final table: S first, so every McNemar row "S vs X" is the success test.
Clear-OneRefEnv; Import-EnvFile @("configs/2026-11-19_frozen.env")
Invoke-Py scripts/compare_runs.py S="$R/post/S" B1_qwen="$R/pre/B1_qwen" B3_k3="$B3" qwen_alone="$QA" `
    B2_internvl="$R/pre/B2_internvl" AB_noverif="$R/pre/AB_noverif" S_nojudge="$R/post/S_nojudge" `
    S_noexpertvote="$R/post/S_noexpertvote" --out $OUT
Invoke-Py scripts/official_summary.py S="$R/post/S" B1_qwen="$R/pre/B1_qwen" B3_k3="$B3" qwen_alone="$QA" `
    B2_internvl="$R/pre/B2_internvl" --out "$OUT/official"
Invoke-Py scripts/error_analysis.py $S --final-dir "$R/post/S/7_aggregator" --out results/error_analysis/test_S
try {
    Invoke-Py scripts/make_figures.py --dev results/compare/2026-11-19_dev_frozen/summary.json --test "$OUT/summary.json" `
        --errors results/error_analysis/test_S/traces.json --out results/figures/test
} catch { Write-Stamp "figures skipped: $_" }

# Shareable copies of the runs (states + telemetry, no heatmaps).
foreach ($run in @("test_S", "test_B3_k3", "test_qwen_alone")) {
    $dst = "results/runs/2026-11-29_$run"; New-Item -ItemType Directory -Force "$dst/logs" | Out-Null
    tar -cJf "$dst/states.tar.xz" -C outputs --exclude=expert_artifacts $run
    Copy-Item "outputs/logs/$run.log" "$dst/logs/"
}
Write-Stamp "done: $OUT"
