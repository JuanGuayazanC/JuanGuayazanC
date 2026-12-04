"""Sección Proyectos: organizaciones públicas, repositorios, estrellas y la lista de Ingeniería de Sistemas.
Actualiza las tarjetas SVG y el bloque PROYECTOS de ambos README."""
import json
import os
import re
import sys
import urllib.request

USER = 'JuanGuayazanC'
LISTA = f'https://github.com/stars/{USER}/lists/ingenier%C3%ADa-de-sistemas'
F = 'font-family="Fira Code, Consolas, monospace"'
BG, CARD, GRIS = '#0d1117', '#161b22', '#8b949e'

def api(ruta):
    h = {'User-Agent': 'profile-readme', 'Accept': 'application/vnd.github+json'}
    tok = os.environ.get('GH_TOKEN')
    if tok:
        h['Authorization'] = 'Bearer ' + tok
    req = urllib.request.Request('https://api.github.com/' + ruta, headers=h)
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r), r.headers.get('Link', '')

def datos():
    orgs, _ = api(f'users/{USER}/orgs?per_page=100')
    user, _ = api(f'users/{USER}')
    _, link = api(f'users/{USER}/starred?per_page=1')
    m = re.search(r'page=(\d+)>; rel="last"', link)
    return [o['login'] for o in orgs], user['public_repos'], int(m[1]) if m else 0

def tarjeta(tipo, en, numero, color):
    textos = {
        'repos': (('Repositorios', 'proyectos, laboratorios y prácticas'), ('Repositories', 'projects, labs and practice')),
        'estrellas': (('Estrellas', 'repos que guardo como referencia'), ('Stars', 'repos I keep as reference')),
        'sistemas': (('Ingeniería de Sistemas', 'repos útiles para la carrera'), ('Systems Engineering', 'useful repos for the degree')),
    }
    titulo, sub = textos[tipo][1 if en else 0]
    cmd = {'repos': 'ls ~/repos', 'estrellas': 'gh star list', 'sistemas': 'gh list sistemas' if not en else 'gh list systems'}[tipo]
    w, h = 330, 170
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
         f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="12" fill="{BG}" stroke="{color}" stroke-opacity=".7" stroke-width="2"/>',
         f'<text x="18" y="28" {F} font-size="11" fill="{GRIS}"><tspan fill="#00c6ff">juan:~$</tspan> {cmd}</text>']
    cx, cy = 62, 98
    if tipo == 'repos':
        for k in range(3):
            s.append(f'<rect x="{cx-30+k*6}" y="{cy-22-k*8}" width="48" height="36" rx="4" fill="{CARD}" stroke="{color}" stroke-width="2">'
                     f'<animate attributeName="y" values="{cy-22-k*8};{cy-26-k*10};{cy-22-k*8}" dur="2.4s" begin="{k*.3}s" repeatCount="indefinite"/></rect>')
        s.append(f'<path d="M{cx-14},{cy+4} v-12 m0,6 c10,0 12,-6 18,-6" stroke="{color}" stroke-width="2" fill="none"/>'
                 f'<circle cx="{cx-14}" cy="{cy+6}" r="3" fill="{color}"/><circle cx="{cx+6}" cy="{cy-2}" r="3" fill="{color}"/>')
    elif tipo == 'estrellas':
        estrella = 'M0,-22 L6,-7 L22,-7 L9,3 L14,19 L0,9 L-14,19 L-9,3 L-22,-7 L-6,-7 Z'
        s.append(f'<path d="{estrella}" transform="translate({cx},{cy})" fill="{color}"><animateTransform attributeName="transform" type="scale" additive="sum" values="1;1.15;1" dur="1.8s" repeatCount="indefinite"/></path>')
        for k, (dx, dy) in enumerate(((-34, -26), (30, -30), (34, 22), (-30, 26))):
            s.append(f'<circle cx="{cx+dx}" cy="{cy+dy}" r="2.5" fill="#fff"><animate attributeName="opacity" values="0;1;0" dur="1.6s" begin="{k*.4}s" repeatCount="indefinite"/></circle>')
    else:
        s.append(f'<path d="M{cx-30},{cy-8} L{cx},{cy-22} L{cx+30},{cy-8} L{cx},{cy+6} Z" fill="{color}"/>'
                 f'<path d="M{cx-16},{cy-1} v12 c8,8 24,8 32,0 v-12" fill="{CARD}" stroke="{color}" stroke-width="2"/>'
                 f'<line x1="{cx+26}" y1="{cy-7}" x2="{cx+26}" y2="{cy+12}" stroke="{color}" stroke-width="2"/>'
                 f'<circle cx="{cx+26}" cy="{cy+14}" r="3" fill="{color}"><animate attributeName="cy" values="{cy+14};{cy+18};{cy+14}" dur="1.5s" repeatCount="indefinite"/></circle>')
    s.append(f'<text x="118" y="78" {F} font-size="15" font-weight="700" fill="#e6edf7">{titulo}</text>')
    if numero is not None:
        s.append(f'<text x="118" y="112" {F} font-size="30" font-weight="700" fill="{color}">{numero}</text>')
    s.append(f'<text x="118" y="{136 if numero is not None else 104}" {F} font-size="10.5" fill="{GRIS}">{sub}</text>')
    s.append(f'<text x="{w-18}" y="{h-14}" {F} font-size="10" fill="{color}" text-anchor="end">{"open" if en else "abrir"} ↗</text></svg>')
    return '\n'.join(s)

