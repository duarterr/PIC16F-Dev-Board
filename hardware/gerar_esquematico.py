# Gera kit_pic16lf1824.tex (CircuiTikZ)
out = []
P = {}  # pinos: P[ref][chave] = (x, y)
def w(s): out.append(s)
def f(v): return f"{v:.2f}"
def pt(p): return f"({f(p[0])},{f(p[1])})"

def ic(ref, title, x, y, left, right, wd=3.4, pitch=0.6, stub=0.8):
    n = max(len(left), len(right))
    h = (n + 1) * pitch
    w(f"\\draw[ic] ({f(x)},{f(y)}) rectangle ({f(x+wd)},{f(y-h)});")
    w(f"\\node[reflbl,anchor=south west] at ({f(x)},{f(y+0.05)}) {{\\textbf{{{ref}}}\\ {title}}};")
    P[ref] = {}
    for i, (num, name) in enumerate(left):
        py = y - (i + 1) * pitch
        w(f"\\draw ({f(x)},{f(py)}) -- ({f(x-stub)},{f(py)});")
        w(f"\\node[pinnum,anchor=south] at ({f(x-stub/2)},{f(py)}) {{{num}}};")
        w(f"\\node[pinname,anchor=west] at ({f(x+0.08)},{f(py)}) {{{name}}};")
        P[ref][str(num)] = (x - stub, py)
    for i, (num, name) in enumerate(right):
        py = y - (i + 1) * pitch
        w(f"\\draw ({f(x+wd)},{f(py)}) -- ({f(x+wd+stub)},{f(py)});")
        w(f"\\node[pinnum,anchor=south] at ({f(x+wd+stub/2)},{f(py)}) {{{num}}};")
        w(f"\\node[pinname,anchor=east] at ({f(x+wd-0.08)},{f(py)}) {{{name}}};")
        P[ref][str(num)] = (x + wd + stub, py)
    return P[ref]

def net(p, name, d="r", L=0.5):
    if d == "r":
        w(f"\\draw {pt(p)} -- ++({L},0) node[net,anchor=west] {{{name}}};")
    elif d == "l":
        w(f"\\draw {pt(p)} -- ++({-L},0) node[net,anchor=east] {{{name}}};")
    elif d == "u":
        w(f"\\draw {pt(p)} -- ++(0,{L}) node[net,anchor=south] {{{name}}};")
    else:
        w(f"\\draw {pt(p)} -- ++(0,{-L}) node[net,anchor=north] {{{name}}};")

def vcc(p, name="3V3"):
    x, y = p
    w(f"\\draw ({f(x)},{f(y)}) -- ({f(x)},{f(y+0.35)}); \\draw[thick] ({f(x-0.22)},{f(y+0.35)}) -- ({f(x+0.22)},{f(y+0.35)}) node[pwr,anchor=south] at ({f(x)},{f(y+0.37)}) {{{name}}};")

def gnd(p):
    w(f"\\draw {pt(p)} node[ground]{{}};")

def frame(x0, y0, x1, y1, title):
    w(f"\\draw[frame] ({x0},{y0}) rectangle ({x1},{y1});")
    w(f"\\node[ftitle,anchor=north west] at ({x0+0.15},{y1-0.1}) {{{title}}};")

def dot(p):
    w(f"\\fill {pt(p)} circle (0.06);")

