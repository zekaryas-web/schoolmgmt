$ports = 8000, 8443
$pids = Get-NetTCPConnection -LocalPort $ports -State Listen -ErrorAction SilentlyContinue |
  Select-Object -ExpandProperty OwningProcess -Unique

if ($pids) {
  Stop-Process -Id $pids -Force
  Write-Host "Stopped PIDs: $($pids -join ', ')"
} else {
  Write-Host "Nothing listening on 8000 or 8443."
}
