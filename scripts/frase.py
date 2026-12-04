"""Frase del día: elige una cita según el día del año y la escribe en ambos README."""
import datetime
import re

FRASES = [
    ('Los programas deben escribirse para que las personas los lean, y solo de paso para que las máquinas los ejecuten.', 'Programs must be written for people to read, and only incidentally for machines to execute.', 'Harold Abelson'),
    ('La simplicidad es requisito previo de la confiabilidad.', 'Simplicity is prerequisite for reliability.', 'Edsger W. Dijkstra'),
    ('Primero resuelve el problema. Luego, escribe el código.', 'First, solve the problem. Then, write the code.', 'John Johnson'),
    ('La mejor forma de predecir el futuro es inventarlo.', 'The best way to predict the future is to invent it.', 'Alan Kay'),
    ('Hablar es barato. Muéstrame el código.', 'Talk is cheap. Show me the code.', 'Linus Torvalds'),
    ('Haz que funcione, hazlo bien, hazlo rápido.', 'Make it work, make it right, make it fast.', 'Kent Beck'),
    ('Sin datos, solo eres otra persona con una opinión.', "Without data, you're just another person with an opinion.", 'W. Edwards Deming'),
    ('La optimización prematura es la raíz de todos los males.', 'Premature optimization is the root of all evil.', 'Donald Knuth'),
    ('Los científicos estudian el mundo tal como es; los ingenieros crean el mundo que nunca ha sido.', 'Scientists study the world as it is; engineers create the world that has never been.', 'Theodore von Kármán'),
    ('Todo debe hacerse tan simple como sea posible, pero no más simple.', 'Everything should be made as simple as possible, but not simpler.', 'Albert Einstein'),
    ('El software es una gran combinación entre arte e ingeniería.', 'Software is a great combination between artistry and engineering.', 'Bill Gates'),
    ('Toda tecnología suficientemente avanzada es indistinguible de la magia.', 'Any sufficiently advanced technology is indistinguishable from magic.', 'Arthur C. Clarke'),
    ('Mide lo que se pueda medir, y haz medible lo que no lo sea.', 'Measure what is measurable, and make measurable what is not so.', 'Galileo Galilei'),
    ('La calidad nunca es un accidente; siempre es el resultado de un esfuerzo inteligente.', 'Quality is never an accident; it is always the result of intelligent effort.', 'John Ruskin'),
    ('Aprender sin pensar es esfuerzo perdido.', 'Learning without thought is labor lost.', 'Confucio / Confucius'),
    ('Lo que no se define no se puede medir; lo que no se mide no se puede mejorar.', 'What is not defined cannot be measured; what is not measured cannot be improved.', 'Lord Kelvin'),
    ('La imaginación es más importante que el conocimiento.', 'Imagination is more important than knowledge.', 'Albert Einstein'),
    ('Nunca confíes en una computadora que no puedas lanzar por la ventana.', "Never trust a computer you can't throw out a window.", 'Steve Wozniak'),
    ('Un problema bien planteado está medio resuelto.', 'A problem well stated is a problem half solved.', 'Charles Kettering'),
    ('La única forma de hacer un gran trabajo es amar lo que haces.', 'The only way to do great work is to love what you do.', 'Steve Jobs'),
]

def bloque(lang, hoy):
    es, en, autor = FRASES[hoy.timetuple().tm_yday % len(FRASES)]
    texto = en if lang == 'en' else es
    titulo = '💬 Frase del día' if lang == 'es' else '💬 Quote of the day'
    return (f'<!--FRASE:START-->\n<p align="center"><sub>{titulo}</sub><br/>\n'
            f'<i>“{texto}”</i><br/><sub>— {autor}</sub></p>\n<!--FRASE:END-->')

def main():
    hoy = datetime.date.today()
    for archivo, lang in (('README.md', 'es'), ('README.en.md', 'en')):
        with open(archivo, encoding='utf-8') as f:
            s = f.read()
        s, n = re.subn(r'<!--FRASE:START-->.*?<!--FRASE:END-->', lambda _: bloque(lang, hoy), s, flags=re.S)
        if n != 1:
            raise SystemExit(f'Falta el bloque FRASE en {archivo}')
        with open(archivo, 'w', encoding='utf-8', newline='') as f:
            f.write(s)

if __name__ == '__main__':
    main()