def sec_ABC(kit):
    global J1,U2,U3,U1,J2,J4
    # ============== A) Alimentação ==============
    frame(0, 19.4, 13.6, 28.6, "A — Entrada USB-C e regulador 3,3 V")
    J1 = ic("J1", "USB-C (só 2.0)", 1.6, 27.4, [], [("A4/B9", "VBUS"), ("A6/B6", "D+"), ("A7/B7", "D$-$"), ("A5", "CC1"), ("B5", "CC2"), ("A1/B12", "GND")], wd=2.4)
    net(J1["A6/B6"], "USB\\_D+")
    net(J1["A7/B7"], "USB\\_D$-$")
    gnd(J1["A1/B12"])
    # CC pulldowns
    for k, xx, rr in (("A5", 6.4, "R28"), ("B5", 5.4, "R29")):
        x, y = J1[k]
        w(f"\\draw ({f(x)},{f(y)}) -- ({f(xx)},{f(y)}) to[R,l={{\\tiny {rr} 4,7\\,k$\\Omega$}}] ({f(xx)},{f(y-1.6)}) node[ground]{{}};")
        dot((xx, y)) if False else None
    # VBUS -> LDO
    vx, vy = J1["A4/B9"]
    U2 = ic("U2", "LD1117V33 (TO-220)", 8.4, 27.5, [("3", "IN")], [("2", "OUT")], wd=2.0, pitch=0.7)
    inx, iny = U2["3"]
    w(f"\\draw ({f(vx)},{f(vy)}) to[fuse,l={{\\tiny F1 PTC 500\\,mA}}] ({f(vx+1.6)},{f(vy)}) -- ({f(inx)},{f(iny)});")
    net((vx+1.85, vy), "VBUS", "u", 0.3); dot((vx+1.85, vy))
    # GND pin of LDO (bottom)
    gx = 9.4; gy = 27.5 - 1.4
    w(f"\\draw ({f(gx)},{f(gy)}) -- ({f(gx)},{f(gy-0.5)}) node[pinnum,anchor=west] at ({f(gx)},{f(gy-0.25)}) {{1}};")
    w(f"\\node[pinname,anchor=south] at ({f(gx)},{f(gy)}) {{GND}};")
    gnd((gx, gy-0.5))
    # C in / C out
    cix = inx - 0.5
    w(f"\\draw ({f(cix)},{f(iny)}) to[C,l_={{\\tiny C1 10\\,$\\mu$F}}] ({f(cix)},{f(iny-1.6)}) node[ground]{{}};"); dot((cix, iny))
    ox, oy = U2["2"]
    w(f"\\draw ({f(ox)},{f(oy)}) -- ({f(ox+1.7)},{f(oy)});")
    w(f"\\draw ({f(ox+0.5)},{f(oy)}) to[C,l={{\\tiny C2 22\\,$\\mu$F}}] ({f(ox+0.5)},{f(oy-1.6)}) node[ground]{{}};"); dot((ox+0.5, oy))
    vcc((ox+1.7, oy))
    # LED de power
    lx = ox + 1.7
    w(f"\\draw ({f(lx)},{f(oy)}) to[R,l={{\\tiny R3 220\\,$\\Omega$}}] ({f(lx)},{f(oy-1.7)}) to[leDo,l={{\\tiny D1 ON}}] ({f(lx)},{f(oy-3.3)}) node[ground]{{}};")
    w(f"\\node[note,anchor=north west,text width=12.8cm] at (0.3,22.0) {{CC1/CC2 com R28/R29 (Rd = 5,1\\,k$\\Omega$ $\\pm$20\\,\\% pela norma; 4,7\\,k$\\Omega$ da doação atende) fazem a fonte USB-C entregar 5\\,V. U2: LD1117V33 em TO-220 (PTH) ou AMS1117-3.3 em SOT-223, mesma pinagem (1 GND, 2 OUT, 3 IN). O regulador pede C2 $\\geq$ 22\\,$\\mu$F eletrolítico ou tântalo (cerâmico puro pode oscilar). Todo o kit roda em 3,3\\,V: o PIC16\\textbf{{LF}}1824 aceita no máximo 3,6\\,V. F1 (PTC rearmável) protege a USB do computador contra curtos " + ("na placa ou em módulos ligados ao J3." if kit == 1 else "na protoboard.") + " A queda no PTC ($\\approx$ 0,1\\,V a 150\\,mA) soma-se ao \\emph{dropout} de $\\approx$ 1,1\\,V do regulador: evite PTC de resistência alta.};")

    # ============== B) CH340C ==============
    frame(14.0, 19.4, 26.6, 28.6, "B — Ponte USB-serial CH340C e auto-reset")
    U3 = ic("U3", "CH340C", 17.9, 27.4,
            [("16", "VCC"), ("4", "V3"), ("5", "UD+"), ("6", "UD$-$"), ("1", "GND")],
            [("2", "TXD"), ("3", "RXD"), ("13", "DTR\\#"), ("14", "RTS\\#"), ("9", "CTS\\#")], wd=2.8)
    x16, y16 = U3["16"]; x4, y4 = U3["4"]
    w(f"\\draw ({f(x16)},{f(y16)}) -- ({f(x16-0.6)},{f(y16)}) -- ({f(x4-0.6)},{f(y4)}) -- ({f(x4)},{f(y4)});")
    dot((x16-0.6, y16)); vcc((x16-0.6, y16))
    w(f"\\draw ({f(x16-0.6)},{f(y16)}) -- ({f(x16-1.6)},{f(y16)}) to[C,l_={{\\tiny C3 47\\,nF}}] ({f(x16-1.6)},{f(y16-1.6)}) node[ground]{{}};")
    net(U3["5"], "USB\\_D+", "l"); net(U3["6"], "USB\\_D$-$", "l")
    gnd(U3["1"])
    x, y = U3["2"]
    w(f"\\draw ({f(x)},{f(y)}) to[R,l={{\\tiny R2 4,7\\,k$\\Omega$}}] ({f(x+1.8)},{f(y)}) -- ++(0.3,0) node[net,anchor=west] {{UART\\_RX}};")
    w(f"\\draw {pt(U3['3'])} -- ++(2.1,0) node[net,anchor=west] {{UART\\_TX}};")
    for k in ("14", "9"):
        x, y = U3[k]
        w(f"\\draw ({f(x)},{f(y)}) -- ++(0.35,0) node[ncx]{{}};")
    # auto-reset
    dx, dy = U3["13"]
    w(f"\\draw ({f(dx)},{f(dy)}) to[C,l_={{\\tiny C4 100\\,nF}}] ({f(dx+2.2)},{f(dy)}) -- ({f(dx+2.6)},{f(dy)});")
    jx = dx + 2.6
    w(f"\\draw ({f(jx)},{f(dy)}) node[ocirc]{{}} ({f(jx+0.6)},{f(dy)}) node[ocirc]{{}};")
    w(f"\\draw[densely dashed] ({f(jx+0.06)},{f(dy+0.12)}) -- ({f(jx+0.54)},{f(dy+0.12)});")
    w(f"\\node[pinname,anchor=south] at ({f(jx+0.3)},{f(dy+0.15)}) {{JP1}};")
    net((jx+0.6, dy), "MCLR", "r", 0.4)
    w(f"\\node[note,anchor=north west,text width=12.0cm] at (14.3,21.2) {{O CH340C tem oscilador interno (sem cristal). Com VCC e V3 em 3,3\\,V, TXD/RXD já saem em nível de 3,3\\,V. DTR\\# $\\rightarrow$ C4 $\\rightarrow$ MCLR reseta o PIC ao abrir a porta serial e faz entrar no bootloader. \\textbf{{Abra JP1 ao usar o MPLAB Snap no J2}} (o capacitor atrapalha o ICSP). $\\times$ = pino não conectado." + ("\\\\[2pt] \\textbf{J4 (dois kits):} cabo cruzado TX$\\leftrightarrow$RX e GND comum. R2 (4,7\\,k$\\Omega$) deixa o TX do outro kit prevalecer sobre o CH340; o TX do PIC continua visível no terminal do PC." if kit == 1 else "\\\\[2pt] R2 permite que um circuito na protoboard (ou outro kit) acione o RX do PIC pela barra J5, prevalecendo sobre o CH340.") + "};")

    if kit == 1:
      J4 = ic("J4", "UART kit-a-kit", 23.4, 24.6, [("1", "TX"), ("2", "RX"), ("3", "GND")], [], wd=2.2, pitch=0.5)
      net(J4["1"], "UART\\_TX", "l", 0.4); net(J4["2"], "UART\\_RX", "l", 0.4)
      x, y = J4["3"]; w(f"\\draw ({f(x)},{f(y)}) -- ++(-0.4,0) node[net,anchor=east] {{GND}};")

    # ============== C) PIC ==============
    frame(26.9, 13.4, 41.4, 28.6, "C — Microcontrolador PIC16LF1824 (DIP/SOIC-14)")
    U1 = ic("U1", "PIC16LF1824", 31.4, 27.4,
            [("1", "VDD"), ("4", "RA3/MCLR"), ("13", "RA0/ICSPDAT"), ("12", "RA1/ICSPCLK"), ("14", "VSS")],
            [("11", "RA2/INT"), ("2", "RA5/CCP2"), ("3", "RA4/AN3"), ("10", "RC0/SCK"), ("9", "RC1"),
             ("8", "RC2/SDO"), ("7", "RC3"), ("6", "RC4/TX"), ("5", "RC5/RX")], wd=3.6)
    if kit == 1:
        net(U1["11"], "BTN1"); net(U1["2"], "LED\\_RA5"); net(U1["3"], "POT")
        net(U1["10"], "SCK"); net(U1["9"], "BTN2"); net(U1["8"], "SDO"); net(U1["7"], "LATCH")
    else:
        for k, nm in (("11", "RA2"), ("2", "RA5"), ("3", "RA4"), ("10", "RC0"), ("9", "RC1"), ("8", "RC2"), ("7", "RC3")):
            net(U1[k], nm)
    net(U1["6"], "UART\\_TX"); net(U1["5"], "UART\\_RX")
    # VDD
    x1, y1 = U1["1"]
    w(f"\\draw ({f(x1)},{f(y1)}) -- ({f(x1-1.0)},{f(y1)});"); vcc((x1-1.0, y1)); dot((x1-1.0, y1))
    w("\\draw (28.0,24.0) to[C,l={\\tiny C5 47\\,nF (junto ao pino 1)}] (28.0,22.6) node[ground]{}; \\draw (28.0,24.0) -- (28.0,24.3) node[net,anchor=south] {3V3};")
    gnd(U1["14"])
    net(U1["13"], "PGD", "l"); net(U1["12"], "PGC", "l")
    # MCLR network
    mx, my = U1["4"]
    nx = mx - 1.6
    w(f"\\draw ({f(mx)},{f(my)}) -- ({f(nx)},{f(my)});"); dot((nx, my))
    net((nx, my), "MCLR", "l", 0.6)
    # R pull-up + botão: abaixo, para não cruzar
    mcx = 28.0; mcy = 19.4
    w(f"\\draw ({f(mcx)},{f(mcy)}) node[net,anchor=east] {{MCLR}} -- ({f(mcx+0.6)},{f(mcy)});")
    px = mcx + 0.6
    dot((px, mcy))
    w(f"\\draw ({f(px)},{f(mcy)}) to[R,l={{\\tiny R1 10\\,k$\\Omega$}}] ({f(px)},{f(mcy+1.6)});"); vcc((px, mcy+1.6))
    w(f"\\draw ({f(px)},{f(mcy)}) -- ({f(px+1.6)},{f(mcy)}) to[push button,l_={{\\tiny S0 RESET}}] ({f(px+1.6)},{f(mcy-1.6)}) node[ground]{{}};")
    # ICSP header J2
    J2 = ic("J2", "ICSP (Snap/PICkit)", 37.2, 20.6, [("1", "MCLR"), ("2", "VDD"), ("3", "GND"), ("4", "PGD"), ("5", "PGC"), ("6", "LVP/n.c.")], [], wd=2.6, pitch=0.55)
    net(J2["1"], "MCLR", "l");
    x2, y2 = J2["2"]; w(f"\\draw ({f(x2)},{f(y2)}) -- ++(-0.5,0) node[net,anchor=east] {{3V3}};")
    x3, y3 = J2["3"]; w(f"\\draw ({f(x3)},{f(y3)}) -- ++(-0.5,0) node[net,anchor=east] {{GND}};")
    net(J2["4"], "PGD", "l"); net(J2["5"], "PGC", "l")
    if kit == 2:
        w("\\node[note,anchor=north west,text width=13.8cm] at (27.0,16.2) {Sem diodo de grampo no MCLR: ao fechar a porta, C4 leva o MCLR a $\\approx$ 6,6\\,V por instantes, abaixo do máximo de 9\\,V e do V$_\\mathrm{IHH}$ de 8\\,V (entrada em programação); um diodo para o VDD prenderia o VPP do PICkit na gravação por alta tensão. Desacoplamento com capacitores de filme de 47\\,nF (doação), o mais perto possível dos pinos. Todos os pinos de I/O vão à barra J5, ao lado da protoboard. RA0/RA1 também são PGD/PGC: um circuito ligado a eles pode impedir a gravação e a depuração --- desconecte-o ao gravar ou prefira os outros pinos. RC4/RC5 continuam ligados ao CH340 (TX direto, RX via R2).};")
    else:
      w(f"\\node[note,anchor=north west,text width=13.8cm] at (27.0,16.2) {{Sem diodo de grampo no MCLR: ao fechar a porta, C4 leva o MCLR a $\\approx$ 6,6\\,V por instantes, abaixo do máximo de 9\\,V e do V$_{{\\mathrm{{IHH}}}}$ de 8\\,V (entrada em programação); um diodo para o VDD prenderia o VPP do PICkit na gravação por alta tensão. Desacoplamento com capacitores de filme de 47\\,nF (doação), o mais perto possível dos pinos. PGD/PGC (RA0/RA1) ficam livres para a gravação e depuração; também vão ao conector de expansão J3. Se for usar o MCLR como entrada (MCLRE=0), é preciso desligar o LVP --- não recomendado no kit. UART no padrão: TX=RC4, RX=RC5. SPI no padrão: SCK=RC0, SDO=RC2 (RC1 é SDI, por isso recebe só um botão). RA5 aciona o LED de usuário direto (GPIO); para PWM, remapear o CCP2 para RA5 (APFCON1.CCP2SEL=1), pois RC3 é o LATCH.}};")


