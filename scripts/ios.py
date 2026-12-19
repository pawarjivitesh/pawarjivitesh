"""Generate self-contained GitHub profile widgets. Python 3.10+, no dependencies."""
import json, os, sys, time
from datetime import date
from pathlib import Path
from html import escape
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from urllib.parse import urlencode

user = 'pawarjivitesh'
root = Path(__file__).resolve().parents[1] / 'ios'
root.mkdir(exist_ok=True)
white,gray,mint,orange,purple='#fafafa','#e1dee9','#62e6ae','#ffb04b','#c3a6ff'

def label(x,y,size,value,color=white,weight=500):
    return f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{color}">{escape(str(value))}</text>'

def line(d,c=gray,w=3):
    return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"/>'

layout={'profile':(0,0,1000,184),'queue':(0,204,490,270),'physics':(510,204,490,270),
        'tools':(0,494,1000,135),'calendar':(0,649,1000,390),'activity':(0,1059,1000,272)}
output=root/'aurora.svg'
bodies={}

def tile(name,width,height,body):
    assert layout[name][2:]==(width,height)
    bodies[name]=body

def previous(name):
    svg=output.read_text(encoding='utf8')
    bodies[name]=svg.split(f'<!--start-{name}-->',1)[1].split(f'<!--end-{name}-->',1)[0]

def dashboard():
    panels,content=[],[]
    for name,(x,y,w,h) in layout.items():
        panels.append(f'<rect x="{x+1}" y="{y+1}" width="{w-2}" height="{h-2}" rx="40"/>')
        content.append(f'<g transform="translate({x} {y})"><!--start-{name}-->{bodies[name]}<!--end-{name}--></g>')
    # Different periods keep the ripples from pulsing in unison.
    pools=[(796,196,520,8,-3,'orchid'),(106,480,480,11,-6,'ice'),
           (913,887,550,9,-2,'ice'),(285,1256,525,13,-7,'orchid')]
    waves=[]
    for x,y,r,period,delay,hue in pools:
        waves.append(f'<g transform="translate({x} {y})"><circle class="wave" r="{r}" fill="url(#{hue})" style="animation-duration:{period}s;animation-delay:{delay}s"/></g>')
    svg=f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 1331" width="1000" height="1331">
<style>
@keyframes bloom {{
  0% {{ opacity:0; transform:translate(0px,0px) scale(.15) }}
  18% {{ opacity:1 }}
  48% {{ opacity:.97; transform:translate(-35px,24px) scale(.73) }}
  100% {{ opacity:0; transform:translate(25px,-48px) scale(1.32) }}
}}
@keyframes floatGlow {{
  0%,100% {{ transform:translate(0px,0px) scale(1) }}
  28% {{ transform:translate(-92px,67px) scale(1.1) }}
  54% {{ transform:translate(25px,90px) scale(.86) }}
  82% {{ transform:translate(78px,-43px) scale(1.06) }}
}}
.wave {{ transform-origin:0 0; animation:bloom 10s linear infinite }}
.halo {{ transform-origin:0 0; animation:floatGlow 14s ease-in-out infinite }}
@media (prefers-reduced-motion:reduce) {{ .halo,.wave {{ animation:none }} .wave {{ opacity:.28 }} }}
</style>
<defs>
<clipPath id="panels">{''.join(panels)}</clipPath>
<radialGradient id="orchid">
 <stop stop-color="#ff2687" stop-opacity=".24"/>
 <stop offset=".42" stop-color="#a22aff" stop-opacity=".14"/>
 <stop offset=".61" stop-color="#8543ff" stop-opacity=".42"/>
 <stop offset=".69" stop-color="#fa3add" stop-opacity=".56"/>
 <stop offset=".72" stop-color="#ff92dd" stop-opacity=".61"/>
 <stop offset=".74" stop-color="#ff4896" stop-opacity=".40"/>
 <stop offset=".88" stop-color="#a438ff" stop-opacity=".10"/>
 <stop offset="1" stop-color="#9120ff" stop-opacity="0"/>
</radialGradient>
<radialGradient id="ice">
 <stop stop-color="#00eaca" stop-opacity=".21"/>
 <stop offset=".44" stop-color="#06b3ff" stop-opacity=".09"/>
 <stop offset=".62" stop-color="#1878ed" stop-opacity=".34"/>
 <stop offset=".70" stop-color="#1beaff" stop-opacity=".46"/>
 <stop offset=".72" stop-color="#81ffef" stop-opacity=".55"/>
 <stop offset=".75" stop-color="#468dff" stop-opacity=".36"/>
 <stop offset=".91" stop-color="#702aff" stop-opacity=".09"/>
 <stop offset="1" stop-color="#702aff" stop-opacity="0"/>
</radialGradient>
<radialGradient id="pearl">
 <stop stop-color="#a052ff" stop-opacity=".27"/>
 <stop offset=".52" stop-color="#7e36ff" stop-opacity=".16"/>
 <stop offset="1" stop-color="#861cff" stop-opacity="0"/>
