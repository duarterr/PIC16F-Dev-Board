// PIC16LF1824 - pisca-LED no RA5 (pino 2)
//
// Este projeto roda sobre o bootloader: o codigo comeca em 0x200
// (-mcodeoffset=200, ja configurado no projeto).
// Gravar: Ctrl+Shift+B ("Gravar via CH340").
//
// Os bits de configuracao abaixo so valem se o chip for gravado/depurado com
// o PICkit (o que apaga o bootloader). Pelo bootloader, valem os dele.
#pragma config FOSC = INTOSC, WDTE = OFF, PWRTE = OFF, MCLRE = ON, CP = OFF
#pragma config CPD = OFF, BOREN = ON, CLKOUTEN = OFF, IESO = OFF, FCMEN = OFF
#pragma config WRT = OFF, PLLEN = OFF, STVREN = ON, BORV = LO, LVP = ON

#include <xc.h>
#define _XTAL_FREQ 16000000UL // usado por __delay_ms

int main(void) {
  OSCCON = 0x7A;        // oscilador interno a 16 MHz
  TRISAbits.TRISA5 = 0; // RA5 como saida

  while (1) {
    LATAbits.LATA5 ^= 1; // inverte o LED
    __delay_ms(500);
  }
}
