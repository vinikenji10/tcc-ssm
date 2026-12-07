# Extrai o roteiro de fala do deck (apresentacao/deck/index.html) para apresentacao/roteiro-10min.md.
import io, re, sys, html
deck, saida = sys.argv[1], sys.argv[2]
s = io.open(deck, encoding="utf-8").read()
secs = re.findall(r'<section class="slide([^"]*)" id="([^"]+)"([^>]*)>(.*?)</section>', s, flags=re.S)
def limpa(t):
    t = re.sub(r"<!--.*?-->", "", t, flags=re.S)
    t = re.sub(r"<b>(.*?)</b>", r"**\1**", t, flags=re.S)
    t = re.sub(r"<[^>]+>", "", t)
    return re.sub(r"\s+", " ", html.unescape(t)).strip()
def seg(t):
    m = re.match(r"(\d+):(\d\d)$", t); return int(m.group(1))*60+int(m.group(2)) if m else None
def mmss(x): return "%d:%02d" % (x//60, x%60)
# Quem fala cada parte: os nomes vêm da constante QUEM do script do deck; a parte de cada slide, do data-quem da fala.
mq = re.search(r'const QUEM = \[([^\]]*)\]', s)
QUEM = re.findall(r'"([^"]*)"', mq.group(1)) if mq else [""]
princ, res = [], []
for cls, sid, attrs, corpo in secs:
    if " hidden" in attrs: continue
    tit = re.search(r"<h[12]>(.*?)</h[12]>", corpo, flags=re.S)
    tit = limpa(tit.group(1)) if tit else "Animação: saturação e atrito, patamares (três atos)"
    f = re.search(r'<aside class="fala" data-tempo="([^"]+)"(?: data-quem="(\d)")?>(.*?)</aside>', corpo, flags=re.S)
    ps = [limpa(p) for p in re.findall(r"<p>(.*?)</p>", f.group(3), flags=re.S)]
    q = int(f.group(2)) if f.group(2) else 0
    n = sum(len(re.findall(r"\w+", p.replace("**",""))) for p in ps)
    (res if "reserva" in cls else princ).append((sid, tit, f.group(1), ps, n, q))
o = []
o.append("# Roteiro de fala\n")
o.append("Apresentação final do TCC, 08/12/2026. Este arquivo é extraído das notas de fala do deck (`deck/index.html`, tecla N). Se o texto mudar lá, gere de novo este arquivo em vez de editar aqui.\n")
o.append("Teclas no deck: → ou espaço avança, ← volta, N mostra estas notas, F tela cheia. No slide da animação, a seta passa pelos três atos da animação antes de mudar de slide.\n")
def nome(q): return QUEM[q] if 0 < q < len(QUEM) else ""
partes = {}
for i,(sid,tit,t,ps,n,q) in enumerate(princ,1):
    d = partes.setdefault(q, [i, i, 0, 0]); d[1] = i; d[2] += seg(t); d[3] += n
if any(partes):
    o.append("## Divisão da fala\n")
    o.append("| Parte | Quem | Slides | Tempo | Palavras |")
    o.append("|---|---|---|---|---|")
    for q in sorted(partes):
        a, b, x, n = partes[q]
        o.append("| %d | %s | %d a %d | %s | %d |" % (q, nome(q), a, b, mmss(x), n))
    o.append("")
    o.append("Os nomes ficam na constante `QUEM` do script do deck; a parte de cada slide, no `data-quem` da fala.\n")
o.append("## Tempos\n")
o.append("| # | Slide | Quem | Tempo | Acumulado | Palavras | Palavras/min |")
o.append("|---|---|---|---|---|---|---|")
ac = 0; tot = 0
for i,(sid,tit,t,ps,n,q) in enumerate(princ,1):
    x = seg(t); ac += x; tot += n
    o.append("| %d | %s | %s | %s | %s | %d | %d |" % (i, tit, nome(q), t, mmss(ac), n, round(n*60/x)))
o.append("| | **Total** | | **%s** | | **%d** | **%d** |" % (mmss(ac), tot, round(tot*60/ac)))
o.append("")
o.append("O ritmo médio do texto é de cerca de %d palavras por minuto. Vale ensaiar com cronômetro.\n" % round(tot*60/ac))
o.append("## Fala por slide\n")
ac = 0
ant = None
for i,(sid,tit,t,ps,n,q) in enumerate(princ,1):
    ac += seg(t)
    if q and q != ant:
        o.append("**Parte %d: %s**\n" % (q, nome(q))); ant = q
    o.append("### %d. %s (%s, até %s)\n" % (i, tit, t, mmss(ac)))
    for p in ps: o.append(p + "\n")
o.append("## Reservas, para as perguntas\n")
o.append("Ficam depois da conclusão (seta para a direita). A tecla End volta à conclusão.\n")
for i,(sid,tit,t,ps,n,q) in enumerate(res,1):
    o.append("### R%d. %s\n" % (i, tit))
    for p in ps: o.append(p + "\n")
io.open(saida, "w", encoding="utf-8", newline="\n").write("\n".join(o))
print(mmss(ac), tot, round(tot*60/ac))
for i,(sid,tit,t,ps,n,q) in enumerate(princ,1): print(i, sid, q, t, n, round(n*60/seg(t)))
for q in sorted(partes): print("parte", q, nome(q), partes[q][0], "a", partes[q][1], mmss(partes[q][2]))
