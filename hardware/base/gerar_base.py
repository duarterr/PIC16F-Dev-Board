# Gera epic_base.tex (CircuiTikZ): placa-base do Projeto ePIC.
# Recebe a placa core e traz os periféricos didáticos (herda o Kit 1 da v1), tudo em 5 V.
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from comum import *

# ================= A) Encaixe do core =================
frame(0, 9.6, 13.6, 28.6, "A — Encaixe do core (duas barras fêmea 1$\\times$13)")
LADO_A = [("A1", "5V", "5V"), ("A2", "RST", None), ("A3", "RA0/AN0", "POT"), ("A4", "RA1/AN1", "LDR"),
          ("A5", "RA2/AN2/DAC", "RA2"), ("A6", "RA3/AN3", "RA3"), ("A7", "RA5/AN4", "RA5"),
          ("A8", "RB0/INT", "BTN1"), ("A9", "RB1", "BTN2"), ("A10", "RB2", "BTN3"), ("A11", "RB3", "BTN4"),
          ("A12", "RB4", "DIG1"), ("A13", "RB5", "DIG2")]
LADO_B = [("B1", "GND", "GND"), ("B2", "RX (RC7)", "RX"), ("B3", "TX (RC6)", "TX"), ("B4", "RC3/SCK/SCL", "SCK\\_SCL"),
          ("B5", "RC4/SDA", "SDA"), ("B6", "RC5/SDO", "SDO"), ("B7", "RC2/CCP1", "RC2"), ("B8", "RC1/CCP2", "BUZ"),
          ("B9", "RA4/CCP5", "RA4"), ("B10", "RC0/T1CKI", "RC0"), ("B11", "RA6", "LATCH"), ("B12", "RA7", "OE\\_595"),
          ("B13", "n.c.", None)]
X1 = ic("X1", "ePIC core (J1 = lado A, J2 = lado B)", 4.6, 27.2,
        [(n, t) for n, t, _ in LADO_A], [(n, t) for n, t, _ in LADO_B], wd=4.2, pitch=0.6)
for n, _, nt in LADO_A:
    net(X1[n], nt, "l", 0.3) if nt else nc(X1[n], "l")
for n, _, nt in LADO_B:
    net(X1[n], nt, "r", 0.3) if nt else nc(X1[n], "r")
uso = [("A1", "5V", "Alimentação vinda do core (USB) ou de fonte no J6"),
       ("A3", "RA0", "Potenciômetro RV1 (AN0)"), ("A4", "RA1", "Sensor de luz LDR1 (AN1)"),
       ("A5--A7", "RA2, RA3, RA5", "Expansão J5 (analógicas, DAC no RA2)"),
       ("A8--A11", "RB0--RB3", "Botões S1--S4 (pull-up interno; S1 no INT)"),
       ("A12, A13", "RB4, RB5", "Dígitos 1 e 2 do display (Q1, Q2)"),
       ("B2, B3", "RX, TX", "J3, UART entre dois kits"),
       ("B4, B6", "RC3, RC5", "SCK e SDO dos 74HC595; RC3 também é o SCL do J4"),
       ("B5", "RC4", "SDA do J4 (I\\textsuperscript{2}C)"),
       ("B7", "RC2", "LED de usuário (no core) e J5"),
       ("B8", "RC1", "Buzzer BZ1 (PWM do CCP2)"),
       ("B9, B10", "RA4, RC0", "Expansão J5 (CCP5, T1CKI)"),
       ("B11, B12", "RA6, RA7", "LATCH e $\\overline{\\mathrm{OE}}$ dos 74HC595")]
lin = " ".join(f"{a} & {b} & {c} \\\\" for a, b, c in uso)
w("\\node[anchor=north west,inner sep=0] at (0.4,18.4) {\\renewcommand{\\arraystretch}{1.12}\\fontsize{7}{8.4}\\selectfont"
  "\\begin{tabular}{l l >{\\raggedright\\arraybackslash}p{6.6cm}}\\toprule \\textbf{Pino} & \\textbf{Sinal} & \\textbf{Uso na placa-base} \\\\ \\midrule "
  + lin + " \\bottomrule\\end{tabular}};")