sec_ABC(1)

# ============== D) 74HC595 + display + LEDs ==============
frame(0, 0.2, 26.4, 19.0, "D — Display duplo de 7 segmentos e barra de 6 LEDs (2$\\times$74HC595 em cascata via SPI)")
def hc595(ref, x, y, label):
    return ic(ref, label, x, y,
              [("14", "DS"), ("11", "SH\\_CP"), ("12", "ST\\_CP"), ("10", "$\\overline{\\mathrm{MR}}$"), ("13", "$\\overline{\\mathrm{OE}}$"), ("16", "VCC"), ("8", "GND")],
              [("15", "QA"), ("1", "QB"), ("2", "QC"), ("3", "QD"), ("4", "QE"), ("5", "QF"), ("6", "QG"), ("7", "QH"), ("9", "QH$'$")],
              wd=2.6, pitch=0.6)
U4 = hc595("U4", 2.2, 17.6, "74HC595 (segmentos)")
U5 = hc595("U5", 2.2, 9.0, "74HC595 (LEDs)")
for U in (U4, U5):
    net(U["11"], "SCK", "l"); net(U["12"], "LATCH", "l")
    x, y = U["10"]; w(f"\\draw ({f(x)},{f(y)}) -- ++(-0.5,0) node[net,anchor=east] {{3V3}};")
    x, y = U["13"]; w(f"\\draw ({f(x)},{f(y)}) -- ++(-0.5,0) node[net,anchor=east] {{OE\\_595}};")
    x, y = U["16"]; w(f"\\draw ({f(x)},{f(y)}) -- ++(-0.5,0) node[net,anchor=east] {{3V3}};")
    x, y = U["8"]; w(f"\\draw ({f(x)},{f(y)}) -- ++(-0.5,0) node[net,anchor=east] {{GND}};")
