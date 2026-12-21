#!/bin/sh
set -e
: "${MESSMER_FLAG:=shellmates{local_test_messmer_flag}}"
printf '%s\n' "$MESSMER_FLAG" > /srv/flag.txt
exec gunicorn -b 0.0.0.0:7000 -w 2 --timeout 30 --access-logfile - app:app
