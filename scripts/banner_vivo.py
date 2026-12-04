import json, re, urllib.request
USER='JuanGuayazanC'
req=urllib.request.Request(f'https://api.github.com/users/{USER}/repos?sort=pushed&per_page=30',headers={'User-Agent':'profile-banner'})
repos=json.load(urllib.request.urlopen(req))
name=next(r['name'] for r in repos if not r['fork'] and r['name']!=USER)
if len(name)>24: name=name[:23].rstrip('-_')+'…'
for path,verb in (('assets/banner.svg','Construyendo'),('assets/banner.en.svg','Building')):
    s=open(path,encoding='utf-8').read()
    s,n=re.subn(r'(>(?:status|estado):</tspan><tspan[^>]*>)[^<]*(</tspan>)',lambda m:m[1]+f' {verb} {name}'+m[2],s)
    assert n==1,'no se encontró el estado en '+path
    open(path,'w',encoding='utf-8',newline='').write(s)
print(name)
