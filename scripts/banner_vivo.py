import json, re, sys, urllib.request
USER='JuanGuayazanC'
req=urllib.request.Request(f'https://api.github.com/users/{USER}/repos?sort=pushed&per_page=30',headers={'User-Agent':'profile-banner'})
repos=json.load(urllib.request.urlopen(req))
name=next(r['name'] for r in repos if not r['fork'] and r['name']!=USER)
if len(name)>24: name=name[:23].rstrip('-_')+'…'
path=sys.argv[1] if len(sys.argv)>1 else 'assets/banner.svg'
s=open(path,encoding='utf-8').read()
s,n=re.subn(r'(>status:</tspan><tspan[^>]*>)[^<]*(</tspan>)',lambda m:m[1]+f' Construyendo {name} · Monitoría'+m[2],s)
assert n==1,'no se encontró status:'
open(path,'w',encoding='utf-8',newline='').write(s)
print(name)