def bloque(en, orgs):
    suf = '.en' if en else ''
    tit = 'Organizations I am part of' if en else 'Organizaciones de las que hago parte'
    avatares = '\n'.join(f'  <a href="https://github.com/{o}"><img src="https://github.com/{o}.png?size=96" width="56" height="56" alt="{o}" title="{o}" /></a>'
                         for o in orgs)
    nota = ('A star list with repos that help with the Systems Engineering courses, in case they are useful to other students.' if en
            else 'Una lista de estrellas con repos que ayudan en las materias de Ingeniería de Sistemas, por si le sirven a otros estudiantes.')
    return (f'<!--PROYECTOS:START-->\n<p align="center"><sub>{tit}</sub></p>\n<p align="center">\n{avatares}\n</p>\n\n'
            f'<p align="center">\n'
            f'  <a href="https://github.com/{USER}?tab=repositories"><img src="assets/proyectos-repos{suf}.svg" width="32%" alt="{"Repositories" if en else "Repositorios"}" /></a>\n'
            f'  <a href="https://github.com/{USER}?tab=stars"><img src="assets/proyectos-estrellas{suf}.svg" width="32%" alt="{"Stars" if en else "Estrellas"}" /></a>\n'
            f'  <a href="{LISTA}"><img src="assets/proyectos-sistemas{suf}.svg" width="32%" alt="{"Systems Engineering list" if en else "Lista de Ingeniería de Sistemas"}" /></a>\n'
            f'</p>\n\n<p align="center"><sub>{nota}</sub></p>\n<!--PROYECTOS:END-->')

def main():
    sys.stdout.reconfigure(encoding='utf-8')
    orgs, repos, estrellas = datos()
    for en in (False, True):
        suf = '.en' if en else ''
        for tipo, num, col in (('repos', repos, '#00c6ff'), ('estrellas', estrellas, '#e3b341'), ('sistemas', None, '#3fb950')):
            with open(f'assets/proyectos-{tipo}{suf}.svg', 'w', encoding='utf-8', newline='\n') as f:
                f.write(tarjeta(tipo, en, num, col))
        archivo = 'README.en.md' if en else 'README.md'
        with open(archivo, encoding='utf-8') as f:
            s = f.read()
        s, n = re.subn(r'<!--PROYECTOS:START-->.*?<!--PROYECTOS:END-->', lambda _: bloque(en, orgs), s, flags=re.S)
        if n != 1:
            raise SystemExit(f'Falta el bloque PROYECTOS en {archivo}')
        with open(archivo, 'w', encoding='utf-8', newline='') as f:
            f.write(s)
    print(f'orgs={len(orgs)} repos={repos} estrellas={estrellas}')

if __name__ == '__main__':
    main()