net(U4["14"], "SDO", "l")
# cascata
qx, qy = U4["9"]; sx, sy = U5["14"]
w(f"\\draw ({f(qx)},{f(qy)}) -- ({f(qx+0.4)},{f(qy)}) -- ({f(qx+0.4)},{f(qy-0.9)}) -- ({f(sx-0.4)},{f(qy-0.9)}) -- ({f(sx-0.4)},{f(sy)}) -- ({f(sx)},{f(sy)});")
w(f"\\node[pinnum,anchor=south] at ({f((qx+sx)/2)},{f(qy-0.9)}) {{cascata QH$'\\rightarrow$DS}};")
x, y = U5["9"]; w(f"\\draw ({f(x)},{f(y)}) -- ++(0.35,0) node[ncx]{{}};")
# desacoplamento
w(f"\\draw (9.0,2.4) to[C,l_={{\\tiny C6, C7 47\\,nF (um junto a cada 595)}}] (9.0,1.0) node[ground]{{}}; \\draw (9.0,2.4) -- (9.0,2.7) node[net,anchor=south] {{3V3}};")
# habilitação e pull-downs
ox0, oy0 = 14.4, 4.6
w(f"\\draw ({f(ox0)},{f(oy0)}) node[net,anchor=east] {{OE\\_595}} -- ({f(ox0+0.8)},{f(oy0)});")
w(f"\\draw ({f(ox0+0.8)},{f(oy0)}) to[R,l={{\\tiny R8 10\\,k$\\Omega$}}] ({f(ox0+0.8)},{f(oy0+1.6)});"); vcc((ox0+0.8, oy0+1.6))
dot((ox0+0.8, oy0))
w(f"\\draw ({f(ox0+0.8)},{f(oy0)}) -- ({f(ox0+1.8)},{f(oy0)}) node[ocirc]{{}} ({f(ox0+2.4)},{f(oy0)}) node[ocirc]{{}} -- ({f(ox0+2.8)},{f(oy0)}) node[ground]{{}};")
w(f"\\draw[densely dashed] ({f(ox0+1.86)},{f(oy0+0.12)}) -- ({f(ox0+2.34)},{f(oy0+0.12)});")
w(f"\\node[pinname,anchor=south] at ({f(ox0+2.1)},{f(oy0+0.15)}) {{JP3 habilita display}};")
for i, nm in enumerate(["SCK", "SDO", "LATCH"]):
    xx = 19.6 + i * 2.0
    w(f"\\draw ({f(xx)},{f(oy0+1.0)}) node[net,anchor=south] {{{nm}}} -- ({f(xx)},{f(oy0+0.8)}) to[R,l={{\\tiny R{[7, 9, 18][i]} 100\\,k$\\Omega$}}] ({f(xx)},{f(oy0-0.8)}) node[ground]{{}};")
w(f"\\node[note,anchor=north west,text width=12.2cm] at (13.6,2.9) {{\\textbf{{JP3 aberto}} (padrão): R8 mantém $\\overline{{\\mathrm{{OE}}}}$ em nível alto e display e barra ficam apagados --- nada aparece nos experimentos de GPIO, botão e ADC. \\textbf{{JP3 fechado}}: habilita as saídas para as aulas de SPI. Os pull-downs de 100\\,k$\\Omega$ fixam SCK, SDO e LATCH enquanto o PIC está em reset ou com os pinos como entrada (padrão após reset), evitando pulsos espúrios e consumo extra.}};")

# segmentos
dispx = 13.2
for i, k in enumerate(["15", "1", "2", "3", "4", "5", "6", "7"]):
    x, y = U4[k]
    w(f"\\draw ({f(x)},{f(y)}) to[R,l={{\\tiny R{10+i} 220\\,$\\Omega$}}] ({f(dispx-0.8)},{f(y)}) -- ({f(dispx)},{f(y)});")
DS = ic("DS1", "Display 7 seg. duplo, catodo comum (confirmado)", dispx+0.8, 17.6,
        [("a", "a"), ("b", "b"), ("c", "c"), ("d", "d"), ("e", "e"), ("f", "f"), ("g", "g"), ("dp", "dp")],
        [("k1", "COM1"), ("k2", "COM2")], wd=5.0)
W8, H8 = 1.0, 0.95
for j, ox in enumerate((dispx + 1.9, dispx + 3.5)):
    oy = 13.4
    w(f"\\begin{{scope}}[line width=2.2pt, line cap=round, color=red!70!black, xshift={f(ox)}cm, yshift={f(oy)}cm]")
    w(f"\\draw (0.1,{2*H8}) -- ({W8},{2*H8}); \\draw ({W8+0.05},{2*H8-0.1}) -- ({W8+0.05},{H8+0.1}); \\draw ({W8+0.05},{H8-0.1}) -- ({W8+0.05},0.1); \\draw (0.1,0) -- ({W8},0); \\draw (0.0,{H8-0.1}) -- (0.0,0.1); \\draw (0.0,{2*H8-0.1}) -- (0.0,{H8+0.1}); \\draw (0.1,{H8}) -- ({W8},{H8}); \\fill ({W8+0.25},0) circle (0.08);")
    w("\\end{scope}")
    w(f"\\node[pinnum,anchor=north] at ({f(ox+0.5)},{f(oy-0.15)}) {{dígito {j+1}}};")
