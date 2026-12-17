"""Fabrique les images animées du profil (SVG, sans dépendance à l'affichage : les textes sont des tracés).

python outils/anime.py <dossier des polices Archivo> <IBMPlexMono_500Medium.ttf>
Les polices sont dans le dépôt Kairios (mobile/assets/fonts). L'état de base d'une image est son état final : c'est ce
que voit une personne qui a demandé moins d'animations.
"""
import math, random, sys
from pathlib import Path
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

POLICES, MONO = Path(sys.argv[1]), sys.argv[2]
SORTIE = Path(__file__).resolve().parent.parent / "anime"
F = {"large": TTFont(POLICES / "ArchivoWide-ExtraBold.ttf"), "texte": TTFont(POLICES / "Archivo-Medium.ttf"),
     "gras": TTFont(POLICES / "Archivo-SemiBold.ttf"), "mono": TTFont(MONO)}
NUIT, BLANC, DOUX, PISTE = "#07090d", "#ffffff", "#a3adbd", "#252c39"
VERT, AMBRE, VIOLET, BLEU = "#34c99f", "#ffa94d", "#9b8cff", "#2b8cff"
MOT = (Path(__file__).parent / "mot.txt").read_text().strip()  # le mot KAIRIOS du kit, 1600 x 215


def texte(s, police, taille, x, y, ancre="debut", espace=0.0):
    """Le tracé d'un texte, ligne de base en y."""
    f = F[police]; gs, cm, k = f.getGlyphSet(), f.getBestCmap(), taille / f["head"].unitsPerEm
    noms = [cm[ord(c)] for c in s]
    largeur = sum(gs[n].width * k + espace for n in noms) - espace
    x -= {"debut": 0, "milieu": largeur / 2, "fin": largeur}[ancre]
    pen = SVGPathPen(gs, lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
    for n in noms:
        gs[n].draw(TransformPen(pen, (k, 0, 0, -k, x, y))); x += gs[n].width * k + espace
    return pen.getCommands()


def t(s, police, taille, x, y, couleur=BLANC, ancre="debut", espace=0.0, cls=""):
    return f'<path{f" class={chr(34)}{cls}{chr(34)}" if cls else ""} fill="{couleur}" d="{texte(s, police, taille, x, y, ancre, espace)}"/>'


def cles(nom, etapes):
    """@keyframes à partir de [(pourcentage, style)]."""
    return f"@keyframes {nom}{{" + "".join(f"{p:.2f}%{{{s}}}" for p, s in etapes) + "}"


def svg(nom, w, h, titre, style, corps, defs=""):
    SORTIE.mkdir(exist_ok=True)
    (SORTIE / f"{nom}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img"><title>{titre}</title>'
        f"<style>@media (prefers-reduced-motion:no-preference){{{style}}}</style><defs>{defs}</defs>{corps}</svg>", encoding="utf8")
    print(nom, (SORTIE / f"{nom}.svg").stat().st_size // 1024, "Ko")


# ---------------------------------------------------------------- 1. la nuit remplit le mot
def nuit():
    W, H, X0, X1, DUREE, FIN = 1000, 500, 60, 940, 12, 56   # la nuit occupe les 56 premiers % de la boucle
    hasard = random.Random(7)
    n = 170
    def pouls(u):   # exemple : il descend jusqu'au milieu de la nuit, puis remonte avant le réveil
        base = 62 - 13 * math.sin(math.pi * min(1, u * 1.12)) ** 0.8 + (9 * ((u - 0.88) / 0.12) ** 2 if u > 0.88 else 0)
        return base + 1.9 * math.sin(u * 41) * math.sin(u * 13 + 1) + hasard.uniform(-1.5, 1.5) + (5 if hasard.random() > 0.955 else 0)
    pts = [(X0 + (X1 - X0) * i / n, 425 - (pouls(i / n) - 44) * 5.0) for i in range(n + 1)]
    cumul = [0.0]
    for a, b in zip(pts, pts[1:]): cumul.append(cumul[-1] + math.dist(a, b))
    long = cumul[-1]
    pas = [(c / long, p) for c, p in zip(cumul, pts)]   # la courbe, le point et le mot avancent ensemble
    ligne = "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
    k = (X1 - X0) / 1600
    cretes = []
    for graine, base, haut, couleur in ((3, 150, 60, "#f0a277"), (5, 178, 62, "#b9658a"), (9, 205, 60, "#4b3a7d")):
        r = random.Random(graine); x, d = 0, f"M0 215"
        while x < 1600:
            d += f"L{x} {base - r.uniform(0, haut):.0f}"; x += r.randint(45, 95)
        cretes.append(f'<path fill="{couleur}" d="{d}L1600 {base}L1600 215Z"/>')
    ciel = [(x, y) for x, y in ((hasard.uniform(20, 980), hasard.uniform(14, 330)) for _ in range(140)) if not (62 < y < 200 or 222 < y < 280 and 190 < x < 810)]
    etoiles = "".join(f'<circle class="e{i % 3}" cx="{x:.0f}" cy="{y:.0f}" r="{hasard.choice((1, 1.3, 1.9))}" fill="#fff" opacity=".35"/>' for i, (x, y) in enumerate(ciel))
    heures = "".join(t(f"{h} h", "texte", 25, X0 + (X1 - X0) * i / 4, 472, DOUX, ("debut", "milieu", "milieu", "milieu", "fin")[i]) for i, h in enumerate((23, 1, 3, 5, 7)))
    style = (f".a{{animation:{DUREE}s linear infinite}}.tr{{animation-name:tr}}.pt{{animation-name:pt}}.mo{{animation-name:mo}}.au{{animation-name:au}}.n1{{animation-name:n1}}.n2{{animation-name:n2}}"
             ".e0,.e1,.e2{animation:sc 3.4s ease-in-out infinite}.e1{animation-delay:-1.2s}.e2{animation-delay:-2.3s}.ha{animation:ha 1.1s ease-out infinite;transform-box:fill-box;transform-origin:center}"
             "@keyframes sc{50%{opacity:.95}}@keyframes ha{from{transform:scale(.5);opacity:.7}to{transform:scale(1.9);opacity:0}}"
             + cles("tr", [(0, "stroke-dashoffset:1;opacity:1"), (FIN, "stroke-dashoffset:0;opacity:1"), (95, "stroke-dashoffset:0;opacity:1"), (99, "stroke-dashoffset:0;opacity:0"), (100, "stroke-dashoffset:1;opacity:0")])
             + cles("pt", [(s * FIN, f"transform:translate({x:.1f}px,{y:.1f}px);opacity:1") for s, (x, y) in pas] + [(95, f"transform:translate({pts[-1][0]:.1f}px,{pts[-1][1]:.1f}px);opacity:1"), (99, f"transform:translate({pts[-1][0]:.1f}px,{pts[-1][1]:.1f}px);opacity:0"), (100, f"transform:translate({X0}px,{pts[0][1]:.1f}px);opacity:0")])
             + cles("mo", [(s * FIN, f"transform:translateX({(x - X0) / k:.0f}px);opacity:1") for s, (x, _) in pas] + [(95, "transform:translateX(1600px);opacity:1"), (95.01, "transform:none;opacity:0"), (99.5, "transform:none;opacity:1"), (100, "transform:none;opacity:1")])
             + cles("au", [(0, "opacity:0"), (FIN - 12, "opacity:0"), (FIN + 6, "opacity:1"), (94, "opacity:1"), (99.5, "opacity:0"), (100, "opacity:0")])
             + cles("n1", [(0, "opacity:0"), (3, "opacity:1"), (FIN - 3, "opacity:1"), (FIN, "opacity:0"), (100, "opacity:0")])
             + cles("n2", [(0, "opacity:0;transform:translateY(14px)"), (FIN + 1, "opacity:0;transform:translateY(14px)"), (FIN + 6, "opacity:1;transform:none"), (94, "opacity:1;transform:none"), (98, "opacity:0;transform:none"), (100, "opacity:0;transform:none")]))
    defs = (f'<clipPath id="m"><path d="{MOT}"/></clipPath><clipPath id="c"><rect width="{W}" height="{H}" rx="16"/></clipPath>'
            '<linearGradient id="ciel" x2="0" y2="1"><stop stop-color="#7fd4ee"/><stop offset=".55" stop-color="#ffd9a8"/><stop offset="1" stop-color="#ff9d6c"/></linearGradient>'
            '<radialGradient id="aube" cx=".82" cy="1.05" r=".75"><stop stop-color="#ff9d6c" stop-opacity=".55"/><stop offset=".45" stop-color="#b9658a" stop-opacity=".22"/><stop offset="1" stop-color="#4b3a7d" stop-opacity="0"/></radialGradient>'
            f'<linearGradient id="tra" gradientUnits="userSpaceOnUse" x1="{X0}" x2="{X1}"><stop stop-color="{VIOLET}"/><stop offset=".6" stop-color="#7fd4ee"/><stop offset="1" stop-color="#ffb27a"/></linearGradient>')
    corps = (f'<g clip-path="url(#c)"><rect width="{W}" height="{H}" fill="{NUIT}"/><rect class="a au" width="{W}" height="{H}" fill="url(#aube)"/>{etoiles}'
             f'<g transform="translate({X0} 72) scale({k:.4f})"><g clip-path="url(#m)"><rect width="1600" height="215" fill="url(#ciel)"/>{"".join(cretes)}<rect class="a mo" width="1600" height="215" fill="#1b212c" style="transform:translateX(1600px)"/></g></g>'
             + t("Pendant que tu dors, Kairios lit ta nuit.", "texte", 34, 500, 262, DOUX, "milieu", cls="a n1").replace("<path ", '<path style="opacity:0" ', 1)
             + t("Le bon moment pour tout donner.", "gras", 38, 500, 262, BLANC, "milieu", cls="a n2")
             + f'<path class="a tr" d="{ligne}" fill="none" stroke="url(#tra)" stroke-width="3.5" stroke-linejoin="round" stroke-linecap="round" pathLength="1" stroke-dasharray="1 1"/>'
             + f'<g class="a pt" style="transform:translate({pts[-1][0]:.1f}px,{pts[-1][1]:.1f}px)"><circle class="ha" r="15" fill="#fff" opacity=".2"/><circle r="6.5" fill="#fff"/></g>{heures}</g>')
    svg("nuit", W, H, "KAIRIOS. Le pouls d'une nuit se trace de 23 h à 7 h et remplit le mot Kairios. Le bon moment pour tout donner.", style, corps, defs)


# ---------------------------------------------------------------- 2. le score du matin
MATINS = [  # exemples : score = 76 + la somme des quatre, comme dans l'app
    (82, "POUSSE.", VERT, (6, 3, -3, 0)), (54, "DOSE.", AMBRE, (-9, -6, -5, -2)), (41, "RÉCUPÈRE.", VIOLET, (-14, -8, -7, -6))]


def matin():
    assert all(76 + sum(p) == s for s, _, _, p in MATINS)
    W, H, DUREE, CX, CY, R = 1000, 520, 16.5, 255, 222, 168
    tiers, va = 100 / 3, 5.5   # durée d'une scène et de son changement, en % de la boucle
    style, uid = ["svg *{transform-box:view-box}"], [0]
    def scenes(valeurs, retard=0.0):   # une propriété qui change à chaque matin ; finit sur le premier matin, pour boucler
        uid[0] += 1; nom = f"k{uid[0]}"; e = [(0, valeurs[0])]
        for i in range(1, 4): e += [(tiers * i - va + retard * 0.6, valeurs[i - 1]), (min(100, tiers * i + retard * 0.6), valeurs[i % 3])]
        style.append(cles(nom, e) + f".{nom}{{animation:{nom} {DUREE}s cubic-bezier(.6,0,.2,1) infinite}}"); return nom
    def parait(i):                     # un texte visible pendant un seul matin
        return scenes([f"opacity:{int(j == i)};transform:translateY({0 if j == i else 16}px)" for j in range(3)])
    C = 2 * math.pi * R
    traits = "".join(f'<rect x="-3" y="{-R - 13}" width="6" height="26" rx="3" transform="rotate({6 * i + 3})"/>' for i in range(60))
    arc = scenes([f"stroke-dashoffset:{C * (1 - round(s * .6) / 60):.1f}px;stroke:{c}" for s, _, c, _ in MATINS])
    # les chiffres roulent comme un compteur
    pas, taille = 150, 132
    def colonne(rang, x):
        nom = scenes([f"transform:translateY({-pas * int(str(s)[rang])}px)" for s, *_ in MATINS], retard=-2.0 * (1 - rang))
        ch = "".join(t(str(d), "large", taille, x, CY + 46 + pas * d, BLANC, "milieu") for d in range(10))
        return f'<g class="{nom}" style="transform:translateY({-pas * int(str(MATINS[0][0])[rang])}px)">{ch}</g>'
    corps = [f'<g clip-path="url(#c)"><rect width="{W}" height="{H}" fill="{NUIT}"/>',
             f'<g transform="translate({CX} {CY})" fill="{PISTE}">{traits}</g>',
             f'<g mask="url(#g)"><circle class="{arc}" cx="{CX}" cy="{CY}" r="{R}" fill="none" stroke-width="30" stroke-dasharray="{C:.1f}" transform="rotate(-90 {CX} {CY})" style="stroke-dashoffset:{C * (1 - 49 / 60):.1f}px;stroke:{VERT}"/></g>',
             f'<g clip-path="url(#n)">{colonne(0, CX - 55)}{colonne(1, CX + 55)}</g>',
             t("sur 100", "mono", 22, CX, CY + 88, DOUX, "milieu")]
    for i, (_, mot, c, _) in enumerate(MATINS):
        corps.append(t(mot, "large", 50, CX, 474, c, "milieu", cls=parait(i)).replace("<path ", f'<path style="opacity:{int(i == 0)}" ', 1))
    corps.append(t("Ce qui pèse ce matin", "gras", 34, 520, 84))
    AXE, ECH = 812, 7
    for r, nom in enumerate(("Variabilité", "Cœur au repos", "Sommeil", "Charge")):
        y = 160 + r * 74; p = [m[3][r] for m in MATINS]
        corps.append(t(nom, "texte", 27, 520, y + 9, "#dfe4ec"))
        for signe, x in ((1, AXE), (-1, AXE - 14 * ECH)):
            large = [max(0, v * signe) / 14 for v in p]
            cl = scenes([f"transform:scaleX({v:.3f})" for v in large], retard=r * 1.2)
            corps.append(f'<rect class="{cl}" x="{x}" y="{y - 12}" width="{14 * ECH}" height="24" rx="3" fill="{VERT if signe > 0 else AMBRE}" style="transform-origin:{AXE}px 0;transform:scaleX({large[0]:.3f})"/>')
        for i, v in enumerate(p):
            corps.append(t("0" if v == 0 else f"{'+' if v > 0 else '−'}{abs(v)}", "mono", 27, 950, y + 9, BLANC, "fin", cls=parait(i)).replace("<path ", f'<path style="opacity:{int(i == 0)}" ', 1))
    corps += [f'<rect x="{AXE - 1}" y="132" width="2" height="280" rx="1" fill="#59647a"/>', t("ta normale", "mono", 22, AXE, 446, DOUX, "milieu"), t("Données d’exemple", "mono", 20, 950, 492, "#7d889b", "fin"), "</g>"]
    defs = (f'<clipPath id="c"><rect width="{W}" height="{H}" rx="16"/></clipPath><clipPath id="n"><rect x="{CX - 130}" y="{CY - 62}" width="260" height="122"/></clipPath>'
            f'<mask id="g" maskUnits="userSpaceOnUse" x="0" y="0" width="{W}" height="{H}"><g transform="translate({CX} {CY})" fill="#fff">{traits}</g></mask>')
    svg("matin", W, H, "Trois matins d'exemple : 82, pousse ; 54, dose ; 41, récupère. À côté, ce qui fait monter ou baisser le score.", "".join(style), "".join(corps), defs)


# ---------------------------------------------------------------- 3. les trois étapes
def etapes():
    W, H, DUREE, Y = 1000, 300, 7, 92
    xs, X0, X1 = (170, 500, 830), 0, 1000
    trait = ((10, -16), (12, 40), (12, -62), (12, 52), (8, -14))
    def blip(x): return f"L{x - 34} {Y}l" + " ".join(f"{a} {b}" for a, b in trait)
    extra = sum(math.hypot(a, b) - a for a, b in trait)   # ce qu'un battement ajoute à la longueur du tracé
    quand = [80 * (x + i * extra) / (X1 + 2 * extra) / 1.12 for i, x in enumerate(xs)]   # quand la tête arrive au rond
    ligne = f"M0 {Y}{blip(335)}{blip(665)}L1000 {Y}"
    style = "".join(cles(f"a{i}", [(0, "transform:scale(1);stroke:#3a4456"), (q - 2, "transform:scale(1);stroke:#3a4456"), (q + 2, f"transform:scale(1.1);stroke:{c}"), (q + 12, f"transform:scale(1);stroke:{c}"), (92, f"transform:scale(1);stroke:{c}"), (100, "transform:scale(1);stroke:#3a4456")])
                    + f".r{i}{{animation:a{i} {DUREE}s ease-out infinite;transform-box:fill-box;transform-origin:center}}" for i, (q, c) in enumerate(zip(quand, (VIOLET, "#7fd4ee", VERT))))
    style += cles("co", [(0, "stroke-dashoffset:.12"), (80, "stroke-dashoffset:-1"), (100, "stroke-dashoffset:-1")]) + f".co{{animation:co {DUREE}s linear infinite}}"
    icones = ('<path d="M12 -20A22 22 0 1 0 20 12A18 18 0 0 1 12 -20Z"/>',                                    # la lune
              '<path d="M-24 8h48M-18 8v-10M-6 8v-22M6 8v-14M18 8v-26"/>',                                     # ta normale
              '<path d="M-20 12A23 23 0 1 1 20 12M0 0L11 -11"/>')                                             # le cadran
    textes = (("TU DORS", "Bracelet ou Apple Santé"), ("KAIRIOS COMPARE", "À ta propre normale"), ("TU DÉCIDES", "Pousse, dose ou récupère"))
    corps = f'<g clip-path="url(#c)"><rect width="{W}" height="{H}" fill="{NUIT}"/><path d="{ligne}" fill="none" stroke="{PISTE}" stroke-width="3" stroke-linejoin="round"/>'
    corps += f'<path class="co" d="{ligne}" fill="none" stroke="#fff" stroke-width="3.5" stroke-linejoin="round" stroke-linecap="round" pathLength="1" stroke-dasharray=".12 1.2" stroke-dashoffset="-1"/>'
    for i, (x, ic, (a, b), c) in enumerate(zip(xs, icones, textes, (VIOLET, "#7fd4ee", VERT))):
        corps += (f'<g transform="translate({x} {Y})"><circle class="r{i}" r="50" fill="{NUIT}" stroke="{c}" stroke-width="3.5"/><g fill="none" stroke="#fff" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round">{ic}</g></g>'
                  + t(a, "large", 26, x, 202, BLANC, "milieu") + t(b, "texte", 25, x, 244, DOUX, "milieu"))
    svg("etapes", W, H, "Tu dors avec le bracelet ou Apple Santé. Kairios compare ta nuit à ta propre normale. Tu décides : pousse, dose ou récupère.", style, corps + "</g>", f'<clipPath id="c"><rect width="{W}" height="{H}" rx="16"/></clipPath>')


# ---------------------------------------------------------------- 4. le bouton
def bouton():
    W, H = 420, 84
    style = cles("br", [(0, "transform:translateX(-160px)"), (45, "transform:translateX(560px)"), (100, "transform:translateX(560px)")]) + ".br{animation:br 4.5s ease-in-out infinite}"
    corps = (f'<g clip-path="url(#c)"><rect width="{W}" height="{H}" fill="#0b6fd8"/><path class="br" d="M0 0h70l-40 84h-70z" fill="#fff" opacity=".28" style="transform:translateX(560px)"/></g>'
             + t("Voir sur l’App Store", "gras", 32, W / 2, 53, BLANC, "milieu"))
    svg("bouton", W, H, "Voir Kairios sur l’App Store", style, corps, f'<clipPath id="c"><rect width="{W}" height="{H}" rx="42"/></clipPath>')


nuit(); matin(); etapes(); bouton()