w("\\node[note,anchor=north west,text width=12.8cm] at (0.3,12.2) {"
  "O core encaixa com a USB para fora da placa. Os sinais usados aqui são fixos: para usar um pino em outra coisa, "
  "leve o core para a protoboard. Pinos livres saem no J5.};")

# ================= B) Display e barra de LEDs =================
DX, DY = 14.4, 9.6
frame(14.0, 9.6, 41.4, 28.6, "B — Display duplo de 7 segmentos e barra de 8 LEDs (2$\\times$74HC595 em cascata via SPI)")
def hc595(ref, x, y, label):
    return ic(ref, label, x, y,
              [("14", "DS"), ("11", "SH\\_CP"), ("12", "ST\\_CP"), ("10", "$\\overline{\\mathrm{MR}}$"), ("13", "$\\overline{\\mathrm{OE}}$"), ("16", "VCC"), ("8", "GND")],
              [("15", "QA"), ("1", "QB"), ("2", "QC"), ("3", "QD"), ("4", "QE"), ("5", "QF"), ("6", "QG"), ("7", "QH"), ("9", "QH$'$")],
              wd=2.6, pitch=0.6)
U1 = hc595("U1", 2.2+DX, 17.6+DY, "74HC595 (segmentos)")
U2 = hc595("U2", 2.2+DX, 9.0+DY, "74HC595 (barra de LEDs)")
for U in (U1, U2):
    net(U["11"], "SCK\\_SCL", "l"); net(U["12"], "LATCH", "l"); net(U["13"], "OE\\_595", "l")
    net(U["10"], "5V", "l"); net(U["16"], "5V", "l"); net(U["8"], "GND", "l")
net(U1["14"], "SDO", "l")
qx, qy = U1["9"]; sx, sy = U2["14"]
w(f"\\draw ({f(qx)},{f(qy)}) -- ({f(qx+0.4)},{f(qy)}) -- ({f(qx+0.4)},{f(qy-0.9)}) -- ({f(sx-0.4)},{f(qy-0.9)}) -- ({f(sx-0.4)},{f(sy)}) -- ({f(sx)},{f(sy)});")
w(f"\\node[pinnum,anchor=south] at ({f((qx+sx)/2)},{f(qy-0.9)}) {{cascata QH$'\\rightarrow$DS}};")
nc(U2["9"])
w(f"\\draw ({f(9.0+DX)},{f(2.4+DY)}) to[C,l_={{\\tiny C1, C2 100\\,nF 0805 (um junto a cada 595)}}] ({f(9.0+DX)},{f(1.0+DY)}) node[ground]{{}}; \\draw ({f(9.0+DX)},{f(2.4+DY)}) -- ({f(9.0+DX)},{f(2.7+DY)}) node[net,anchor=south] {{5V}};")
# OE com pull-up: display apagado até o firmware liberar
ox0, oy0 = 14.6+DX, 4.4+DY
w(f"\\draw ({f(ox0)},{f(oy0)}) node[net,anchor=east] {{OE\\_595}} -- ({f(ox0+0.8)},{f(oy0)});"); dot((ox0+0.8, oy0))
w(f"\\draw ({f(ox0+0.8)},{f(oy0)}) to[R,l={{\\tiny R19 100\\,k$\\Omega$}}] ({f(ox0+0.8)},{f(oy0+1.5)});"); vcc((ox0+0.8, oy0+1.5))
w(f"\\node[note,anchor=west,text width=9.6cm] at ({f(ox0+1.6)},{f(oy0+0.4)}) {{R19 mantém $\\overline{{\\mathrm{{OE}}}}$ em nível alto: display e barra ficam apagados no reset e enquanto o programa não usar o RA7. "
  "Assim as aulas de GPIO, botões e ADC não acendem nada por acaso, sem precisar de jumper.};")
# segmentos
dispx = 13.2 + DX
for i, k in enumerate(["15", "1", "2", "3", "4", "5", "6", "7"]):
    x, y = U1[k]
    w(f"\\draw ({f(x)},{f(y)}) to[R,l={{\\tiny R{1+i} 1,5\\,k$\\Omega$}}] ({f(dispx-0.8)},{f(y)}) -- ({f(dispx)},{f(y)});")
