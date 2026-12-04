"""Sección Proyectos: tarjetas que llevan a organizaciones, repositorios y listas de estrellas.
No usa la API: genera las tarjetas SVG y el bloque PROYECTOS de ambos README. Ejecutar solo si cambia el diseño."""
import re
import sys

USER = 'JuanGuayazanC'
LISTA = f'https://github.com/stars/{USER}/lists/ingenier%C3%ADa-de-sistemas'
F = 'font-family="Fira Code, Consolas, monospace"'
BG, CARD, GRIS = '#0d1117', '#161b22', '#8b949e'

TEXTOS = {  # tipo: (es, en) -> (título, línea 1, línea 2, comando)
    'organizaciones': (('Organizaciones', 'equipos y proyectos', 'en los que participo', 'gh org list'),
                       ('Organizations', 'teams and projects', 'I take part in', 'gh org list')),
    'repos': (('Repositorios', 'proyectos, laboratorios', 'y prácticas', 'ls ~/repos'),
              ('Repositories', 'projects, labs', 'and practice', 'ls ~/repos')),
    'estrellas': (('Listas de estrellas', 'Ingeniería de Sistemas y', 'otros recursos útiles', 'gh star list'),
                  ('Star lists', 'Systems Engineering and', 'other useful resources', 'gh star list')),
    'sistemas': (('Ingeniería de Sistemas', 'repos útiles para', 'las materias de la carrera', 'gh list sistemas'),
                 ('Systems Engineering', 'useful repos for', 'the degree courses', 'gh list systems')),
}

DESTACADOS = [  # nombre, enlace, color, (línea es, línea en), tecnologías
    ('Festa', 'https://github.com/Desparcha2-SWNT', '#ff7b9c', ('app de eventos · 11 microservicios', 'events app · 11 microservices'), 'Flutter · Spring · RabbitMQ · Azure'),
    ('RaceFlow', 'https://github.com/RaceFlowECI', '#00c6ff', ('carreras en tiempo real', 'real-time races'), 'Java 21 · WebSocket · Redis · Grafana'),
    ('AgentGuard', 'https://github.com/AgentGuard-FDSI', '#3fb950', ('mínimo privilegio para agentes LLM', 'least privilege for LLM agents'), 'Python · TypeScript · LLM'),
    ('TechCup Fútbol', 'https://github.com/techcup-futbol-dosw', '#e3b341', ('torneo de fútbol de la Escuela', 'the school football tournament'), 'Spring Boot · microservicios · TS'),
    ('SICEI', f'https://github.com/{USER}/SICEI-MBDA', '#a371f7', ('gestión académica en Oracle', 'academic management in Oracle'), 'SQL · PL/SQL · Astah'),
    ('POOBvsZOMBIES', f'https://github.com/{USER}/POOBvsZOMBIES-POOB', '#f0883e', ('juego de estrategia en Java', 'strategy game in Java'), 'Java · Swing · JUnit'),
]

def destacado(nombre, color, linea, tec, en):
    w, h = 330, 150
    tec = tec.replace('microservicios', 'microservices') if en else tec
    return '\n'.join([
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
        f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="12" fill="{BG}" stroke="{color}" stroke-opacity=".7" stroke-width="2"/>',
        f'<rect x="1" y="1" width="6" height="{h-2}" rx="3" fill="{color}"/>',
        f'<circle cx="300" cy="28" r="5" fill="{color}"><animate attributeName="opacity" values="1;.3;1" dur="1.6s" repeatCount="indefinite"/></circle>',
        f'<text x="24" y="42" {F} font-size="17" font-weight="700" fill="#e6edf7">{nombre}</text>',
        f'<text x="24" y="70" {F} font-size="11" fill="{GRIS}">{linea[1 if en else 0]}</text>',
        f'<text x="24" y="102" {F} font-size="10.5" fill="{color}">{tec}</text>',
        f'<text x="{w-18}" y="{h-14}" {F} font-size="10" fill="{color}" text-anchor="end">{"open" if en else "abrir"} ↗</text></svg>'])

