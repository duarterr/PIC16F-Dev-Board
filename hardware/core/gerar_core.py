# Gera epic_core.tex (CircuiTikZ): placa "core" do Projeto ePIC.
# PIC16F1936-I/SS reaproveitado, 5 V, USB-serial CH340C, formato de módulo para protoboard.
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from comum import *

# ================= A) Alimentação =================
frame(0, 19.4, 13.6, 28.6, "A — Entrada USB-C e alimentação de 5\\,V")
J1 = ic("J1", "USB-C (só 2.0)", 1.4, 27.4,
        [], [("A4/B9", "VBUS"), ("A6/B6", "D+"), ("A7/B7", "D$-$"), ("A5", "CC1"), ("B5", "CC2"), ("A1/B12", "GND")], wd=2.4)
net(J1["A6/B6"], "USB\\_D+"); net(J1["A7/B7"], "USB\\_D$-$")
# todos os terras do bloco no nível do mais baixo (R2)
gy = J1["B5"][1] - 1.5
x, y = J1["A1/B12"]
w(f"\\draw ({f(x)},{f(y)}) -- ({f(x)},{f(gy)}) node[ground]{{}};")
for k, xx, rr in (("A5", 6.6, "R1"), ("B5", 5.4, "R2")):
    x, y = J1[k]
    w(f"\\draw ({f(x)},{f(y)}) -- ({f(xx)},{f(y)}) to[R,l={{\\tiny {rr} 5,1\\,k$\\Omega$}}] ({f(xx)},{f(y-1.5)}) -- ({f(xx)},{f(gy)}) node[ground]{{}};")
vx, vy = J1["A4/B9"]
# VBUS -> F1 -> D2 (M7) -> 5V
w(f"\\draw ({f(vx)},{f(vy)}) to[fuse,l={{\\tiny F1 PTC 500\\,mA}}] ({f(vx+1.5)},{f(vy)}) to[D,l={{\\tiny D2 M7}}] ({f(vx+3.0)},{f(vy)}) -- ({f(vx+3.3)},{f(vy)});")
r5 = vx + 3.3
dot((r5, vy))
# LED de ligado
lx = r5 + 0.0
w(f"\\draw ({f(lx)},{f(vy)}) to[R,l_={{\\tiny R3 1,5\\,k$\\Omega$}}] ({f(lx)},{f(vy-1.5)}) to[leDo,l_={{\\tiny D1 ON}}] ({f(lx)},{f(vy-3.0)}) -- ({f(lx)},{f(gy)}) node[ground]{{}};")
cx = r5 + 0.8
w(f"\\draw ({f(cx)},{f(vy)}) to[C,l={{\\tiny C1 10\\,$\\mu$F}}] ({f(cx)},{f(vy-1.5)}) -- ({f(cx)},{f(gy)}) node[ground]{{}};"); dot((cx, vy))
zx = cx + 1.5
w(f"\\draw ({f(r5)},{f(vy)}) -- ({f(zx+0.6)},{f(vy)}) node[net,anchor=west] {{5V}};"); dot((zx, vy))
w(f"\\draw ({f(zx)},{f(gy)}) node[ground]{{}} -- ({f(zx)},{f(vy-1.5)}) to[zD,l_={{\\tiny D5 6\\,V}}] ({f(zx)},{f(vy)});")
w("\\node[note,anchor=north west,text width=13.0cm] at (0.3,22.4) {"
  "R1/R2 (Rd = 5,1\\,k$\\Omega$) fazem a fonte USB-C liberar 5\\,V; 8,2 ou 10\\,k$\\Omega$ falham com carregadores de 3\\,A. F1 protege a USB do computador. "
  "\\textbf{O pino 5V da barra é de entrada e de saída:} com a USB, alimenta o circuito externo (até $\\approx$ 400\\,mA no total); sem a USB, recebe 4,5--5,5\\,V de fora (placa-base, fonte). "
  "\\textbf{D2 (M7 = 1N4007, reaproveitado)} impede que a fonte externa volte para o PC. A queda de $\\approx$ 0,7--0,8\\,V deixa o 5V em $\\approx$ 4,1--4,3\\,V pela USB: "
  "o PIC aceita (2,3--5,5\\,V), mas o CH340C fica perto do seu mínimo (4\\,V) --- \\textbf{validar no protótipo}, inclusive com o PC fornecendo pouco (4,75\\,V). Se falhar, a troca é por um Schottky SS14 (mesma footprint SMA). "
  "\\textbf{D5 (zener 6\\,V MELF)} grampeia sobretensão no 5V; vinda da USB, faz o F1 desarmar. "
  "\\textbf{Tudo em 5\\,V, sem regulador:} a placa não fornece 3,3\\,V. Módulos de 3,3\\,V precisam de alimentação própria "
  "(ou um regulador na placa-base) e de conversor de nível nas linhas que o PIC aciona.};")