DS = ic("DS1", "Display 7 seg. duplo, catodo comum (doação)", dispx+0.8, 17.6+DY,
        [("a", "a"), ("b", "b"), ("c", "c"), ("d", "d"), ("e", "e"), ("f", "f"), ("g", "g"), ("dp", "dp")],
        [("k1", "COM1"), ("k2", "COM2")], wd=5.0)
W8, H8 = 1.0, 0.95
for j, ox in enumerate((dispx + 1.9, dispx + 3.5)):
    oy = 13.4 + DY
    w(f"\\begin{{scope}}[line width=2.2pt, line cap=round, color=red!70!black, xshift={f(ox)}cm, yshift={f(oy)}cm]")
    w(f"\\draw (0.1,{2*H8}) -- ({W8},{2*H8}); \\draw ({W8+0.05},{2*H8-0.1}) -- ({W8+0.05},{H8+0.1}); \\draw ({W8+0.05},{H8-0.1}) -- ({W8+0.05},0.1); \\draw (0.1,0) -- ({W8},0); \\draw (0.0,{H8-0.1}) -- (0.0,0.1); \\draw (0.0,{2*H8-0.1}) -- (0.0,{H8+0.1}); \\draw (0.1,{H8}) -- ({W8},{H8}); \\fill ({W8+0.25},0) circle (0.08);")
    w("\\end{scope}")
    w(f"\\node[pinnum,anchor=north] at ({f(ox+0.5)},{f(oy-0.15)}) {{dígito {j+1}}};")
w(f"\\node[pinnum,anchor=north west] at ({f(dispx+0.8)},{f(17.6+DY-5.45)}) {{pinos conforme o display da doação (conferir)}};")
w(f"\\draw ({f(24.3+DX)},{f(13.4+DY)}) node[npn](Q1){{}}; \\draw ({f(22.5+DX)},{f(15.4+DY)}) node[npn](Q2){{}};")
c1x, c1y = DS["k1"]; c2x, c2y = DS["k2"]
w(f"\\draw ({f(c1x)},{f(c1y)}) -| (Q1.C); \\draw ({f(c2x)},{f(c2y)}) -| (Q2.C);")
w("\\draw (Q1.E) node[ground]{}; \\draw (Q2.E) node[ground]{};")
w("\\draw (Q1.B) to[R,l_={\\tiny R17 10\\,k$\\Omega$}] ++(-1.7,0) node[net,anchor=east] {DIG1};")
w("\\draw (Q2.B) to[R,l_={\\tiny R18 10\\,k$\\Omega$}] ++(-1.7,0) node[net,anchor=east] {DIG2};")
w("\\node[pinname,anchor=west] at ([xshift=2pt]Q1.east) {Q1 BC547C}; \\node[pinname,anchor=west] at ([xshift=2pt]Q2.east) {Q2 BC547C};")
# barra de 8 LEDs
busx = 11.6 + DX
for i, k in enumerate(["15", "1", "2", "3", "4", "5", "6", "7"]):
    x, y = U2[k]
    w(f"\\draw ({f(x)},{f(y)}) to[R,l={{\\tiny R{9+i} 1,5\\,k$\\Omega$}}] ({f(x+3.2)},{f(y)}) to[leDo] ({f(x+5.0)},{f(y)}) -- ({f(busx)},{f(y)});")
lyt = U2["15"][1]; lyb = U2["7"][1]
w(f"\\node[pinname,anchor=south] at ({f(U2['15'][0]+4.1)},{f(lyt+0.75)}) {{LED1 (QA) \\dots\\ LED8 (QH), 5\\,mm}};")
w(f"\\draw ({f(busx)},{f(lyt)}) -- ({f(busx)},{f(lyb-0.6)}) node[ground]{{}};")
for k in ["1", "2", "3", "4", "5", "6", "7"]:
    dot((busx, U2[k][1]))
