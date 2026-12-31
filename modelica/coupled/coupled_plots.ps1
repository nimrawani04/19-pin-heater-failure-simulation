using namespace System.Drawing
$data=Import-Csv coupled_cases.csv
$blue='#12678C'
$red='#BD491D'
$ink='#173049'
$muted='#506578'
function Paint-Label($label,$x,$y,$size,$color=$ink,$bold=$false,$align='Near'){
 $fmt=[StringFormat]::new()
 $fmt.Alignment=$align
 $font=[Font]::new('Segoe UI',[single]$size,[FontStyle][int]$bold,[GraphicsUnit]::Pixel)
 $brush=[SolidBrush]::new([ColorTranslator]::FromHtml($color))
 $g.DrawString([string]$label,$font,$brush,[PointF]::new($x,$y),$fmt)
 $font.Dispose();$fmt.Dispose();$brush.Dispose()
}
function Paint-Line($x,$y,$u,$v,$c,$width=1){
 $pen=[Pen]::new([ColorTranslator]::FromHtml($c),[single]$width)
 $g.DrawLine($pen,[float]$x,[float]$y,[float]$u,[float]$v)
 $pen.Dispose()
}
$trace=Import-Csv coupled_trace.csv | Where-Object {[double]$_.t -ge 198 -and [double]$_.t -le 215}
foreach($view in 0,1,2){
 $bmp=[Bitmap]::new(1460,1270)
 $g=[Graphics]::FromImage($bmp)
 $g.Clear([Color]::White)
 $g.SmoothingMode='AntiAlias'
 $g.TextRenderingHint='AntiAliasGridFit'
 Paint-Label 'NACIE-UP    /    OPENMODELICA                                     LBE INLET   240 °C     •     FLOW   2.56 kg/s' 60 28 22 $muted $true
 Paint-Label @('Electrical and thermal response across all failures','The first five open circuits','Transient response to the fifth open circuit')[$view] 55 66 44 $ink $true
 Paint-Line 60 155 115 155 $blue 6
 Paint-Label 'Before   /   fixed 30.43 V' 130 135 26 $blue $true
 Paint-Line 625 155 650 155 $red 6
 Paint-Line 660 155 685 155 $red 6
 Paint-Label 'After   /   30 kW target with caps' 705 135 26 $red $true
 $keys='T','R','V','I','P','Q'
 $labels='Mean working pin (°C)','Resistance per working pin (Ω)','DC voltage (V)','Total current (A)','Joule heating (kW)','Coolant heat removal (kW)'
 $lows=250,.575,0,0,0,0
 $highs=360,.605,100,1000,32,32
 $values=$data
 $ticks=0,3,6,9,12,15,17,19
 $xmax=19
 $xmin=0
 $axis='Failed pins'
 if($view -ge 1){
  $lows=275,.584,30,700,20,18
  $highs=295,.588,36,1000,32,30
  $values=$data[0..5];$ticks=0..5;$xmax=5
 }
 if($view -eq 2){
  $values=$trace;$ticks=-2,0,3,6,9,12,15;$xmin=-2;$xmax=15
  $axis='Seconds from fifth failure'
  $lows=276,.584,30,700,20,18
  $highs=292,.588,36,900,32,30
 }
 foreach($i in 0..5){
  $left=135+700*($i%2)
  $top=270+307*[math]::Floor($i/2)
  $low=$lows[$i];$high=$highs[$i]
  Paint-Label $labels[$i] ($left-20) ($top-52) 28 $ink $true
  foreach($j in 0..4){
   $y=$top+202-50.5*$j
   Paint-Line $left $y ($left+550) $y '#D7E2E8' 2
   Paint-Label ([math]::Round($low+($high-$low)*$j/4,4)) ($left-12) ($y-15) 22 $muted $false 'Far'
  }
  foreach($tick in $ticks){
   $x=$left+550*($tick-$xmin)/($xmax-$xmin)
   Paint-Label $tick $x ($top+216) 23 $muted $false 'Center'
   if($view -eq 2 -and $tick -eq 0){Paint-Line $x $top $x ($top+202) '#A4ADB4' 2}
  }
  foreach($m in 'A','B'){
   $c=if($m -eq 'A'){$blue}else{$red}
   $field=$keys[$i]+$m
   $pen=[Pen]::new([ColorTranslator]::FromHtml($c),5)
   if($m -eq 'B'){$pen.DashPattern=[single[]]@(3,1.5)}
   $pts=foreach($r in $values){
    if($i -lt 2 -and [int]$r.failed -eq 19){continue}
    $u=if($view -eq 2){[double]$r.t-200}else{[double]$r.failed}
    $x=$left+550*($u-$xmin)/($xmax-$xmin)
    $y=$top+202-202*([double]$r.$field-$low)/($high-$low)
    [PointF]::new($x,$y)
   }
   $g.DrawLines($pen,[PointF[]]$pts)
   if($view -ne 2){foreach($pt in $pts){$g.FillEllipse($pen.Brush,($pt.X-4),($pt.Y-4),8,8)}}
   $pen.Dispose()
  }
 }
 Paint-Label $axis 730 1148 26 $ink $true 'Center'
 Paint-Label @('After 18 failures only one pin remains. No working pin temperature or resistance exists at 19.','Each point is sampled 39.8 seconds after the case begins. Electrical heat includes 10% outside the active region.','Time scale depends on the assumed pin heat capacity of 80 J/K. The vertical line marks the failure.')[$view] 730 1210 22 $muted $false 'Center'
 $bmp.Save((Join-Path $PWD @('coupled_all.png','coupled_first5.png','coupled_transient.png')[$view]),[Imaging.ImageFormat]::Png)
 $g.Dispose();$bmp.Dispose()
}