# ================= B) CH340C =================
frame(14.0, 19.4, 26.6, 28.6, "B — USB-serial CH340C, UART compartilhada e auto-reset")
U2 = ic("U2", "CH340C", 17.6, 27.4,
        [("16", "VCC"), ("5", "UD+"), ("6", "UD$-$"), ("4", "V3"), ("1", "GND")],
        [("2", "TXD"), ("3", "RXD"), ("14", "RTS\\#"), ("9", "CTS\\#"), ("13", "DTR\\#")], wd=2.6)
x16, y16 = U2["16"]; x4, y4 = U2["4"]
w(f"\\draw ({f(x16)},{f(y16)}) -- ({f(x16-0.4)},{f(y16)});"); dot((x16-0.4, y16)); vcc((x16-0.4, y16), "5V")
w(f"\\draw ({f(x16-0.4)},{f(y16)}) to[C,l_={{\\tiny C2 100\\,nF}}] ({f(x16-2.2)},{f(y16)}) -- ++(0,-0.15) node[ground]{{}};")
w(f"\\draw ({f(x4)},{f(y4)}) -- ({f(x4-0.4)},{f(y4)}) to[C,l={{\\tiny C3 100\\,nF}}] ({f(x4-2.2)},{f(y4)}) -- ++(0,-0.15) node[ground]{{}};")
net(U2["5"], "USB\\_D+", "l", 0.6); net(U2["6"], "USB\\_D$-$", "l", 0.6)
gnd(U2["1"])
x, y = U2["2"]
w(f"\\draw ({f(x)},{f(y)}) to[R,l={{\\tiny R4 10\\,k$\\Omega$}}] ({f(x+1.7)},{f(y)}) -- ++(0.3,0) node[net,anchor=west] {{RC7\\_RX}};")
w(f"\\draw {pt(U2['3'])} -- ++(2.0,0) node[net,anchor=west] {{RC6\\_TX}};")
for k in ("14", "9"):
    x, y = U2[k]; w(f"\\draw ({f(x)},{f(y)}) -- ++(0.35,0) node[ncx]{{}};")
