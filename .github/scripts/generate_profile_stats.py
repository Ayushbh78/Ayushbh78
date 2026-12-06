#!/usr/bin/env python3
"""Builds gold/red themed GitHub analytics SVGs into ./assets using the GitHub GraphQL API.
Uses only the Python standard library. Run with --placeholder to write 'syncing' images without any API call."""
import datetime, json, os, sys, urllib.request
from xml.sax.saxutils import escape

BG="#080405"; PANEL="#12090b"; RED="#c4161c"; RED2="#e5232b"; GOLD="#d4a62a"; GOLDL="#f3d98b"; GOLDD="#8a5f12"; TXT="#efe6d2"; MUTE="#a89a80"
FONT="'Segoe UI', Helvetica, Arial, sans-serif"; MONO="'Courier New', Consolas, monospace"
SHADES=["#f3d98b","#d4a62a","#b8791a","#e5232b","#c4161c","#7a0f13"]
ASSETS=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","..","assets")

DEFS=f'''<defs>
<pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse"><path d="M40 0H0V40" fill="none" stroke="{GOLD}" stroke-opacity="0.08"/></pattern>
<linearGradient id="name" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{GOLDL}"/><stop offset="0.5" stop-color="{GOLD}"/><stop offset="1" stop-color="{RED2}"/></linearGradient>
<linearGradient id="scan" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{RED}" stop-opacity="0"/><stop offset="0.5" stop-color="{GOLDL}" stop-opacity="0.85"/><stop offset="1" stop-color="{RED}" stop-opacity="0"/></linearGradient>
<radialGradient id="gl" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="{RED}" stop-opacity="0.45"/><stop offset="1" stop-color="{RED}" stop-opacity="0"/></radialGradient>
</defs>'''

def corners(w,h,m=8,l=18):
    return (f'<g stroke="{GOLD}" stroke-width="2" fill="none"><path d="M{m} {m+l} V{m} H{m+l}"/><path d="M{w-m-l} {m} H{w-m} V{m+l}"/>'
            f'<path d="M{m} {h-m-l} V{h-m} H{m+l}"/><path d="M{w-m-l} {h-m} H{w-m} V{h-m-l}"/></g>')

def frame(w,h,body,title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{DEFS}'
            f'<rect width="{w}" height="{h}" rx="12" fill="{BG}"/><rect width="{w}" height="{h}" rx="12" fill="url(#grid)"/>'
            f'<ellipse cx="{w*0.15}" cy="{h*0.2}" rx="{w*0.5}" ry="{h*0.6}" fill="url(#gl)"/>'
            f'<text x="26" y="38" font-family="{MONO}" font-size="13" fill="{RED2}" letter-spacing="4">{title}</text>'
            f'{body}'
            f'<rect x="0" y="0" width="{w}" height="2" fill="url(#scan)"><animate attributeName="y" values="0;{h}" dur="6s" repeatCount="indefinite"/></rect>'
            f'{corners(w,h)}</svg>')

def fmt(n):
    if n is None: return "--"
    return f"{n/1000:.1f}k" if n>=10000 else f"{n:,}"

def ring(cx,cy,r,big,small,dur=12):
    return (f'<g transform="translate({cx},{cy})">'
            f'<circle r="{r}" fill="none" stroke="{GOLD}" stroke-opacity="0.35" stroke-width="2"/>'
            f'<circle r="{r}" fill="none" stroke="{RED2}" stroke-width="5" stroke-dasharray="{r*1.2:.0f} {r*5:.0f}" stroke-linecap="round"><animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="{dur}s" repeatCount="indefinite"/></circle>'
            f'<circle r="{r-12}" fill="none" stroke="{GOLD}" stroke-width="2" stroke-dasharray="3 8"><animateTransform attributeName="transform" type="rotate" from="360" to="0" dur="{dur*2}s" repeatCount="indefinite"/></circle>'
            f'<text y="6" text-anchor="middle" font-family="{FONT}" font-weight="800" font-size="30" fill="url(#name)">{big}</text>'
            f'<text y="{r*0.5:.0f}" text-anchor="middle" font-family="{MONO}" font-size="9" fill="{MUTE}" letter-spacing="1">{small}</text></g>')