w(f"\\node[pinnum,anchor=north west] at ({f(dispx+0.8)},{f(17.6-5.45)}) {{pinos conforme o display da doação (conferir)}};")
# transistores de seleção de dígito
w("\\draw (24.3,13.4) node[npn](Q1){}; \\draw (22.5,15.4) node[npn](Q2){};")
c1x, c1y = DS["k1"]; c2x, c2y = DS["k2"]
w(f"\\draw ({f(c1x)},{f(c1y)}) -| (Q1.C); \\draw ({f(c2x)},{f(c2y)}) -| (Q2.C);")
w("\\draw (Q1.E) node[ground]{}; \\draw (Q2.E) node[ground]{};")
w("\\draw (Q1.B) to[R,l_={\\tiny R27 4,7\\,k$\\Omega$}] ++(-1.7,0) node[net,anchor=east] {SEL1};")
w("\\draw (Q2.B) to[R,l_={\\tiny R26 4,7\\,k$\\Omega$}] ++(-1.7,0) node[net,anchor=east] {SEL2};")
w("\\node[pinname,anchor=west] at ([xshift=2pt]Q1.east) {Q1 BC547C}; \\node[pinname,anchor=west] at ([xshift=2pt]Q2.east) {Q2 BC547C};")
# LEDs (6) + seleção
for i, k in enumerate(["15", "1", "2", "3", "4", "5"]):
    x, y = U5[k]
    w(f"\\draw ({f(x)},{f(y)}) to[R,l={{\\tiny R{20+i} 220\\,$\\Omega$}}] ({f(x+3.2)},{f(y)}) to[leDo] ({f(x+5.0)},{f(y)}) -- ({f(11.6)},{f(y)});")
net(U5["6"], "SEL1"); net(U5["7"], "SEL2")
lyt = U5["15"][1]; lyb = U5["5"][1]
w(f"\\node[pinname,anchor=south] at ({f(U5['15'][0]+4.1)},{f(lyt+0.75)}) {{LED1 (QA) \\dots\\ LED6 (QF), vermelhos 5\\,mm}};")
w(f"\\draw ({f(11.6)},{f(lyt)}) -- ({f(11.6)},{f(lyb-0.6)}) node[ground]{{}};")
for k in ["1", "2", "3", "4", "5"]:
    dot((11.6, U5[k][1]))
w(f"\\node[note,anchor=north west,text width=11.6cm] at (13.6,9.6) {{\\textbf{{Multiplexação:}} U4 envia os segmentos (comuns aos dois dígitos); QG/QH de U5 (SEL1/SEL2) ligam Q1/Q2, que fecham o catodo de cada dígito. O firmware alterna os dígitos numa interrupção de timer ($\\geq$ 100\\,Hz por dígito): enviar 2 bytes [LEDs+SEL, segmentos] e dar LATCH. Apagar os segmentos antes de trocar de dígito evita \\emph{{ghosting}}.\\\\[3pt] Todos os LEDs e segmentos com 220\\,$\\Omega$: $\\approx$ 5\\,mA cada (considerando a resistência de saída do 595 em 3,3\\,V), $\\approx$ 40\\,mA com os 8 segmentos acesos e $\\approx$ 30\\,mA com a barra toda acesa --- folga em relação ao limite absoluto de 70\\,mA por 74HC595.}};")

# ============== E) Entradas e expansão ==============
frame(26.9, 0.2, 41.4, 13.0, "E — LED de usuário, botões, potenciômetro e expansão")
bx = 28.6
for i, (nm, lab) in enumerate((("BTN1", "S1"), ("BTN2", "S2"))):
    x0 = bx + i * 3.0; y0 = 9.0
    w(f"\\draw ({f(x0)},{f(y0+1.6)}) to[R,l_={{\\tiny R{4+i} 10\\,k$\\Omega$}}] ({f(x0)},{f(y0)}) to[push button,l_={{\\tiny {lab}}}] ({f(x0)},{f(y0-1.6)}) node[ground]{{}};")
    vcc((x0, y0+1.6)); dot((x0, y0))
    w(f"\\draw ({f(x0)},{f(y0)}) -- ({f(x0+0.6)},{f(y0)}) node[net,anchor=west] {{{nm}}};")
# Pot
px0 = 35.2
w(f"\\draw ({f(px0)},{f(10.6)}) to[pR,n=pot,l_={{\\tiny RV1 10\\,k$\\Omega$}}] ({f(px0)},{f(7.4)}) node[ground]{{}};")
vcc((px0, 10.6))
w(f"\\draw (pot.wiper) -- ++(0.8,0) coordinate (wp) -- ++(0.6,0) node[net,anchor=west] {{POT}};")
w(f"\\draw (wp) to[C,l={{\\tiny C8 100\\,nF}}] ++(0,-1.5) node[ground]{{}};")
w("\\fill (wp) circle (0.06);")
# LED PWM
w(f"\\draw (28.0,4.6) node[net,anchor=east] {{LED\\_RA5}} -- (28.4,4.6) to[R,l={{\\tiny R6 220\\,$\\Omega$}}] (30.6,4.6) to[leDo,l={{\\tiny LED0 (usuário)}}] (32.4,4.6) -- (32.8,4.6) node[ground]{{}};")
w("\\node[note,anchor=north west,text width=6.6cm] at (27.4,3.9) {\\textbf{LED de usuário ligado direto ao RA5}: primeiro pisca-LED só com GPIO (TRISA5/LATA5). Depois o mesmo LED serve para a aula de PWM (CCP2 em RA5).};")
# Expansão
J3 = ic("J3", "Expansão", 37.6, 6.4, [("1", "3V3"), ("2", "RA0/PGD"), ("3", "RA1/PGC"), ("4", "RA5/LED"), ("5", "GND")], [], wd=2.6, pitch=0.55)
x, y = J3["1"]; w(f"\\draw ({f(x)},{f(y)}) -- ++(-0.5,0) node[net,anchor=east] {{3V3}};")
net(J3["2"], "PGD", "l"); net(J3["3"], "PGC", "l"); net(J3["4"], "LED\\_RA5", "l")
x, y = J3["5"]; w(f"\\draw ({f(x)},{f(y)}) -- ++(-0.5,0) node[net,anchor=east] {{GND}};")
w(f"\\node[note,anchor=north west,text width=13.8cm] at (27.0,1.9) {{S1 em RA2/INT permite aula de interrupção externa; S2 (RC1) é lido por varredura. Os pull-ups externos podem ser trocados pelos internos (WPUA). RV1 de 10\\,k$\\Omega$ atende à impedância de fonte recomendada para o ADC; o de 2,2\\,M$\\Omega$ da doação é alto demais. J3 leva o RA5 (LED/PWM) e os pinos de ICSP para módulos externos (ex.: driver da fita RGB).}};")

