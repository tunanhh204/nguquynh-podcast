#!/bin/bash
P=/home/user/nguquynh_tap1
cd $P/source_clips
ls *.mp4 | sort -V | while read f; do d=$P/work/analysis/${f%.mp4}; [ -f $d/detect_summary.txt ] && [ -f $d/sheet_1.jpg ] || echo $f; done | xargs -P 4 -I{} sh -c '$0/work/scripts/probe_clip.sh {} $0/work/analysis/$(basename {} .mp4) >/dev/null 2>&1; echo probed {}' $P
dirs=$(ls *.mp4 | sort -V | while read f; do d=$P/work/analysis/${f%.mp4}; [ -f $d/match.json ] || echo $d; done)
[ -n "$dirs" ] && python3 $P/work/scripts/transcribe_match.py $dirs
echo ALLDONE
