USER=alice
CODE=$(python3 -c 'import hashlib,sys; print(hashlib.sha256(("echofeed-session-secret-2026:"+sys.argv[1]).encode()).hexdigest())' "$USER")

curl -k -H "X-RCTF-Token: $TEAM_TOKEN" \
     -H "Content-Type: application/json" \
     -d "{\"username\":\"$USER\",\"session_code\":\"$CODE\"}" \
     https://reverse-echofeed.challs.alphabit.club:9092/api/v1/auth/login
