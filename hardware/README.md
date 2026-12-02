# Hardware do Projeto ePIC (PIC16F1936)

Duas placas, com esquemáticos e listas de materiais gerados por script:

- **ePIC core:** o microcontrolador, a USB-serial e a gravação, num módulo que encaixa na protoboard (fileiras a 15,24 mm).
- **ePIC base:** recebe o core e traz os periféricos das aulas: display duplo, barra de LEDs, botões, potenciômetro, sensor de luz e buzzer.

Para montar circuitos próprios, o core sai da base e vai para a protoboard; não há uma placa separada com área de prototipagem.

| Arquivo | O que é |
|---|---|
| `core/epic_core.pdf` | Esquemático e lista de materiais do core (2 folhas A3) |
| `core/gerar_core.py` | Fonte do core. **É aqui que se edita** |
| `base/epic_base.pdf` | Esquemático e lista de materiais da placa-base (2 folhas A3) |
| `base/gerar_base.py` | Fonte da placa-base |
| `comum.py` | Estilos e funções de desenho usados pelos dois geradores |

Os `.tex` são gerados pelos scripts; não edite à mão.

## Como gerar os PDFs

Dentro da pasta de cada placa:

```bash
python gerar_core.py        # ou gerar_base.py
pdflatex epic_core.tex  # ou epic_base.tex
```

Requer Python 3 e LaTeX com `circuitikz`, `booktabs`, `pifont` e `enumitem` (TeX Live ou MiKTeX). Feche o PDF antes de compilar: no Windows, o visualizador bloqueia o arquivo.

## ePIC core

- **Microcontrolador:** PIC16F1936-I/SS (SSOP-28) retirado das placas da Zagonel. Teste cada chip com o PICkit (Device ID 0x2360) antes de soldar.
- **Tudo em 5 V, sem regulador.** USB-C → F1 (PTC 500 mA) → D2 (M7) → 5V, com o zener D5 de 6 V contra sobretensão.
  - Pela USB o 5V fica em ≈ 4,1–4,3 V por causa da queda do M7. **Validar o CH340C no protótipo**, inclusive numa porta USB fraca. Se falhar, troque o D2 por um SS14 (mesma footprint SMA).
  - O pino 5V da barra é de entrada e de saída: com a USB alimenta o circuito externo; sem a USB aceita 4,5–5,5 V de fora. O D2 impede que isso volte para o PC.
- **USB-serial:** CH340C ligado à EUSART (RC6 = TX, RC7 = RX).
- **Auto-reset:** DTR# → C4 → JP1 → MCLR, com o D3 (M7) grampeando o pico de ≈ 10 V ao fechar a porta. O JP1 é um resistor de 220 Ω no lugar de um 0 Ω. Sem ele, o PICkit grava por alta tensão no J2.
- **UART compartilhada:** TX e RX também vão à barra, por R5/R6 (220 Ω). R4 (10 kΩ) dá prioridade ao RX da barra sobre o CH340: duas placas conversam entre si e o PC continua vendo o TX. Desligue o fio do RX antes de gravar pela USB.
- **ICSP:** J2 de 5 pinos. RB6/RB7 são exclusivos da gravação; o MCLR vai à barra como RST.
- **LED de usuário** no RC2/CCP1, com R8 de 1,5 kΩ (≈ 2 mA); retire o R8 para liberar o pino.
- **Resistores 1206:** 220 Ω, 1,5 kΩ e 10 kΩ do estoque, sem associações. Só os Rd do USB-C (5,1 kΩ) são comprados: 8,2 kΩ ou 10 kΩ falham com carregadores de 3 A.

### Barras do core (2×13, fileiras a 15,24 mm)

Agrupadas por função, como num pinout de Arduino, e sem sinais repetidos:

| Pino | J3 (lado A) | J4 (lado B) |
|---|---|---|
| 1 | 5V | GND |
| 2 | RST | RX (RC7) |
| 3–7 | RA0, RA1, RA2, RA3, RA5 (AN0–AN4) | TX (RC6), SCK/SCL (RC3), SDI/SDA (RC4), SDO (RC5), CCP1 (RC2) |
| 8–13 | RB0–RB5 (AN12, AN10, AN8, AN9, AN11, AN13) | CCP2 (RC1), CCP5 (RA4), T1CKI (RC0), RA6, RA7, sem ligação |

O lado A tem as 11 entradas analógicas e o PORTB (pull-up interno, interrupção por mudança, INT no RB0). O lado B tem UART, SPI/I²C, PWM e os digitais restantes.

## ePIC base

| Periférico | Pinos do core |
|---|---|
| Potenciômetro RV1 (10 kΩ) | RA0/AN0 |
| Sensor de luz LDR1 | RA1/AN1 |
| Botões S1–S4, sem resistor (pull-up interno) | RB0 (INT), RB1, RB2, RB3 |
| Display duplo de 7 segmentos, multiplexado | segmentos pelo U1 (74HC595); dígitos por RB4/RB5 e Q1/Q2 |
| Barra de 8 LEDs | U2 (74HC595, em cascata com o U1) |
| 74HC595: SCK, SDO, LATCH, $\overline{OE}$ | RC3, RC5, RA6, RA7 |
| Buzzer passivo BZ1 (PWM), com JP1 para silenciar | RC1/CCP2 |
| J3: UART entre dois kits | TX, RX |
| J4: I²C (GND, VCC, SCL, SDA) | RC3, RC4 |
| J5: expansão | RA2 (DAC), RA3, RA5, RA4 (CCP5), RC0, RC2 (CCP1) |
| J6: fonte externa de 5 V | — |

- O pull-up de 100 kΩ no $\overline{OE}$ deixa display e barra apagados até o programa usar o RA7. Isso substitui o jumper "habilita display" do Kit 1.
- Segmentos e LEDs com 1,5 kΩ (≈ 2 mA). Se o display da doação ficar fraco, o menor valor seguro nos R1–R8 é 470 Ω.
- O I²C e o display dividem o RC3 (mesmo módulo MSSP): use um de cada vez.
- A comprar: os dois 74HC595, o LDR e o buzzer. O resto vem da doação ou do estoque.

## Antes do layout

1. **Testar os PIC16F1936 retirados:** ler o Device ID e gravar 2 ou 3 chips. Se vierem com o LVP desligado, a primeira gravação exige alta tensão (PICkit 4/5).
2. **Montar um core em protoboard ou placa de teste** e validar:
   - o CH340C com o 5V em ≈ 4,2 V (queda do M7), em mais de um computador;
   - o auto-reset e o grampo do D3;
   - a UART compartilhada entre duas placas.
3. **Levantar a pinagem física do display duplo** e atualizar o símbolo do DS1 em `base/gerar_base.py`.
4. **Conferir o brilho** dos LEDs e do display com 1,5 kΩ.
5. **Confirmar no estoque:** capacitores 0805 de 100 nF, barras de pinos fêmea e shunts.
