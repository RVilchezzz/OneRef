# Final step of the test without "Qwen alone" (deadline of Nov 30: the run is stopped after B3).
#   powershell -ExecutionPolicy Bypass -File scripts/finalize_test.ps1 *> outputs/logs/finalize_test.log
# Stops scripts/run_test.ps1 (and its Qwen-alone pass, if started), unloads the Ollama models to free RAM,
# then writes step 5 of run_test.ps1 for S, its re-aggregations and B3 only.
# "Qwen alone" stays measured on dev (63.1, results/compare/2026-11-29_dev_dinov2) and on the 200-image test
# (64.5, results/test/test200_2026-11-25), not on this 2,000-image sample.
$ErrorActionPreference = "Continue"
Set-Location (Split-Path $PSScriptRoot -Parent)
$env:PYTHONPATH = "src;scripts"; $env:PYDANTIC_AI_NO_BANNER = "1"; $env:PYTHONIOENCODING = "utf-8"
$PY = ".venv\Scripts\python.exe"
$S = "outputs/test_S"; $B3 = "outputs/test_B3_k3"; $R = "outputs/reagg/test_S"
$OUT = "results/test/frozen_2026-11-19"
New-Item -ItemType Directory -Force $OUT | Out-Null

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

if ((Get-ChildItem "$B3/7_aggregator" -Filter *.json -ErrorAction SilentlyContinue).Count -lt 2000) { throw "B3 is not complete" }

# Stop run_test.ps1 and the Qwen-alone pass.
Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'run_test\.ps1|run-name test_qwen_alone' } |
    ForEach-Object { Write-Stamp "stopping $($_.ProcessId): $($_.Name)"; Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }
foreach ($m in @("qwen3-vl:4b-instruct", "hf.co/bartowski/OpenGVLab_InternVL3_5-4B-GGUF:Q4_K_M", "gemma4:e2b")) { ollama stop $m 2>$null }
Write-Stamp "finalize: start"

Clear-OneRefEnv; Import-EnvFile @("configs/2026-11-19_frozen.env")
Invoke-Py scripts/compare_runs.py S="$R/post/S" B1_qwen="$R/pre/B1_qwen" B3_k3="$B3" `
    B2_internvl="$R/pre/B2_internvl" AB_noverif="$R/pre/AB_noverif" S_nojudge="$R/post/S_nojudge" `
    S_noexpertvote="$R/post/S_noexpertvote" --out $OUT
Invoke-Py scripts/official_summary.py S="$R/post/S" B1_qwen="$R/pre/B1_qwen" B3_k3="$B3" `
    B2_internvl="$R/pre/B2_internvl" --out "$OUT/official"
Invoke-Py scripts/error_analysis.py $S --final-dir "$R/post/S/7_aggregator" --out results/error_analysis/test_S
try {
    Invoke-Py scripts/make_figures.py --dev results/compare/2026-11-19_dev_frozen/summary.json --test "$OUT/summary.json" `
        --errors results/error_analysis/test_S/traces.json --out results/figures/test
} catch { Write-Stamp "figures skipped: $_" }

foreach ($run in @("test_S", "test_B3_k3")) {
    $dst = "results/runs/2026-11-29_$run"; New-Item -ItemType Directory -Force "$dst/logs" | Out-Null
    tar -cJf "$dst/states.tar.xz" -C outputs --exclude=expert_artifacts $run
    Copy-Item "outputs/logs/$run.log" "$dst/logs/"
}
Write-Stamp "finalize: done $OUT"
