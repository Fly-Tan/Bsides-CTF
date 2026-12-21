import urllib.request
import zlib

BASE = "https://toyoraljannah.pythonanywhere.com/.git"

def get_object(sha):
    url = f"{BASE}/objects/{sha[:2]}/{sha[2:]}"
    raw = urllib.request.urlopen(url).read()
    data = zlib.decompress(raw)
    header, body = data.split(b"\x00", 1)
    obj_type, size = header.decode().split(" ")
    return obj_type, body
