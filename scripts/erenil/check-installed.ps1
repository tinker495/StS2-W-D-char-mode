# Requested by wjdrb, 2026-12-15. Inspect the actual installed Erenil overlays
# separately from the authoring files, without opening a game or a user profile.
param([Parameter(Mandatory)]$Context)
$ErrorActionPreference = 'Stop'
$paths = Get-DevelopmentPaths $Context.ProjectRoot $Context.DotNet
$game = Get-SpineRuntimeExecutable $paths.Sts2Path
$pck = Join-Path $paths.Sts2Path 'mods/Sts2WD/Sts2WD.pck'
$out = $Context.OutputDirectory
$project = Join-Path $out 'runtime'
$scene = Join-Path $project 'check.gd'
$log = Join-Path $out 'engine.log'
New-Item -ItemType Directory -Path $project | Out-Null
Copy-Item -LiteralPath (Join-Path $PSScriptRoot 'check.gd') -Destination $scene
@"
config_version=5
[application]
config/name="ErenilInstalledCheck"
"@ | Set-Content -LiteralPath (Join-Path $project 'project.godot') -Encoding Ascii

Write-Host "Installed pack SHA256: $((Get-FileHash -LiteralPath $pck -Algorithm SHA256).Hash)"
Invoke-WithLocalSpineExtension -TargetProjectDir $project -Sts2Path $paths.Sts2Path -Action {
    $arguments = @('--headless', '--path', $project, '--script', $scene,
        '--log-file', $log, '--quit-after', '60', '--', $pck)
    Invoke-RecordedCommand -Executable $game -Arguments $arguments -LogDirectory $out -Step 'poses' -Summary
}
if (-not (Select-String -LiteralPath $log -Pattern '^ERENIL_CHECK_COMPLETE$') -or
    (Select-String -LiteralPath $log -Pattern '^(SCRIPT )?ERROR:')) {
    throw "Incomplete installed pose check. See $log"
}
Get-Content -LiteralPath $log | Select-String '^Erenil frames'
