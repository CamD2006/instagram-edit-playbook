#!/bin/zsh
# qadd.sh <number> <NAME_SUFFIX> <link> "<queue note>"
# Makes ~/UFCR_<number>_<NAME_SUFFIX>/{ref,work,out,assets}, resolves a TikTok short link, downloads the
# reference to ref/ref.mp4 (video + its own audio), prints its size/fps/duration, and appends a QUEUED line to
# the queue file ($UFCR_QUEUE, default ~/UFCR_QUEUE.md) at the end of its "## Queue" section.
# The source account is never written anywhere: not in the queue, not in file names.
setopt err_exit
n=$1; suf=$2; link=$3; note=$4
[ -z "$note" ] && { echo 'usage: qadd.sh 48A JOIN_GAINESVILLE <link> "note"'; exit 1; }
HERE=${0:A:h}
Q=${UFCR_QUEUE:-~/UFCR_QUEUE.md}
d=~/UFCR_${n}_${suf}
mkdir -p $d/{ref,work,out,assets}
case $link in *tiktok.com/t/*|*vm.tiktok.com*) link=$($HERE/resolve_link.sh "$link");; esac
link=${link%%\?*}
cd $d/ref
yt-dlp -q --no-warnings -o "ref.%(ext)s" -f "bv*+ba/b" --merge-output-format mp4 "$link"
ffprobe -v error -select_streams v:0 -show_entries stream=width,height,r_frame_rate:format=duration -of csv=p=0 ref.mp4
python3 - "$Q" "$n" "$suf" "$note" <<'PY'
import os, sys
q, n, suf, note = sys.argv[1:5]
s = open(q).read() if os.path.exists(q) else "# UFCR edit queue\n\n## Queue (delivery order)\n\n## Delivered\n"
entry = f"{n} [QUEUED] {note} (~/UFCR_{n}_{suf}).\n"
# append at the end of the "## Queue" section (before the next "## " heading), else before "## Delivered"
i = s.find("\n## Queue")
j = s.find("\n## ", i + 1) if i >= 0 else s.find("\n## Delivered")
s = s[:j] + "\n" + entry + s[j:] if j >= 0 else s + entry
open(q, "w").write(s)
print("queued:", entry.strip())
PY
