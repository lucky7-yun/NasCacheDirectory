Stop-Process -Name python -Force -ErrorAction SilentlyContinue
Start-Sleep -Seconds 1
Set-Location 'd:\NasCacheDirectory\backend'
$py = 'D:\NasCacheDirectory\.venv\Scripts\python.exe'
if (Test-Path $py) {
    Start-Process -FilePath $py -ArgumentList '-m','uvicorn','app.main:app','--host','127.0.0.1','--port','8080' -NoNewWindow -PassThru
} else {
    Write-Host "venv python not found at $py, attempting system python"
    Start-Process -FilePath 'python' -ArgumentList '-m','uvicorn','app.main:app','--host','127.0.0.1','--port','8080' -NoNewWindow -PassThru
}