# auto-reset com grampo
dx, dy = U2["13"]
nx = dx + 1.8
w(f"\\draw ({f(dx)},{f(dy)}) to[C,l_={{\\tiny C4 100\\,nF}}] ({f(nx)},{f(dy)});"); dot((nx, dy))
w(f"\\draw ({f(nx)},{f(dy)}) to[D,l_={{\\tiny D3 M7}}] ({f(nx)},{f(dy+1.0)}) node[net,anchor=south] {{5V}};")
w(f"\\draw ({f(nx)},{f(dy)}) to[R,l_={{\\tiny JP1 220\\,$\\Omega$}}] ({f(nx+1.3)},{f(dy)});")
net((nx + 1.3, dy), "MCLR", "r", 0.2)
# rede de compartilhamento da UART
ux = 14.4
w(f"\\draw ({f(ux)},22.9) node[net,anchor=west] {{RX (J4-2)}} ++(1.7,0) -- ++(0.2,0) to[R,l={{\\tiny R6 220\\,$\\Omega$}}] ++(1.6,0) -- ++(0.3,0) node[net,anchor=west] {{RC7\\_RX}};")
w(f"\\draw ({f(ux)},21.9) node[net,anchor=west] {{RC6\\_TX}} ++(1.35,0) -- ++(0.55,0) to[R,l={{\\tiny R5 220\\,$\\Omega$}}] ++(1.6,0) -- ++(0.3,0) node[net,anchor=west] {{TX (J4-3)}};")
w("\\node[note,anchor=north west,text width=5.3cm] at (21.2,23.3) {"
  "\\textbf{UART compartilhada:} o PC e a barra usam a mesma EUSART. "
  "R4 (10\\,k$\\Omega$) $\\gg$ R6 (220\\,$\\Omega$): quem liga no RX da barra prevalece sobre o CH340. "
  "O TX do PIC vai aos dois ao mesmo tempo (o PC vê tudo). R5/R6 protegem os pinos contra curto e ligação invertida.};")
w("\\node[note,anchor=north west,text width=12.0cm] at (14.3,21.1) {"
  "Com VCC = 5\\,V, o V3 do CH340C leva só o C3 de desacoplamento (não ligar ao VCC). "
  "DTR\\# $\\rightarrow$ C4 $\\rightarrow$ JP1 $\\rightarrow$ MCLR reseta o PIC ao abrir a porta e o faz entrar no bootloader. "
  "\\textbf{D3 é obrigatório em 5\\,V}: ao fechar a porta, o DTR\\# sobe e o C4 empurraria o MCLR a $\\approx$ 10\\,V (máximo absoluto 9\\,V; acima de 8\\,V o PIC entra em programação). "
  "JP1 é um resistor de 220\\,$\\Omega$ (1206, do estoque, no lugar de um 0\\,$\\Omega$; não altera o pulso): montado, a placa grava pela USB; \\textbf{sem o JP1}, o C4 e o D3 ficam isolados e o PICkit pode usar o J2 com alta tensão (VPP). "
  "Para gravar o bootloader, grave antes de soldar o JP1 ou use o PICkit em LVP. $\\times$ = não conectado.};")

# ================= C) PIC =================
frame(26.9, 9.6, 41.4, 28.6, "C — PIC16F1936-I/SS (SSOP-28, reaproveitado das placas Zagonel)")
U1 = ic("U1", "PIC16F1936", 31.6, 27.2,
        # na ordem do encapsulamento: 1-14 à esquerda (de cima para baixo), 28-15 à direita
        [("1", "RE3/$\\overline{\\mathrm{MCLR}}$/VPP"), ("2", "RA0/AN0"), ("3", "RA1/AN1"), ("4", "RA2/AN2/DAC"),
         ("5", "RA3/AN3/VREF+"), ("6", "RA4/T0CKI/CCP5"), ("7", "RA5/AN4/SS"), ("8", "VSS"), ("9", "RA7"),
         ("10", "RA6"), ("11", "RC0/T1CKI/P2B"), ("12", "RC1/CCP2"), ("13", "RC2/CCP1"), ("14", "RC3/SCK/SCL")],
        [("28", "RB7/ICSPDAT"), ("27", "RB6/ICSPCLK"), ("26", "RB5/AN13/CCP3*"), ("25", "RB4/AN11/P1D"),
         ("24", "RB3/AN9/CCP2*"), ("23", "RB2/AN8/P1B"), ("22", "RB1/AN10/P1C"), ("21", "RB0/AN12/INT/CCP4"),
         ("20", "VDD"), ("19", "VSS"), ("18", "RC7/RX"), ("17", "RC6/TX"), ("16", "RC5/SDO"), ("15", "RC4/SDI/SDA")],
        wd=5.0, pitch=0.6)
