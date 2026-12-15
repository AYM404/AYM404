import re, urllib.request
from pathlib import Path
urls=sorted(set(re.findall(r'https://[^)\s<>"\']+',Path('README.md').read_text())))
failed=[]
for url in urls:
    try:
        with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'AYM404-profile-link-check'}),timeout=25) as res:
            if res.status>=400: failed.append(url)
        print('OK',url)
    except Exception as exc:
        print('FAIL',url,str(exc)); failed.append(url)
if failed: raise SystemExit(1)
