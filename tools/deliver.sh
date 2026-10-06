#!/bin/zsh
# deliver.sh <out.mp4> <NAME> [extra files...]     (the lead runs this after review; builders never deliver)
# 1. ~/Downloads/<NAME>/<NAME>.mp4 plus extras (build.py, sources.json/sources.txt); refuses an existing name.
# 2. <NAME>_phone.mp4 under ~28 MB when the full file is bigger (bitrate from the duration).
# 3. rclone copy to "$RCLONE_REMOTE:UFCR Back/<NAME with spaces>" and print a share link.
# RCLONE_REMOTE is the remote name set up once with `rclone config` (keep that config out of git).
setopt err_exit
src=$1; name=$2; shift 2 || { echo "usage: deliver.sh out.mp4 NAME [files...]"; exit 1; }
[ -z "$RCLONE_REMOTE" ] && { echo "set RCLONE_REMOTE (see rclone listremotes)"; exit 1; }
d=~/Downloads/$name
[ -e $d/$name.mp4 ] && { echo "$d/$name.mp4 exists; pick a distinct name"; exit 1; }
mkdir -p $d
cp "$src" $d/$name.mp4
for f in "$@"; do cp "$f" $d/; done
size=$(stat -f %z $d/$name.mp4)
if [ $size -gt 28000000 ]; then
  dur=$(ffprobe -v error -show_entries format=duration -of csv=p=0 $d/$name.mp4)
  br=$(python3 -c "print(f'{max(1.5, min(9.0, 27e6*8/$dur/1e6 - 0.35)):.1f}M')")
  ffmpeg -v error -y -i $d/$name.mp4 -c:v libx264 -b:v $br -maxrate $br -bufsize 16M -preset slow -pix_fmt yuv420p \
    -c:a aac -b:a 192k -movflags +faststart $d/${name}_phone.mp4
  ls -lh $d/${name}_phone.mp4 | awk '{print "phone copy:", $5}'
fi
remote="$RCLONE_REMOTE:UFCR Back/${name//_/ }"
rclone copy $d "$remote"
rclone link "$remote/$name.mp4"