for k, nm in (("1", "MCLR"), ("2", "RA0"), ("3", "RA1"), ("4", "RA2"), ("5", "RA3"), ("6", "RA4"), ("7", "RA5"),
              ("8", "GND"), ("9", "RA7"), ("10", "RA6"), ("11", "RC0"), ("12", "RC1"), ("13", "RC2"), ("14", "RC3")):
    net(U1[k], nm, "l")
for k, nm in (("28", "PGD"), ("27", "PGC"), ("26", "RB5"), ("25", "RB4"), ("24", "RB3"), ("23", "RB2"),
              ("22", "RB1"), ("21", "RB0"), ("20", "5V"), ("19", "GND"), ("18", "RC7\\_RX"), ("17", "RC6\\_TX"),
              ("16", "RC5"), ("15", "RC4")):
    net(U1[k], nm, "r")
# desacoplamento
w("\\draw (31.6,17.2) node[net,anchor=south] {5V} -- (31.6,16.9) to[C,l_={\\tiny C5 100\\,nF}] (31.6,15.5) node[ground]{};")
# MCLR: pull-up + botão
mcx, mcy = 27.4, 14.4
w(f"\\draw ({f(mcx+0.6)},{f(mcy)}) node[net,anchor=east] {{MCLR}} -- ({f(mcx+1.2)},{f(mcy)});")
px = mcx + 1.2; dot((px, mcy))
w(f"\\draw ({f(px)},{f(mcy)}) to[R,l={{\\tiny R7 10\\,k$\\Omega$}}] ({f(px)},{f(mcy+1.5)});"); vcc((px, mcy+1.5), "5V")
w(f"\\draw ({f(px)},{f(mcy)}) to[push button,l_={{\\tiny S1 RESET}}] ({f(px)},{f(mcy-1.5)}) node[ground]{{}};")
# ICSP
J2 = ic("J2", "ICSP (PICkit/Snap)", 34.4, 17.0,
        [("1", "MCLR/VPP"), ("2", "VDD"), ("3", "GND"), ("4", "PGD"), ("5", "PGC")], [], wd=2.4, pitch=0.55)
net(J2["1"], "MCLR", "l", 0.4); net(J2["2"], "5V", "l", 0.4); net(J2["3"], "GND", "l", 0.4)
net(J2["4"], "PGD", "l", 0.4); net(J2["5"], "PGC", "l", 0.4)
# aviso que vai para a serigrafia, junto do J2
w("\\node[note,anchor=north west,text width=4.2cm,text=red!80!black,draw=red!80!black,dashed,inner sep=3pt] at (33.4,13.4) {"
  "\\textbf{SERIGRAFIA (junto do J2):} ``RETIRE O JP1 PARA GRAVAR PELO ICSP''. "
  "Com o JP1 montado, o VPP ($\\approx$ 9\\,V) do PICkit escoa pelo D3 para o 5V.};")
# LED de usuário
# R8 na altura do R7 (RC2 na altura do 5V) e D4 na altura do S1
lx = 39.2
w(f"\\draw ({f(lx)},{f(mcy+1.85)}) node[net,anchor=south] {{RC2}} -- ({f(lx)},{f(mcy+1.5)}) to[R,l={{\\tiny R8 1,5\\,k$\\Omega$}}] ({f(lx)},{f(mcy)}) to[leDo,l={{\\tiny D4 LED}}] ({f(lx)},{f(mcy-1.5)}) node[ground]{{}};")
w("\\node[note,anchor=north west,text width=13.8cm] at (27.0,11.6) {"
  "Configuração: oscilador interno (até 32\\,MHz com PLL), \\textbf{VCAPEN = 11} (sem capacitor no VCAP: o PIC16F1936 tem regulador interno, e RA0/RA5/RA6 ficam livres), "
  "MCLRE = 1, LVP = 1. C5 (0805) encostado nos pinos 20 e 19. \\textbf{RB6/RB7 são exclusivos da gravação} (J2): não vão à barra. "
  "LED de usuário no RC2/CCP1 ($\\approx$ 2\\,mA com 1,5\\,k$\\Omega$, LED de alto brilho); para usar o RC2 sem carga, retire o R8. "
  "* = função remapeável pelo APFCON (CCP2 no RC1 ou RB3; CCP3 no RC6 ou RB5; P2B no RC0 ou RB5; SS no RA5 ou RA0). "
  "Os PICs vêm de placas de produção: o primeiro gravador pode exigir alta tensão (PICkit 4/5) se o LVP estiver desligado.};")

