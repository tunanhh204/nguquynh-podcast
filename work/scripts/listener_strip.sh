#!/bin/bash
# listener_strip.sh <clip> <layout wide|med> <listener bach|lan> <out.png>
C=$1; L=$2; P=$3; O=$4
case "$L-$P" in
 wide-bach) CR="240:240:440:360";; wide-lan) CR="240:240:1340:380";;
 med-bach) CR="260:260:380:290";;  med-lan) CR="260:260:1360:310";;
esac
ffmpeg -v error -y -i /home/user/nguquynh_tap1/source_clips/$C.mp4 -vf "fps=2,crop=$CR,scale=128:128,drawtext=text='$C %{pts\:hms}':fontsize=11:fontcolor=yellow:x=2:y=2:borderw=1,tile=15x2:padding=2" -frames:v 1 $O
