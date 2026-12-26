import argparse, json, os, urllib.request
from pathlib import Path
from html import escape

def gradient(name, colors, direction='x2="0%" y2="100%"'):
    stops = ''.join(f'<stop offset="{offset}%" stop-color="#{color}"/>'
                    for offset, color in colors)
    return f'<linearGradient id="{name}" {direction}>{stops}</linearGradient>'

def svg(content, dark, height=180, extra='', hero=False):
    fg, muted, accent = ('#f4f7fb','#bbc5cf','#dbe4ef') if dark else ('#121a23','#404c59','#344353')
    surface = ([(0,'303842'),(32,'151a20'),(65,'0b0e12'),(100,'262e37')] if dark else
               [(0,'d4dbe3'),(34,'fafbfc'),(70,'e5eaf0'),(100,'bcc6d1')])
    chrome = [(0,'697584'),(19,'edf4fc'),(35,'ffffff'),(49,'95a3b4'),
              (51,'3d4756'),(68,'8997a7'),(86,'faffff'),(100,'798697')]
    defs = gradient('panel', surface, 'x2="95%" y2="35%"') + gradient('chrome', chrome)
    defs += gradient('rim', chrome, 'x2="100%" y2="12%"')
    if hero:
        ink = ([(0,'ffffff'),(46,'e6edf6'),(49,'a6b3c3'),(80,'ffffff'),(100,'adbaca')] if dark else
               [(0,'151c26'),(43,'465363'),(47,'10151c'),(80,'354353'),(100,'10161d')])
        defs += gradient('ink', ink)
        extra += '.title{fill:url(#ink);letter-spacing:-2px}'
    defs += f'<clipPath id="frame"><rect width="800" height="{height}" rx="16"/></clipPath>'
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 {height}" role="img" aria-label="AYM404 profile graphic">
<defs>{defs}</defs>
<style>
text{{font-family:Arial,sans-serif;fill:{fg}}}.muted{{fill:{muted}}}.accent{{fill:{accent};font-weight:bold;letter-spacing:1px}}
{extra}
</style>
<g clip-path="url(#frame)">
<rect width="800" height="{height}" fill="url(#panel)"/>
{content}
</g>
<rect x=".75" y=".75" width="798.5" height="{height-1.5}" rx="15.25" fill="none" stroke="url(#rim)" stroke-width="1.5"/>
</svg>"""

def banner(dark):
    return svg("""
<defs>
  <linearGradient id="glint">
    <stop stop-color="white" stop-opacity="0"/>
    <stop offset=".49" stop-color="white" stop-opacity=".12"/>
    <stop offset=".56" stop-color="white" stop-opacity=".44"/>
    <stop offset="1" stop-color="white" stop-opacity="0"/>
  </linearGradient>