# ================= D) Barras =================
frame(0, 0.2, 26.6, 19.0, "D — Barras de pinos (2$\\times$13, passo 2,54\\,mm, fileiras a 15,24\\,mm), agrupadas por função")
# (nº, texto no símbolo, net ligada)
J3 = [("1", "\\textbf{5V}", "5V"), ("2", "RST", "MCLR"),
      ("3", "RA0 $\\cdot$ AN0", "RA0"), ("4", "RA1 $\\cdot$ AN1", "RA1"), ("5", "RA2 $\\cdot$ AN2/DAC", "RA2"),
      ("6", "RA3 $\\cdot$ AN3/VREF+", "RA3"), ("7", "RA5 $\\cdot$ AN4", "RA5"),
      ("8", "RB0 $\\cdot$ AN12/INT", "RB0"), ("9", "RB1 $\\cdot$ AN10", "RB1"), ("10", "RB2 $\\cdot$ AN8", "RB2"),
      ("11", "RB3 $\\cdot$ AN9", "RB3"), ("12", "RB4 $\\cdot$ AN11", "RB4"), ("13", "RB5 $\\cdot$ AN13", "RB5")]
J4 = [("1", "\\textbf{GND}", "GND"), ("2", "RX $\\cdot$ RC7", "RX (via R6)"), ("3", "TX $\\cdot$ RC6", "TX (via R5)"),
      ("4", "RC3 $\\cdot$ SCK/SCL", "RC3"), ("5", "RC4 $\\cdot$ SDI/SDA", "RC4"), ("6", "RC5 $\\cdot$ SDO", "RC5"),
      ("7", "RC2 $\\cdot$ CCP1", "RC2"), ("8", "RC1 $\\cdot$ CCP2", "RC1"), ("9", "RA4 $\\cdot$ CCP5", "RA4"),
      ("10", "RC0 $\\cdot$ T1CKI", "RC0"), ("11", "RA6", "RA6"), ("12", "RA7", "RA7"), ("13", "n.c.", None)]
def barra(ref, title, x, y, pinos, grupos, pitch=0.6):
    p = ic(ref, title, x, y, [], [(n, t) for n, t, _ in pinos], wd=2.3, pitch=pitch)
    for n, _, nt in pinos:
        if nt: net(p[n], nt, "r", 0.3)
        else: w(f"\\draw {pt(p[n])} -- ++(0.3,0) node[ncx]{{}};")
    for a, b, txt in grupos:
        yt = y - a * pitch + 0.25; yb = y - b * pitch - 0.25
        w(f"\\draw[decorate,decoration={{brace,amplitude=4pt}},thick,black!60] ({f(x-0.15)},{f(yb)}) -- ({f(x-0.15)},{f(yt)});")
        w(f"\\node[note,anchor=east,align=right] at ({f(x-0.4)},{f((yt+yb)/2)}) {{{txt}}};")
barra("J3", "lado A (pino 1 no canto superior esquerdo)", 3.1, 17.6, J3,
      [(1, 2, "\\textbf{Alim./reset}"), (3, 7, "\\textbf{Analógicas}\\\\PORTA"), (8, 13, "\\textbf{Analógicas}\\\\PORTB: INT,\\\\IOC, pull-up")])
