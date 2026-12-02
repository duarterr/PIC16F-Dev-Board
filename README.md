<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="logo/epic_branco.svg">
    <img src="logo/epic.svg" alt="ePIC" width="360">
  </picture>
</p>

# Projeto ePIC — kit didático com PIC16F1936 (GEDRE/UFSM)

Kit de microcontrolador para aulas de programação embarcada, montado em boa parte com componentes doados pela Zagonel. O microcontrolador é o PIC16F1936, retirado das cerca de 1500 placas da doação. O aluno grava pela própria USB do kit, sem programador, graças a um bootloader serial.

O kit tem duas placas:

- **ePIC core:** o PIC, a USB-serial (CH340C) e a gravação, num módulo que encaixa na protoboard. Tudo em 5 V, com 22 I/O nas barras, agrupados por função.
- **ePIC base:** recebe o core e traz os periféricos das aulas: display duplo de 7 segmentos, barra de 8 LEDs, 4 botões, potenciômetro, sensor de luz, buzzer e conectores de UART, I²C e expansão.

Para montar circuitos próprios, o core sai da base e vai para a protoboard.

## Estrutura

```
.
├── hardware/                  esquemáticos e listas de materiais
│   ├── core/                  ePIC core: gerar_core.py e PDF
│   ├── base/                  ePIC base: gerar_base.py e PDF
│   ├── comum.py               estilos e funções comuns aos geradores
│   └── README.md
├── logo/                      logo do projeto em SVG (preto e branco), para serigrafia e documentos
└── firmware/                  bootloader, aplicação de exemplo e gravador do PC
    ├── bootloader/
    ├── aplicacao/
    ├── host/picboot.py
    └── README.md
```

- [hardware/README.md](hardware/README.md): resumo das duas placas, pinagens, como gerar os PDFs e o que validar antes do layout.
- [firmware/README.md](firmware/README.md): bootloader, gravação e protocolo.

> O firmware ainda é o da versão anterior (PIC16LF1824). O porte para o PIC16F1936 é a próxima tarefa: UART no RC6/RC7, flash de 8 K palavras gravada em linhas de 32 palavras (4 blocos de 8) e Device ID 0x2360.

## Situação

| Parte | Estado |
|---|---|
| Esquemático e BOM do core | Rev. 0 pronta, falta validar em protótipo |
| Esquemático e BOM da placa-base | Rev. 0 pronta, falta validar em protótipo |
| Bootloader e gravador `picboot.py` | Prontos para o PIC16LF1824; a portar para o PIC16F1936 |
| Lista de compras na LCSC | A fazer |
| Layout das PCBs | A fazer |
| Programação por blocos | A fazer |
| Exemplos das aulas | A fazer |

## Próximas tarefas

1. **Portar o bootloader** para o PIC16F1936 e testar num core montado.
2. **Protótipo do core:** validar o CH340C com o 5V em ≈ 4,2 V (queda do M7), o auto-reset e a UART compartilhada. Ver o checklist em [hardware/README.md](hardware/README.md#antes-do-layout).
3. **Lista de compras na LCSC** para as duas placas.
4. **Layout das PCBs:** passar os esquemáticos para o KiCad, conferindo as footprints das peças da doação; o core primeiro, depois a placa-base.
5. **Programação por blocos:** editor com [Blockly](https://developers.google.com/blockly) e blocos próprios do kit, gerando C para o XC8 e gravando pelo mesmo caminho (`picboot.py`).
6. **Exemplos:** um por aula (GPIO, botões com interrupção, ADC, PWM e buzzer, UART entre kits, SPI com display e barra, I²C), cada um com um README curto.

## Ferramentas

- MPLAB XC8, VS Code com MPLAB Extensions (ou MPLAB X)
- Python 3 + `pyserial`
- Python 3 + LaTeX (`circuitikz`) para gerar os esquemáticos
- PICkit 4/5 ou MPLAB Snap para gravar o bootloader e depurar
