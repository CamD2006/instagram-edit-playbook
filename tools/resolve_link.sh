#!/bin/zsh
# resolve_link.sh <tiktok.com/t/... or vm.tiktok.com/... short link>
# Prints the full video URL (https://www.tiktok.com/@<account>/video/<id>) with the query string removed.
# TikTok answers a bare curl with a bot page, so send a normal browser User-Agent. Strip the query string:
# share links carry the sharer's user code and tracking ids, which must not end up in files or URLs we keep.
url=$1
[ -z "$url" ] && { echo "usage: resolve_link.sh <short link>"; exit 1; }
UA='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36'
for i in 1 2 3 4 5; do
  loc=$(curl -sI -A "$UA" "$url" | awk 'tolower($1)=="location:" {print $2}' | tr -d '\r')
  [ -z "$loc" ] && break
  case $loc in /*) loc="https://www.tiktok.com$loc";; esac
  url=$loc
  case $url in *"/video/"*|*"/photo/"*) break;; esac
done
echo "${url%%\?*}"
