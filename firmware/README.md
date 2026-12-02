# Firmware do ePIC core (PIC16F1936)

| Pasta | O que é | Como grava |
|---|---|---|
| `bootloader/` | Bootloader serial (0x000–0x1FF) | PICkit, uma vez por chip |
| `aplicacao/` | Programa do aluno (a partir de 0x200) | CH340, pelo bootloader |
| `host/picboot.py` | Gravador do lado do PC (Python + pyserial) | — |

Abra cada pasta separadamente no VS Code (File → Open Folder). As duas são projetos MPLAB.

## Requisitos

- MPLAB XC8 4.x e o pack `PIC12-16F1xxx_DFP` (instalado pelo MPLAB).
- VS Code com as MPLAB Extensions, ou o MPLAB X.
- Python 3 com `pyserial` (`pip install pyserial`) para o `picboot.py`.
- PICkit 4/5 ou MPLAB Snap, só para gravar o bootloader e depurar.

## 1. Gravar o bootloader (uma vez por chip)

1. Abra `bootloader/` no VS Code.
2. Ligue o PICkit no J2 e **abra o JP1**.
3. Ctrl+Shift+P → **MPLAB: Program Device**. Não use F5: a depuração não aceita a proteção `WRT = BOOT`.

Sem aplicação gravada, o PIC fica parado no bootloader e o LED fica apagado.

## 2. Gravar a aplicação pelo CH340

1. Abra `aplicacao/` no VS Code.
2. Feche o JP1 (auto-reset) e ligue a USB do kit.
3. **Ctrl+Shift+B** ("Gravar via CH340"): compila e grava.

Sem auto-reset, rode no terminal o comando abaixo e aperte o reset do kit quando ele pedir:

```
python ../host/picboot.py out/aplicacao/default.hex --sem-reset
```

Use `-p COMx` se houver mais de um conversor USB-serial ligado.

## Sequência didática sugerida (Kit 1)

1. pisca-LED no RC2, o LED de usuário D4 (é o `aplicacao/` atual);
2. botão no RA2 acendendo o LED;
3. interrupção externa;
4. ADC com o potenciômetro;
5. PWM no LED;
6. UART com o PC (115200 8N1; a aplicação precisa reconfigurar a UART, porque o bootloader a desliga);
7. SPI com a barra de LEDs (fechar o JP3 e enviar zeros antes);
8. multiplexação do display com interrupção de timer;
9. UART entre dois kits pelo J4.

Antes de usar um pino como digital, configure ANSEL e TRIS: depois do reset os pinos começam como entradas analógicas.

## Situação dos testes

**02/12/2026, protoboard:** PIC16F1936 retirado das placas Zagonel, módulo USB-serial CH340 em 5 V e auto-reset montado como no core (DTR → 100 nF → 220 Ω → MCLR, com diodo de grampo para o 5V).

- Bootloader gravado pelo PICkit (alta tensão, sem o resistor de 220 Ω no MCLR).
- `picboot.py` com auto-reset: sincronizou, apagou, gravou, verificou e executou o pisca-LED no RC2.
- Falta: testar no core montado (CH340C com o 5V em ≈ 4,2 V) e a regravação do bootloader por LVP com o JP1 montado.

## Como o bootloader funciona

- **Partida:** depois do reset, espera 0,3 s pela sequência `BL` na serial (115200 8N1, RC6 = TX, RC7 = RX). Se ela não chegar e houver aplicação gravada, salta para 0x200.
- **Interrupções:** o vetor 0x004 repassa para 0x204, sem mexer na RAM.
- **Gravação:** o PC apaga a área da aplicação, grava linha por linha (32 palavras; o PIC grava cada linha em 4 blocos de 8, o tamanho dos seus latches) e lê tudo de volta para verificar. A linha 0x200 é gravada por último: se a gravação for interrompida, o PIC continua no bootloader.
- **Bits de configuração:** valem os do bootloader (comentados no `boot.c`), por isso a aplicação não tem `#pragma config`. A aplicação roda com INTOSC, watchdog controlado por software (`WDTCONbits.SWDTEN`), PLL ligável por software (`OSCCONbits.SPLLEN`, 32 MHz), power-up timer de 64 ms, brown-out em ≈ 2,5 V, MCLR ligado e LVP ligado. Mudá-los exige regravar o bootloader pelo PICkit.
- **Estado ao saltar:** o bootloader devolve a UART e o oscilador ao estado de reset (500 kHz). A aplicação deve configurar o OSCCON.

## Cuidados

- **Retire o JP1 antes de gravar pelo PICkit em alta tensão.** Com ele montado, o VPP (≈ 9 V) escoa pelo JP1 e pelo D3 para o 5V e a gravação falha. Ver a serigrafia junto do J2.
- **Depurar a aplicação com o PICkit (F5) apaga o bootloader.** Depois, grave o bootloader de novo (passo 1). Como a aplicação não tem `#pragma config`, para depurar é preciso copiar antes os `#pragma config` do `boot.c` (com `WRT = OFF`).
- **O projeto `aplicacao` já tem `-mcodeoffset=200`.** Um projeto novo de aluno precisa dessa opção. Sem ela, o `picboot.py` recusa o .hex.
- **Bootloader com `-Os`:** a otimização `-Os` é obrigatória. Sem ela, o código não cabe em 512 palavras.

## Protocolo (para quem quiser escrever outro host)

| Comando | Envio | Resposta |
|---|---|---|
| Sincronismo | `B` `L` | `K`, versão |
| Apagar aplicação | `X` | `K` |
| Gravar linha | `W` aH aL 64 bytes (palavras little-endian) ck | `K`, `C` (checksum) ou `A` (endereço) |
| Ler linha | `R` aH aL | 64 bytes |
| Executar | `G` | `K` |

`ck` é a soma de 8 bits de aH, aL e dos 64 bytes de dados. O endereço é em palavras, múltiplo de 32 e ≥ 0x200.