</defs>
<path d="M380 204 C570 192 559 -72 846 15 L846 85 C625 -46 586 204 380 204Z" fill="url(#rim)"/>
<path d="M402 -26 C583 -8 604 205 845 72 L854 161 C619 268 564 31 402 -26Z" fill="url(#chrome)" stroke="url(#rim)"/>
<path d="M425 212 C647 148 693 -35 838 7 L836 34 C660 -24 632 178 425 212Z" fill="url(#rim)"/>
<path d="M421 188 Q545 159 600 45 T817 -45 M459 -18 C610 26 626 221 840 158" fill="none" stroke="url(#rim)" opacity=".8"/>
<rect x="32" y="35" width="5" height="110" rx="2" fill="url(#chrome)"/>
<text x="58" y="96" font-size="66" font-weight="900" class="title">AYM404</text>
<text x="61" y="132" font-size="18" class="muted">Selected projects · code &amp; tools</text>
<g class="shine"><rect x="-210" width="200" height="180" transform="skewX(-22)" fill="url(#glint)"/></g>
""", dark, extra="""
@media (prefers-reduced-motion:no-preference){
  .shine{animation:polish 6s ease-in-out infinite}
  @keyframes polish{0%{transform:translateX(0)}55%,100%{transform:translateX(1120px)}}
}""", hero=True)

def current_streak(weeks, today=None):
    from datetime import datetime, timezone, timedelta, date
    today=today or datetime.now(timezone.utc).date()
    counts={date.fromisoformat(d['date']):d['contributionCount'] for w in weeks for d in w['contributionDays']}
    end=today if counts.get(today,0)>0 else today-timedelta(days=1)
    total=0
    while counts.get(end,0)>0:
        total+=1
        end-=timedelta(days=1)
    return total

def render(data, out):
    out.mkdir(parents=True,exist_ok=True)
    for dark in (False,True):
        theme='dark' if dark else 'light'
        items={
          'banner':banner(dark),
          'intro':svg('<defs><clipPath id="reveal"><rect class="reveal" width="736" height="80"/></clipPath></defs><text x="32" y="47" font-size="19" clip-path="url(#reveal)">Explore my projects and recent work.</text>',dark,80,'.reveal{animation:reveal 1.8s steps(38,end) 1}@keyframes reveal{from{width:0}to{width:736px}}@media(prefers-reduced-motion:reduce){.reveal{animation:none}}'),
          'stack':svg(''.join(f'<rect x="{32+i*244}" y="20" width="228" height="60" rx="10" fill="none" stroke="url(#rim)"/><text x="{48+i*244}" y="59" font-size="21" class="accent">{icon}</text><text x="{92+i*244}" y="58" font-size="18">{label}</text>' for i,(icon,label) in enumerate([('R','React'),('TS','TypeScript'),('ϟ','Vite')])),dark,100)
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
        streak=current_streak(data.get('weeks',[])) if data.get('weeks') else None
        text+=f'<text x="32" y="158" font-size="16">Current streak · {str(streak)+" days" if streak is not None else "—"}</text><text x="32" y="184" font-size="12" class="muted">UTC calendar · today may remain open · visible contribution history</text>'
        items['stats']=svg(text,dark,208)
        arrow = "#d6dee8" if dark else "#384758"
        for name,title,description in [
            ('distrobridge','DistroBridge','Linux package translation · system inventory and migration profiles'),
            ('codetrace','CodeTrace','Competitive programming · code review and practice history'),
            ('skillsignal','SkillSignal','Labour market intelligence · skills and training capacity'),
        ]:
            items[name]=svg(f'<text x="32" y="40" font-size="12" class="accent">SELECTED PROJECT</text><text x="32" y="81" font-size="28" font-weight="700">{title}</text><text x="32" y="116" font-size="16" class="muted">{description}</text><path d="M730 40h20v20m-20 0 20-20" fill="none" stroke="{arrow}" stroke-width="2"/>',dark,150)
        weeks=data.get('weeks',[])
        cells=''
        path=[]
        empty='#343d47' if dark else '#c1cad4'
        active='#f3f8ff' if dark else '#273444'
        for w,week in enumerate(weeks):
            for d,day in enumerate(week['contributionDays']):
                count=day['contributionCount']
                x,y=32+w*13,32+d*13
                cells+=f'<rect x="{x}" y="{y}" width="10" height="10" rx="2" fill="{ active if count else empty}" opacity="{min(1,.58+count*.08) if count else 1}"><title>{escape(day["date"])}: {count} contributions</title></rect>'
                if count: path.append((x+5,y+5))
        if not weeks: cells='<text x="32" y="65" font-size="17" class="muted">Contribution snake appears after the first workflow run.</text>'
        elif path:
            route='M'+' L'.join(f'{x},{y}' for x,y in path)
            cells+=f'<path d="{route}" fill="none" stroke="{active}" stroke-width="3" stroke-linecap="round" stroke-dasharray="8 24" class="snake"/>'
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
        summary=f"Current streak {current_streak(data['weeks'])} days (UTC, visible calendar) · Public repositories {s['repositories']} · Followers {s['followers']} · Public repository stars {s['stars']} · Contributions over the last year {s['contributions']}\n\n{data['date']}"
        readme.write_text(re.sub(r'<!-- STATS:START -->.*?<!-- STATS:END -->','<!-- STATS:START -->\n'+summary+'\n<!-- STATS:END -->',readme.read_text(),flags=re.S))
