# 토스증권 Open API에서 최근 약 한 달치 1분봉을 받아 바탕화면에 soxl_toss_data.zip 으로 묶는다.
# 사용법: 아래 "& {" 부터 마지막 "}" 까지를 Windows PowerShell 창에 그대로 붙여넣고 Enter.
#   - 뜨는 입력 창의 "사용자 이름"에 client_id, "암호"에 client_secret 을 넣는다 (화면·파일·zip에 남지 않는다).
#   - 토스증권 WTS 설정 > Open API > 허용 IP 관리에 등록된 PC에서만 동작한다.
#   - 부르는 주소는 토큰 발급(/oauth2/token)과 캔들 조회(/api/v1/candles) 두 가지뿐이다. 계좌·주문은 건드리지 않는다.
#   - 토큰을 새로 받으면 같은 키로 받아 둔 이전 토큰은 무효가 된다 (다른 프로그램은 토큰을 다시 받아야 한다).
& {
$ProgressPreference = "SilentlyContinue"
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
$base = if ($env:TOSS_BASE) { $env:TOSS_BASE } else { "https://openapi.tossinvest.com" }
$desk = if ($env:TOSS_OUT) { $env:TOSS_OUT } else { [Environment]::GetFolderPath("Desktop") }
$days = if ($env:TOSS_DAYS) { [int]$env:TOSS_DAYS } else { 31 }
$dir = Join-Path $desk "soxl_toss_data"
New-Item -ItemType Directory -Force -Path $dir | Out-Null
if ($env:TOSS_CLIENT_ID) { $id = $env:TOSS_CLIENT_ID; $sec = $env:TOSS_CLIENT_SECRET }
else {
  $c = Get-Credential -Message "Toss Open API: User name = client_id, Password = client_secret"
  if (-not $c) { Write-Host "CANCELLED"; return }
  $id = $c.UserName.TrimStart("\").Trim(); $sec = $c.GetNetworkCredential().Password.Trim()
}
$h = @{}
function Get-Why($e) {
  $code = 0; try { $code = [int]$e.Exception.Response.StatusCode } catch {}
  "HTTP $code $($e.Exception.Message) $($e.ErrorDetails.Message)"
}
function Set-Token {
  $t = Invoke-RestMethod -Method Post -Uri "$base/oauth2/token" -Body @{ grant_type = "client_credentials"; client_id = $id; client_secret = $sec }
  $h["Authorization"] = "Bearer " + $t.access_token
}
function Get-Page($sym, $itv, $before) {
  $u = "$base/api/v1/candles?symbol=$sym&interval=$itv&count=200"
  if ($before) { $u += "&before=" + [uri]::EscapeDataString($before) }
  foreach ($n in 1..6) {
    try {
      $r = Invoke-WebRequest -Uri $u -Headers $h -UseBasicParsing
      if ($r.Content -is [byte[]]) { return [Text.Encoding]::UTF8.GetString($r.Content) }
      return [string]$r.Content
    } catch {
      $code = 0; try { $code = [int]$_.Exception.Response.StatusCode } catch {}
      if ($code -eq 401 -and $n -le 2) { Set-Token }
      elseif ($code -eq 429 -or $code -ge 500) { Start-Sleep -Seconds (2 * $n) }
      else { throw }
    }
  }
  throw "too many retries"
}
try { Set-Token } catch {
  Write-Host "TOKEN FAILED: $(Get-Why $_)"
  Write-Host "HTTP 403 = this PC's IP is not in the allowed IP list (Toss WTS > Settings > Open API). HTTP 401 = wrong client_id or client_secret."
  return
}
$cut = [DateTimeOffset]::UtcNow.AddDays(-$days)
$inv = [Globalization.CultureInfo]::InvariantCulture
$ok = 0; $bad = 0
foreach ($s in "SOXL", "SOXS", "SOXX", "QQQ", "NVDA") {
  $f = Join-Path $dir "${s}_1m.jsonl"
  if (Test-Path $f) { Remove-Item $f }
  $before = $null; $pages = 0; $bars = 0; $newest = $null; $oldest = $null
  try {
    while ($pages -lt 400) {
      $raw = (Get-Page $s "1m" $before) -replace "[\r\n]+", " "
      [IO.File]::AppendAllText($f, $raw + "`n")
      $pages++
      $ts = [regex]::Matches($raw, '"timestamp"\s*:\s*"([^"]+)"')
      if ($ts.Count -eq 0) { break }
      $bars += $ts.Count
      if (-not $newest) { $newest = $ts[0].Groups[1].Value }
      $oldest = $ts[$ts.Count - 1].Groups[1].Value
      if ($pages % 25 -eq 0) { Write-Host "  $s ... $pages pages, back to $oldest" }
      $m = [regex]::Match($raw, '"nextBefore"\s*:\s*"([^"]+)"')
      if (-not $m.Success) { break }
      if ($m.Groups[1].Value -eq $before) { break }
      $before = $m.Groups[1].Value
      if ([DateTimeOffset]::Parse($oldest, $inv) -lt $cut) { break }
      Start-Sleep -Milliseconds 120
    }
    if ($bars -gt 0) { $ok++; Write-Host "$s 1m OK: $bars bars, $newest back to $oldest ($pages pages)" }
    else { $bad++; Write-Host "$s 1m EMPTY" }
  } catch { $bad++; Write-Host "$s 1m FAILED after $pages pages: $(Get-Why $_)" }
}
try {
  $raw = (Get-Page "SOXL" "1d" $null) -replace "[\r\n]+", " "
  [IO.File]::WriteAllText((Join-Path $dir "SOXL_1d.jsonl"), $raw + "`n")
  Write-Host "SOXL 1d OK"
} catch { Write-Host "SOXL 1d FAILED: $(Get-Why $_)" }
$sec = $null; $h.Clear()
if ($ok -eq 0) { Write-Host "NOTHING DOWNLOADED. Copy the messages above and send them to Claude." }
else {
  Compress-Archive -Path (Join-Path $dir "*") -DestinationPath "$dir.zip" -Force
  Write-Host "DONE: $ok ok, $bad failed -> $dir.zip"
}
}