def stats_svg(d,pending):
    rows=[("TOTAL STARS",d["stars"]),("COMMITS (1 YEAR)",d["commits"]),("PULL REQUESTS",d["prs"]),("ISSUES",d["issues"]),("PUBLIC REPOS",d["repos"]),("FOLLOWERS",d["followers"]),("FORKS",d["forks"])]
    b=""
    for i,(k,v) in enumerate(rows):
        y=70+i*26
        b+=(f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" begin="{0.15*i:.2f}s" dur="0.6s" fill="freeze"/>'
            f'<path d="M30 {y-4} l5 5 l-5 5 l-5 -5 Z" fill="{RED2}"/>'
            f'<text x="46" y="{y+5}" font-family="{MONO}" font-size="13" fill="{GOLD}" letter-spacing="1">{k}</text>'
            f'<text x="290" y="{y+5}" text-anchor="end" font-family="{FONT}" font-weight="700" font-size="16" fill="{TXT}">{fmt(v)}</text></g>')
    b+=ring(398,128,62,fmt(d["total"]),"CONTRIBS")
    return frame(490,275,b+(f'<text x="26" y="262" font-family="{MONO}" font-size="11" fill="{MUTE}">{"AWAITING FIRST SYNC" if pending else "LAST 12 MONTHS - AUTO UPDATED"}</text>'),"// GITHUB STATS")

def lang_svg(d,pending):
    langs=d["langs"]; b=""
    if not langs:
        b+=f'<rect x="26" y="66" width="438" height="16" rx="8" fill="#241416"/><text x="26" y="120" font-family="{MONO}" font-size="13" fill="{MUTE}">{"AWAITING FIRST SYNC" if pending else "NO LANGUAGE DATA YET"}</text>'
    else:
        total=sum(s for _,s,_ in langs[:6]) or 1
        b+=f'<clipPath id="bar"><rect x="26" y="66" width="438" height="16" rx="8"/></clipPath><rect x="26" y="66" width="438" height="16" rx="8" fill="#241416"/><g clip-path="url(#bar)">'
        x=26
        for i,(n,s,_) in enumerate(langs[:6]):
            w=438*s/total
            b+=f'<rect x="{x:.1f}" y="66" width="0" height="16" fill="{SHADES[i]}"><animate attributeName="width" from="0" to="{w:.1f}" begin="{0.2*i:.1f}s" dur="0.8s" fill="freeze"/></rect>'
            x+=w
        b+='</g>'
        for i,(n,s,_) in enumerate(langs[:6]):
            col=i%2; row=i//2; lx=26+col*225; ly=118+row*44
            b+=(f'<rect x="{lx}" y="{ly-10}" width="12" height="12" rx="3" fill="{SHADES[i]}"/>'
                f'<text x="{lx+20}" y="{ly}" font-family="{FONT}" font-weight="600" font-size="15" fill="{TXT}">{escape(n)}</text>'
                f'<text x="{lx+20}" y="{ly+18}" font-family="{MONO}" font-size="12" fill="{GOLD}">{100*s/total:.1f}%</text>')
    return frame(490,275,b,"// TOP LANGUAGES")

RANKS=["-","C","B","A","S"]
def rank(v,th):
    if v is None: return "-"
    return RANKS[sum(1 for t in th if v>=t)]

def trophies_svg(d,pending):
    items=[("STARS",d["stars"],[1,10,50,200]),("COMMITS",d["commits"],[10,100,500,1500]),("FOLLOWERS",d["followers"],[1,10,50,200]),
           ("REPOS",d["repos"],[1,5,15,30]),("PULL REQ",d["prs"],[1,10,50,150]),("ISSUES",d["issues"],[1,5,20,60]),("CONTRIB",d["total"],[10,150,500,1500])]
    b=""; step=1000/len(items)
    for i,(k,v,th) in enumerate(items):
        cx=step*i+step/2; cy=100; r=r_=44; rk=rank(v,th)
        pts=" ".join(f"{cx+r*__import__('math').cos(__import__('math').radians(60*j-90)):.1f},{cy+r*__import__('math').sin(__import__('math').radians(60*j-90)):.1f}" for j in range(6))
        hot = rk in ("A","S")
        b+=(f'<g><polygon points="{pts}" fill="{PANEL}" stroke="{GOLD if rk!="-" else "#4a3a2a"}" stroke-width="2.5"/>'
            f'<polygon points="{pts}" fill="none" stroke="{RED2}" stroke-width="2" stroke-dasharray="20 240"><animate attributeName="stroke-dashoffset" values="0;-260" dur="{4+i*0.5:.1f}s" repeatCount="indefinite"/></polygon>'
            f'<text x="{cx}" y="{cy+12}" text-anchor="middle" font-family="{FONT}" font-weight="800" font-size="34" fill="{"url(#name)" if rk!="-" else MUTE}">{rk}'
            + (f'<animate attributeName="opacity" values="1;0.65;1" dur="2.4s" repeatCount="indefinite"/>' if hot else '') +
            f'</text>'
            f'<text x="{cx}" y="{cy+66}" text-anchor="middle" font-family="{MONO}" font-size="12" fill="{GOLD}" letter-spacing="2">{k}</text>'
            f'<text x="{cx}" y="{cy+86}" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="16" fill="{TXT}">{fmt(v)}</text></g>')
    return frame(1000,215,b,"// ACHIEVEMENTS")

