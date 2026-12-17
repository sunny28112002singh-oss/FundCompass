"""Optional licensed/otherwise authorized normalized HTTPS feed. Do not put credentials in client code."""
import os, sys, urllib.request, urllib.parse, json, pathlib
url=os.environ['TRI_FEED_URL']
if urllib.parse.urlparse(url).scheme!='https':raise ValueError('HTTPS feed required')
headers={'Accept':'application/json'}
if os.environ.get('TRI_FEED_TOKEN'):headers['Authorization']='Bearer '+os.environ['TRI_FEED_TOKEN']
with urllib.request.urlopen(urllib.request.Request(url,headers=headers),timeout=60) as r:
    if urllib.parse.urlparse(r.geturl()).scheme!='https':raise ValueError('Insecure redirect')
    data=json.load(r)
if data.get('rightsConfirmed') is not True:raise ValueError('Authorization must be documented')
pathlib.Path(sys.argv[1]).write_text(json.dumps(data))
