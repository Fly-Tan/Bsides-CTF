from Crypto.Hash import keccak
h = keccak.new(digest_bits=256)
h.update((1729).to_bytes(32, "big"))
print(h.hexdigest())
# 76771c02f9df833c35efe606b1301d192e9d94d2e76a17acdf31b47424f1a210
