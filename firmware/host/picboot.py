#!/usr/bin/env python3
"""
picboot - grava a aplicacao no PIC16F1936 (ePIC core) pelo bootloader serial (CH340).

Uso:
    python picboot.py app.hex            # acha o CH340 sozinho
    python picboot.py app.hex -p COM5    # porta explicita
    python picboot.py app.hex --sem-reset   # kit sem auto-reset (JP1 aberto):
                                            # aperte o reset quando pedir

A aplicacao precisa ser compilada com -mcodeoffset=0x200.
Requer pyserial (pip install pyserial).
"""
import argparse
import sys
import time

import serial
import serial.tools.list_ports

APP_INICIO = 0x200
FLASH_FIM = 0x2000
LINHA = 32          # palavras por linha
CONFIG_INICIO = 0x8000
CH340_VID = 0x1A86


# ------------------------------------------------------------------ HEX
def le_hex(caminho):
    """Retorna {endereco_em_palavras: palavra} a partir de um Intel HEX."""
    bytes_ = {}
    base = 0
    with open(caminho) as f:
        for n, linha in enumerate(f, 1):
            linha = linha.strip()
            if not linha:
                continue
            if not linha.startswith(':'):
                sys.exit(f'{caminho}:{n}: linha invalida')
            d = bytes.fromhex(linha[1:])
            if sum(d) & 0xFF:
                sys.exit(f'{caminho}:{n}: checksum invalido')
            tam, end, tipo = d[0], (d[1] << 8) | d[2], d[3]
            dados = d[4:4 + tam]
            if tipo == 0:
                for i, b in enumerate(dados):
                    bytes_[base + end + i] = b
            elif tipo == 1:
                break
            elif tipo == 4:
                base = ((dados[0] << 8) | dados[1]) << 16
            elif tipo == 2:
                base = ((dados[0] << 8) | dados[1]) << 4
    palavras = {}
    for b in sorted(bytes_):
        w = b // 2
        atual = palavras.get(w, 0x3FFF)
        if b & 1:
            atual = (atual & 0x00FF) | (bytes_[b] << 8)
        else:
            atual = (atual & 0xFF00) | bytes_[b]
        palavras[w] = atual
    return palavras


def separa(palavras):
    flash = {a: w for a, w in palavras.items() if a < FLASH_FIM}
    resto = {a: w for a, w in palavras.items() if a >= FLASH_FIM}

    baixos = sorted(a for a in flash if a < APP_INICIO)
    if baixos:
        sys.exit(
            f'ERRO: o .hex tem codigo em 0x{baixos[0]:03X}, dentro da area do bootloader.\n'
            f'      Compile a aplicacao com -mcodeoffset=0x{APP_INICIO:X}.')
    if not flash:
        sys.exit('ERRO: o .hex nao tem nada para gravar na flash.')

    linhas = {}
    for a, w in flash.items():
        base = a & ~(LINHA - 1)
        linhas.setdefault(base, [0x3FFF] * LINHA)[a - base] = w & 0x3FFF

    if any(CONFIG_INICIO + 7 <= a <= CONFIG_INICIO + 8 for a in resto):
        print('Aviso: os bits de configuracao do .hex sao ignorados; '
              'valem os do bootloader.')
    if any(a >= 0xF000 for a in resto):
        print('Aviso: dados de EEPROM no .hex sao ignorados.')
    return linhas


# ------------------------------------------------------------------ Serial
def acha_porta():
    ch340 = [p.device for p in serial.tools.list_ports.comports() if p.vid == CH340_VID]
    if len(ch340) == 1:
        return ch340[0]
    todas = [f'{p.device} ({p.description})' for p in serial.tools.list_ports.comports()]
    if not ch340:
        sys.exit('ERRO: nenhum CH340 encontrado. Portas: ' + (', '.join(todas) or 'nenhuma'))
    sys.exit('ERRO: varios CH340 conectados, escolha com -p: ' + ', '.join(ch340))


