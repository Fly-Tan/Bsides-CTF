import zlib, json
img = open("node07-var.img", "rb").read()
off = 0x848a000
d = zlib.decompressobj(31)
out = d.decompress(img[off:off+65536])
print(out)
# b'{"ts":"2026-12-13T23:48:51Z","pid":4706,"euid":0,"egid":0,'
# b'"mntns":"mnt:[4026533326]","pidns":"pid:[4026533330]",'
# b'"userns":"user:[4026531837]","host_docker_socket":true}\n'
