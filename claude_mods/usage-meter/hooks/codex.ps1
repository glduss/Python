$ErrorActionPreference='SilentlyContinue'
$now=[DateTime]::UtcNow; $today=(Get-Date).Date
$days=@{}; $last5=0L; $latestTs=[DateTime]::MinValue; $lim=$null; $plan=$null
function G($s,$p){ $m=[regex]::Match($s,$p); if($m.Success){$m.Groups[1].Value}else{$null} }
Get-ChildItem "$HOME\.codex\sessions" -Recurse -Filter *.jsonl | Where-Object { ($now - $_.LastWriteTimeUtc).TotalDays -le 8 } | ForEach-Object {
  $prev=0L
  foreach($line in [IO.File]::ReadLines($_.FullName)){
    if(-not $line.Contains('"token_count"') -or -not $line.Contains('"total_token_usage"')){continue}
    $ts=G $line '"timestamp":"([^"]+)"'; if(-not $ts){continue}
    $dt=[DateTime]::Parse($ts,$null,'RoundtripKind')
    $tot=[long](G $line '"total_token_usage":\{[^}]*?"total_tokens":(\d+)')
    $d=$tot-$prev; if($d -lt 0){$d=$tot}; $prev=$tot
    $loc=$dt.ToLocalTime(); $k=$loc.Date.ToString('yyyy-MM-dd')
    $days[$k]=[long]$days[$k]+$d
    if(($now-$dt.ToUniversalTime()).TotalHours -lt 5){$last5+=$d}
    if($dt -gt $latestTs -and $line.Contains('"used_percent"')){
      $latestTs=$dt; $plan=G $line '"plan_type":"([^"]+)"'
      $l=@()
      foreach($w in 'primary','secondary'){
        $blk=G $line ('"'+$w+'":\{([^}]*)\}')
        if($blk){ $l+=@{ kind=$w; p=[double](G $blk '"used_percent":([\d.]+)'); min=[long](G $blk '"window_minutes":(\d+)'); reset=[long](G $blk '"resets_at":(\d+)') } }
      }
      $lim=$l
    }
  }
}
$ds=6..0 | ForEach-Object { $today.AddDays(-$_) }
$arr=@($ds | ForEach-Object { @{ d=$_.ToString('MM/dd'); t=[long]$days[$_.ToString('yyyy-MM-dd')] } })
$week=0L; $arr | ForEach-Object { $week+=$_.t }
@{ today=[long]$days[$today.ToString('yyyy-MM-dd')]; last5h=$last5; week=$week; days=$arr; plan=$plan; limits=@($lim) } | ConvertTo-Json -Depth 4 -Compress
