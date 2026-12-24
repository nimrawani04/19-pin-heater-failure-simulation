using namespace System.Drawing
$data=Import-Csv thermal_cases.csv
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
foreach($full in @($false,$true)){
 $bmp=[Bitmap]::new(1460,1280)
 $g=[Graphics]::FromImage($bmp)
 $g.Clear([Color]::White)
 $g.SmoothingMode='AntiAlias'
 $g.TextRenderingHint='AntiAliasGridFit'
 Paint-Label 'NACIE-UP     /     19-PIN HEATER                                      OPENMODELICA    •    DC MODEL' 55 24 22 $muted $true
 $title=if($full){'How pin failures affect the 30 kW target'}else{'How temperature changes the required voltage'}
 Paint-Label $title 52 60 45 $ink $true
 Paint-Line 60 155 115 155 $blue 6
 Paint-Label 'Before   /   fixed 30.52 V' 130 135 26 $blue $true
 Paint-Line 600 155 655 155 $red 6
 Paint-Label 'After   /   30 kW target with electrical limits' 670 135 26 $red $true
 foreach($col in 0,1){
  $left=130+705*$col
  if($full){
   $temp=@(300,550)[$col]
   $values=@($data | Where-Object {[int]$_.T -eq $temp})
   $ticks=@(0,3,6,9,12,15,17,19)
   $heading="$temp °C"
   $xlabel='Failed pins'
  }else{
   $fail=@(1,5)[$col]
   $values=@($data | Where-Object {[int]$_.failed -eq $fail})
   $ticks=@(20,100,200,300,400,500,550)
   $heading=@('One failed pin','Five failed pins')[$col]
   $xlabel='Prescribed temperature (°C)'
  }
  Paint-Label $heading ($left+268) 195 33 $ink $true 'Center'
  foreach($row in 0,1,2){
   $top=305+310*$row
   $key=@('V','I','P')[$row]
   $desc=@('Bus voltage (V)','Total current (A)','Joule heating (kW)')[$row]
   $low=@(28,600,18)[$row]
   $high=@(38,1100,33)[$row]
   if($full){$low=0;$high=@(100,1100,35)[$row]}
   Paint-Label $desc $left ($top-46) 26 $ink $true
   foreach($j in 0..5){
    $y=$top+200-40*$j
    Paint-Line $left $y ($left+550) $y '#D7E2E8' 2
    Paint-Label ($low+($high-$low)*$j/5) ($left-15) ($y-16) 23 $muted $false 'Far'
   }
   foreach($tick in $ticks){
    $x=if($full){$left+550*$tick/19}else{$left+550*($tick-20)/530}
    Paint-Label $tick $x ($top+213) 22 $muted $false 'Center'
   }
   foreach($mode in 'before','after'){
    $c=if($mode -eq 'before'){$blue}else{$red}
    $field=$key+'_'+$mode
    $pen=[Pen]::new([ColorTranslator]::FromHtml($c),5)
    if($mode -eq 'after'){$pen.DashPattern=[single[]]@(3,1.5)}
    $pts=for($j=0;$j -lt $values.Count;$j++){
     $x=$left+550*$j/($values.Count-1)
     $y=$top+200-200*([double]$values[$j].$field-$low)/($high-$low)
     [PointF]::new($x,$y)
    }
    $g.DrawLines($pen,[PointF[]]$pts)
    $pen.Dispose()
   }
  }
  Paint-Label $xlabel ($left+275) 1180 24 $muted $true 'Center'
 }
 Paint-Label 'Uniform pin resistance from the ENEA curve. Heat is total electrical power. Active-region heat is estimated at 90%.' 55 1232 22 $muted
 $file=if($full){'failure_comparison.png'}else{'temperature_comparison.png'}
 $bmp.Save((Join-Path $PWD $file),[Imaging.ImageFormat]::Png)
 $g.Dispose();$bmp.Dispose()
}