w(f"\\node[note,anchor=north west,text width=11.6cm] at ({f(13.6+DX)},{f(9.4+DY)}) {{\\textbf{{Multiplexação:}} U1 envia os segmentos, comuns aos dois dígitos; DIG1/DIG2 (RB4/RB5) ligam Q1/Q2, que fecham o catodo de cada dígito. "
  f"O firmware alterna os dígitos numa interrupção de timer ($\\geq$ 100\\,Hz por dígito): enviar 2 bytes pela SPI [barra, segmentos], dar o pulso de LATCH e acender o dígito. Apagar os dois dígitos antes de trocar os segmentos evita \\emph{{ghosting}}.\\\\[3pt]"
  f"Segmentos e LEDs com 1,5\\,k$\\Omega$ (estoque): $\\approx$ 2\\,mA cada, 16\\,mA por 595 com tudo aceso (limite 70\\,mA). "
  f"Se o display da doação ficar fraco, o menor valor seguro é 470\\,$\\Omega$ ($\\approx$ 6\\,mA, 50\\,mA com os 8 segmentos).}};")

# ================= C) Botões, potenciômetro, luz e buzzer =================
frame(0, 0.2, 20.6, 9.2, "C — Botões, potenciômetro, sensor de luz e buzzer")
for i in range(4):
    x0 = 1.0 + i * 1.9
    w(f"\\draw ({f(x0)},{f(7.6)}) node[net,anchor=south] {{BTN{i+1}}} -- ({f(x0)},{f(7.3)}) to[push button,l_={{\\tiny S{i+1}}}] ({f(x0)},{f(5.7)}) node[ground]{{}};")
px0 = 9.4
w(f"\\draw ({f(px0)},{f(7.8)}) to[pR,n=pot,l_={{\\tiny RV1 10\\,k$\\Omega$}}] ({f(px0)},{f(5.0)}) node[ground]{{}};")
vcc((px0, 7.8))
w("\\draw (pot.wiper) -- ++(0.7,0) coordinate (wp) -- ++(0.5,0) node[net,anchor=west] {POT};")
w("\\draw (wp) to[C,l={\\tiny C3 100\\,nF}] ++(0,-1.4) node[ground]{};")
w("\\fill (wp) circle (0.06);")
lx0 = 13.6
w(f"\\draw ({f(lx0)},{f(7.8)}) to[phR,l_={{\\tiny LDR1}}] ({f(lx0)},{f(6.4)}) to[R,l_={{\\tiny R20 10\\,k$\\Omega$}}] ({f(lx0)},{f(5.0)}) node[ground]{{}};")
vcc((lx0, 7.8)); dot((lx0, 6.4))
w(f"\\draw ({f(lx0)},{f(6.4)}) -- ({f(lx0+0.5)},{f(6.4)}) node[net,anchor=west] {{LDR}};")
bx0 = 17.6
w(f"\\draw ({f(bx0)},{f(7.6)}) node[net,anchor=south] {{BUZ}} -- ({f(bx0)},{f(7.3)}) to[R,l_={{\\tiny R21 220\\,$\\Omega$}}] ({f(bx0)},{f(6.2)});")
w(f"\\draw ({f(bx0)},{f(6.2)}) node[ocirc]{{}} ({f(bx0)},{f(5.6)}) node[ocirc]{{}};")
w(f"\\draw[densely dashed] ({f(bx0+0.12)},{f(6.14)}) -- ({f(bx0+0.12)},{f(5.66)}); \\node[pinname,anchor=west] at ({f(bx0+0.2)},{f(5.9)}) {{JP1 som}};")
w(f"\\draw ({f(bx0)},{f(5.6)}) to[buzzer,l_={{\\tiny BZ1}}] ({f(bx0)},{f(4.2)}) node[ground]{{}};")
w("\\node[note,anchor=north west,text width=20.0cm] at (0.3,3.6) {"
  "Botões entre o pino e o GND, \\textbf{sem resistor}: o PORTB tem pull-up interno (OPTION\\_REG.$\\overline{\\mathrm{WPUEN}}$ = 0 e WPUB) e interrupção por mudança (IOC); S1 também está no INT (RB0). "
  "RV1 de 10\\,k$\\Omega$ respeita a impedância máxima recomendada para o ADC (C3 filtra o cursor). "
  "LDR1 com R20 forma um divisor: mais luz, tensão maior no AN1. "
  "BZ1 é um buzzer \\emph{passivo} (piezo sem oscilador): o som vem do PWM do CCP2 no RC1, o que dá aulas de frequência e notas musicais. "
  "\\textbf{JP1 aberto silencia o buzzer} (padrão, para não virar barulho na sala).};")