class Boot:
    def __init__(self, porta):
        self.s = serial.Serial(porta, 115200, timeout=1)

    def le(self, n):
        d = self.s.read(n)
        if len(d) != n:
            raise TimeoutError(f'o PIC nao respondeu (esperava {n} bytes, veio {len(d)})')
        return d

    def reset(self):
        # DTR# -> C4 -> MCLR: uma borda de descida em DTR# gera o pulso de reset
        self.s.dtr = False
        time.sleep(0.05)
        self.s.dtr = True
        time.sleep(0.01)
        self.s.dtr = False

    def sincroniza(self, segundos):
        self.s.reset_input_buffer()
        fim = time.time() + segundos
        self.s.timeout = 0.01
        while time.time() < fim:
            self.s.write(b'BL')
            r = self.s.read(2)
            if r[:1] == b'K':
                time.sleep(0.05)           # descarta respostas aos "BL" extras
                self.s.reset_input_buffer()
                self.s.timeout = 2
                return r[1] if len(r) > 1 else None
        self.s.timeout = 2
        return False

    def comando(self, dados, esperado=b'K'):
        self.s.write(dados)
        r = self.le(1)
        if r != esperado:
            erros = {b'C': 'checksum', b'A': 'endereco invalido'}
            raise RuntimeError(f'o PIC respondeu {r!r} ({erros.get(r, "?")})')

    def apaga(self):
        self.s.timeout = 5
        self.comando(b'X')
        self.s.timeout = 2

    def grava(self, a, ws):
        corpo = bytes([a >> 8, a & 0xFF]) + b''.join(bytes([w & 0xFF, w >> 8]) for w in ws)
        self.comando(b'W' + corpo + bytes([sum(corpo) & 0xFF]))

    def le_linha(self, a):
        self.s.write(bytes([ord('R'), a >> 8, a & 0xFF]))
        d = self.le(2 * LINHA)
        return [d[2 * i] | (d[2 * i + 1] << 8) for i in range(LINHA)]

    def executa(self):
        self.comando(b'G')


# ------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser(description='Grava o PIC16F1936 (ePIC core) pelo bootloader serial.')
    ap.add_argument('hex')
    ap.add_argument('-p', '--porta')
    ap.add_argument('--sem-reset', action='store_true',
                    help='nao usa o DTR; espera voce apertar o reset do kit')
    args = ap.parse_args()

    linhas = separa(le_hex(args.hex))
    porta = args.porta or acha_porta()
    palavras = sum(1 for ws in linhas.values() for w in ws if w != 0x3FFF)
    print(f'{args.hex}: {palavras} palavras em {len(linhas)} linhas')

    b = Boot(porta)
    print(f'Conectando em {porta}...', end=' ', flush=True)
    if args.sem_reset:
        print('\nAperte o reset do kit (ou desligue e ligue).', flush=True)
        versao = b.sincroniza(15)
    else:
        b.reset()
        versao = b.sincroniza(2)
    if versao is False:
        sys.exit('\nERRO: o bootloader nao respondeu.\n'
                 '  - O JP1 (auto-reset) esta fechado? Senao use --sem-reset.\n'
                 '  - O bootloader foi gravado com o PICkit?\n'
                 '  - Depois de depurar com o PICkit, o bootloader e apagado: grave-o de novo.')
    print(f'ok (bootloader v{versao})')

    t0 = time.time()
    print('Apagando...', flush=True)
    b.apaga()

    # A linha 0x200 (reset da aplicacao) vai por ultimo: se a gravacao for
    # interrompida, o bootloader continua achando que nao ha aplicacao.
    ordem = sorted(linhas, key=lambda a: (a == APP_INICIO, a))
    for i, a in enumerate(ordem, 1):
        b.grava(a, linhas[a])
        print(f'\rGravando {i}/{len(ordem)}', end='', flush=True)
    print()

    for a in ordem:
        lido = b.le_linha(a)
        if lido != linhas[a]:
            n = next(i for i in range(LINHA) if lido[i] != linhas[a][i])
            sys.exit(f'ERRO na verificacao em 0x{a + n:03X}: '
                     f'lido 0x{lido[n]:04X}, esperado 0x{linhas[a][n]:04X}')
    print(f'Verificado. ({time.time() - t0:.1f} s)')

    b.executa()
    print('Aplicacao rodando.')


if __name__ == '__main__':
    try:
        main()
    except (TimeoutError, RuntimeError, serial.SerialException) as e:
        sys.exit(f'ERRO: {e}')
