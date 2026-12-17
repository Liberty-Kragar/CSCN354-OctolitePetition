# build.ps1 - Build the release version of Octolite with PyInstaller.
#
#   Output: dist\Octolite\Octolite.exe (plus its _internal folder)
#
# Run it from anywhere:
#   powershell -ExecutionPolicy Bypass -File build.ps1
#
# The built .exe has the debug keys (F1-F12) turned off: Main.DEBUG defaults to
# False whenever the game runs frozen (the PETITION_DEBUG environment variable
# overrides that). Needs Python with pygame-ce and pyinstaller.

$ErrorActionPreference = "Stop"
$root = $PSScriptRoot
$name = "Octolite"
$out = Join-Path $root "dist\$name"
$work = Join-Path $root "build"         # PyInstaller's work folder, which also gets the .spec (both ignored by git)

# Clear the old build first. OneDrive may still be syncing it and hold a file
# open for a moment, so it tries up to 5 times, 3 seconds apart, and stops
# with an error if the folder is still there.
for ($try = 1; (Test-Path -LiteralPath $out) -and $try -le 5; $try++) {
    try { Remove-Item -LiteralPath $out -Recurse -Force -ErrorAction Stop }
    catch { Write-Host "Old build is in use (OneDrive syncing?); retrying..."; Start-Sleep -Seconds 3 }
}
if (Test-Path -LiteralPath $out) {
    throw "Couldn't delete $out. Close the game and pause OneDrive syncing, then run this again."
}

# The asset folders to bundle (assets\Music\Unused Themes is left out)
$assets = @(
    "Sprites",
    "SFX",
    "Music\Boss Themes",
    "Music\Dungeon Themes",
    "Music\Menu Themes",
    "Music\Other Themes"
)
$dataArgs = @()
foreach ($folder in $assets) {
    $dataArgs += "--add-data"
    $dataArgs += "$(Join-Path $root "assets\$folder");assets\$folder"
}

python -m PyInstaller --noconfirm --clean --windowed `
    --name $name `
    --distpath (Join-Path $root "dist") `
    --workpath $work `
    --specpath $work `
    @dataArgs `
    (Join-Path $root "Main.py")
if ($LASTEXITCODE -ne 0) { throw "PyInstaller failed (exit code $LASTEXITCODE)." }

Write-Host ""
Write-Host "Built $out\$name.exe"