body = "\n".join(out)
# ===================== PÁGINA 2: KIT 2 (protoboard) =====================
out.clear(); P.clear()
sec_ABC(2)
frame(0, 0.2, 26.4, 19.0, "D — Barras de pinos e área de protoboard")
J5 = ic("J5", "Barra de pinos -- portas do PIC", 3.4, 17.6,
        [("1", "3V3"), ("2", "GND"), ("3", "RA0/PGD"), ("4", "RA1/PGC"), ("5", "RA2"), ("6", "RA4"), ("7", "RA5"),
         ("8", "RC0"), ("9", "RC1"), ("10", "RC2"), ("11", "RC3"), ("12", "RC4/TX"), ("13", "RC5/RX"), ("14", "GND")], [], wd=2.4, pitch=0.55)
for k, nm in (("1", "3V3"), ("2", "GND"), ("3", "PGD"), ("4", "PGC"), ("5", "RA2"), ("6", "RA4"), ("7", "RA5"), ("8", "RC0"),
              ("9", "RC1"), ("10", "RC2"), ("11", "RC3"), ("12", "UART\\_TX"), ("13", "UART\\_RX"), ("14", "GND")):
    net(J5[k], nm, "l", 0.4)
J6 = ic("J6", "Barra de alimentação", 3.4, 7.4, [("1", "5\\,V"), ("2", "3V3"), ("3", "GND"), ("4", "GND")], [], wd=2.4, pitch=0.55)
for k, nm in (("1", "VBUS"), ("2", "3V3"), ("3", "GND"), ("4", "GND")):
    net(J6[k], nm, "l", 0.4)
# desenho da protoboard (meia, 30 colunas)
bx0, by0, sp, nc = 9.0, 7.6, 0.5, 30
bx1 = bx0 + (nc + 1) * sp + 0.4
w(f"\\fill[black!4, rounded corners=4pt] ({f(bx0-0.3)},{f(by0-0.5)}) rectangle ({f(bx1)},{f(by0+9.3)});")
w(f"\\draw[black!50, rounded corners=4pt] ({f(bx0-0.3)},{f(by0-0.5)}) rectangle ({f(bx1)},{f(by0+9.3)});")
def hole(x, y):
    w(f"\\fill[black!60] ({f(x-0.06)},{f(y-0.06)}) rectangle ({f(x+0.06)},{f(y+0.06)});")
rails = [(by0 + 8.6, "red", "+ 3V3"), (by0 + 8.1, "blue", "$-$ GND"), (by0 + 0.5, "red", "+ 3V3"), (by0 + 0.0, "blue", "$-$ GND")]
for (yy, col, lab) in rails:
    w(f"\\draw[{col}!70, line width=0.8pt] ({f(bx0)},{f(yy+0.25 if col=='red' else yy-0.25)}) -- ({f(bx1-0.4)},{f(yy+0.25 if col=='red' else yy-0.25)});")
    w(f"\\node[pinname,text={col}!70!black,anchor=east] at ({f(bx0-0.35)},{f(yy)}) {{{lab}}};")
    for c in range(nc):
        if c % 6 != 5:
            hole(bx0 + 0.3 + c * sp, yy)
rows_top = [by0 + 7.0 - i * sp for i in range(5)]
rows_bot = [by0 + 3.6 - i * sp for i in range(5)]
for letters, rows in (("abcde", rows_top), ("fghij", rows_bot)):
    for li, yy in enumerate(rows):
        w(f"\\node[pinnum,anchor=east] at ({f(bx0+0.05)},{f(yy)}) {{{letters[li]}}};")
        for c in range(nc):
            hole(bx0 + 0.3 + c * sp, yy)
w(f"\\fill[black!12] ({f(bx0)},{f(by0+4.25)}) rectangle ({f(bx1-0.4)},{f(by0+4.55)});")
for c in range(0, nc, 5):
    w(f"\\node[pinnum,anchor=south] at ({f(bx0+0.3+c*sp)},{f(rows_top[0]+0.12)}) {{{c+1}}};")
w(f"\\node[pinname,anchor=south west] at ({f(bx0-0.3)},{f(by0+9.35)}) {{Protoboard de 400 pontos (fixada na placa, colada à barra J5)}};")
w("\\node[note,anchor=north west,text width=16.4cm] at (9.0,6.6) {\\textbf{Montagem sugerida:} a barra J5 fica encostada à lateral da protoboard, na mesma sequência de pinos, para os jumpers saírem curtos. J6 alimenta os trilhos: \\textbf{3V3 no trilho +} e GND no trilho $-$. O 5\\,V (VBUS, depois do F1) fica disponível só para cargas externas (fita de LED, relé, buzzer) acionadas por transistor --- \\textbf{nunca ligue 5\\,V a um pino do PIC}.\\\\[3pt] Sem MCLR na barra: o reset fica só no botão S0 e no auto-reset.};")

# ---- E) limites ----
frame(26.9, 0.2, 41.4, 13.0, "E — Limites elétricos e cuidados com a protoboard")
w("\\node[note,anchor=north west,text width=13.8cm,font=\\fontsize{7.5}{9.4}\\selectfont] at (27.1,12.2) {"
  "\\begin{itemize}\\setlength{\\itemsep}{2pt}\\setlength{\\leftmargin}{10pt}"
  "\\item \\textbf{Tensão nos pinos:} 0 a 3,3\\,V. O PIC16\\textbf{LF}1824 suporta no máximo 3,6\\,V em VDD; sinais de 5\\,V queimam o chip. Para ler um sinal de 5\\,V, use divisor resistivo.\\\\[1pt]"
  "\\item \\textbf{Corrente por pino:} limite absoluto de 25\\,mA; projete para $\\leq$ 10\\,mA. LED direto no pino: 220\\,$\\Omega$ ($\\approx$ 5\\,mA) a 4,7\\,k$\\Omega$. Cargas maiores: BC547C (doação) como chave.\\\\[1pt]"
  "\\item \\textbf{Corrente total da protoboard:} limitada pelo regulador U2 e pela USB (F1 de 500\\,mA). Motores, relés e fitas de LED devem usar o 5\\,V do J6, com diodo de roda livre em cargas indutivas.\\\\[1pt]"
  "\\item \\textbf{RA0/RA1 (PGD/PGC):} desconecte o circuito desses pinos ao gravar ou depurar.\\\\[1pt]"
  "\\item \\textbf{RC4/RC5 (UART):} já estão ligados ao CH340. Use-os para comunicação serial; como I/O comum, o terminal do PC vê o que sair no RC4.\\\\[1pt]"
  "\\item \\textbf{Entradas sem uso} ficam como analógicas após o reset: configure ANSELA/ANSELC e TRIS antes de usar um pino como digital."
  "\\end{itemize}};")
