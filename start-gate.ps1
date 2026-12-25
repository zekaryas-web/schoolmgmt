$dir = "C:\Users\zekaryast\Music\school-gate"
Set-Location $dir

if (-not (Get-NetTCPConnection -LocalPort 8000 -State Listen -ErrorAction SilentlyContinue)) {
  Start-Process -FilePath "python" `
    -ArgumentList "-m waitress --listen=127.0.0.1:8000 app:app" `
    -WorkingDirectory $dir `
    -RedirectStandardOutput ".\waitress.out.log" `
    -RedirectStandardError ".\waitress.err.log" `
    -WindowStyle Minimized
}

if (-not (Get-NetTCPConnection -LocalPort 8443 -State Listen -ErrorAction SilentlyContinue)) {
  Start-Process -FilePath "caddy" `
    -ArgumentList "run --config .\Caddyfile" `
    -WorkingDirectory $dir `
    -RedirectStandardOutput ".\caddy.out.log" `
    -RedirectStandardError ".\caddy.err.log" `
    -WindowStyle Minimized
}

Start-Sleep -Seconds 2
Get-NetTCPConnection -LocalPort 8443, 8000 -State Listen -ErrorAction SilentlyContinue |
  Select-Object LocalAddress, LocalPort, State, OwningProcess
curl.exe -I --ssl-no-revoke https://10.39.30.210:8443
