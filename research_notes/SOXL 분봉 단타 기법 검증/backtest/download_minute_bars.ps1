# SOXL 등 1분봉 내려받기 (Windows PowerShell, 설치 필요 없음)
# 사용법: PowerShell 창을 열고 이 파일의 내용을 통째로 붙여넣은 뒤 Enter.
# 바탕화면에 soxl_minute_data.zip 이 생기면 그 파일을 Claude 대화창에 올린다.
# 받는 자료 (Yahoo Finance, 최근 4주): SOXL 1분봉(프리장 포함), SOXS·SOXX·QQQ·NVDA 1분봉, SOXL 일봉 6개월
$ProgressPreference = "SilentlyContinue"
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
$base = if ($env:YF_BASE) { $env:YF_BASE } else { "https://query1.finance.yahoo.com" }
$desk = if ($env:YF_OUT) { $env:YF_OUT } else { [Environment]::GetFolderPath("Desktop") }
$dir = Join-Path $desk "soxl_minute_data"
New-Item -ItemType Directory -Force -Path $dir | Out-Null
$now = [DateTimeOffset]::UtcNow.ToUnixTimeSeconds()
$ok = 0; $bad = 0
foreach ($s in "SOXL","SOXS","SOXX","QQQ","NVDA") {
  foreach ($k in 0..3) {
    $p2 = $now - 604800 * $k
    $p1 = $p2 - 604800
    $pp = if ($s -eq "SOXL") { "true" } else { "false" }
    $u = "$base/v8/finance/chart/${s}?period1=$p1&period2=$p2&interval=1m&includePrePost=$pp"
    try { Invoke-WebRequest -Uri $u -OutFile (Join-Path $dir "${s}_1m_$k.json") -UseBasicParsing; $ok++; Write-Host "$s week $k OK" }
    catch { $bad++; Write-Host "$s week $k FAILED: $($_.Exception.Message)" }
    Start-Sleep -Milliseconds 700
  }
}
try { Invoke-WebRequest -Uri "$base/v8/finance/chart/SOXL?range=6mo&interval=1d" -OutFile (Join-Path $dir "SOXL_1d.json") -UseBasicParsing; Write-Host "SOXL daily OK" }
catch { Write-Host "SOXL daily FAILED: $($_.Exception.Message)" }
if ($ok -eq 0) { Write-Host "NOTHING DOWNLOADED. Copy the messages above and send them to Claude." }
else { Compress-Archive -Path (Join-Path $dir "*") -DestinationPath "$dir.zip" -Force; Write-Host "DONE: $ok ok, $bad failed -> $dir.zip" }