barra("J4", "lado B (pino 1 no canto superior direito)", 10.9, 17.6, J4,
      [(1, 1, "\\textbf{Terra}"), (2, 3, "\\textbf{UART}"), (4, 6, "\\textbf{SPI / I\\textsuperscript{2}C}"),
       (7, 9, "\\textbf{PWM}"), (10, 12, "\\textbf{Digitais}\\\\timer")])

def row(a, b): return f"{a} & {b} \\\\"
fun = [
 ("\\multicolumn{2}{l}{\\textbf{J3 --- lado A}}", None),
 ("1 \\ 5V", "Entrada e saída: com USB alimenta o circuito externo; sem USB recebe 4,5--5,5\\,V"),
 ("2 \\ RST", "$\\overline{\\mathrm{MCLR}}$: nível baixo reseta o PIC"),
 ("3 \\ RA0", "AN0, C12IN0$-$, C2OUT*, SS*"),
 ("4 \\ RA1", "AN1, C12IN1$-$"),
 ("5 \\ RA2", "AN2, \\textbf{DACOUT}, VREF$-$, C2IN+"),
 ("6 \\ RA3", "AN3, VREF+, C1IN+"),
 ("7 \\ RA5", "AN4, SS, C2OUT*, CPS7"),
 ("8 \\ RB0", "AN12, \\textbf{INT}, CCP4, CPS0"),
 ("9 \\ RB1", "AN10, P1C, C12IN3$-$, CPS1"),
 ("10 \\ RB2", "AN8, P1B, CPS2"),
 ("11 \\ RB3", "AN9, CCP2*/P2A*, C12IN2$-$, CPS3"),
 ("12 \\ RB4", "AN11, P1D, CPS4"),
 ("13 \\ RB5", "AN13, CCP3*/P3A*, P2B*, T1G*, CPS5"),
 ("\\multicolumn{2}{l}{\\textbf{J4 --- lado B}}", None),
 ("1 \\ GND", "Terra"),
 ("2 \\ RX", "RC7: RX/DT da EUSART (via R6, prevalece sobre o CH340); também P3B"),
 ("3 \\ TX", "RC6: TX/CK da EUSART (via R5); também CCP3/P3A"),
 ("4 \\ RC3", "SCK (SPI) / SCL (I\\textsuperscript{2}C)"),
 ("5 \\ RC4", "SDI (SPI) / SDA (I\\textsuperscript{2}C), T1G*"),
 ("6 \\ RC5", "SDO (SPI)"),
 ("7 \\ RC2", "\\textbf{CCP1}/P1A (PWM com ponte completa P1A--P1D); LED de usuário via R8"),
 ("8 \\ RC1", "\\textbf{CCP2}/P2A*, T1OSI"),
 ("9 \\ RA4", "\\textbf{CCP5}, T0CKI, C1OUT, CPS6"),
 ("10 \\ RC0", "T1CKI, T1OSO, P2B*"),
 ("11 \\ RA6", "I/O digital (livre com o oscilador interno)"),
 ("12 \\ RA7", "I/O digital (livre com o oscilador interno)"),
 ("13 \\ --", "Sem ligação (posição livre)"),
]
lines = []
for a, b in fun:
    lines.append(a + " \\\\" if b is None else row("\\textbf{" + a + "}", b))
tab = ("\\renewcommand{\\arraystretch}{1.12}\\fontsize{7}{8.4}\\selectfont"
       "\\begin{tabular}{l >{\\raggedright\\arraybackslash}p{7.9cm}}\\toprule "
       "\\textbf{Pino} & \\textbf{Funções (\\,* = posição alternativa via APFCON)} \\\\ \\midrule "
       + " ".join(lines) + " \\bottomrule\\end{tabular}")
