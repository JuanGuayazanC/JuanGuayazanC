import collections, json, os, re, urllib.request

USER = 'JuanGuayazanC'

def api(path):
    headers = {'User-Agent': 'profile-readme'}
    if os.environ.get('GH_TOKEN'):
        headers['Authorization'] = 'Bearer ' + os.environ['GH_TOKEN']
    return json.load(urllib.request.urlopen(urllib.request.Request('https://api.github.com/' + path, headers=headers)))

ALL = ['Python', 'Java', 'R', 'C', 'C++', 'C#', 'Go', 'Haskell', 'JavaScript', 'TypeScript', 'HTML', 'CSS',
       'PHP', 'Bash', 'SQL', 'PL/SQL', 'Assembly', 'LaTeX', 'Prolog', 'XML']
ICONS = {'Python': 'python', 'Java': 'java', 'R': 'r', 'C': 'c', 'C++': 'cpp', 'C#': 'cs', 'Go': 'go',
         'Haskell': 'haskell', 'JavaScript': 'js', 'TypeScript': 'ts', 'HTML': 'html', 'CSS': 'css', 'PHP': 'php',
         'Bash': 'bash', 'SQL': 'sql', 'PL/SQL': 'plsql', 'Assembly': 'assembly', 'LaTeX': 'latex', 'Prolog': 'prolog', 'XML': 'xml'}

def icon(name, x, y, size=36):
    # el SVG se copia dentro: como imagen incrustada GitHub no lo dibuja
    key = ICONS[name]
    with open(f'assets/icons/{key}.svg', encoding='utf-8') as f:
        svg = f.read()
    svg = svg[svg.index('<svg'):]
    # ids y clases unicos por icono para que no choquen entre si
    for old in set(re.findall(r'\sid="([^"]+)"', svg)):
        new = f'{key}-{old}'
        svg = svg.replace(f'id="{old}"', f'id="{new}"').replace(f'url(#{old})', f'url(#{new})').replace(f'href="#{old}"', f'href="#{new}"')
    for old in set(c for v in re.findall(r'class="([^"]+)"', svg) for c in v.split()):
        svg = re.sub(rf'\.{re.escape(old)}', f'.{key}-{old}', svg)
    svg = re.sub(r'class="([^"]+)"', lambda m: 'class="' + ' '.join(f'{key}-{c}' for c in m[1].split()) + '"', svg)
    end = svg.index('>')
    head = re.sub(r'\s(width|height|x|y)="[^"]*"', '', svg[:end])
    return f'<svg x="{x}" y="{y}" width="{size}" height="{size}"' + head[4:] + svg[end:]

ALIAS = {'TeX': 'LaTeX', 'PLSQL': 'PL/SQL', 'PLpgSQL': 'SQL', 'TSQL': 'SQL', 'Shell': 'Bash'}

repos, size = collections.Counter(), collections.Counter()
for r in api(f'users/{USER}/repos?per_page=100&type=owner'):
    if r['fork']:
        continue
    found = collections.Counter()
    for name, n in api(f"repos/{r['full_name']}/languages").items():
        found[ALIAS.get(name, name)] += n
    for name, n in found.items():
        repos[name] += 1
        size[name] += n

order = sorted(ALL, key=lambda k: (-repos[k], -size[k]))
top = max(repos[k] for k in ALL) or 1
F = 'font-family="ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"'
s = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1100 490" width="1100" height="490" role="img" '
     'aria-label="Lenguajes ordenados por uso: ' + ', '.join(order) + '">',
     '<rect width="1100" height="490" rx="14" fill="#0d1117"/>',
     f'<text x="40" y="40" {F} font-size="18" fill="#e6edf7"><tspan fill="#00c6ff">juan:~$</tspan> ./reproducir --lenguajes</text>']
for i, k in enumerate(order):
    row, col = divmod(i, 10)
    cols = 10 if row == 0 else len(order) - 10
    x = (1100 - cols * 104) // 2 + col * 104 + 14
    base = 200 + row * 210
    n = max(1, round(repos[k] / top * 12))
    h = n * 11
    for j in range(12):
        s.append(f'<rect x="{x}" y="{base - 8 - j * 11}" width="76" height="8" rx="2" fill="#14233a"/>')
    ys = [base + 1 - round(h * f) for f in (1, .55, .88, .4, 1)]
    hs = [round(h * f) for f in (1, .55, .88, .4, 1)]
    dur = 0.9 + (i * 0.17) % 0.7
    s.append(f'<clipPath id="c{i}"><rect x="{x}" width="76" y="{ys[0]}" height="{hs[0]}">'
             f'<animate attributeName="y" values="{";".join(map(str, ys))}" dur="{dur:.2f}s" repeatCount="indefinite"/>'
             f'<animate attributeName="height" values="{";".join(map(str, hs))}" dur="{dur:.2f}s" repeatCount="indefinite"/>'
             f'</rect></clipPath><g clip-path="url(#c{i})">')
    for j in range(n):
        color = '#00ffd0' if j > 8 else '#00c6ff' if j > 3 else '#0e75b6'
        s.append(f'<rect x="{x}" y="{base - 8 - j * 11}" width="76" height="8" rx="2" fill="{color}"/>')
    s.append(f'</g>{icon(k, x + 20, base + 10)}'
             f'<text x="{x + 38}" y="{base + 64}" {F} font-size="14" font-weight="700" fill="#e6edf7" text-anchor="middle">{k}</text>')
s.append('</svg>')
svg = '\n'.join(s)
open('assets/ecualizador.svg', 'w', encoding='utf-8').write(svg)
open('assets/ecualizador.en.svg', 'w', encoding='utf-8').write(
    svg.replace('./reproducir --lenguajes', './play --languages').replace('Lenguajes ordenados por uso', 'Languages sorted by usage'))
print(', '.join(f'{k}:{repos[k]}' for k in order))
