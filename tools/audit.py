import re,glob,json,os,html
D='dist'; pages=[p for p in glob.glob(D+'/**/*.html',recursive=True)]; T={};bad=0
ids={}
for p in pages: ids[p]=set(re.findall(r'id="([^"]+)"',open(p).read()))
for p in sorted(pages):
    s=open(p).read(); t=html.unescape(re.search('<title>(.*?)</title>',s)[1]); d=html.unescape(re.search('name="description" content="(.*?)"',s)[1]); h=len(re.findall('<h1',s)); e=[]
    if len(t)>65: e.append(f'title {len(t)}')
    if not 60<=len(d)<=175 and '404' not in p: e.append(f'desc {len(d)}')
    if h!=1: e.append(f'h1 {h}')
    if t in T: e.append('dup title')
    T[t]=1
    for i in re.findall('<img[^>]*>',s):
        if 'alt="' not in i or 'width=' not in i: e.append('img '+i[:80])
    for u in set(re.findall(r'(?:href|src|data-img)="(/[^"]*)"',s)+[x.strip().split()[0] for v in re.findall(r'srcset="([^"]*)"',s) for x in v.split(',')]):
        a,_,x=u.partition('#'); f=D+a+('index.html' if a.endswith('/') else '')
        if not os.path.exists(f): e.append('missing '+u)
        elif x and x not in ids.get(f,()): e.append('anchor '+u)
    for x in re.findall(r'href="#([^"]+)"',s):
        if x not in ids[p]: e.append('anchor #'+x)
    g=json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>',s)[1])['@graph']
    lv=[int(x) for x in re.findall('<h([1-6])',s)]
    if any(b>a+1 for a,b in zip(lv,lv[1:])): e.append('heading jump')
    words=len(re.sub('<[^>]+>',' ',re.search('<main.*?</main>',s,re.S)[0]).split())
    print(p[5:-11] or '/',len(t),len(d),words,'w',[x['@type'] for x in g][3:],e or 'ok'); bad+=bool(e)
print('pages with issues',bad)