</radialGradient>
<linearGradient id="glass" x2=".25" y2="1"><stop stop-color="#25232c"/><stop offset=".55" stop-color="#18181f"/><stop offset="1" stop-color="#101015"/></linearGradient>
<linearGradient id="edge" x2=".35" y2="1"><stop stop-color="#939395"/><stop offset=".48" stop-color="#464648"/><stop offset="1" stop-color="#38383a"/></linearGradient>
<linearGradient id="contact" x2="0" y2="1"><stop stop-color="#99999e"/><stop offset="1" stop-color="#55555b"/></linearGradient>
</defs>
<g fill="url(#glass)" stroke="url(#edge)" stroke-width="1.6">{''.join(panels)}</g>
<g clip-path="url(#panels)">
 <g transform="translate(555 362)"><ellipse class="halo" rx="540" ry="430" fill="url(#pearl)"/></g>
 <g transform="translate(385 1030)"><ellipse class="halo" style="animation-delay:-7s" rx="540" ry="520" fill="url(#pearl)"/></g>
 {''.join(waves)}
</g>
<g font-family="-apple-system,BlinkMacSystemFont,Helvetica Neue,Arial,sans-serif">{''.join(content)}</g>
</svg>'''
    output.write_text(svg+'\n',encoding='utf8')

def badge(x,caption,color):
    width=32+len(caption)*11
    return (f'<rect x="{x}" y="208" width="{width}" height="36" rx="18" fill="{color}" opacity=".13"/>'+
            label(x+16,233,19,caption,color,600))

def static():
    tile('profile',1000,184,'<circle cx="93" cy="92" r="58" fill="url(#contact)"/>'+
         label(65,108,45,'JP',white,600)+label(180,74,46,'Jivitesh Pawar',white,700)+
         label(181,112,25,'Computer Science & Engineering  ·  NMIET, Pune',gray)+
         label(181,147,23,'I write code, draw digital art and edit video.',gray))
    tile('queue',490,270,line('M34 37h10m-10 12h10m-10 12h10M54 37h32M54 49h24M54 61h15',mint,5)+
         label(32,111,37,'QueueCraft',white,700)+label(32,153,24,'Students take a token and track',gray)+
         label(32,185,24,'their place in line from a phone.',gray)+
         badge(32,'Node.js',mint)+badge(154,'Real-time',mint))
    tile('physics',490,270,line('M34 63Q59 2 91 60',orange,4)+'<circle cx="78" cy="42" r="8" fill="#ffb04b"/>'+
         label(32,111,37,'Physics Lab',white,700)+label(32,153,24,'Aim a slingshot and preview the',gray)+
         label(32,185,24,'flight path before you fire.',gray)+
         badge(32,'Python',orange)+badge(143,'Pygame',orange)+badge(254,'Pymunk',orange))
    body=''
    for i,(name,detail,accent,path) in enumerate([
        ('Code','C  ·  C++  ·  Python',mint,'M-13 -10l11 10-11 10M3 10h12'),
        ('Create','Canva  ·  ibis Paint X',orange,'M-13 12l3-10 18-18 8 8-18 18zM-10 2l8 8'),
        ('AI tools','Claude Code  ·  ChatGPT  ·  Gemini',purple,'M0 -16Q2 -2 15 0Q2 2 0 16Q-2 2 -15 0Q-2 -2 0 -16Z')]):
        x=[34,307,604][i]
        body+=f'<g transform="translate({x+22} 46)"><rect x="-22" y="-22" width="44" height="44" rx="13" fill="{accent}" opacity=".14"/>'+line(path,accent)+'</g>'+label(x+58,55,26,name,white,600)+label(x,105,21,detail,gray)
    tile('tools',1000,135,body)

def get(path,**params):
    req=Request('https://api.github.com/'+path+'?'+urlencode(params),headers={
        'Authorization':'Bearer '+os.environ['GITHUB_TOKEN'],'User-Agent':'pawarjivitesh-profile'})
    with urlopen(req,timeout=20) as f:
        return json.load(f)

def snapshot():
    repos=[]
    page=1
    while True:
        batch=get(f'users/{user}/repos',type='owner',per_page=100,page=page)
        repos.extend(r for r in batch if not r['private'])
        if len(batch)<100: break
        page+=1
    projects=[r for r in repos if r['name']!=user and r['size'] and r['pushed_at']]
    last=max(projects,key=lambda r:r['pushed_at'],default=None)
    commits=get('search/commits',q=f'author:{user} is:public -repo:{user}/{user}',sort='committer-date',order='desc',per_page=1)
    prs=get('search/issues',q=f'author:{user} is:pr is:public',sort='updated',order='desc',per_page=1)
    if commits['incomplete_results'] or prs['incomplete_results']:
        raise RuntimeError('Incomplete search. Keeping previous widgets.')
    c=next(iter(commits['items']),None)
    # Search can skip forks and repositories that have not been indexed.
    if not c:
        candidates=[]
        for repo in sorted(projects,key=lambda r:r['pushed_at'],reverse=True)[:20]:
            try:
                rows=get('repos/'+repo['full_name']+'/commits',author=user,per_page=1)
            except HTTPError as error:
                if error.code in (404,409): continue
                raise
            if rows:
                candidates.append(dict(rows[0],repository=repo))
        c=max(candidates,key=lambda row:row['commit']['committer']['date'],default=None)
    p=next(iter(prs['items']),None)
    return [str(len(repos)), (last['name']+' · '+last['pushed_at'][:16].replace('T',' ')+' UTC') if last else '—',
            c['repository']['name']+' · '+c['sha'][:7] if c else '—',
            p['repository_url'].split('/')[-1]+' #'+str(p['number'])+' · '+('merged' if p['pull_request'].get('merged_at') else p['state']) if p else '—']

def activity(values):
    body=line('M34 48h12l8-17 12 34 9-17h14',mint,4)+label(105,58,30,'Public activity',white,600)
    for i,(key,value) in enumerate(zip(['Repositories','Latest project push','Latest commit','Pull request'],values)):
        y=106+i*45
        if i: body+=line(f'M35 {y-30}H966','#464649',1)
        if len(value)>43: value=value[:18]+'…'+value[-23:]
        body+=label(35,y,23,key,gray)+label(316,y,23,value)
    tile('activity',1000,272,body)

def contributions():
    query = """query($login:String!) {
      user(login:$login) {
        contributionsCollection {
          totalPullRequestContributions
          contributionCalendar {
            weeks { contributionDays { date weekday contributionCount } }
          }
        }
      }
    }"""
    req=Request('https://api.github.com/graphql',
                data=json.dumps({'query':query,'variables':{'login':user}}).encode(),
                headers={'Authorization':'Bearer '+os.environ['GITHUB_TOKEN'],
                         'Content-Type':'application/json','User-Agent':'pawarjivitesh-profile'})
    with urlopen(req,timeout=20) as response:
        result=json.load(response)
    if result.get('errors'):
        raise RuntimeError(result['errors'][0]['message'])
    return result['data']['user']['contributionsCollection']

def calendar(stats):
    weeks=stats['contributionCalendar']['weeks']
    days=[day for week in weeks for day in week['contributionDays']]
    if not days:
        raise ValueError('No calendar data')
    colors=['#454549','#215943','#28865c','#36be7c','#79f4b8']
    body=line('M36 52h9l7-18 11 33 8-15h14',mint,4)+label(102,60,32,'Contributions',white,650)
    body+=label(804,58,22,'Past 12 months',gray)
    for y,day in [(134,'Mon'),(168,'Wed'),(202,'Fri')]:
        body+=label(34,y,16,day,gray)
    step=880/len(weeks)
    streak=best=active=total=0
    for col,week in enumerate(weeks):
        x=86+col*step
        for day in week['contributionDays']:
            d=date.fromisoformat(day['date'])
            if d.day==1 and col<len(weeks)-2:
                body+=label(round(x),97,17,d.strftime('%b'),gray)
            count=day['contributionCount']
            active+=int(count>0)
            total+=count
            streak=streak+1 if count else 0
            best=max(best,streak)
            level=sum(count>=threshold for threshold in (1,3,6,10))
            y=105+day['weekday']*17
            body+=f'<rect x="{x:.1f}" y="{y}" width="13.5" height="14" rx="3.6" fill="{colors[level]}"><title>{d} · {count}</title></rect>'
    body+=label(86,251,17,'Less',gray)+label(254,251,17,'More',gray)
    for i,color in enumerate(colors):
        body+=f'<rect x="{133+i*23}" y="237" width="15" height="15" rx="4" fill="{color}"/>'
    body+=line('M35 274H965','#48484a',1)
    for x,n,title,color in [(36,total,'Contributions',mint),(281,active,'Active days',white),
                            (510,best,'Best streak (days)',orange),(776,stats['totalPullRequestContributions'],'Pull requests',purple)]:
        body+=label(x,324,37,f'{n:,}',color,600)+label(x,358,22,title,gray)
    tile('calendar',1000,390,body)

def refresh(name, fetch, render):
    for attempt in range(3):
        try:
            data=fetch()
            break
        except (OSError, RuntimeError, ValueError) as error:
            if attempt<2:
                time.sleep(3 * (attempt+1))
                continue
            if not output.is_file():
                raise
            previous(name)
            print(f'::warning::Keeping previous {name} after three attempts ({type(error).__name__}).')
            return
    render(data)

if __name__=='__main__':
    static()
    if '--static' not in sys.argv:
        refresh('activity', snapshot, activity)
        refresh('calendar', contributions, calendar)
    else:
        previous('calendar')
        previous('activity')
    dashboard()
