# 分析参考图：背景分离、前景剖面、主色聚类（供 bpy 建模用）
Add-Type -AssemblyName System.Drawing
$dir = 'e:\desktop\UnityXiangMu\Weixin\Assets\Art\Environment\Props\Reference'
foreach ($f in @('ref_1.png','ref_2.png','ref_3.png')) {
    $bmp = [System.Drawing.Bitmap]::new((Join-Path $dir $f))
    $w = $bmp.Width; $h = $bmp.Height
    # 四角 16x16 平均 = 背景色
    $bg = [System.Drawing.Color]::Empty
    $sumR=0; $sumG=0; $sumB=0; $n=0
    foreach ($corner in @(@(0,0),@($w-16,0),@(0,$h-16),@($w-16,$h-16))) {
        for ($y=$corner[1]; $y -lt $corner[1]+16; $y++) {
            for ($x=$corner[0]; $x -lt $corner[0]+16; $x++) {
                $p = $bmp.GetPixel($x,$y); $sumR+=$p.R; $sumG+=$p.G; $sumB+=$p.B; $n++
            }
        }
    }
    $bgR=[int]($sumR/$n); $bgG=[int]($sumG/$n); $bgB=[int]($sumB/$n)
    # 前景统计
    $bands = New-Object int[] 20
    $bandR = New-Object long[] 20; $bandG = New-Object long[] 20; $bandB = New-Object long[] 20
    $colorBuckets = @{}
    $fgCount = 0
    $minX=$w; $maxX=0; $minY=$h; $maxY=0
    for ($y=0; $y -lt $h; $y+=2) {
        for ($x=0; $x -lt $w; $x+=2) {
            $p = $bmp.GetPixel($x,$y)
            $d = [math]::Sqrt([math]::Pow($p.R-$bgR,2)+[math]::Pow($p.G-$bgG,2)+[math]::Pow($p.B-$bgB,2))
            if ($d -gt 45) {
                $fgCount++
                if ($x -lt $minX) {$minX=$x}; if ($x -gt $maxX) {$maxX=$x}
                if ($y -lt $minY) {$minY=$y}; if ($y -gt $maxY) {$maxY=$y}
                $band = [int]([math]::Floor($y * 20 / $h))
                $bands[$band]++
                $bandR[$band]+=$p.R; $bandG[$band]+=$p.G; $bandB[$band]+=$p.B
                $key = ('{0:X2}{1:X2}{2:X2}' -f ([int]($p.R/40)*40), ([int]($p.G/40)*40), ([int]($p.B/40)*40))
                if ($colorBuckets.ContainsKey($key)) { $colorBuckets[$key]++ } else { $colorBuckets[$key]=1 }
            }
        }
    }
    $total = [math]::Ceiling($w/2) * [math]::Ceiling($h/2)
    $fgPct = [math]::Round($fgCount * 100.0 / $total, 1)
    "=== $f size=${w}x${h} bg=($bgR,$bgG,$bgB) fgPct=$fgPct% bbox=($minX,$minY)-($maxX,$maxY) aspectH/W=$([math]::Round(($maxY-$minY)/[math]::Max(1,($maxX-$minX)),2))"
    # 剖面（20 带，自顶向下）：fg 占该带 % + 带平均色
    for ($i=0; $i -lt 20; $i++) {
        $bandTotal = [math]::Ceiling($w/2) * [math]::Ceiling($h/40)
        $cnt = $bands[$i]
        $pct = [math]::Round($cnt * 100.0 / [math]::Max(1,$bandTotal), 0)
        if ($cnt -gt 0) {
            $r=[int]($bandR[$i]/$cnt); $g=[int]($bandG[$i]/$cnt); $b=[int]($bandB[$i]/$cnt)
            Write-Output ("  band{0,2} y{1,3}%  fg={2,3}%  avg=({3},{4},{5})" -f $i, ($i*5), $pct, $r, $g, $b)
        }
    }
    # 主色 top6
    $top = $colorBuckets.GetEnumerator() | Sort-Object Value -Descending | Select-Object -First 6
    $s = ($top | ForEach-Object { $_.Key + ':' + [math]::Round($_.Value*100.0/$fgCount,0) + '%' }) -join ' '
    Write-Output "  mainColors(quantized40): $s"
    $bmp.Dispose()
}