w(f"\\node[anchor=north west,inner sep=0] at (16.9,18.2) {{{tab}}};")
w("\\node[note,anchor=north west,text width=15.8cm] at (0.3,8.2) {"
  "\\textbf{Como num pinout de Arduino:} 5V e GND no topo, um de cada lado; o lado A reúne as 11 entradas analógicas "
  "(o PORTB inteiro tem também pull-up interno, interrupção por mudança e o INT no RB0); "
  "o lado B reúne as comunicações (UART, SPI/I\\textsuperscript{2}C), o PWM (CCP1, CCP2 e CCP5; o CCP4 no RB0 e o CCP3 no RB5 ficam no lado A) e os digitais restantes."
  "Cada sinal aparece uma única vez. 25 sinais em 26 posições: J4-13 fica sem ligação.\\\\[3pt]"
  "CPS = sensor capacitivo de toque. Além do listado: DAC de 5 bits, 2 comparadores e PWM em ponte completa (P1A--P1D).\\\\[3pt]"
  "As fileiras a 15,24\\,mm deixam uma fileira de furos livre de cada lado na protoboard; na placa-base, a placa encaixa em duas barras fêmea de 13.};")

# ================= E) Regras de uso =================
frame(26.9, 0.2, 41.4, 9.2, "E — Limites e regras de uso")
w("\\node[note,anchor=north west,text width=13.8cm,font=\\fontsize{7}{8.6}\\selectfont] at (27.1,8.5) {"
  "\\begin{itemize}[leftmargin=10pt,itemsep=1pt,topsep=0pt]"
  "\\item \\textbf{Níveis:} pinos em 5\\,V. Entradas Schmitt (porta B, MCLR, T0CKI etc.) só reconhecem nível alto acima de 0,8\\,VDD = 4\\,V: um módulo de 3,3\\,V não aciona o PIC sem conversor de nível.\\\\[1pt]"
  "\\item \\textbf{Corrente:} 25\\,mA por pino (máximo absoluto), 170\\,mA no total do VDD; projete para $\\leq$ 10\\,mA por pino.\\\\[1pt]"
  "\\item \\textbf{UART entre duas placas:} TX$\\rightarrow$RX, RX$\\leftarrow$TX e GND comum. \\textbf{Desligue o fio do RX antes de gravar pela USB}: o TX da outra placa prevalece sobre o CH340 e a gravação falha.\\\\[1pt]"
  "\\item \\textbf{JP1 (220\\,$\\Omega$):} montado para gravar pela USB (bootloader). Gravação por alta tensão no J2 só sem o JP1; em LVP o PICkit funciona com ele montado.\\\\[1pt]"
  "\\item \\textbf{Pino 5V:} com a USB, alimenta o circuito externo (o F1 limita a 500\\,mA no total); sem a USB, aceita 4,5--5,5\\,V de fora. D2 impede que a fonte externa volte para o PC.\\\\[1pt]"
  "\\item \\textbf{Após o reset} os pinos com ADC ficam analógicos: configure ANSELx e TRISx antes de usar como digital."
  "\\end{itemize}};")
esq = folha("Projeto ePIC --- ePIC core, PIC16F1936 (5\\,V) --- GEDRE/UFSM",
            "Folha 1/2 --- Rev. 0 --- 02/12/2026 --- esquemático conceitual, conferir antes do layout")

