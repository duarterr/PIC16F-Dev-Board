# Hardware dos kits PIC16LF1824

Esquemáticos e listas de materiais dos dois kits, gerados por script.

| Arquivo | O que é |
|---|---|
| `kit_pic16lf1824.pdf` | Esquemático e listas de materiais (4 folhas A3) |
| `gerar_esquematico.py` | Script que gera o `.tex`. **É aqui que se edita o projeto** |
| `kit_pic16lf1824.tex` | Fonte CircuiTikZ gerada pelo script (não editar à mão) |
| `compras_lcsc.xlsx` | Itens a comprar na LCSC: 2 a 7 opções por item, com links, preço por faixa, estoque e totais (consulta de 01/12/2026) |

Folhas do PDF:

1. Kit 1 — esquemático com periféricos (display duplo, barra de LEDs, botões, potenciômetro)
2. Kit 2 — esquemático mínimo (gravador, micro, reset) com área de protoboard
3. Kit 1 — lista de materiais
4. Kit 2 — lista de materiais

## Como editar e gerar o PDF

Dentro desta pasta:

```bash
python gerar_esquematico.py      # gera kit_pic16lf1824.tex
pdflatex kit_pic16lf1824.tex     # gera o PDF de 4 folhas
```

Requer Python 3 e uma distribuição LaTeX com `circuitikz`, `booktabs`, `pifont` e `enumitem` (TeX Live ou MiKTeX). Valores de componentes, textos das notas e as listas de materiais (`bom1` e `bom2`) ficam todos no script. Feche o PDF antes de compilar: no Windows, o visualizador bloqueia o arquivo.

## Resumo do projeto

**Os dois kits têm em comum:**

- PIC16**LF**1824 em soquete DIP-14. O kit inteiro funciona em **3,3 V**, porque a versão LF aceita no máximo 3,6 V.
- Entrada por USB-C, com fusível PTC rearmável de 500 mA (**F1**, protege a USB do computador) e regulador LD1117V33 em TO-220 (ou AMS1117-3.3 em SOT-223, mesma pinagem).
- Montagem preferencialmente PTH. O único CI só em SMD é o CH340C (SOP-16, soldável à mão).
- Ponte USB-serial CH340C (oscilador interno, sem cristal), ligada à UART do PIC (TX = RC4, RX = RC5).
- Auto-reset: DTR# → C4 → MCLR, com o jumper **JP1**. Abra o JP1 ao usar o MPLAB Snap ou o PICkit.
  Não há diodo de grampo no MCLR: o pico de ≈ 6,6 V ao fechar a porta fica abaixo do máximo de 9 V e do V_IHH de 8 V, e um diodo para o VDD bloquearia a gravação por alta tensão (VPP) do PICkit.
- Conector ICSP **J2** de 6 pinos, padrão PICkit/Snap. O PIC16LF1824 depura sem header (ICD no próprio chip).
- LED de ligado D1 com R3 de 220 Ω (≈ 7 mA no 3V3).

**Kit 1 — periféricos:**

- LED de usuário **direto no RA5**, para o primeiro pisca-LED sem SPI. O mesmo LED serve depois para a aula de PWM (CCP2 remapeado para o RA5).
- Botões em RA2 (com interrupção externa) e RC1. Potenciômetro de 10 kΩ no RA4/AN3.
- Dois 74HC595 em cascata pela SPI (SCK = RC0, SDO = RC2, LATCH = RC3):
  - **U4:** segmentos do display duplo de catodo comum, multiplexado por Q1/Q2 (BC547C);
  - **U5:** barra de 6 LEDs e seleção dos dígitos (QG/QH).
- **JP3** habilita o display e a barra. Deixe-o aberto nas aulas de GPIO, botão e ADC.
- **J3:** expansão. **J4:** UART entre dois kits (R2 faz o TX do outro kit prevalecer sobre o CH340).

**Kit 2 — protoboard:**

- Barra **J5** com todos os I/O, mais a barra **J6** de alimentação (5 V, 3V3, GND), ao lado de uma protoboard de 400 pontos.

### Pinagem do PIC (Kit 1)

| Pino | Função | Pino | Função |
|---|---|---|---|
| RA0 / RA1 | ICSP (PGD / PGC), J3 | RC0 | SCK |
| RA2 | Botão S1 (INT) | RC1 | Botão S2 |
| RA3 | MCLR | RC2 | SDO |
| RA4 | Potenciômetro (AN3) | RC3 | LATCH |
| RA5 | LED de usuário / PWM | RC4 / RC5 | UART TX / RX |

## Antes do layout

1. **Testar os PIC16LF1824 da doação.** Confirme que são DIP-14 e grave 2 ou 3 chips com um Snap ou PICkit. Se vieram da linha de produção com o LVP desligado, a primeira gravação exige alta tensão (PICkit 4/5; o Snap não gera alta tensão).
2. **Levantar a pinagem do display duplo.** Acenda segmento por segmento com uma fonte e um resistor e anote os pinos de a–g, dp, COM1 e COM2. Depois atualize o símbolo do DS1 no script.
3. **Confirmar o estoque:** potenciômetro de 10 kΩ, barra de pinos (de preferência fêmea para o J5/J6 do Kit 2) e shunts para os jumpers.
4. **Comprar os itens laranja** das folhas 3 e 4. Multiplique pelo número de kits e acrescente cerca de 10 % de reserva. Os principais são LD1117V33, CH340C, 74HC595, USB-C, soquete DIP-14, resistores de 220 Ω, capacitores de 10 µF e 22 µF, PTC, protoboard e fios.
5. **Montar um protótipo em protoboard.** Teste:
   - o regulador com o C2 eletrolítico (estabilidade) e a queda no F1 com a USB do computador;
   - o auto-reset pelo CH340 com e sem o JP1;
   - o JP3 apagando os 595 no power-up;
   - a multiplexação do display.

## Pontos de atenção no layout

- Capacitores de 47 nF encostados nos pinos de alimentação de cada CI, e o C2 junto ao regulador U2.
- Nada ligado ao PGD/PGC além do J2 e do J3.
- A função dos jumpers escrita na serigrafia (JP1 "auto-reset", JP3 "display").
- No Kit 2, o J5 alinhado com a borda da protoboard.

## Pendências e pontos a conferir

- **Corrente por pino:** os 25 mA vêm do limite absoluto típico da família. Confirme na tabela "Absolute Maximum Ratings" do datasheet do PIC16LF1824 antes de distribuir a folha 2 aos alunos.
- **Limites do MCLR** (9 V máximo, V_IHH de 8 V): confirmar no datasheet.
- **Substituições por peças da doação**, a validar no protótipo:
  - resistores de 4,7 kΩ nos pinos CC do USB-C (a norma pede 5,1 kΩ ±20 %);
  - capacitores de filme de 47 nF no desacoplamento.
- **Corrente dos 595:** com 220 Ω, cada 74HC595 fica em uns 40 mA no pior caso, abaixo do limite de 70 mA. Não reduza esses resistores sem refazer a conta.
