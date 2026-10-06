#!/bin/zsh
# publish_check.sh <project dir or file>... [-- extra words to forbid, e.g. the reference account name]
# Last check before anything leaves the machine (delivery folder, Dropbox, this repo). Flags:
#   @handles, email addresses, phone numbers, tokens/keys, home-folder paths, and any extra words given;
#   plus the container tags (title/comment/description) of every .mp4, which yt-dlp fills with the creator's text.
# A hit is not always wrong (an @ in code, a decorator); read each one.
setopt null_glob
targets=(); extra=()
while [ $# -gt 0 ]; do
  if [ "$1" = "--" ]; then shift; extra=("$@"); break; fi
  targets+=("$1"); shift
done
pat='@[A-Za-z0-9_.]{3,}|[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[a-z]{2,}|\b[0-9]{3}[-. ][0-9]{3}[-. ][0-9]{4}\b|gho_|ghp_|sk-[A-Za-z0-9]{8}|key=|token|/Users/[a-z]'
for w in "${extra[@]}"; do pat="$pat|$w"; done
grep -rniE --exclude-dir=.git --exclude='*.mp4' --exclude='*.npy' --exclude='*.png' --exclude='*.jpg' -I "$pat" "${targets[@]}" \
  | grep -vE '@functools|@property|@staticmethod|@classmethod|@dataclass' | cut -c1-200
for t in "${targets[@]}"; do
  for f in $(find "$t" -name '*.mp4' 2>/dev/null); do
    tags=$(ffprobe -v error -show_entries format_tags -of compact=p=0 "$f")
    [ -n "$tags" ] && echo "$f tags: $tags" | cut -c1-200
  done
done
echo "publish_check done"
