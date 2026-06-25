$proc = New-Object System.Diagnostics.Process
$proc.StartInfo.FileName = "C:\Users\Hackbiao\.trae-cn\mcp-tools\04-Tscan\TscanPlus_Win_Amd64.exe"
$proc.StartInfo.Arguments = "mcp stdio"
$proc.StartInfo.UseShellExecute = $false
$proc.StartInfo.RedirectStandardInput = $true
$proc.StartInfo.RedirectStandardOutput = $true
$proc.StartInfo.RedirectStandardError = $true
$proc.StartInfo.CreateNoWindow = $true

$output = [System.Collections.Concurrent.ConcurrentBag[string]]::new()
$errorOutput = [System.Collections.Concurrent.ConcurrentBag[string]]::new()

$global:output = $output
$global:errorOutput = $errorOutput

$oevent = Register-ObjectEvent -InputObject $proc -EventName 'OutputDataReceived' -Action {
    $data = $Event.SourceEventArgs.Data
    if ($data) { 
        Write-Host "OUT: $data"
        ($global:output).Add($data) 
    }
}
$eevent = Register-ObjectEvent -InputObject $proc -EventName 'ErrorDataReceived' -Action {
    $data = $Event.SourceEventArgs.Data
    if ($data) {
        Write-Host "ERR: $data"
        ($global:errorOutput).Add($data)
    }
}

$proc.Start() | Out-Null
Write-Host "Process started with PID: $($proc.Id)"
$proc.BeginOutputReadLine()
$proc.BeginErrorReadLine()

$init = '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"test","version":"1.0"}}}'
Write-Host "Sending init: $init"
$proc.StandardInput.WriteLine($init)
$proc.StandardInput.Flush()
Write-Host "Sent. Waiting 20s..."

for ($i = 1; $i -le 20; $i++) {
    Start-Sleep -Seconds 1
    if ($i % 5 -eq 0) { Write-Host "Waited ${i}s, got $($output.Count) output lines so far" }
    if ($proc.HasExited) { Write-Host "Process exited at ${i}s with code $($proc.ExitCode)"; break }
}

Write-Host "=== Total output lines: $($output.Count) ==="
if ($output.Count -gt 0) { $output.ToArray() -join "`n" }

Write-Host "=== Total error lines: $($errorOutput.Count) ==="
if ($errorOutput.Count -gt 0) { $errorOutput.ToArray() -join "`n" }

Unregister-Event -SourceIdentifier $oevent.Name -ErrorAction SilentlyContinue
Unregister-Event -SourceIdentifier $eevent.Name -ErrorAction SilentlyContinue

if (-not $proc.HasExited) { 
    Write-Host "Killing process..."
    $proc.Kill() 
}
$proc.Dispose()