body2 = "\n".join(out)
# ===================== LISTAS DE MATERIAIS =====================
ORIG = {"D": ("Temos --- doação", "green!14", "\\ding{51}"),
        "E": ("Temos --- estoque GEDRE", "green!14", "\\ding{51}"),
        "C": ("Comprar", "orange!22", "\\ding{55}"),
        "F": ("Fabricar", "blue!10", "\\ding{55}")}
def bom_page(title, sub, rows):
    lines = []
    for i, (ref, q, comp, spec, o, obs) in enumerate(rows, 1):
        lab, col, mk = ORIG[o]
        lines.append(f"\\rowcolor{{{col}}} {i} & {ref} & {q} & {comp} & {spec} & {mk}\\ {lab} & {obs} \\\\")
    nC = sum(1 for r in rows if r[4] == "C"); nT = sum(1 for r in rows if r[4] in "DE")
    tab = ("\\renewcommand{\\arraystretch}{1.5}\\fontsize{12.5}{15}\\selectfont"
           "\\begin{tabular}{r >{\\raggedright\\arraybackslash}p{4.2cm} c >{\\raggedright\\arraybackslash}p{6.4cm} >{\\raggedright\\arraybackslash}p{7.6cm} >{\\raggedright\\arraybackslash}p{5.8cm} >{\\raggedright\\arraybackslash}p{11.4cm}}\\toprule "
           "\\textbf{\\#} & \\textbf{Ref.} & \\textbf{Qtd/kit} & \\textbf{Componente} & \\textbf{Especificação} & \\textbf{Origem} & \\textbf{Observação} \\\\ \\midrule "
           + " ".join(lines) + " \\bottomrule\\end{tabular}")
    return (f"\\begin{{tikzpicture}}\n\\useasboundingbox (0,0) rectangle (41.4,29.7);\n"
            f"\\node[anchor=south west,font=\\Large\\bfseries] at (0,29.3) {{{title}}};\n"
            f"\\node[anchor=south east,font=\\footnotesize] at (41.4,29.35) {{{sub}}};\n"
            f"\\node[anchor=north west,inner sep=0] (tab) at (0,28.6) {{{tab}}};\n"
            f"\\node[anchor=north west,font=\\large,text width=40cm,align=left] at ([yshift=-5mm]tab.south west) {{\\textbf{{Resumo:}} {len(rows)} itens --- {nT} já disponíveis, {nC} a comprar, placa a fabricar. Quantidades por kit; multiplicar pelo número de kits e acrescentar $\\approx$ 10\\,\\% de reserva nos itens comprados.}};\n"
            f"\\end{{tikzpicture}}\n")

bom1 = [
 ("U1", "1", "Microcontrolador", "PIC16LF1824-I/P (DIP-14), 1,8--3,6\\,V", "D", "Vai no soquete; gravar o bootloader em lote antes de montar."),
 ("U1 (soquete)", "1", "Soquete DIP-14", "Torneado (pino redondo) de preferência", "C", "Permite trocar o PIC danificado pelo aluno."),
 ("U2", "1", "Regulador LDO 3,3\\,V 1\\,A", "LD1117V33 (TO-220); alternativa SMD: AMS1117-3.3 (SOT-223)", "C", "Os LM78L da doação não servem (não há versão 3,3\\,V)."),
 ("U3", "1", "Ponte USB-serial", "CH340C (SOIC-16, oscilador interno)", "C", "Único CI só em SMD. Não confundir com CH340G, que exige cristal."),
 ("U4, U5", "2", "Registrador de deslocamento", "74HC595, DIP-16 (SOIC-16 como reserva)", "C", "Família HC, alimentação mínima $\\leq$ 3\\,V (evitar 74HCT e clones de 3,2\\,V)."),
 ("J1", "1", "Conector USB-C", "Receptáculo 16 pinos, USB 2.0, PTH", "C", "Com CC1/CC2 acessíveis."),
 ("F1", "1", "Fusível rearmável (PTC)", "500\\,mA de manutenção, 6\\,V ou mais, radial PTH", "C", "Protege a USB do computador contra curtos."),
 ("DS1", "1", "Display 7 segmentos duplo", "Catodo comum, vermelho", "D", "Levantar a pinagem física antes do layout."),
 ("D1, LED0, LED1--LED6", "8", "LED", "5\\,mm vermelho", "D", "D1 = indicação de ligado."),
 ("Q1, Q2", "2", "Transistor NPN", "BC547C (TO-92)", "D", "Chaveamento dos catodos dos dígitos."),
 ("S0, S1, S2", "3", "Chave táctil", "6$\\times$6\\,mm, 4 terminais", "D", "S0 = reset."),
 ("RV1", "1", "Potenciômetro linear", "10\\,k$\\Omega$ (trimpot ou eixo)", "E", "Não usar o de 2,2\\,M$\\Omega$ da doação (alto demais para o ADC)."),
 ("R1, R4, R5, R8", "4", "Resistor", "10\\,k$\\Omega$ 1/4\\,W", "D", ""),
 ("R2, R26--R29", "5", "Resistor", "4,7\\,k$\\Omega$ 1/4\\,W", "D", "R28/R29 = Rd do USB-C (5,1\\,k$\\Omega$ $\\pm$20\\,\\%)."),
 ("R7, R9, R18", "3", "Resistor", "100\\,k$\\Omega$ 1/4\\,W", "D", "Pull-downs de SCK, SDO e LATCH."),
 ("R3, R6, R10--R17, R20--R25", "16", "Resistor", "220\\,$\\Omega$ 1/4\\,W", "C", "LED de ligado, LED de usuário, segmentos e barra ($\\approx$ 5\\,mA cada). A doação não tem valor entre 100\\,$\\Omega$ e 4,7\\,k$\\Omega$."),
 ("C3, C5, C6, C7", "4", "Capacitor de filme", "47\\,nF 100\\,V (EPCOS B32559)", "D", "Desacoplamento, junto aos pinos de alimentação."),
 ("C4, C8", "2", "Capacitor de filme", "100\\,nF 250\\,V", "D", "Auto-reset e filtro do potenciômetro."),
 ("C1", "1", "Capacitor eletrolítico", "10\\,$\\mu$F $\\geq$ 16\\,V, radial", "C", "Entrada do regulador. Não há equivalente na doação."),
 ("C2", "1", "Capacitor eletrolítico", "22\\,$\\mu$F $\\geq$ 10\\,V, radial (ou tântalo)", "C", "Saída do regulador: sem ele o U2 pode oscilar; o filme de 2,2\\,$\\mu$F da doação não basta."),
 ("J2, J3, J4, JP1, JP3", "18 pinos", "Barra de pinos macho", "Passo 2,54\\,mm", "E", "J2 = 6, J3 = 5, J4 = 3, JP1 = 2, JP3 = 2."),
 ("JP1, JP3", "2", "Jumper (shunt)", "Passo 2,54\\,mm", "E", ""),
 ("--", "1", "Placa de circuito impresso", "Dupla face, a projetar", "F", ""),
]
bom2 = [
 ("U1", "1", "Microcontrolador", "PIC16LF1824-I/P (DIP-14), 1,8--3,6\\,V", "D", "Vai no soquete; gravar o bootloader em lote antes de montar."),
 ("U1 (soquete)", "1", "Soquete DIP-14", "Torneado (pino redondo) de preferência", "C", "Essencial no Kit 2: erros na protoboard podem danificar o PIC."),
 ("U2", "1", "Regulador LDO 3,3\\,V 1\\,A", "LD1117V33 (TO-220); alternativa SMD: AMS1117-3.3", "C", ""),
 ("U3", "1", "Ponte USB-serial", "CH340C (SOIC-16, oscilador interno)", "C", "Único CI só em SMD."),
 ("J1", "1", "Conector USB-C", "Receptáculo 16 pinos, USB 2.0, PTH", "C", ""),
 ("F1", "1", "Fusível rearmável (PTC)", "500\\,mA de manutenção, 6\\,V ou mais, radial PTH", "C", "Protege a USB do computador contra curtos na protoboard."),
 ("D1", "1", "LED", "5\\,mm vermelho", "D", "Indicação de ligado."),
 ("S0", "1", "Chave táctil", "6$\\times$6\\,mm", "D", "Reset."),
 ("R1", "1", "Resistor", "10\\,k$\\Omega$ 1/4\\,W", "D", "Pull-up do MCLR."),
 ("R2, R28, R29", "3", "Resistor", "4,7\\,k$\\Omega$ 1/4\\,W", "D", "R28/R29 = Rd do USB-C."),
 ("R3", "1", "Resistor", "220\\,$\\Omega$ 1/4\\,W", "C", "LED de ligado ($\\approx$ 7\\,mA). A doação não tem esse valor."),
 ("C3, C5", "2", "Capacitor de filme", "47\\,nF 100\\,V (EPCOS B32559)", "D", "Desacoplamento."),
 ("C4", "1", "Capacitor de filme", "100\\,nF 250\\,V", "D", "Auto-reset."),
 ("C1", "1", "Capacitor eletrolítico", "10\\,$\\mu$F $\\geq$ 16\\,V, radial", "C", ""),
 ("C2", "1", "Capacitor eletrolítico", "22\\,$\\mu$F $\\geq$ 10\\,V, radial (ou tântalo)", "C", ""),
 ("J2, J5, J6, JP1", "26 pinos", "Barra de pinos", "Passo 2,54\\,mm; J5/J6 fêmea de preferência", "E", "J2 = 6, J5 = 14, J6 = 4, JP1 = 2. Barra fêmea facilita os jumpers."),
 ("JP1", "1", "Jumper (shunt)", "Passo 2,54\\,mm", "E", ""),
 ("--", "1", "Protoboard", "400 pontos, com adesivo", "C", "Fixada na placa, ao lado do J5."),
 ("--", "1 jogo", "Fios para protoboard", "Jumpers macho-macho, 10--20\\,cm", "C", ""),
 ("--", "1", "Placa de circuito impresso", "Dupla face, a projetar", "F", ""),
]
bom_tex = bom_page("Kit 1 --- Lista de materiais", "Folha 3/4 --- Rev. 0 --- 01/12/2026", bom1) + bom_page("Kit 2 --- Lista de materiais", "Folha 4/4 --- Rev. 0 --- 01/12/2026", bom2)

