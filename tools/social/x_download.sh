#!/bin/zsh
# Download every post listed in $CRAWL_DIR/xlist.txt (from x_collect.js) into $SOCIAL_DIR as
# x_<status id>[_<n>].mp4, and fetch each post's metadata JSON into $CRAWL_DIR/xmeta/.
# Posts without a video just fail and land in dl_fail.txt (the DOM video flag is not reliable, so all ids are tried).
# yt-dlp is called once per post (zsh does not word-split unquoted $vars, so never build a spec list in one string).
# Failures are logged to $CRAWL_DIR/dl_fail.txt and skipped on the next run; re-run to retry the rest.
# A generic browser User-Agent is used. Never put an email address or any personal identifier in it.
SOCIAL_DIR=${SOCIAL_DIR:-~/UFCR_STOCK/ufcr_social}
CRAWL_DIR=${CRAWL_DIR:-$SOCIAL_DIR/crawl}
UA='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36'
mkdir -p $SOCIAL_DIR $CRAWL_DIR/xmeta
for id in $(awk '{print $1}' $CRAWL_DIR/xlist.txt | sort -u); do
  if [ ! -s $CRAWL_DIR/xmeta/$id.json ]; then
    nice -n 10 yt-dlp -q --no-warnings --socket-timeout 30 --skip-download -J "https://x.com/UFCR/status/$id" \
      > $CRAWL_DIR/xmeta/$id.json 2>/dev/null
  fi
  ls $SOCIAL_DIR/x_${id}*.mp4 >/dev/null 2>&1 && continue
  grep -qx "$id" $CRAWL_DIR/dl_fail.txt 2>/dev/null && continue
  nice -n 10 yt-dlp -q --no-warnings -f 'bv*+ba/b' --merge-output-format mp4 --user-agent "$UA" \
    -o "$SOCIAL_DIR/x_${id}%(playlist_index&_{}|)s.%(ext)s" "https://x.com/UFCR/status/$id" \
    >> $CRAWL_DIR/dl_log.txt 2>&1 || echo $id >> $CRAWL_DIR/dl_fail.txt
  sleep 1
done
echo done
