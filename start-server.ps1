$dir = "C:\Users\zekaryast\Music\school-gate"
Set-Location $dir

$pythonExe = if (Test-Path "$dir\.venv\Scripts\python.exe") { "$dir\.venv\Scripts\python.exe" } else { (Get-Command python).Source }
$caddyExe  = (Get-Command caddy).Source

if (-not (Get-NetTCPConnection -LocalPort 8000 -State Listen -ErrorAction SilentlyContinue)) {
  Start-Process -FilePath $pythonExe `
    -ArgumentList "-m waitress --listen=127.0.0.1:8000 app:app" `
    -WorkingDirectory $dir `
    -RedirectStandardOutput "$dir\waitress.out.log" `
    -RedirectStandardError "$dir\waitress.err.log" `
    -WindowStyle Hidden
}

if (-not (Get-NetTCPConnection -LocalPort 8443 -State Listen -ErrorAction SilentlyContinue)) {
  Start-Process -FilePath $caddyExe `
    -ArgumentList "run --config `"$dir\Caddyfile`"" `
    -WorkingDirectory $dir `
    -RedirectStandardOutput "$dir\caddy.out.log" `
    -RedirectStandardError "$dir\caddy.err.log" `
    -WindowStyle Hidden
}
