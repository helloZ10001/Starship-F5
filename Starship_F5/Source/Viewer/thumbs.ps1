# Resize the rendered gallery to embeddable JPEG previews. The PNGs are read-only inputs.
param([string]$SourceDir, [string]$DestinationDir, [int]$Extent = 2048, [switch]$AllNames, [string]$Matte = '')
$ErrorActionPreference='Stop'
if ($Extent -lt 64) {throw 'Expected a gallery image size of 64 pixels or more.'}
if (!$SourceDir) { $SourceDir = Join-Path $PSScriptRoot '../../Views' }
if (!$DestinationDir) { $DestinationDir = Join-Path $PSScriptRoot 'thumbs' }
Add-Type -AssemblyName System.Drawing
$folder=[IO.Directory]::CreateDirectory($DestinationDir)
$encoder=[System.Drawing.Imaging.ImageCodecInfo]::GetImageEncoders() | Where-Object {$_.MimeType -eq 'image/jpeg'}
$settings=[System.Drawing.Imaging.EncoderParameters]::new(1)
$settings.Param[0]=[System.Drawing.Imaging.EncoderParameter]::new([System.Drawing.Imaging.Encoder]::Quality,[long]90)
foreach ($item in Get-ChildItem -LiteralPath $SourceDir -Filter '*.png') {
    $key=$item.BaseName
    if (!$AllNames -and $key -notmatch '^\d\d_') {continue}
    $target=Join-Path $folder.FullName ($key+'.jpg')
    $inputImage=[System.Drawing.Image]::FromFile($item.FullName)
    try {
        $scale=[Math]::Min([double]1, $Extent/[double][Math]::Max($inputImage.Width,$inputImage.Height))
        $w=[Math]::Max(1,[int]($inputImage.Width*$scale))
        $h=[Math]::Max(1,[int]($inputImage.Height*$scale))
        if ((Test-Path -LiteralPath $target) -and (Get-Item -LiteralPath $target).LastWriteTime -gt $item.LastWriteTime) {
            $previous=[System.Drawing.Image]::FromFile($target)
            try {if ($w -eq $previous.Width -and $h -eq $previous.Height) {continue}} finally {$previous.Dispose()}
        }
        $buf=[System.Drawing.Bitmap]::new($w,$h,[System.Drawing.Imaging.PixelFormat]::Format24bppRgb)
        $graphics=[System.Drawing.Graphics]::FromImage($buf)
        if ($Matte) { $graphics.Clear([System.Drawing.ColorTranslator]::FromHtml($Matte)) }
        $graphics.InterpolationMode=[System.Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
        $graphics.PixelOffsetMode=[System.Drawing.Drawing2D.PixelOffsetMode]::HighQuality
        $graphics.CompositingQuality=[System.Drawing.Drawing2D.CompositingQuality]::HighQuality
        $attrs=[System.Drawing.Imaging.ImageAttributes]::new()
        $attrs.SetWrapMode([System.Drawing.Drawing2D.WrapMode]::TileFlipXY)
        $graphics.DrawImage($inputImage,[System.Drawing.Rectangle]::new(0,0,$w,$h),0,0,$inputImage.Width,$inputImage.Height,[System.Drawing.GraphicsUnit]::Pixel,$attrs)
        $buf.Save($target,$encoder,$settings)
        $attrs.Dispose();$graphics.Dispose();$buf.Dispose()
    } finally { $inputImage.Dispose() }
}
$settings.Dispose()
