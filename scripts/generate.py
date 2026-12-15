import argparse, json, os, urllib.request
from pathlib import Path
from html import escape

def svg(content, dark, height=180, extra=''):
    bg,fg,muted=('#101014','#fafafa','#b6b6c4') if dark else ('#ffffff','#17171c','#555563')
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 {height}" role="img" aria-label="AYM404 profile graphic"><style>text{{font-family:Arial,sans-serif;fill:{fg}}}.muted{{fill:{muted}}}.accent{{fill:#9460dc}}{extra}</style><rect width="800" height="{height}" rx="16" fill="{bg}"/>{content}</svg>'

def render(data, out):
    out.mkdir(parents=True,exist_ok=True)
    for dark in (False,True):
        theme='dark' if dark else 'light'
        items={
          'banner':svg('<rect x="32" y="32" width="4" height="116" rx="2" fill="#9460dc"/><text x="60" y="88" font-size="38" font-weight="700">AYM404</text><text x="60" y="126" font-size="18" class="muted">[Your role / one-line tagline]</text>',dark),
          'intro':svg('<defs><clipPath id="reveal"><rect class="reveal" width="736" height="80"/></clipPath></defs><text x="32" y="47" font-size="19" clip-path="url(#reveal)">Explore my projects and recent work.</text>',dark,80,'.reveal{animation:reveal 1.8s steps(38,end) 1}@keyframes reveal{from{width:0}to{width:736px}}@media(prefers-reduced-motion:reduce){.reveal{animation:none}}'),
          'stack':svg('<text x="32" y="45" font-size="18" class="muted">[Add the technologies you actually use]</text>',dark,80)
        }
        vals=data.get('stats',{})
        labels=[('Public repos','repositories'),('Followers','followers'),('Public repo stars','stars'),('Contributions / year','contributions')]
        text=''
        for i,(label,key) in enumerate(labels):
            value=vals.get(key)
            if value is not None and (type(value) is not int or value<0): raise ValueError('Invalid metric')
            x=32+i*190
            text+=f'<text x="{x}" y="44" font-size="13" class="muted">{label}</text><text x="{x}" y="85" font-size="29">{value if value is not None else "—"}</text>'
        text+='<text x="32" y="120" font-size="12" class="muted">'+escape(data.get('date','Awaiting first GitHub Actions run'))+'</text>'
        items['stats']=svg(text,dark,145)
        weeks=data.get('weeks',[])
        cells=''
        path=[]
        empty='#27272f' if dark else '#ededf2'
        for w,week in enumerate(weeks):
            for d,day in enumerate(week['contributionDays']):
                count=day['contributionCount']
                x,y=32+w*13,32+d*13
                cells+=f'<rect x="{x}" y="{y}" width="10" height="10" rx="2" fill="{ "#9460dc" if count else empty}" opacity="{min(1,.35+count*.08) if count else 1}"><title>{escape(day["date"])}: {count} contributions</title></rect>'
                if count: path.append((x+5,y+5))
        if not weeks: cells='<text x="32" y="65" font-size="17" class="muted">Contribution snake appears after the first workflow run.</text>'
        elif path:
            route='M'+' L'.join(f'{x},{y}' for x,y in path)
            cells+=f'<path d="{route}" fill="none" stroke="#9460dc" stroke-width="3" stroke-linecap="round" stroke-dasharray="8 24" class="snake"/>'
        items['snake']=svg(cells,dark,150,'.snake{animation:travel 4s linear infinite}@keyframes travel{to{stroke-dashoffset:-32}}@media(prefers-reduced-motion:reduce){.snake{animation:none}}')
        for name,content in items.items(): (out/f'{name}-{theme}.svg').write_text(content)

def api(url, token, payload=None):
    body=json.dumps(payload).encode() if payload else None
    req=urllib.request.Request(url,data=body,headers={'Authorization':'Bearer '+token,'User-Agent':'AYM404-profile','Accept':'application/vnd.github+json','Content-Type':'application/json'})
    with urllib.request.urlopen(req,timeout=30) as res: return json.load(res)

def fetch():
    token=os.environ['GH_TOKEN']
    user=api('https://api.github.com/users/AYM404',token)
    repos=[]
    page=1
    while True:
        batch=api(f'https://api.github.com/users/AYM404/repos?type=owner&per_page=100&page={page}',token)
        repos+=batch
        if len(batch)<100: break
        page+=1
    q='query { user(login:"AYM404") { contributionsCollection { contributionCalendar { totalContributions weeks { contributionDays { contributionCount date } } } } } }'
    response=api('https://api.github.com/graphql',token,{'query':q})
    if response.get('errors'): raise RuntimeError('GitHub GraphQL rejected the request')
    cal=response['data']['user']['contributionsCollection']['contributionCalendar']
    from datetime import datetime,timezone
    return {'stats':{'repositories':user['public_repos'],'followers':user['followers'],'stars':sum(r['stargazers_count'] for r in repos if not r['private']),'contributions':cal['totalContributions']},'weeks':cal['weeks'],'date':'Updated '+datetime.now(timezone.utc).strftime('%Y-%m-%d UTC')}

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--sample')
    parser.add_argument('--output',default='assets')
    args=parser.parse_args()
    data=json.loads(Path(args.sample).read_text()) if args.sample else fetch()
    render(data,Path(args.output))

    if not args.sample:
        import re
        readme=Path('README.md')
        s=data['stats']
        summary=f"Public repositories {s['repositories']} · Followers {s['followers']} · Public repository stars {s['stars']} · Contributions over the last year {s['contributions']}\n\n{data['date']}"
        readme.write_text(re.sub(r'<!-- STATS:START -->.*?<!-- STATS:END -->','<!-- STATS:START -->\n'+summary+'\n<!-- STATS:END -->',readme.read_text(),flags=re.S))
