param([string]$Folder)
Add-Type -AssemblyName WindowsBase,PresentationCore,PresentationFramework
$spec = Get-Content -Raw -Encoding UTF8 -LiteralPath (Join-Path $Folder 'text.json') | ConvertFrom-Json
$culture=[System.Globalization.CultureInfo]::InvariantCulture
$out=@{}
foreach ($s in $spec) {
  $family=New-Object System.Windows.Media.FontFamily -ArgumentList ([string]$s.font)
  $weight=if ($s.bold) {[System.Windows.FontWeights]::Bold} else {[System.Windows.FontWeights]::Normal}
  $style=if ($s.ital) {[System.Windows.FontStyles]::Italic} else {[System.Windows.FontStyles]::Normal}
  $tf=[System.Windows.Media.Typeface]::new($family,$style,$weight,[System.Windows.FontStretches]::Normal)
  $f=[System.Windows.Media.FormattedText]::new([string]$s.txt,[System.Globalization.CultureInfo]::GetCultureInfo("zh-CN"),[System.Windows.FlowDirection]::LeftToRight,$tf,[double]$s.size,[System.Windows.Media.Brushes]::Black,1.0)
  $g=$f.BuildGeometry([System.Windows.Point]::new(0,0))
  $path=([System.Windows.Media.PathGeometry]::CreateFromGeometry($g)).ToString($culture)
  $out[$s.id]=@{d=($path -replace '^F[01]\s*','');w=$f.WidthIncludingTrailingWhitespace}
}
[System.IO.File]::WriteAllText((Join-Path $Folder 'outlines.json'),($out | ConvertTo-Json -Compress),[System.Text.UTF8Encoding]::new($false))