def streak_svg(d,pending):
    blocks=[("TOTAL CONTRIBUTIONS",fmt(d["total"]),"LAST 12 MONTHS"),("CURRENT STREAK",fmt(d["cur"]),"DAYS"),("LONGEST STREAK",fmt(d["best"]),"DAYS")]
    b=""
    for i,(k,v,sub) in enumerate(blocks):
        cx=167+i*333
        if i==1: b+=ring(cx,98,52,v,sub,10)
        else: b+=(f'<text x="{cx}" y="100" text-anchor="middle" font-family="{FONT}" font-weight="800" font-size="40" fill="url(#name)">{v}</text>'
                  f'<text x="{cx}" y="124" text-anchor="middle" font-family="{MONO}" font-size="11" fill="{MUTE}" letter-spacing="2">{sub}</text>')
        b+=f'<text x="{cx}" y="176" text-anchor="middle" font-family="{MONO}" font-size="13" fill="{GOLD}" letter-spacing="3">{k}</text>'
        if i<2: b+=f'<line x1="{cx+166}" y1="60" x2="{cx+166}" y2="170" stroke="{GOLD}" stroke-opacity="0.35"/>'
    return frame(1000,200,b,"// CONTRIBUTION STREAK")


LC_USER=os.environ.get("LC_USER","aayushbhardwaj7466")

def leet_svg(lc,pending):
    lc=lc or {}
    tot=lc.get("total"); e=lc.get("Easy"); m=lc.get("Medium"); h=lc.get("Hard")
    note="AWAITING FIRST SYNC" if pending else ("LIVE FROM LEETCODE - AUTO UPDATED" if tot is not None else "LEETCODE SYNC FAILED - WILL RETRY")
    b=(f'<text x="26" y="86" font-family="{FONT}" font-weight="800" font-size="30" fill="url(#name)" letter-spacing="3">@{escape(LC_USER)}</text>'
       f'<text x="26" y="112" font-family="{MONO}" font-size="12" fill="{MUTE}" letter-spacing="1">PROBLEM SOLVING PROFILE</text>'
       f'<text x="26" y="168" font-family="{MONO}" font-size="11" fill="{MUTE}">{note}</text>')
    b+=ring(560,110,62,fmt(tot),"SOLVED",12)
    base=[("EASY",e,GOLDL),("MEDIUM",m,GOLD),("HARD",h,RED2)]
    mx=max([v for _,v,_ in base if v] or [1])
    for i,(k,v,c) in enumerate(base):
        y=66+i*40; wd=0 if not v else max(8,int(260*v/mx))
        b+=(f'<text x="680" y="{y}" font-family="{MONO}" font-size="12" fill="{GOLD}" letter-spacing="2">{k}</text>'
            f'<text x="960" y="{y}" text-anchor="end" font-family="{FONT}" font-weight="700" font-size="16" fill="{TXT}">{fmt(v)}</text>'
            f'<rect x="680" y="{y+8}" width="280" height="8" rx="4" fill="#241416"/>'
            f'<rect x="680" y="{y+8}" width="0" height="8" rx="4" fill="{c}"><animate attributeName="width" from="0" to="{wd}" begin="{0.2*i:.1f}s" dur="0.9s" fill="freeze"/></rect>')
    return frame(1000,200,b,"// LEETCODE STATS")

def fetch_leetcode():
    q="query($u:String!){matchedUser(username:$u){submitStatsGlobal{acSubmissionNum{difficulty count}}}}"
    try:
        req=urllib.request.Request("https://leetcode.com/graphql",data=json.dumps({"query":q,"variables":{"u":LC_USER}}).encode(),
            headers={"Content-Type":"application/json","Referer":"https://leetcode.com","User-Agent":"Mozilla/5.0"})
        with urllib.request.urlopen(req,timeout=30) as r: res=json.load(r)
        out={x["difficulty"]:x["count"] for x in res["data"]["matchedUser"]["submitStatsGlobal"]["acSubmissionNum"]}
        return {"total":out.get("All"),"Easy":out.get("Easy"),"Medium":out.get("Medium"),"Hard":out.get("Hard")}
    except Exception as ex:
        print("LeetCode fetch failed:",ex); return None

def api(path,token):
    req=urllib.request.Request("https://api.github.com"+path,headers={"Authorization":f"Bearer {token}","Accept":"application/vnd.github+json","User-Agent":"profile-analytics"})
    with urllib.request.urlopen(req,timeout=60) as r: return json.load(r)

