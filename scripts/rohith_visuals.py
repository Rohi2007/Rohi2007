"""Original SVG cards for Rohi2007, using only the user's public GitHub data.
Run --init for initial placeholders; Actions run normally to refresh actual data.
"""
import os, sys, json, urllib.request, urllib.parse
from pathlib import Path
from html import escape
from collections import Counter
from datetime import datetime,timezone

ROOT=Path(__file__).resolve().parents[1]
ASSETS=ROOT/'assets/v3'
OUT=ASSETS/'generated'
OUT.mkdir(parents=True,exist_ok=True)
PROJECTS=json.loads((ASSETS/'projects.json').read_text(encoding='utf-8'))
USER=os.environ.get('GITHUB_REPOSITORY_OWNER','Rohi2007')
PALETTES={
 'dark':dict(bg='#151b22',fg='#e6edf3',mut='#a0aab5',border='#34434c',bar='#2d3b41',accent='#83b7a0'),
 'light':dict(bg='#f6f8fa',fg='#20262c',mut='#505d66',border='#d0d7de',bar='#dce5e3',accent='#3c8064')
}
ICONS={
 'call':'<path d="M25 25Q15 32 28 48T52 53L57 45 47 37 40 43Q32 40 30 32L36 26 29 18Z"/>',
 'camera':'<rect x="17" y="28" width="43" height="30" rx="5"/><circle cx="38" cy="43" r="10"/><path d="M26 28l5-8h14l5 8"/>',
 'game':'<rect x="15" y="27" width="48" height="30" rx="12"/><path d="M25 42H39M32 35V49M49 38h2M55 46h2"/>',
 'calendar':'<rect x="19" y="21" width="40" height="39" rx="4"/><path d="M19 32H59M29 16V26M49 16V26M29 44l7 7 13-15"/>'
}
def text(x,y,v,size,color,bold=False,mono=False):
 return f'<text x="{x}" y="{y}" font-family="{"monospace" if mono else "sans-serif"}" font-size="{size}" font-weight="{"bold" if bold else "normal"}" fill="{color}">{escape(str(v))}</text>'
def write(name,w,h,theme,content):
 c=PALETTES[theme]
 svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><rect x="1" y="1" width="{w-2}" height="{h-2}" rx="10" fill="{c["bg"]}" stroke="{c["border"]}"/>{content}</svg>'
 (OUT/f'{name}-{theme}.svg').write_text(svg,encoding='utf-8')
def request(url,body=None):
 headers={'Accept':'application/vnd.github+json','User-Agent':'rohith-profile-visuals'}
 token=os.getenv('GH_TOKEN')
 if token:headers['Authorization']='Bearer '+token
 if body is not None:headers['Content-Type']='application/json'
 req=urllib.request.Request(url,headers=headers,data=None if body is None else json.dumps(body).encode())
 with urllib.request.urlopen(req,timeout=35) as r:return json.load(r)
def load():
 query='''query($login:String!){user(login:$login){followers{totalCount} repositories(first:100,privacy:PUBLIC,ownerAffiliations:OWNER){totalCount nodes{name isFork stargazerCount forkCount primaryLanguage{name} languages(first:20){edges{size node{name}}}}} contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}'''
 out=request('https://api.github.com/graphql',{'query':query,'variables':{'login':USER}})
 if out.get('errors'):raise RuntimeError('GitHub GraphQL query returned errors; inspect the workflow log and token access.')
 u=out['data']['user']
 repos=u['repositories']['nodes']
 if u['repositories']['totalCount']>len(repos):print('Language statistics cover the first 100 public repositories.')
 cal=u['contributionsCollection']['contributionCalendar']
 langs=Counter()
 for r in repos:
  if not r['isFork']:
   for e in r['languages']['edges']:langs[e['node']['name']]+=int(e['size'])
 days=[x for w in cal['weeks'] for x in w['contributionDays']]
 longest=run=0
 for x in days:
  run=run+1 if x['contributionCount'] else 0;longest=max(longest,run)
 current=0
 if days and days[-1]['contributionCount']==0:days=days[:-1]
 for x in reversed(days):
  if not x['contributionCount']:break
  current+=1
 return dict(repos={r['name'].casefold():r for r in repos},total=u['repositories']['totalCount'],contributions=cal['totalContributions'],stars=sum(r['stargazerCount'] for r in repos if not r['isFork']),followers=u['followers']['totalCount'],current=current,longest=longest,langs=langs)
def render(data=None):
 for theme,c in PALETTES.items():
  for p in PROJECTS:
   r=(data or {}).get('repos',{}).get(p['repo'].casefold())
   # Color icon only; body text stays legible in both themes.
   b=f'<g stroke="{p["accent"]}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" fill="none" transform="translate(8 20)">{ICONS[p["symbol"]]}</g>'
   b+=text(83,37,p['title'],21,c['fg'],True)+text(83,63,p['description'],14,c['mut'])
   if r:
    lang=(r.get('primaryLanguage') or {}).get('name','Not specified')
    b+=text(83,91,lang,13,c['accent'],mono=True)+text(83,116,f'Stars {r["stargazerCount"]}   Forks {r["forkCount"]}',13,c['mut'],mono=True)
   else:b+=text(83,104,'View repository →',13,c['accent'],mono=True)
   write('project-'+p['slug'],480,138,theme,b)
  b=text(20,32,'GitHub statistics',20,c['fg'],True)
  if data:
   for i,(label,value) in enumerate([('Contributions · past year',data['contributions']),('Public repositories',data['total']),('Followers',data['followers']),('Stars · non-fork repos',data['stars']),('Current streak · days',data['current']),('Longest streak · days',data['longest'])]):
    b+=text(20,65+i*27,label,15,c['mut'])+text(365,65+i*27,value,17,c['accent'],True)
   b+=text(20,242,'Updated '+datetime.now(timezone.utc).strftime('%Y-%m-%d'),11,c['mut'],mono=True)
  else:b+=text(20,77,'Updates after the workflow runs.',14,c['mut'])
  write('stats',450,258,theme,b)
  b=text(20,32,'Most used languages',20,c['fg'],True)
  if data and data['langs']:
   vals=data['langs'].most_common(5);tot=sum(data['langs'].values())
   for i,(lang,v) in enumerate(vals):
    pct=v/tot*100;y=65+i*34
    b+=text(20,y,lang,14,c['fg'])+text(365,y,f'{pct:.1f}%',13,c['mut'])+f'<rect x="20" y="{y+7}" width="410" height="5" rx="2" fill="{c["bar"]}"/><rect x="20" y="{y+7}" width="{410*pct/100:.2f}" height="5" rx="2" fill="{c["accent"]}"/>'
   b+=text(20,243,'Public non-fork repos · language bytes',11,c['mut'])
  else:b+=text(20,77,'Updates after the workflow runs.',14,c['mut'])
  write('languages',450,258,theme,b)
  if data is None:
   for n,label,h in [('3d','3D contribution landscape',178),('snake','Contribution snake',105)]:
    write(n,900,h,theme,text(24,35,label,20,c['fg'],True)+text(24,68,'Waiting for the first GitHub Actions update.',15,c['mut']))
if __name__=='__main__':render(None if '--init' in sys.argv else load())