# ================= D) Conectores =================
frame(21.0, 0.2, 31.0, 9.2, "D — Conectores")
J3 = ic("J3", "UART kit a kit", 23.0, 8.0, [("1", "TX"), ("2", "RX"), ("3", "GND")], [], wd=1.8, pitch=0.45)
net(J3["1"], "TX", "l", 0.3); net(J3["2"], "RX", "l", 0.3); net(J3["3"], "GND", "l", 0.3)
J4 = ic("J4", "I\\textsuperscript{2}C", 23.0, 5.7, [("1", "GND"), ("2", "VCC"), ("3", "SCL"), ("4", "SDA")], [], wd=1.8, pitch=0.45)
net(J4["1"], "GND", "l", 0.3); net(J4["2"], "5V", "l", 0.3); net(J4["3"], "SCK\\_SCL", "l", 0.3); net(J4["4"], "SDA", "l", 0.3)
for i, nm in enumerate(("SCK\\_SCL", "SDA")):
    xx = 21.9 + i * 1.6
    w(f"\\draw ({f(xx)},{f(1.0)}) node[net,anchor=north] {{{nm}}} -- ({f(xx)},{f(1.2)}) to[R,l={{\\tiny R{22+i} 10\\,k$\\Omega$}}] ({f(xx)},{f(2.4)});"); vcc((xx, 2.4))
J5 = ic("J5", "Expansão", 28.6, 8.0, [("1", "5V"), ("2", "GND"), ("3", "RA2/DAC"), ("4", "RA3"), ("5", "RA5"), ("6", "RA4/CCP5"), ("7", "RC0"), ("8", "RC2/CCP1")], [], wd=1.9, pitch=0.5)
for k, nm in (("1", "5V"), ("2", "GND"), ("3", "RA2"), ("4", "RA3"), ("5", "RA5"), ("6", "RA4"), ("7", "RC0"), ("8", "RC2")):
    net(J5[k], nm, "l", 0.3)
J6 = ic("J6", "Fonte externa", 28.6, 2.6, [("1", "5V"), ("2", "GND")], [], wd=1.9, pitch=0.5)
net(J6["1"], "5V", "l", 0.3); net(J6["2"], "GND", "l", 0.3)

# ================= E) Regras =================
frame(31.4, 0.2, 41.4, 9.2, "E — Alimentação e regras de uso")
w("\\node[note,anchor=north west,text width=9.6cm] at (31.6,8.5) {"
  "\\begin{itemize}[leftmargin=10pt,itemsep=2pt,topsep=0pt]"
  "\\item \\textbf{Alimentação:} pela USB do core (até 500\\,mA, limitados pelo PTC) ou por uma fonte de 5\\,V no J6 com a USB desligada ou ligada (o diodo do core isola o PC). A placa-base não tem regulador. C4 (2,2\\,$\\mu$F, filme da doação) é a reserva do 5V da placa.\\\\[1pt]"
  "\\item \\textbf{J3:} cabo cruzado entre dois kits (TX$\\rightarrow$RX, RX$\\leftarrow$TX, GND). Desligue antes de gravar pela USB.\\\\[1pt]"
  "\\item \\textbf{J4 e o display dividem o RC3} (SCK e SCL vêm do mesmo módulo MSSP): use I\\textsuperscript{2}C ou o display, um de cada vez. Os pulsos do I\\textsuperscript{2}C não aparecem no display, porque o LATCH não pulsa.\\\\[1pt]"
  "\\item \\textbf{J4} segue a pinagem comum dos módulos I\\textsuperscript{2}C (GND, VCC, SCL, SDA), em 5\\,V. Módulos de 3,3\\,V precisam de conversor de nível."
  "\\end{itemize}};")