tex = r"""\PassOptionsToPackage{table}{xcolor}
\documentclass[tikz,border=4mm]{standalone}
\usepackage[T1]{fontenc}
\usepackage[utf8]{inputenc}
\usepackage[scaled=0.95]{helvet}
\renewcommand{\familydefault}{\sfdefault}
\usepackage[siunitx,european,straightvoltages]{circuitikz}
\usetikzlibrary{shapes.misc}
\usepackage{enumitem,booktabs,array,pifont}
\ctikzset{bipoles/length=1.1cm, resistors/scale=0.75, capacitors/scale=0.8, diodes/scale=0.6}
\tikzset{
 ic/.style={draw, thick, fill=yellow!6},
 ncx/.style={cross out, draw, minimum size=5pt, inner sep=0pt},
 reflbl/.style={font=\scriptsize},
 pinnum/.style={font=\fontsize{5}{6}\selectfont, inner sep=1pt, text=black!70},
 pinname/.style={font=\fontsize{6.5}{7}\selectfont, inner sep=1pt},
 net/.style={draw, rounded corners=1.5pt, fill=blue!6, font=\fontsize{6.5}{7}\selectfont\bfseries, inner sep=1.6pt},
 pwr/.style={font=\fontsize{6.5}{7}\selectfont\bfseries, inner sep=1pt},
 frame/.style={draw=black!45, dashed, rounded corners=3pt},
 ftitle/.style={font=\small\bfseries},
 note/.style={font=\fontsize{7}{8.6}\selectfont, align=left},
}
\begin{document}
\begin{tikzpicture}
\node[anchor=south west,font=\Large\bfseries] at (0,29.3) {Kit 1 --- PIC16LF1824 com periféricos didáticos --- GEDRE/UFSM};
\node[anchor=south east,font=\footnotesize] at (41.4,29.35) {Folha 1/4 --- Rev. 0 --- 01/12/2026 --- esquemático conceitual, conferir pinagens antes do layout};
""" + body + r"""
\end{tikzpicture}
\begin{tikzpicture}
\node[anchor=south west,font=\Large\bfseries] at (0,29.3) {Kit 2 --- PIC16LF1824 com área de protoboard --- GEDRE/UFSM};
\node[anchor=south east,font=\footnotesize] at (41.4,29.35) {Folha 2/4 --- Rev. 0 --- 01/12/2026 --- blocos A, B e C iguais ao Kit 1 (sem o J4)};
""" + body2 + r"""
\end{tikzpicture}
""" + bom_tex + r"""
\end{document}
"""
open("kit_pic16lf1824.tex", "w", encoding="utf-8").write(tex)
print("ok", len(out))
