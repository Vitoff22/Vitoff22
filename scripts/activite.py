"""Génère le graphique des contributions visibles publiquement, sans jeton."""
from datetime import date, timedelta
from html.parser import HTMLParser
from pathlib import Path
from urllib.request import urlopen


class Calendrier(HTMLParser):
    def __init__(self):
        super().__init__()
        self.dates = {}
        self.scores = {}
        self.jour = None

    def handle_starttag(self, tag, attrs):
        info = dict(attrs)
        if tag == "td" and "data-date" in info:
            self.dates[info["id"]] = date.fromisoformat(info["data-date"])
        if tag == "tool-tip":
            self.jour = self.dates.get(info.get("for"))

    def handle_data(self, data):
        if self.jour and "contribution" in data:
            nombre = data.split()[0].replace(",", "")
            self.scores[self.jour] = 0 if nombre == "No" else int(nombre)

    def handle_endtag(self, tag):
        if tag == "tool-tip":
            self.jour = None


with urlopen("https://github.com/users/Vitoff22/contributions", timeout=30) as page:
    calendrier = Calendrier()
    calendrier.feed(page.read().decode())

scores = calendrier.scores
fin = max(scores)
debut = fin - timedelta(days=77 + fin.weekday())
semaines = [0] * 12
for i in range((fin - debut).days + 1):
    semaines[i // 7] += scores[debut + timedelta(days=i)]

svg = ['''<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="236" viewBox="0 0 1080 236">
<style>
text { font: 18px Arial, sans-serif; fill: #c1e1d5 }
rect.bar { transform-origin: 0 179px; animation: grow .8s ease-out backwards }
@keyframes grow { from { transform: scaleY(.75) } to { transform: scaleY(1) } }
@media (prefers-reduced-motion: reduce) { rect.bar { animation: none } }
</style>
<rect width="1080" height="236" fill="#0c201c" rx="16"/>''',
       f'<text x="34" y="42" style="font:bold 25px Arial;fill:#9cf6c8">{sum(semaines)} contributions sur 12 semaines</text>',
       f'<text x="1046" y="41" text-anchor="end">Au {fin:%d/%m/%Y} · semaine en cours incluse</text>']
for index, total in enumerate(semaines):
    lundi = debut + timedelta(days=7 * index)
    x = 78 + index * 84
    hauteur = max(2, round(92 * total / max(1, max(semaines))))
    couleur = "#8ff2bc" if total else "#386256"
    svg.extend([
        f'<rect class="bar" x="{x-26}" y="{179-hauteur}" width="52" height="{hauteur}" rx="3" fill="{couleur}" style="animation-delay:{index*50}ms"/>',
        f'<text x="{x}" y="{169-hauteur}" text-anchor="middle">{total}</text>',
        f'<text x="{x}" y="211" text-anchor="middle">{lundi:%d/%m}</text>',
    ])
svg.append("</svg>")
destination = Path(__file__).resolve().parents[1] / "assets" / "activite.svg"
destination.write_text("\n".join(svg), encoding="utf-8")
print(fin, semaines)
