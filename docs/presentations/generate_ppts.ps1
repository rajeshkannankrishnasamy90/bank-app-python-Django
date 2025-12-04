# PowerShell helper to convert Markdown slides to PPTX using Pandoc
# Requires pandoc installed and available on PATH

$mdFiles = Get-ChildItem -Path . -Filter *.md
foreach ($f in $mdFiles) {
    $out = "$($f.BaseName).pptx"
    Write-Host "Converting $($f.Name) -> $out"
    pandoc.exe --from markdown --to pptx --standalone -o $out $f.FullName
}

Write-Host "Done. Converted $($mdFiles.Count) files."