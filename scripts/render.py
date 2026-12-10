from pathlib import Path
from html import escape
import json, os, urllib.request


OUT = Path(__file__).resolve().parents[1]
Y, W, G, B, D = '#ffef14', '#f6f5ee', '#b8b8c2', '#0d0d10', '#1b1b22'
def rect(x,y,w,h,c,r=12):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{c}"/>'
def t(x,y,s,size=18,c=W,b=400,m=False):
    f='DejaVu Sans Mono,monospace' if m else 'Arial,Helvetica,sans-serif'
    return f'<text x="{x}" y="{y}" font-family="{f}" font-size="{size}" font-weight="{b}" fill="{c}">{escape(str(s))}</text>'
def mono(x,y,s,size=16,c=G,b=400):
    return t(x,y,s,size,c,b,True)
def save(name,h,body,width=960,bg=B):
    pattern='<defs><pattern id="dots" width="16" height="16" patternUnits="userSpaceOnUse"><circle cx="4" cy="4" r="1" fill="#ffffff" opacity=".045"/></pattern></defs>'
    text=f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{h}" viewBox="0 0 {width} {h}">'+pattern+rect(0,0,width,h,bg,16 if h>60 else 9)
    if h>60: text+=rect(0,0,width,h,'url(#dots)',16)
    (OUT/'img'/f'{name}.svg').write_text(text+body+'</svg>\n',encoding='utf-8')
def static():
    s='<path d="M37 62H122V79H55V142H104V117H78V100H122V159H37Z" fill="#f6f5ee"/>'+rect(94,62,28,17,Y,0)
    s+=t(160,84,"Hi, I’m",55,W,700)+rect(339,32,151,66,Y,10)+t(350,84,'Gleb',55,B,700)
    s+=mono(719,55,'@GlebMikhailov',18,Y,700)
    s+=t(160,134,'I write real-time services in TypeScript and build tools in Rust.',22)
    s+=mono(161,180,'BACKEND ENGINEER   /   DISTRIBUTED SYSTEMS   /   OPEN TO WORK',16,G)
    save('hello',222,s)
    for n,label,w in [('telegram','Telegram ↗',138),('linkedin','LinkedIn ↗',138),('email','Email ↗',108)]:
        save(n,40,mono(18,26,label,16,B if n=='telegram' else W,700),w,Y if n=='telegram' else D)
    s=t(34,52,'Tachyon',32,W,700)+mono(690,49,'RUST  /  TOKIO  /  HYPER',15,Y)
    s+=t(35,91,'An HTTP and WebSocket gateway with routing rules you can change in Rhai.',21)
    for i,(v,l) in enumerate([('73.3k','requests / second'),('4 ms','p99 latency'),('200','concurrent connections')]):
        x=34+i*302
        s+=rect(x,120,288,116,D if i else Y)+t(x+18,179,v,47,W if i else B,700)+mono(x+18,211,l,16,G if i else B)
    s+=mono(35,273,'Local benchmark  /  static response  /  no upstream service',16)
    save('tachyon',304,s)
    save('rhai',141,mono(33,39,'OPEN SOURCE',15,Y,700)+t(33,79,'Rhai for JetBrains IDEs',29,W,700)+t(33,113,'I built a syntax highlighter for the scripting language I used in Tachyon.',20,G)+rect(772,45,153,46,Y,10)+mono(790,74,'View repo ↗',17,B,700))
    s=rect(16,16,928,280,'#141419')+mono(377,46,'gleb@github ~',16)
    for x,c in [(41,'#fc6964'),(63,'#777783'),(85,Y)]:s+=rect(x,33,12,12,c,6)
    for i,(cmd,lines) in enumerate([('whoami',['Backend engineer. I’ve built WebSocket services and led a team of three.']),('cat stack.txt',['TypeScript · Node.js · NestJS · PostgreSQL · Redis · Kubernetes']),('cat now.txt',['Building a web automation service.','Looking for backend work, especially in Rust or distributed computing.'])]):
        y=86+i*71
        s+=mono(39,y,'$',19,Y,700)+mono(63,y,cmd,18,W,700)
        for j,l in enumerate(lines):s+=mono(39,y+28+26*j,l,18,G)
    save('terminal',312,s)

def activity(days):
    days=sorted(days,key=lambda d:d['date'])[-182:]
    if len(days)!=182: raise ValueError('Incomplete contribution calendar')
    counts=[d['contributionCount'] for d in days]
    peak=max(counts) or 1
    s=t(34,49,'On GitHub',29,W,700)+mono(547,46,f"{sum(counts):,} contributions  /  last 26 weeks",16,Y)
    for i,n in enumerate(counts):
        x,y=34+i//7*34,78+(i%7)*27
        c=[D,'#534f18','#948b17','#cbbf15',Y][0 if not n else max(1,round(4*(n/peak)**0.5))]
        s+=rect(x,y,30,23,c,5)
    s+=mono(35,296,days[0]['date'],15)+mono(819,296,days[-1]['date'],15)
    save('activity',321,s)
    path=OUT/'README.md'
    raw=path.read_text(encoding='utf-8')
    a,b='<!-- activity:start -->','<!-- activity:end -->'
    path.write_text(raw.split(a)[0]+a+'\n![GitHub contributions over the last 26 weeks](./img/activity.svg)\n'+b+raw.split(b)[1],encoding='utf-8')

if __name__=='__main__':
    static()
    if os.getenv('GH_TOKEN'):
        query='query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}'
        body=json.dumps({'query':query,'variables':{'login':os.environ['GITHUB_REPOSITORY_OWNER']}}).encode()
        req=urllib.request.Request('https://api.github.com/graphql',body,{'Authorization':'Bearer '+os.environ['GH_TOKEN'],'Content-Type':'application/json'})
        with urllib.request.urlopen(req,timeout=30) as f:
            weeks=json.load(f)['data']['user']['contributionsCollection']['contributionCalendar']['weeks']
        activity([day for week in weeks for day in week['contributionDays']])
