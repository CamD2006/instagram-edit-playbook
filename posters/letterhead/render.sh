#!/bin/zsh
cd ~/FCR_LETTERHEAD/study; mkdir -p out
for n in "$@"; do
  perl -e 'alarm 90; exec @ARGV' "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --disable-gpu --hide-scrollbars \
    --allow-file-access-from-files --force-device-scale-factor=1 --window-size=1350,1688 --virtual-time-budget=15000 \
    --screenshot=out/$n.png "file://$PWD/$n.html" 2>/dev/null
  [ -f out/$n.png ] && echo "$n ok" || echo "$n FAILED"
done
