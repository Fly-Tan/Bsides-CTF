file_key = base64url_to_a32(key)
k  = (file_key[0] ^ file_key[4], file_key[1] ^ file_key[5],
      file_key[2] ^ file_key[6], file_key[3] ^ file_key[7])
iv = file_key[4:6] + (0, 0)          # high 64 bits of the CTR counter
