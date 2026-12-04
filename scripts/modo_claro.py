"""Genera la versión clara (*.light.svg) de las imágenes oscuras del README.

Cambia la paleta oscura de GitHub por la clara: fondos oscuros a claros, textos claros a oscuros
y acentos a tonos con buen contraste sobre blanco. Uso: python scripts/modo_claro.py [archivos...]
También envuelve las imágenes de ambos README en <picture> para que GitHub elija según el tema.
Sin argumentos convierte todas las imágenes de assets/ que no tienen versión clara propia.
"""
import glob
import os
import re
import sys

PALETA = {
    # fondos
    '#0d1117': '#ffffff', '#0b0e17': '#ffffff', '#161b22': '#f6f8fa', '#101a2e': '#f3f7fc',
    '#14233a': '#e7f0fa', '#1c2a44': '#dbe7f4', '#1f2a3d': '#e4ecf5', '#242938': '#eef1f6',
    '#2a3550': '#d3dcea', '#2b4a6f': '#b4c9e2', '#21262d': '#eaeef2', '#30363d': '#d0d7de',
    '#484f58': '#8c959f', '#4b5877': '#9aa6bd', '#231f20': '#eaeef2',
    '#0f1a2c': '#f6f8fa', '#0d1526': '#ffffff', '#06101c': '#ffffff', '#0b1220': '#ffffff',
    '#232c46': '#d3dcea', '#25324a': '#d3dcea',
    # textos
    '#e6edf7': '#1f2328', '#e6edf3': '#1f2328', '#f0f6fc': '#1f2328', '#c9d1d9': '#24292f',
    '#c9d3e6': '#32383f', '#ebebeb': '#32383f', '#8b949e': '#57606a', '#6e7681': '#6e7781',
    '#6b7ea3': '#57606a', '#8f9bb5': '#57606a', '#5b6882': '#6e7781', '#8f91a8': '#6e7781',
    '#c7d4ee': '#32383f', '#b8d4e8': '#24527a', '#f3a0b5': '#c9506f',
    # acentos
    '#00c6ff': '#0a7fc2', '#7ee8ff': '#0969da', '#00ffd0': '#1a7f72', '#0e75b6': '#0e75b6',
    '#3fb950': '#1a7f37', '#e3b341': '#9a6700', '#a371f7': '#8250df', '#ff7b9c': '#cf3a62',
    '#f78ca0': '#d1456b', '#ffc2ce': '#c9506f', '#f0883e': '#bc4c00', '#ffe08a': '#9a6700',
    '#ff5f56': '#cf222e',
}
CORTOS = {'#fff': '#1f2328', '#ffffff': '#1f2328'}  # textos o puntos blancos sobre fondo oscuro
PROPIOS = {'radar-dark', 'radar-light'}  # ya tienen versión clara hecha a mano

def convertir(svg):
    # las imágenes embebidas (íconos en base64) no se tocan
    partes = re.split(r'(data:[^"\')]+)', svg)
    for i in range(0, len(partes), 2):
        p = partes[i]
        p = re.sub(r'#(?:fff|ffffff)\b(?![0-9a-fA-F])', lambda m: CORTOS[m.group(0).lower()], p, flags=re.I)
        p = re.sub(r'#[0-9a-fA-F]{6}\b', lambda m: PALETA.get(m.group(0).lower(), m.group(0)), p)
        partes[i] = p
    return ''.join(partes)

def destino(ruta):
    return ruta[:-4] + '.light.svg'

def envolver(md):
    """Pone cada imagen propia del README en un <picture> con su versión clara (idempotente)."""
    trozos = re.split(r'(<picture>.*?</picture>)', md, flags=re.S)
    def cambio(m):
        tag, src = m.group(0), m.group(1)
        clara = destino(src)
        if not os.path.exists(clara) and 'bonsai' not in src:
            return tag
        return (f'<picture><source media="(prefers-color-scheme: light)" srcset="{clara}">{tag}</picture>')
    for i in range(0, len(trozos), 2):
        trozos[i] = re.sub(r'<img src="(assets/[^"]+?(?<!\.light)\.svg)"[^>]*>', cambio, trozos[i])
    return ''.join(trozos)

def main(rutas):
    if not rutas:
        rutas = [r for r in glob.glob('assets/**/*.svg', recursive=True)
                 if not r.endswith('.light.svg') and os.path.basename(r).split('.')[0] not in PROPIOS
                 and os.sep + 'icons' + os.sep not in r and '/icons/' not in r]
    for r in rutas:
        with open(r, encoding='utf-8') as f:
            s = f.read()
        with open(destino(r), 'w', encoding='utf-8', newline='\n') as f:
            f.write(convertir(s))
    print(f'{len(rutas)} imágenes claras generadas')
    for archivo in ('README.md', 'README.en.md'):
        with open(archivo, encoding='utf-8') as f:
            md = f.read()
        nuevo = envolver(md)
        if nuevo != md:
            with open(archivo, 'w', encoding='utf-8', newline='') as f:
                f.write(nuevo)

if __name__ == '__main__':
    main(sys.argv[1:])
