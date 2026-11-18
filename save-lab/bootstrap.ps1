param([string[]]$LaunchArgs = @('--gui'))
$ErrorActionPreference = 'Stop'

# Only Node must be located before launch.cjs can resolve the remaining settings.
function Read-NodePath($File, $Keys) {
    if (!$File -or !(Test-Path -LiteralPath $File)) { return }
    $entries = @{}
    foreach ($line in [IO.File]::ReadLines($File)) {
        $pair = $line.Split([char[]]'=', 2)
        $key = $pair[0].Trim()
        if ($pair.Count -ne 2 -or $key -cnotin $Keys) { continue }
        if ($entries.ContainsKey($key)) { throw "Duplicate .env key: $key" }
        $entries[$key] = $pair[1].Trim()
    }
    foreach ($key in $Keys) {
        if (!$entries.ContainsKey($key)) { continue }
        $value = $entries[$key]
        if ($value.StartsWith('"') -or $value.StartsWith("'")) {
            if ($value.Length -lt 2 -or $value[-1] -ne $value[0]) { throw "Invalid .env quotes: $key" }
            $value = $value.Substring(1,$value.Length-2)
        }
        if ([string]::IsNullOrWhiteSpace($value)) { throw "Invalid .env path: $key" }
        if (![IO.Path]::IsPathRooted($value)) { $value = Join-Path (Split-Path -Parent $File) $value }
        if (!(Test-Path -LiteralPath $value -PathType Leaf)) { throw "Invalid .env path: $key" }
        return [IO.Path]::GetFullPath($value)
    }
}

try {
    $settings = Get-Content -Raw -LiteralPath (Join-Path $PSScriptRoot 'path-settings.json') | ConvertFrom-Json
    $shared = $env:AKI_SHARED_ENV_FILE
    if ($null -eq $shared) { $shared = $settings.windowsSharedFile }
    if ($shared -notmatch '^(?:[A-Za-z]:[\\/]|[\\/]{2})') { throw 'AKI_SHARED_ENV_FILE must be an absolute path' }
    $node = Read-NodePath $shared @('SAVE_LAB_NODE', $settings.keys.SAVE_LAB_NODE)
    if (!$node) { $node = Read-NodePath (Join-Path $PSScriptRoot '.env') @('SAVE_LAB_NODE') }
    if (!$node) { $node = $env:SAVE_LAB_NODE }
    if (!$node) { $node = 'node' }
    Push-Location $PSScriptRoot
    try { & $node (Join-Path $PSScriptRoot 'launch.cjs') @LaunchArgs; $code = $LASTEXITCODE }
    finally { Pop-Location }
    exit $code
} catch {
    Write-Error $_.Exception.Message -ErrorAction Continue
    exit 2
}
