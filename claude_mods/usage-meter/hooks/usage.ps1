$ErrorActionPreference='SilentlyContinue'
$now=[DateTime]::UtcNow; $today=(Get-Date).Date
$seen=@{}; $days=@{}; $hours=New-Object 'long[]' 24; $models=@{}; $last5=0L; $cache=0L
function G($s,$p){ $m=[regex]::Match($s,$p); if($m.Success){$m.Groups[1].Value}else{$null} }
Get-ChildItem "$HOME\.claude\projects" -Recurse -Filter *.jsonl | Where-Object { ($now - $_.LastWriteTimeUtc).TotalDays -le 8 } | ForEach-Object {
  foreach($line in [IO.File]::ReadLines($_.FullName)){
    if(-not $line.Contains('"output_tokens"')){continue}
    $id=G $line '"message":\{[^{]*?"id":"([^"]+)"'; $rq=G $line '"requestId":"([^"]+)"'
    if($id){ $k="$id|$rq"; if($seen.ContainsKey($k)){continue}; $seen[$k]=1 }
    $ts=G $line '"timestamp":"([^"]+)"'; if(-not $ts){continue}
    $dt=[DateTime]::Parse($ts,$null,'RoundtripKind').ToLocalTime()
    $i=[long](G $line '"input_tokens":(\d+)'); $o=[long](G $line '"output_tokens":(\d+)')
    $c=[long](G $line '"cache_creation_input_tokens":(\d+)')+[long](G $line '"cache_read_input_tokens":(\d+)')
    $t=$i+$o; $d=$dt.Date.ToString('yyyy-MM-dd')
    $days[$d]=[long]$days[$d]+$t
    if($dt.Date -eq $today){ $hours[$dt.Hour]+=$t; $cache+=$c; $mn=G $line '"model":"([^"]+)"'; if($mn){$models[$mn]=[long]$models[$mn]+$t} }
    if(($now-$dt.ToUniversalTime()).TotalHours -lt 5){$last5+=$t}
  }
}
$ds=6..0 | ForEach-Object { $today.AddDays(-$_) }
$arr=@($ds | ForEach-Object { @{ d=$_.ToString('MM/dd'); t=[long]$days[$_.ToString('yyyy-MM-dd')] } })
$week=0L; $arr | ForEach-Object { $week+=$_.t }
$ml=@($models.GetEnumerator() | Sort-Object Value -Descending | Select-Object -First 5 | ForEach-Object { @{ m=$_.Key; t=$_.Value } })
@{ today=[long]$days[$today.ToString('yyyy-MM-dd')]; last5h=$last5; week=$week; days=$arr; hours=@($hours); cacheToday=$cache; models=$ml } | ConvertTo-Json -Depth 4 -Compress
