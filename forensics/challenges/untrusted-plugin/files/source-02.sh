zcat recovered/log/sitewarden/sitewarden-maint.log.2.gz | jq -c \
  'select(.event=="maintenance_queued")' > /tmp/queued.jsonl
wc -l /tmp/queued.jsonl
# 43
wc -l recovered/log/sitewarden/change-tickets.jsonl
# 42
