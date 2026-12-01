# Kits didáticos PIC16LF1824 — GEDRE/UFSM

Dois kits de microcontrolador para aulas de programação embarcada, montados em boa parte com componentes doados pela Zagonel. O aluno grava os programas pela própria USB do kit, sem programador, graças a um bootloader serial.

- **Kit 1 — periféricos:** LED, botões, potenciômetro, barra de LEDs e display de 7 segmentos duplo.
- **Kit 2 — protoboard:** o mínimo para o PIC funcionar, com todos os pinos numa barra ao lado de uma protoboard.

Os dois usam o PIC16LF1824 (DIP-14, 3,3 V), USB-C com fusível PTC e regulador LD1117V33, e o conversor USB-serial CH340C com auto-reset.

## Estrutura

```
.
├── hardware/                 esquemáticos e listas de materiais
│   ├── kit_pic16lf1824.pdf   4 folhas A3: esquemas e BOM dos dois kits
│   ├── gerar_esquematico.py  fonte do projeto (gera o .tex)
│   ├── compras_lcsc.xlsx     lista de compras na LCSC com opções, preços e estoque
│   └── README.md
└── firmware/
    ├── bootloader/           bootloader serial (0x000–0x1FF), gravado uma vez com o PICkit
    ├── aplicacao/            programa do aluno (a partir de 0x200): pisca-LED
    ├── host/picboot.py       gravador do lado do PC (Python + pyserial)
    └── README.md
```

- [hardware/README.md](hardware/README.md): resumo do circuito, pinagem, como gerar o PDF, checklist antes do layout.
- [firmware/README.md](firmware/README.md): como gravar o bootloader e a aplicação, protocolo, sequência didática.

## Começo rápido

1. Grave o bootloader com um PICkit no J2, com o JP1 aberto (uma vez por chip).
2. Feche o JP1, ligue a USB do kit e abra `firmware/aplicacao/` no VS Code.
3. **Ctrl+Shift+B** compila e grava pelo CH340. O LED do RA5 começa a piscar.

Detalhes em [firmware/README.md](firmware/README.md).

## Situação

| Parte | Estado |
|---|---|
| Esquemáticos e BOM (Kits 1 e 2) | Rev. 0 pronta, falta validar em protótipo |
| Bootloader serial + gravador `picboot.py` | Pronto, falta teste em placa |
| Aplicação de exemplo (pisca-LED) | Pronta |
| Layout da PCB | A fazer |
| Programação por blocos | A fazer |
| Exemplos das aulas | A fazer |

## Próximas tarefas

### 1. Layout da PCB

Organizar a equipe do layout. Sugestão de divisão:

- **Protótipo e validação** (antes de tudo): montar em protoboard, testar o regulador com o C2, o auto-reset, o JP3 e o display, e levantar a pinagem física do display duplo. Ver o checklist em [hardware/README.md](hardware/README.md#antes-do-layout).
- **Captura no CAD:** passar o esquemático do PDF para o KiCad (sugestão: é livre e roda em qualquer máquina dos alunos), com as footprints das peças da doação conferidas com o paquímetro.
- **Layout Kit 1 e layout Kit 2:** podem andar em paralelo, porque os blocos de alimentação, USB-serial e PIC são iguais. Fazer esses blocos uma vez e copiar.
- **Revisão:** uma pessoa que não desenhou confere DRC, serigrafia (função dos jumpers, pinagem do J5) e os pontos de atenção do README do hardware antes de mandar fabricar.

### 2. Programação por blocos

Uma interface fácil para ensinar programação em escolas, sem exigir C no primeiro contato. Caminho sugerido:

- Editor de blocos com [Blockly](https://developers.google.com/blockly), com blocos próprios do kit (acender LED, ler botão, ler potenciômetro, mostrar número no display, esperar).
- Os blocos geram C para o XC8, compilado e gravado pelo mesmo caminho de hoje (`picboot.py`). O aluno pode ver o C gerado e fazer a transição depois.
- Decidir se roda no navegador (precisa de um serviço local para compilar e acessar a serial) ou como aplicativo de desktop.

### 3. Exemplos

Um exemplo por aula, seguindo a sequência didática de [firmware/README.md](firmware/README.md#sequência-didática-sugerida-kit-1): botão, interrupção, ADC, PWM, UART, SPI com a barra de LEDs, display multiplexado e comunicação entre dois kits. Cada exemplo em sua pasta, com o `-mcodeoffset=200` do projeto `aplicacao/`, um README curto e, quando houver, a versão em blocos.

## Ferramentas

- MPLAB XC8 4.x, VS Code com MPLAB Extensions (ou MPLAB X)
- Python 3 + `pyserial`
- Python 3 + LaTeX (`circuitikz`) para gerar o esquemático
- PICkit 4/5 ou MPLAB Snap para o bootloader e depuração
