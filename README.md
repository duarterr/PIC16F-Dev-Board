<p align="center">
  <img src="logo/epic_readme.svg" alt="ePIC" width="360">
</p>

# Projeto ePIC — kit didático com PIC16F1936 (GEDRE/UFSM)

Kit de microcontrolador para aulas de programação embarcada, montado em boa parte com componentes doados pela Zagonel. O microcontrolador é o PIC16F1936, retirado das cerca de 1500 placas da doação. O aluno grava pela própria USB do kit, sem programador, graças a um bootloader serial.

O kit tem duas placas:

- **ePIC core:** o PIC, a USB-serial (CH340C) e a gravação, num módulo que encaixa na protoboard. Tudo em 5 V, com 22 I/O nas barras, agrupados por função.
- **ePIC base:** recebe o core e traz os periféricos das aulas: display duplo de 7 segmentos, barra de 8 LEDs, 4 botões e o reset, potenciômetro, sensor de luz, buzzer e conectores de UART, I²C e expansão.

Para montar circuitos próprios, o core sai da base e vai para a protoboard.

## Estrutura

```
.
├── hardware/                  projetos KiCad
│   ├── ePIC_Core/             ePIC core: esquemático, placa e biblioteca do PIC16F1936
│   └── README.md
├── logo/                      logo em SVG: epic.svg e epic_branco.svg (traço, para serigrafia), epic_readme.svg;
│   │                          epic_esquematico.png (300 dpi, para o KiCad)
│   └── ufsm/                  marca oficial da UFSM (brasão/monograma horizontal, de ufsm.br/identidade-institucional)
└── firmware/                  bootloader, aplicação de exemplo e gravador do PC
    ├── bootloader/
    ├── aplicacao/
    ├── host/picboot.py
    └── README.md
```

- [hardware/README.md](hardware/README.md): resumo das duas placas, pinagens, arquivos do KiCad e o que validar antes do layout.
- [firmware/README.md](firmware/README.md): bootloader, gravação e protocolo.

## Situação (03/12/2026)

| Parte | Estado |
|---|---|
| Esquemático do core | Rev. 0 no KiCad (folha A4), ERC sem erros. Falta validar o circuito num protótipo |
| Placa do core | Iniciada: as 26 footprints já estão na placa (2 camadas). Faltam o contorno, o posicionamento, as trilhas e o DRC |
| Placa-base | Especificada no [hardware/README.md](hardware/README.md#epic-base); falta desenhar o esquemático e a placa no KiCad |
| Bootloader e gravador `picboot.py` | Portados para o PIC16F1936 e testados na protoboard (02/12/2026); falta testar num core montado |
| Lista de compras na LCSC | Em andamento: o esquemático do core já tem os códigos LCSC de quase todas as peças a comprar (faltam o 5,1 kΩ e os LEDs); a base ainda não |
| Programação por blocos | A fazer |
| Exemplos das aulas | Só o pisca-LED (`firmware/aplicacao`) |

## Próximas tarefas

1. **Placa do core:** contorno do módulo com as barras 2×13 a 15,24 mm, posicionamento, trilhas e DRC. Conferir as footprints das peças da doação (ver [hardware/README.md](hardware/README.md#a-conferir-antes-de-fabricar)) e pôr os logos na serigrafia.
2. **Protótipo do core:** montar e validar o CH340C com o 5V em ≈ 4,2 V (queda do M7), o auto-reset e a UART compartilhada, e testar o bootloader no core montado.
3. **Lista de compras na LCSC:** completar o core (5,1 kΩ e LEDs) e fazer a da base.
4. **Placa-base no KiCad:** esquemático e placa, depois de levantar a pinagem do display duplo.
5. **Programação por blocos:** editor com [Blockly](https://developers.google.com/blockly) e blocos próprios do kit, gerando C para o XC8 e gravando pelo mesmo caminho (`picboot.py`).
6. **Exemplos:** um por aula (GPIO, botões com interrupção, ADC, PWM e buzzer, UART entre kits, SPI com display e barra, I²C), cada um com um README curto.

## Ferramentas

- MPLAB XC8, VS Code com MPLAB Extensions (ou MPLAB X)
- Python 3 + `pyserial`
- KiCad 10 para os esquemáticos e as placas
- PICkit 4/5 ou MPLAB Snap para gravar o bootloader e depurar
