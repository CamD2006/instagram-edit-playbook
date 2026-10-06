#!/bin/zsh
# Download UFCR's Instagram reels listed in $CRAWL_DIR/ig_list.txt (one shortcode per line) into $SOCIAL_DIR
# as ig_<shortcode>.mp4, recording id|timestamp|duration in $CRAWL_DIR/ig_meta.txt.
# Getting the list: open https://www.instagram.com/ufcollegerepublicans/reels/ logged out and collect the
# /reel/<shortcode>/ links on the page (logged out, Instagram shows only the newest 16 or so). Do not log in
# with anyone's account to get more.
SOCIAL_DIR=${SOCIAL_DIR:-~/UFCR_STOCK/ufcr_social}
CRAWL_DIR=${CRAWL_DIR:-$SOCIAL_DIR/crawl}
mkdir -p $SOCIAL_DIR $CRAWL_DIR
for id in $(cat $CRAWL_DIR/ig_list.txt); do
  ls $SOCIAL_DIR/ig_${id}.* >/dev/null 2>&1 && continue
  nice -n 10 yt-dlp -q --no-warnings --socket-timeout 30 -f 'bv*+ba/b' --merge-output-format mp4 \
    --print-to-file "%(id)s|%(timestamp)s|%(duration)s" $CRAWL_DIR/ig_meta.txt \
    -o "$SOCIAL_DIR/ig_${id}.%(ext)s" "https://www.instagram.com/reel/$id/" \
    >> $CRAWL_DIR/dl_ig_log.txt 2>&1 || echo $id >> $CRAWL_DIR/ig_fail.txt
  sleep 2
done
echo done
