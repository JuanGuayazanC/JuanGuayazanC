"""Triqui (tic-tac-toe) jugable desde el README.

Uso: python scripts/triqui.py "<título del issue>" "<usuario>"
El visitante juega con X; el bot responde con O. Escribe el resultado del
turno en el archivo que indique GITHUB_OUTPUT (o en la salida estándar).
"""
import json
import os
import re
import sys
from urllib.parse import quote

REPO = 'JuanGuayazanC/JuanGuayazanC'
STATE = 'games/triqui.json'
LINES = [(0, 1, 2), (3, 4, 5), (6, 7, 8), (0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 4, 8), (2, 4, 6)]
TEXT = {
    'es': dict(file='README.md', title='🎮 Juega Triqui Conmigo', turn='Tu turno: juegas con ❌. Haz clic en una casilla vacía y luego en <b>Submit new issue</b>; el bot responde con ⭕ en segundos.',
               new='Nueva partida', last='Últimas jugadas', won='¡{u} ganó la partida! 🎉', lost='Ganó el bot 🤖', draw='Empate 🤝',
               played='{u} jugó en la casilla {c}', stats='Partidas: {g} · Ganadas por visitantes: {w} · Empates: {d} · Ganadas por el bot: {l}'),
    'en': dict(file='README.en.md', title='🎮 Play Tic-Tac-Toe With Me', turn='Your turn: you play ❌. Click an empty square, then <b>Submit new issue</b>; the bot answers with ⭕ in seconds.',
               new='New game', last='Latest moves', won='{u} won the game! 🎉', lost='The bot won 🤖', draw="It's a draw 🤝",
               played='{u} played square {c}', stats='Games: {g} · Won by visitors: {w} · Draws: {d} · Won by the bot: {l}'),
}


def winner(b):
    for a, c, d in LINES:
        if b[a] and b[a] == b[c] == b[d]:
            return b[a]
    return 'draw' if all(b) else None


def minimax(b, me):
    w = winner(b)
    if w == 'O':
        return 1, None
    if w == 'X':
        return -1, None
    if w == 'draw':
        return 0, None
    best = (-2, None) if me == 'O' else (2, None)
    for i in range(9):
        if not b[i]:
            b[i] = me
            score, _ = minimax(b, 'X' if me == 'O' else 'O')
            b[i] = ''
            if (me == 'O' and score > best[0]) or (me == 'X' and score < best[0]):
                best = (score, i)
    return best


def load():
    if os.path.exists(STATE):
        with open(STATE, encoding='utf-8') as f:
            return json.load(f)
    return {'board': [''] * 9, 'log': [], 'stats': {'games': 0, 'visitors': 0, 'draws': 0, 'bot': 0}, 'result': None}


def link(title, label):
    url = f'https://github.com/{REPO}/issues/new?title={quote(title)}&body={quote("Haz clic en Submit new issue / Click Submit new issue 🎮")}'
    return f'<a href="{url}">{label}</a>'


def render(st, lang):
    tx = TEXT[lang]
    b = st['board']
    over = st['result'] is not None
    cells = []
    for i in range(9):
        if b[i] == 'X':
            cells.append('❌')
        elif b[i] == 'O':
            cells.append('⭕')
        elif over:
            cells.append('⬜')
        else:
            cells.append(link(f'triqui|jugar|{i + 1}', '⬜'))
    rows = '\n'.join('| ' + ' | '.join(cells[r * 3:r * 3 + 3]) + ' |' for r in range(3))
    res = st['result']
    if res:
        u = res.get('user', '')
        msg = {'X': tx['won'], 'O': tx['lost'], 'draw': tx['draw']}[res['winner']].format(u=f'@{u}' if u else '')
        status = f'<b>{msg}</b> · {link("triqui|nueva|0", "🔄 " + tx["new"])}'
    else:
        status = tx['turn']
    log = '\n'.join(f'- {tx["played"].format(u="@" + e["user"], c=e["cell"])}' for e in st['log'][-5:][::-1]) or '- —'
    s = st['stats']
    return (f'<!--TRIQUI:START-->\n## {tx["title"]}\n\n<div align="center">\n\n| | | |\n|:-:|:-:|:-:|\n{rows}\n\n</div>\n\n'
            f'<p align="center">{status}</p>\n\n<details>\n<summary>{tx["last"]}</summary>\n\n{log}\n\n'
            f'<sub>{tx["stats"].format(g=s["games"], w=s["visitors"], d=s["draws"], l=s["bot"])}</sub>\n\n</details>\n<!--TRIQUI:END-->')


def write_readmes(st):
    for lang, tx in TEXT.items():
        with open(tx['file'], encoding='utf-8') as f:
            s = f.read()
        s, n = re.subn(r'<!--TRIQUI:START-->.*?<!--TRIQUI:END-->', lambda _: render(st, lang), s, flags=re.S)
        if n != 1:
            raise SystemExit(f'Falta el bloque TRIQUI en {tx["file"]}')
        with open(tx['file'], 'w', encoding='utf-8', newline='') as f:
            f.write(s)


def play(title, user):
    m = re.fullmatch(r'triqui\|(jugar|nueva)\|([0-9])', title.strip())
    if not m or not re.fullmatch(r'[A-Za-z0-9-]{1,39}', user):
        return 'ignorado', 'Movimiento no válido / Invalid move.'
    st = load()
    action, cell = m[1], int(m[2])
    if action == 'nueva':
        if st['result'] is None and any(st['board']):
            return 'rechazado', 'La partida sigue en curso / The game is still on.'
        st['board'], st['result'] = [''] * 9, None
        write_readmes(st); save(st)
        return 'ok', 'Nueva partida lista / New game ready 🎮'
    i = cell - 1
    if st['result'] is not None:
        return 'rechazado', 'La partida terminó; empieza una nueva / Game over, start a new one.'
    if not 0 <= i < 9 or st['board'][i]:
        return 'rechazado', 'Esa casilla está ocupada / That square is taken.'
    st['board'][i] = 'X'
    st['log'].append({'user': user, 'cell': cell})
    st['log'] = st['log'][-20:]
    w = winner(st['board'])
    if not w:
        _, j = minimax(st['board'], 'O')
        st['board'][j] = 'O'
        w = winner(st['board'])
    if w:
        st['result'] = {'winner': w, 'user': user}
        st['stats']['games'] += 1
        st['stats'][{'X': 'visitors', 'O': 'bot', 'draw': 'draws'}[w]] += 1
    write_readmes(st); save(st)
    return 'ok', f'¡Jugada registrada! / Move recorded! Mira el tablero / See the board: https://github.com/{REPO.split("/")[0]}'


def save(st):
    os.makedirs(os.path.dirname(STATE), exist_ok=True)
    with open(STATE, 'w', encoding='utf-8') as f:
        json.dump(st, f, ensure_ascii=False, indent=1)


if __name__ == '__main__':
    status, msg = play(sys.argv[1], sys.argv[2])
    out = os.environ.get('GITHUB_OUTPUT')
    text = f'status={status}\nmessage={msg}\n'
    if out:
        with open(out, 'a', encoding='utf-8') as f:
            f.write(text)
    sys.stdout.reconfigure(encoding='utf-8')
    print(text, end='')
