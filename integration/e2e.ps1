param([int]$PythonPort = 0, [int]$JavaPort = 0, [int]$ReadinessTimeoutSeconds = 45, [string]$LogDirectory = '')
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$python = Join-Path $root '.venv\Scripts\python.exe'
$model = Join-Path $root 'models\final\primary_tfidf_logreg_frozen_baseline.joblib'
$owned = [System.Collections.Generic.List[System.Diagnostics.Process]]::new()
$logRoot = if ($LogDirectory) { $LogDirectory } else { Join-Path $root 'integration\e2e-logs' }
New-Item -ItemType Directory -Force -Path $logRoot | Out-Null
$runId = Get-Date -Format 'yyyyMMdd-HHmmss-fff'
$pythonStdout = Join-Path $logRoot "$runId.python.stdout.log"; $pythonStderr = Join-Path $logRoot "$runId.python.stderr.log"
$javaStdout = Join-Path $logRoot "$runId.java.stdout.log"; $javaStderr = Join-Path $logRoot "$runId.java.stderr.log"
function Get-FreePort { $l=[Net.Sockets.TcpListener]::new([Net.IPAddress]::Loopback,0); try {$l.Start();return $l.LocalEndpoint.Port} finally {$l.Stop()} }
function Wait-Ready([string]$Name,[string]$Url,[int]$TimeoutSeconds) { $d=(Get-Date).AddSeconds($TimeoutSeconds); do { foreach ($p in $owned) { if ($p.HasExited) { throw "$Name cannot become ready because owned process $($p.Id) exited. Logs: $pythonStdout, $pythonStderr, $javaStdout, $javaStderr" } }; try { Invoke-RestMethod $Url -TimeoutSec 2 | Out-Null; return } catch { Start-Sleep -Milliseconds 250 } } while ((Get-Date) -lt $d); throw "$Name did not become ready at $Url within $TimeoutSeconds seconds. Logs: $pythonStdout, $pythonStderr, $javaStdout, $javaStderr" }
function Stop-Owned {
  $ids = [System.Collections.Generic.HashSet[int]]::new()
  foreach ($p in $owned) { [void]$ids.Add($p.Id) }
  do {
    $added = $false
    foreach ($child in @(Get-CimInstance Win32_Process -ErrorAction SilentlyContinue)) {
      if ($ids.Contains([int]$child.ParentProcessId) -and $ids.Add([int]$child.ProcessId)) { $added = $true }
    }
  } while ($added)
  foreach ($id in @($ids | Sort-Object -Descending)) { try { & taskkill.exe /PID $id /T /F 2>$null | Out-Null } catch {} }
}
try {
  if ($PythonPort -eq 0) { $PythonPort=Get-FreePort }; if ($JavaPort -eq 0) { $JavaPort=Get-FreePort }
  if ($PythonPort -eq $JavaPort) { throw 'Python and Java ports must be distinct.' }
  $oldModel = $env:MODEL_PATH; $oldPort = $env:PORT
  $env:MODEL_PATH = $model; $env:PORT = "$PythonPort"
  $pythonProc = Start-Process -FilePath $python -ArgumentList 'integration/python-inference/app.py' -WorkingDirectory $root -PassThru -RedirectStandardOutput $pythonStdout -RedirectStandardError $pythonStderr -WindowStyle Hidden
  $owned.Add($pythonProc)
  if ($null -eq $oldModel) { Remove-Item Env:MODEL_PATH -ErrorAction SilentlyContinue } else { $env:MODEL_PATH = $oldModel }
  if ($null -eq $oldPort) { Remove-Item Env:PORT -ErrorAction SilentlyContinue } else { $env:PORT = $oldPort }
  $oldInferenceUrl = $env:ML_INFERENCE_BASE_URL
  $oldServerPort = $env:SERVER_PORT
  $env:ML_INFERENCE_BASE_URL = "http://127.0.0.1:$PythonPort"
  $env:SERVER_PORT = "$JavaPort"
  $javaArgs = "/c mvn.cmd spring-boot:run -Dspring-boot.run.jvmArguments=-Dml.inference.base-url=http://127.0.0.1:$PythonPort -Dspring-boot.run.arguments=--server.port=$JavaPort"
  $javaProc = Start-Process -FilePath 'cmd.exe' -ArgumentList $javaArgs -WorkingDirectory (Join-Path $root 'integration/spring-boot-adapter') -PassThru -RedirectStandardOutput $javaStdout -RedirectStandardError $javaStderr -WindowStyle Hidden
  $owned.Add($javaProc)
  Wait-Ready 'Python inference service' "http://127.0.0.1:$PythonPort/ready" $ReadinessTimeoutSeconds
  Wait-Ready 'Spring adapter' "http://127.0.0.1:$JavaPort/v1/predictions/health" $ReadinessTimeoutSeconds
  $body = @{ candidateText='Synthetic Java Spring testing'; jobText='Synthetic backend engineer' } | ConvertTo-Json
  try { $result = Invoke-RestMethod "http://127.0.0.1:$JavaPort/v1/predictions" -Method Post -ContentType 'application/json' -Body $body }
  catch {
    $detail = $_.ErrorDetails.Message
    if ([string]::IsNullOrWhiteSpace($detail)) { $detail = $_.Exception.Message }
    if ([string]::IsNullOrWhiteSpace($detail)) { $detail = 'no error detail was returned' }
    throw "prediction failed: $detail. Logs: $javaStdout, $javaStderr, $pythonStdout, $pythonStderr"
  }
  if ($result.label -notin @('high','medium','low')) { throw 'unexpected label' }
  $probabilityNames = @($result.probabilities.PSObject.Properties.Name)
  if ($probabilityNames.Count -ne 3 -or -not $result.experimental -or $result.validatedForHiring -or -not $result.humanReviewRequired) { throw 'response contract mismatch' }
  try { Invoke-RestMethod "http://127.0.0.1:$JavaPort/v1/predictions" -Method Post -ContentType 'application/json' -Body '{"candidateText":"","jobText":"x"}' | Out-Null; throw 'invalid input was accepted' } catch { if ($_.Exception.Response.StatusCode.value__ -ne 400) { throw } }
  Write-Output "E2E PASS: Java -> Python; ports $JavaPort/$PythonPort; logs $javaStdout"
} finally {
  if ($null -eq $oldInferenceUrl) { Remove-Item Env:ML_INFERENCE_BASE_URL -ErrorAction SilentlyContinue } else { $env:ML_INFERENCE_BASE_URL = $oldInferenceUrl }
  if ($null -eq $oldServerPort) { Remove-Item Env:SERVER_PORT -ErrorAction SilentlyContinue } else { $env:SERVER_PORT = $oldServerPort }
  Stop-Owned
}