# ================= BOM =================
bom = [
 ("U1", "1", "Microcontrolador", "PIC16F1936-I/SS (SSOP-28, 1,8--5,5\\,V)", "D", "Retirado das placas Zagonel (ar quente, 300--330\\,\\textdegree C). Limpar e estanhar os terminais; testar com o PICkit antes de soldar (ler o Device ID 0x2360)."),
 ("U2", "1", "Ponte USB-serial", "CH340C (SOP-16, oscilador interno)", "C", "Não confundir com CH340G (exige cristal)."),
 ("J1", "1", "Conector USB-C", "Receptáculo 16 pinos, USB 2.0, PTH", "C", "Mesmo dos kits v1/v2."),
 ("F1", "1", "Fusível rearmável (PTC)", "500\\,mA de manutenção, $\\geq$ 6\\,V, SMD 1206 ou 1812", "C", "Protege a USB do computador."),
 ("D2, D3", "2", "Diodo retificador", "M7 (1N4007 em SMA/DO-214AC)", "D", "Reaproveitados das placas Zagonel. D2 = USB $\\rightarrow$ 5V (5V fica em $\\approx$ 4,2\\,V; se o CH340C falhar, trocar por SS14, mesma footprint). D3 = grampo do auto-reset."),
 ("D5", "1", "Diodo zener", "6\\,V, encapsulamento MELF", "D", "Da doação. Grampo de sobretensão no 5V (com o F1). O de 5,1\\,V não serve: conduziria com a USB em 5,25\\,V."),
 ("D1, D4", "2", "LED", "SMD 1206 (ou 0805), vermelho/verde, alto brilho", "C", "D1 = ligado, D4 = usuário (RC2). Com 1,5\\,k$\\Omega$ trabalham a $\\approx$ 2\\,mA."),
 ("S1", "1", "Chave táctil", "SMD 3$\\times$6\\,mm ou 6$\\times$6\\,mm", "D", "Reset."),
 ("R1, R2", "2", "Resistor", "5,1\\,k$\\Omega$ 1206", "C", "Rd do USB-C. Único valor sem equivalente no estoque: 8,2\\,k$\\Omega$ fica fora da norma e carregadores de 3\\,A deixam de liberar o 5\\,V."),
 ("R3, R8", "2", "Resistor", "1,5\\,k$\\Omega$ 1206 (marcação 152)", "D", "LEDs a $\\approx$ 2\\,mA (usar LED de alto brilho)."),
 ("R4, R7", "2", "Resistor", "10\\,k$\\Omega$ 1206 (marcação 103 ou 1002)", "D", "R4 = TXD do CH340 $\\rightarrow$ RC7; R7 = pull-up do MCLR."),
 ("R5, R6, JP1", "3", "Resistor", "220\\,$\\Omega$ 1206", "D", "R5/R6 = proteção do TX/RX da barra; JP1 = auto-reset (faz o papel de um 0\\,$\\Omega$)."),
 ("C1", "1", "Capacitor cerâmico", "10\\,$\\mu$F 16\\,V X5R/X7R 1206", "C", "Reserva do 5V."),
 ("C2--C5", "4", "Capacitor cerâmico", "100\\,nF 0805", "D", "Da doação. C2/C3 no CH340, C4 auto-reset, C5 no PIC. Confirmar o valor e a quantidade."),
 ("J2", "5 pinos", "Barra de pinos macho", "1$\\times$5, passo 2,54\\,mm, reta", "E", "ICSP, padrão PICkit/Snap."),
 ("J3, J4", "26 pinos", "Barra de pinos macho", "2$\\times$ 1$\\times$13, passo 2,54\\,mm", "E", "Soldadas por baixo, para encaixar na protoboard. J4-13 pode ficar sem pino."),
 ("--", "1", "Placa de circuito impresso", "Dupla face, $\\approx$ 20$\\times$45\\,mm", "F", ""),
]
bom_tex = folha_bom("ePIC core --- Lista de materiais", "Folha 2/2 --- Rev. 0 --- 02/12/2026", bom,
    "Resistores 1206 do estoque (220\\,$\\Omega$, 1,5\\,k$\\Omega$, 10\\,k$\\Omega$); só o 5,1\\,k$\\Omega$ do USB-C é comprado. Das placas Zagonel saem o PIC e os M7; o zener, os resistores e capacitores 0805 também vêm da doação.")
salvar("epic_core.tex", [esq, bom_tex])
