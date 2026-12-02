// PIC16F1936 (ePIC core) - pisca o LED de usuario D4 no RC2 (pino 13)
//
// Este projeto roda sobre o bootloader: o codigo comeca em 0x200
// (-mcodeoffset=200, ja configurado no projeto).
// Gravar: Ctrl+Shift+B ("Gravar via CH340").
//
// Sem #pragma config: os bits de configuracao sao os do bootloader
// (ver bootloader/boot.c) e nao podem ser mudados pela aplicacao.

#include <xc.h>
#define _XTAL_FREQ 16000000UL // usado por __delay_ms

int main(void)
{
  OSCCON = 0x7A;        // oscilador interno a 16 MHz
  TRISCbits.TRISC2 = 0; // RC2 como saida

  while (1)
  {
    LATCbits.LATC2 ^= 1; // inverte o LED
    __delay_ms(100);
  }
}
