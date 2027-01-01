#!/usr/bin/env bash
# One look at every machine, in parallel, one block each: load, memory, disks, GPU, the five busiest jobs; one line of each goes into the diary.
#   look.sh HOST[:win] ...      `local` is this machine; without names: the machines of the last look
# Read only. Instead of a hand-typed ssh line per question.
set -u
if [[ -n "${LEAD_DIR:-}" ]]; then d="$LEAD_DIR"; else
  g="$(git rev-parse --path-format=absolute --git-common-dir 2>/dev/null)" || { echo "look: not in a repository; set LEAD_DIR"; exit 2; }; d="$(dirname "$g")/.lead"; fi
mkdir -p "$d"; [[ $# -gt 0 ]] && printf '%s\n' "$@" > "$d/machines.txt"
[[ -s "$d/machines.txt" ]] || { echo "look.sh HOST[:win] ..."; exit 2; }
unix='export LC_ALL=C; n=$(sysctl -n hw.ncpu 2>/dev/null || nproc); l=$(uptime | sed "s/.*load averages*: *//" | tr -d "," | cut -d" " -f1)
if command -v memory_pressure >/dev/null; then m="$(memory_pressure -Q 2>/dev/null | sed -n "s/.*percentage: //p") free, swap $(sysctl -n vm.swapusage | sed "s/.*used = \([^ ]*\).*/\1/")"
else m="$(awk "/MemAvailable/{a=\$2}/MemTotal/{t=\$2}END{printf \"%d%% free\", 100*a/t}" /proc/meminfo)"; fi
v=$(df -Pk / /Volumes/* 2>/dev/null | awk "NR>1 && \$2>20000000 && !s[\$1]++ {k=\$6; for(i=7;i<=NF;i++) k=k\" \"\$i; printf \"%s %d GB, \", k, \$4/1048576}")
g=$(nvidia-smi --query-gpu=utilization.gpu,memory.used --format=csv,noheader 2>/dev/null | head -1)
echo "load $l of $n | memory $m | free: ${v%, }${g:+ | GPU $g}"
{ ps -Ao pcpu=,etime=,command= -r 2>/dev/null || ps -eo pcpu=,etime=,args= --sort=-pcpu; } | head -5 | sed -E "s#^( *[^ ]+ +[^ ]+ )/[^ ]*/#\1#" | cut -c1-150'
win='$p=Get-CimInstance Win32_Processor; $o=Get-CimInstance Win32_OperatingSystem; $v=(Get-PSDrive -PSProvider FileSystem | Where-Object {$_.Used} | ForEach-Object { $_.Name+": "+[int]($_.Free/1GB)+" GB" }) -join ", "; $g=(nvidia-smi --query-gpu=utilization.gpu,memory.used --format=csv,noheader 2>$null | Select-Object -First 1); "load "+[int]($p|Measure-Object LoadPercentage -Average).Average+"% | memory "+[int](100*$o.FreePhysicalMemory/$o.TotalVisibleMemorySize)+"% free | free: "+$v+" | GPU "+$g; Get-Process | Sort-Object CPU -Descending | Select-Object -First 5 | ForEach-Object { ""+[int]$_.CPU+" s "+$_.ProcessName }'
t="$(mktemp -d)"; trap 'rm -rf "$t"' EXIT; i=0
while read -r m; do i=$((i + 1)); h="${m%%:*}"
  ( if [[ "$h" == local ]]; then bash -c "$unix"
    elif [[ "$m" == *:win ]]; then ssh -n -o BatchMode=yes -o ConnectTimeout=6 "$h" powershell -NoProfile -EncodedCommand "$(printf '%s' "$win" | iconv -t UTF-16LE | base64 | tr -d '\n')"
    else ssh -n -o BatchMode=yes -o ConnectTimeout=6 "$h" "$unix"; fi > "$t/$i" 2>/dev/null
    [[ -s "$t/$i" ]] || echo "not reachable" > "$t/$i" ) &
done < "$d/machines.txt"; wait; i=0
while read -r m; do i=$((i + 1)); echo "$m: $(head -1 "$t/$i")"; sed -n '2,6s/^ */    /p' "$t/$i"
  printf '%s LOOK %s | %s\n' "$(date '+%m-%d %H:%M')" "$m" "$(head -1 "$t/$i")" >> "$d/diary.md"; done < "$d/machines.txt"
