# Preview assets are embedded into the index page by pack.py.
param([Parameter(Mandatory)][string]$Out, [string]$Draft = '')
$ErrorActionPreference = 'Stop'
$top = (Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
if (!$Draft) { $Draft = $top }
$resize = Join-Path $PSScriptRoot '../Viewer/thumbs.ps1'
& $resize -SourceDir (Join-Path $top 'Views') -DestinationDir (Join-Path $Out 'main') -Extent 688
& $resize -SourceDir (Join-Path $top 'Ortho') -DestinationDir (Join-Path $Out 'ortho') -Extent 996 -AllNames -Matte '#263848'
& $resize -SourceDir (Join-Path $top 'Exploded/Views') -DestinationDir (Join-Path $Out 'studies') -Extent 688 -AllNames
& $resize -SourceDir (Join-Path $Draft 'Flight/Views') -DestinationDir (Join-Path $Out 'flight') -Extent 1440 -AllNames
& $resize -SourceDir (Join-Path $Draft 'Starbase/Views') -DestinationDir (Join-Path $Out 'pad') -Extent 688 -AllNames
& $resize -SourceDir (Join-Path $Draft 'Desktop_1-200') -DestinationDir (Join-Path $Out 'kit') -Extent 688 -AllNames
Write-Output 'Preview assets ready.'