def tarjeta(tipo, en, color):
    titulo, l1, l2, cmd = TEXTOS[tipo][1 if en else 0]
    w, h = 330, 170
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
         f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="12" fill="{BG}" stroke="{color}" stroke-opacity=".7" stroke-width="2"/>',
         f'<text x="18" y="28" {F} font-size="11" fill="{GRIS}"><tspan fill="#00c6ff">juan:~$</tspan> {cmd}</text>']
    cx, cy = 62, 98
    if tipo == 'organizaciones':
        nodos = [(cx, cy - 26), (cx - 28, cy + 16), (cx + 28, cy + 16)]
        for a in range(3):
            for b in range(a + 1, 3):
                s.append(f'<line x1="{nodos[a][0]}" y1="{nodos[a][1]}" x2="{nodos[b][0]}" y2="{nodos[b][1]}" stroke="{color}" stroke-opacity=".5" stroke-width="2"/>')
        for k, (x, y) in enumerate(nodos):
            s.append(f'<circle cx="{x}" cy="{y}" r="13" fill="{CARD}" stroke="{color}" stroke-width="2.5"/>'
                     f'<circle cx="{x}" cy="{y-3}" r="4" fill="{color}"/><path d="M{x-7},{y+8} a7,6 0 0 1 14,0" fill="{color}"/>'
                     f'<circle cx="{x}" cy="{y}" r="13" fill="none" stroke="{color}" stroke-width="2">'
                     f'<animate attributeName="r" values="13;20" dur="2s" begin="{k*.6}s" repeatCount="indefinite"/>'
                     f'<animate attributeName="opacity" values=".8;0" dur="2s" begin="{k*.6}s" repeatCount="indefinite"/></circle>')
    elif tipo == 'repos':
        for k in range(3):
            s.append(f'<rect x="{cx-30+k*6}" y="{cy-22-k*8}" width="48" height="36" rx="4" fill="{CARD}" stroke="{color}" stroke-width="2">'
                     f'<animate attributeName="y" values="{cy-22-k*8};{cy-26-k*10};{cy-22-k*8}" dur="2.4s" begin="{k*.3}s" repeatCount="indefinite"/></rect>')
        s.append(f'<path d="M{cx-14},{cy+4} v-12 m0,6 c10,0 12,-6 18,-6" stroke="{color}" stroke-width="2" fill="none"/>'
                 f'<circle cx="{cx-14}" cy="{cy+6}" r="3" fill="{color}"/><circle cx="{cx+6}" cy="{cy-2}" r="3" fill="{color}"/>')
    elif tipo == 'sistemas':
        s.append(f'<path d="M32,90 L62,76 L92,90 L62,104 Z" fill="{color}"/><path d="M46,97 v12 c8,8 24,8 32,0 v-12" fill="{CARD}" stroke="{color}" stroke-width="2"/>'
                 f'<line x1="88" y1="91" x2="88" y2="110" stroke="{color}" stroke-width="2"/><circle cx="88" cy="112" r="3" fill="{color}">'
                 f'<animate attributeName="cy" values="112;116;112" dur="1.5s" repeatCount="indefinite"/></circle>')
    else:
        estrella = 'M0,-22 L6,-7 L22,-7 L9,3 L14,19 L0,9 L-14,19 L-9,3 L-22,-7 L-6,-7 Z'
        s.append(f'<path d="{estrella}" transform="translate({cx},{cy})" fill="{color}"><animateTransform attributeName="transform" type="scale" additive="sum" values="1;1.15;1" dur="1.8s" repeatCount="indefinite"/></path>')
        for k, (dx, dy) in enumerate(((-34, -26), (30, -30), (34, 22), (-30, 26))):
            s.append(f'<circle cx="{cx+dx}" cy="{cy+dy}" r="2.5" fill="#fff"><animate attributeName="opacity" values="0;1;0" dur="1.6s" begin="{k*.4}s" repeatCount="indefinite"/></circle>')
    s.append(f'<text x="112" y="80" {F} font-size="15" font-weight="700" fill="#e6edf7">{titulo}</text>'
             f'<text x="112" y="104" {F} font-size="10.5" fill="{GRIS}">{l1}</text>'
             f'<text x="112" y="120" {F} font-size="10.5" fill="{GRIS}">{l2}</text>'
             f'<text x="{w-18}" y="{h-14}" {F} font-size="10" fill="{color}" text-anchor="end">{"open" if en else "abrir"} ↗</text></svg>')
    return '\n'.join(s)