w("\\draw (39.4,1.0) node[ground]{} to[C,l_={\\tiny C4 2,2\\,$\\mu$F}] (39.4,2.4) node[net,anchor=south] {5V};")

esq = folha("Projeto ePIC --- ePIC base, periféricos didáticos (recebe o core) --- GEDRE/UFSM",
            "Folha 1/2 --- Rev. 0 --- 02/12/2026 --- esquemático conceitual, conferir antes do layout")

bom = [
 ("X1", "1", "ePIC core", "Ver o esquemático do core", "F", "Encaixa nas barras J1/J2; sai para usar em protoboard."),
 ("J1, J2", "26 pinos", "Barra de pinos fêmea", "2$\\times$ 1$\\times$13, passo 2,54\\,mm, fileiras a 15,24\\,mm", "E", "Soquete do core."),
 ("U1, U2", "2", "Registrador de deslocamento", "74HC595, DIP-16", "C", "Família HC (não HCT). Soquete DIP-16 opcional."),
 ("DS1", "1", "Display 7 segmentos duplo", "Catodo comum, vermelho", "D", "Levantar a pinagem física antes do layout."),
 ("LED1--LED8", "8", "LED", "5\\,mm vermelho", "D", "Barra de LEDs."),
 ("Q1, Q2", "2", "Transistor NPN", "BC547C (TO-92)", "D", "Seleção dos dígitos."),
 ("S1--S4", "4", "Chave táctil", "6$\\times$6\\,mm, 4 terminais", "D", "Sem resistor: pull-up interno do PORTB."),
 ("RV1", "1", "Potenciômetro linear", "10\\,k$\\Omega$ (trimpot ou eixo)", "E", "Não usar o de 2,2\\,M$\\Omega$ da doação (alto demais para o ADC)."),
 ("LDR1", "1", "Fotorresistor", "GL5528 (5 mm), $\\approx$ 10--20\\,k$\\Omega$ com luz ambiente", "C", ""),
 ("BZ1", "1", "Buzzer passivo", "Piezo sem oscilador, 12\\,mm, 5\\,V", "C", "Passivo: o tom vem do PWM."),
 ("R1--R16", "16", "Resistor", "1,5\\,k$\\Omega$ 1206 (marcação 152)", "D", "Segmentos e barra, $\\approx$ 2\\,mA. Se o display ficar fraco: 470\\,$\\Omega$ nos R1--R8."),
 ("R17, R18, R20, R22, R23", "5", "Resistor", "10\\,k$\\Omega$ 1206 (marcação 103 ou 1002)", "D", "Bases de Q1/Q2, divisor do LDR, pull-ups do I\\textsuperscript{2}C."),
 ("R19", "1", "Resistor", "100\\,k$\\Omega$ 1206 (marcação 104)", "D", "Pull-up do $\\overline{\\mathrm{OE}}$ dos 595."),
 ("R21", "1", "Resistor", "220\\,$\\Omega$ 1206", "D", "Série do buzzer."),
 ("C1--C3", "3", "Capacitor cerâmico", "100\\,nF 0805", "D", "Desacoplamento dos 595 e filtro do potenciômetro."),
 ("C4", "1", "Capacitor de filme", "2,2\\,$\\mu$F", "D", "Reserva do 5V da placa-base."),
 ("J3--J6, JP1", "19 pinos", "Barra de pinos macho", "Passo 2,54\\,mm", "E", "J3 = 3, J4 = 4, J5 = 8, J6 = 2, JP1 = 2."),
 ("JP1", "1", "Jumper (shunt)", "Passo 2,54\\,mm", "E", "Liga o buzzer."),
 ("--", "1", "Placa de circuito impresso", "Dupla face, a projetar", "F", ""),
]
bom_tex = folha_bom("ePIC base --- Lista de materiais", "Folha 2/2 --- Rev. 0 --- 02/12/2026", bom,
    "Resistores 1206 do estoque (220\\,$\\Omega$, 1,5\\,k$\\Omega$, 10\\,k$\\Omega$, 100\\,k$\\Omega$). A comprar: os dois 74HC595, o LDR e o buzzer.")
salvar("epic_base.tex", [esq, bom_tex])
