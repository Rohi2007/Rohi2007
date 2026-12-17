"""Generate a self-hosted SVG of public GitHub activity."""
import json, os, html, urllib.request
from pathlib import Path
from datetime import datetime, timezone
user=os.environ.get('GITHUB_REPOSITORY_OWNER','Rohi2007')
query='''query($login:String!){user(login:$login){repositories(privacy:PUBLIC,ownerAffiliations:OWNER){totalCount} followers{totalCount} contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{contributionCount}}}}}}'''
req=urllib.request.Request('https://api.github.com/graphql',data=json.dumps({'query':query,'variables':{'login':user}}).encode(),headers={'Authorization':'Bearer '+os.environ['GH_TOKEN'],'Content-Type':'application/json','User-Agent':'profile-activity'})
with urllib.request.urlopen(req,timeout=25) as r: result=json.load(r)
if result.get('errors'): raise RuntimeError(result['errors'])
u=result['data']['user']; cal=u['contributionsCollection']['contributionCalendar']
header='<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="200" viewBox="0 0 1120 200" role="img" aria-label="GitHub activity"><rect width="1120" height="200" rx="12" fill="#0b1017"/>'
parts=[header,'<text x="30" y="33" font-family="monospace" font-size="16" fill="#67c2da">GITHUB / ACTIVITY</text>']
for i,(label,value) in enumerate([('Contributions · last year',cal['totalContributions']),('Public repositories',u['repositories']['totalCount']),('Followers',u['followers']['totalCount'])]):
 x=30+i*180
 parts.append(f'<text x="{x}" y="85" font-family="sans-serif" font-size="34" font-weight="bold" fill="#f0f4f6">{value}</text><text x="{x}" y="108" font-family="sans-serif" font-size="13" fill="#9caab3">{html.escape(label)}</text>')
colors=['#212d35','#214454','#32778b','#54a7bb','#e7ae64']
for x,week in enumerate(cal['weeks'][-52:]):
 for y,day in enumerate(week['contributionDays']):
  n=day['contributionCount']; level=0 if n==0 else 1 if n<=2 else 2 if n<=5 else 3 if n<=10 else 4
  parts.append(f'<rect x="{570+x*10}" y="{43+y*11}" width="8" height="8" rx="1" fill="{colors[level]}"/>')
parts.append(f'<text x="30" y="169" font-family="monospace" font-size="13" fill="#9caab3">Updated {datetime.now(timezone.utc):%Y-%m-%d} UTC</text></svg>')
Path('assets/activity.svg').write_text(''.join(parts),encoding='utf-8')