def bloque(en):
    suf = '.en' if en else ''
    alt = (('Organizations', 'Repositories', 'Star lists') if en else ('Organizaciones', 'Repositorios', 'Listas de estrellas'))
    titulo, sub, alt_l = (('Star lists', 'Among many others:', 'Systems Engineering list') if en
                          else ('Listas de estrellas', 'Entre muchas otras:', 'Lista Ingeniería de Sistemas'))
    cab, explora = (('Featured projects', 'Explore more') if en else ('Proyectos destacados', 'Explora más'))
    tarj = ''.join(f'  <a href="{url}"><img src="assets/destacado-{i}{suf}.svg" width="32%" alt="{n}" /></a>\n'
                   for i, (n, url, *_) in enumerate(DESTACADOS))
    return (f'<!--PROYECTOS:START-->\n<h3 align="center">{cab}</h3>\n<p align="center">\n{tarj}</p>\n\n'
            f'<h3 align="center">{explora}</h3>\n<p align="center">\n'
            f'  <a href="https://github.com/{USER}"><img src="assets/proyectos-organizaciones{suf}.svg" width="32%" alt="{alt[0]}" /></a>\n'
            f'  <a href="https://github.com/{USER}?tab=repositories"><img src="assets/proyectos-repos{suf}.svg" width="32%" alt="{alt[1]}" /></a>\n'
            f'  <a href="https://github.com/{USER}?tab=stars"><img src="assets/proyectos-estrellas{suf}.svg" width="32%" alt="{alt[2]}" /></a>\n'
            f'</p>\n\n<h3 align="center">{titulo}</h3>\n<p align="center"><sub>{sub}</sub></p>\n'
            f'<p align="center">\n  <a href="{LISTA}"><img src="assets/proyectos-sistemas{suf}.svg" width="32%" alt="{alt_l}" /></a>\n</p>\n<!--PROYECTOS:END-->')

def main():
    sys.stdout.reconfigure(encoding='utf-8')
    for en in (False, True):
        suf = '.en' if en else ''
        for tipo, col in (('organizaciones', '#a371f7'), ('repos', '#00c6ff'), ('estrellas', '#e3b341'), ('sistemas', '#3fb950')):
            with open(f'assets/proyectos-{tipo}{suf}.svg', 'w', encoding='utf-8', newline='\n') as f:
                f.write(tarjeta(tipo, en, col))
        for i, (n, _, col, lin, tec) in enumerate(DESTACADOS):
            with open(f'assets/destacado-{i}{suf}.svg', 'w', encoding='utf-8', newline='\n') as f:
                f.write(destacado(n, col, lin, tec, en))
        archivo = 'README.en.md' if en else 'README.md'
        with open(archivo, encoding='utf-8') as f:
            s = f.read()
        s, n = re.subn(r'<!--PROYECTOS:START-->.*?<!--PROYECTOS:END-->', lambda _: bloque(en), s, flags=re.S)
        if n != 1:
            raise SystemExit(f'Falta el bloque PROYECTOS en {archivo}')
        with open(archivo, 'w', encoding='utf-8', newline='') as f:
            f.write(s)

if __name__ == '__main__':
    main()
