#!/bin/zsh
# List and download UFCR's TikTok posts into $SOCIAL_DIR as tt_<post id>.mp4.
# Step 1 writes $CRAWL_DIR/tt_list.txt as  id|unix timestamp|duration|title  (one yt-dlp call for the profile).
# Photo slideshows come down as audio only; build_index.py skips files without a video stream.
# $CRAWL_DIR/tt_local_ids.txt (optional): post ids already in the local library, skipped.
SOCIAL_DIR=${SOCIAL_DIR:-~/UFCR_STOCK/ufcr_social}
CRAWL_DIR=${CRAWL_DIR:-$SOCIAL_DIR/crawl}
ACCOUNT=${TT_ACCOUNT:-uf.college.republ}
mkdir -p $SOCIAL_DIR $CRAWL_DIR
if [ ! -s $CRAWL_DIR/tt_list.txt ]; then
  yt-dlp -q --no-warnings --flat-playlist --print "%(id)s|%(timestamp)s|%(duration)s|%(title).200s" \
    "https://www.tiktok.com/@$ACCOUNT" > $CRAWL_DIR/tt_list.txt
fi
touch $CRAWL_DIR/tt_local_ids.txt
for id in $(cut -d'|' -f1 $CRAWL_DIR/tt_list.txt); do
  grep -qx "$id" $CRAWL_DIR/tt_local_ids.txt && continue
  ls $SOCIAL_DIR/tt_${id}.* >/dev/null 2>&1 && continue
  grep -qx "$id" $CRAWL_DIR/tt_fail.txt 2>/dev/null && continue
  nice -n 10 yt-dlp -q --no-warnings --socket-timeout 30 -f 'bv*+ba/b' --merge-output-format mp4 \
    -o "$SOCIAL_DIR/tt_${id}.%(ext)s" "https://www.tiktok.com/@$ACCOUNT/video/$id" \
    >> $CRAWL_DIR/dl_tt_log.txt 2>&1 || echo $id >> $CRAWL_DIR/tt_fail.txt
  sleep 1
done
echo done
