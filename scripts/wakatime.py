"""Resumen semanal de WakaTime en ambos README.

WakaTime ya no deja leer estadísticas con la clave de API (solo sirve para los plugins).
Por eso se usa el enlace público de un gráfico compartido de lenguajes en formato JSON,
guardado en el secreto WAKATIME_SHARE_URL (WakaTime → Settings → Share → Embeddable charts).
"""
import json
import os
import re
import urllib.request

def barra(pct, ancho=25):
    llenos = round(pct / 100 * ancho)
    return '█' * llenos + '░' * (ancho - llenos)

def bloque(lang, langs):
    if not langs:
        msg = ('Las estadísticas de WakaTime aparecerán aquí cuando se conecte la cuenta.' if lang == 'es'
               else 'WakaTime stats will show up here once the account is connected.')
        return f'<!--WAKA:START-->\n<p align="center"><sub>{msg}</sub></p>\n<!--WAKA:END-->'
    cab = 'Últimos 7 días · lenguajes en WakaTime' if lang == 'es' else 'Last 7 days · languages on WakaTime'
    filas = [f'{l["name"][:16]:<16} {barra(l.get("percent", 0))} {l.get("percent", 0):5.1f} %' for l in langs[:6]]
    return '<!--WAKA:START-->\n```text\n' + cab + '\n\n' + '\n'.join(filas) + '\n```\n<!--WAKA:END-->'

def leer(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'perfil-readme/1.0', 'Accept': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            datos = json.load(r).get('data')
    except Exception as e:  # sin datos, se deja el aviso y no falla el resto del workflow
        print('WakaTime no respondió:', type(e).__name__, getattr(e, 'code', ''))
        if hasattr(e, 'read'):
            print('Respuesta:', e.read()[:300].decode('utf-8', 'replace'))
        return None
    # El gráfico compartido de lenguajes devuelve una lista; se ignora "Other" si hay más datos.
    if isinstance(datos, dict):
        datos = datos.get('languages')
    if not isinstance(datos, list):
        print('El enlace no es un gráfico de lenguajes en JSON.')
        return None
    return sorted((l for l in datos if l.get('name')), key=lambda l: -l.get('percent', 0))

def main():
    url = os.environ.get('WAKATIME_SHARE_URL', '').strip()
    langs = leer(url) if url.startswith('https://wakatime.com/share/') else None
    if url and langs is None and not url.startswith('https://wakatime.com/share/'):
        print('WAKATIME_SHARE_URL debe empezar por https://wakatime.com/share/')
    for archivo, lang in (('README.md', 'es'), ('README.en.md', 'en')):
        with open(archivo, encoding='utf-8') as f:
            s = f.read()
        s, n = re.subn(r'<!--WAKA:START-->.*?<!--WAKA:END-->', lambda _: bloque(lang, langs), s, flags=re.S)
        if n != 1:
            raise SystemExit(f'Falta el bloque WAKA en {archivo}')
        with open(archivo, 'w', encoding='utf-8', newline='') as f:
            f.write(s)

if __name__ == '__main__':
    main()
