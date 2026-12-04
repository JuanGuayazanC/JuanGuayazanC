"""Resumen semanal de WakaTime en ambos README. Necesita el secreto WAKATIME_API_KEY."""
import base64
import json
import os
import re
import urllib.request

def barra(pct, ancho=25):
    llenos = round(pct / 100 * ancho)
    return '█' * llenos + '░' * (ancho - llenos)

def bloque(lang, datos):
    if not datos:
        msg = ('Las estadísticas de WakaTime aparecerán aquí cuando se conecte la cuenta.' if lang == 'es'
               else 'WakaTime stats will show up here once the account is connected.')
        return f'<!--WAKA:START-->\n<p align="center"><sub>{msg}</sub></p>\n<!--WAKA:END-->'
    total = datos.get('human_readable_total', '0 mins')
    cab = f'Últimos 7 días · {total}' if lang == 'es' else f'Last 7 days · {total}'
    filas = [f'{l["name"][:14]:<14} {l.get("text", ""):<16} {barra(l.get("percent", 0))} {l.get("percent", 0):5.1f} %'
             for l in datos.get('languages', [])[:6]]
    return '<!--WAKA:START-->\n```text\n' + cab + '\n\n' + '\n'.join(filas or ['—']) + '\n```\n<!--WAKA:END-->'

def main():
    clave = os.environ.get('WAKATIME_API_KEY', '').strip()
    datos = None
    if clave:
        req = urllib.request.Request('https://wakatime.com/api/v1/users/current/stats/last_7_days',
                                     headers={'Authorization': 'Basic ' + base64.b64encode(clave.encode()).decode(),
                                              'User-Agent': 'perfil-readme/1.0', 'Accept': 'application/json'})
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                datos = json.load(r).get('data')
        except Exception as e:  # sin datos, se deja el aviso y no falla el resto del workflow
            print('WakaTime no respondió:', type(e).__name__, getattr(e, 'code', ''), getattr(e, 'reason', ''))
            if hasattr(e, 'read'):
                print('Respuesta:', e.read()[:300].decode('utf-8', 'replace'))
    for archivo, lang in (('README.md', 'es'), ('README.en.md', 'en')):
        with open(archivo, encoding='utf-8') as f:
            s = f.read()
        s, n = re.subn(r'<!--WAKA:START-->.*?<!--WAKA:END-->', lambda _: bloque(lang, datos), s, flags=re.S)
        if n != 1:
            raise SystemExit(f'Falta el bloque WAKA en {archivo}')
        with open(archivo, 'w', encoding='utf-8', newline='') as f:
            f.write(s)

if __name__ == '__main__':
    main()
