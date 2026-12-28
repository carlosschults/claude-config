$skillsDir = $PSScriptRoot

Get-ChildItem -Path $skillsDir -Directory | ForEach-Object {
    $zipPath = Join-Path $skillsDir "$($_.Name).zip"
    Compress-Archive -Path $_.FullName -DestinationPath $zipPath -Force
    Write-Host "Zipped: $($_.Name).zip"
}