def fetch_rest(login,token):
    u=api(f"/users/{login}",token); repos=[]
    for pg in (1,2,3):
        chunk=api(f"/users/{login}/repos?per_page=100&type=owner&page={pg}",token)
        repos+=[r for r in chunk if not r.get("fork")]
        if len(chunk)<100: break
    lang={}
    for r in repos:
        if r.get("language"): lang[r["language"]]=lang.get(r["language"],0)+max(r.get("size",1),1)
    return dict(stars=sum(r["stargazers_count"] for r in repos),forks=sum(r["forks_count"] for r in repos),repos=u["public_repos"],followers=u["followers"],
        prs=None,issues=None,commits=None,total=None,cur=None,best=None,langs=sorted(((n,sz,None) for n,sz in lang.items()),key=lambda x:-x[1]))

QUERY="""query($login:String!){user(login:$login){
 followers{totalCount}
 pullRequests{totalCount}
 issues{totalCount}
 repositories(ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC,first:100,orderBy:{field:PUSHED_AT,direction:DESC}){
  totalCount
  nodes{stargazerCount forkCount languages(first:10,orderBy:{field:SIZE,direction:DESC}){edges{size node{name color}}}}}
 contributionsCollection{totalCommitContributions contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}
}}"""

def fetch(login,token):
    req=urllib.request.Request("https://api.github.com/graphql",data=json.dumps({"query":QUERY,"variables":{"login":login}}).encode(),
        headers={"Authorization":f"Bearer {token}","Content-Type":"application/json","User-Agent":"profile-analytics"})
    with urllib.request.urlopen(req,timeout=60) as r: res=json.load(r)
    if "errors" in res or not res.get("data",{}).get("user"): raise SystemExit("GitHub API error: "+json.dumps(res)[:800])
    u=res["data"]["user"]; repos=u["repositories"]["nodes"]
    lang={}
    for rp in repos:
        for e in rp["languages"]["edges"]:
            n=e["node"]["name"]; lang[n]=lang.get(n,0)+e["size"]
    langs=sorted(((n,s,None) for n,s in lang.items()),key=lambda x:-x[1])
    days=[x for w in u["contributionsCollection"]["contributionCalendar"]["weeks"] for x in w["contributionDays"]]
    days.sort(key=lambda x:x["date"])
    best=run=0
    for x in days:
        run=run+1 if x["contributionCount"]>0 else 0; best=max(best,run)
    cur=0; i=len(days)-1
    if i>=0 and days[i]["contributionCount"]==0: i-=1   # today may not have contributions yet
    while i>=0 and days[i]["contributionCount"]>0: cur+=1; i-=1
    return dict(stars=sum(r["stargazerCount"] for r in repos),forks=sum(r["forkCount"] for r in repos),repos=u["repositories"]["totalCount"],
        followers=u["followers"]["totalCount"],prs=u["pullRequests"]["totalCount"],issues=u["issues"]["totalCount"],
        commits=u["contributionsCollection"]["totalCommitContributions"],total=u["contributionsCollection"]["contributionCalendar"]["totalContributions"],
        cur=cur,best=best,langs=langs)

def main():
    pending="--placeholder" in sys.argv
    lc=None
    if "--sample" in sys.argv:
        d=dict(stars=42,forks=7,repos=18,followers=35,prs=23,issues=9,commits=480,total=612,cur=12,best=41,
               langs=[("Python",52000,None),("Jupyter Notebook",31000,None),("JavaScript",14000,None),("C++",9000,None),("HTML",5000,None),("CSS",3000,None)])
        lc={"total":210,"Easy":120,"Medium":80,"Hard":10}
    elif pending:
        d=dict(stars=None,forks=None,repos=None,followers=None,prs=None,issues=None,commits=None,total=None,cur=None,best=None,langs=[])
    else:
        user=os.environ["GH_USER"]; token=os.environ["GITHUB_TOKEN"]
        try: d=fetch(user,token)
        except BaseException as ex:
            print("GraphQL failed, using REST fallback:",ex); d=fetch_rest(user,token)
        lc=fetch_leetcode()
    os.makedirs(ASSETS,exist_ok=True)
    for name,fn in (("stats",stats_svg),("languages",lang_svg),("streak",streak_svg),("trophies",trophies_svg)):
        open(os.path.join(ASSETS,f"{name}.svg"),"w",encoding="utf-8").write(fn(d,pending))
    open(os.path.join(ASSETS,"leetcode.svg"),"w",encoding="utf-8").write(leet_svg(lc,pending))
    print("wrote analytics SVGs")
if __name__=="__main__": main()
