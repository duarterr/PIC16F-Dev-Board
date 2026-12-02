/*
 * Bootloader serial para PIC16F1936 - Projeto ePIC (GEDRE/UFSM)
 *
 * Mapa da flash (palavras):
 *   0x000-0x1FF  bootloader (protegido por WRT = BOOT)
 *   0x200        reset da aplicacao   (app compilada com -mcodeoffset=0x200)
 *   0x204        interrupcao da app   (o vetor 0x004 redireciona para ca)
 *
 * UART: 115200 8N1, TX = RC6, RX = RC7 (CH340C).
 * Ao ligar, espera ~300 ms pela sequencia "BL". Se nao chegar e houver
 * aplicacao valida, salta para 0x200. Sem aplicacao, fica no bootloader.
 *
 * Protocolo (host -> PIC, cada comando responde 'K' se ok):
 *   "BL"                 sincronismo -> 'K', VERSAO
 *   'X'                  apaga toda a area da aplicacao -> 'K'
 *   'W' aH aL d[64] ck   grava 1 linha (32 palavras, little-endian;
 *                        o PIC grava em 4 blocos de 8, o tamanho dos latches);
 *                        ck = soma de aH, aL e dos 64 bytes (8 bits)
 *                        -> 'K', 'C' (checksum) ou 'A' (endereco invalido)
 *   'R' aH aL            le 1 linha -> 64 bytes
 *   'G'                  -> 'K' e executa a aplicacao
 *
 * Os bits de configuracao sao os DESTE arquivo: o PIC nao consegue
 * regravar a configuracao sozinho, entao a da aplicacao e ignorada.
 * Valem para toda aplicacao gravada pela UART; muda-los exige regravar o
 * bootloader pelo PICkit (sem o JP1).
 */
// CONFIG1
#pragma config FOSC = INTOSC   // oscilador interno; RA6/RA7 livres. Clock escolhido no OSCCON
#pragma config WDTE = SWDTEN   // watchdog desligado no reset; a aplicacao liga com WDTCONbits.SWDTEN = 1
#pragma config PWRTE = ON      // espera 64 ms na partida para o 5V estabilizar
#pragma config MCLRE = ON      // pino 1 e reset (botao, auto-reset, RST da barra); RE3 nao fica disponivel
#pragma config CP = OFF        // flash legivel pelo PICkit
#pragma config CPD = OFF       // EEPROM legivel pelo PICkit
#pragma config BOREN = ON      // brown-out sempre ativo
#pragma config CLKOUTEN = OFF  // RA6 como I/O, sem saida de clock
#pragma config IESO = OFF      // troca de oscilador na partida: irrelevante com INTOSC
#pragma config FCMEN = OFF     // monitor de falha de clock: irrelevante com INTOSC
// CONFIG2
#pragma config WRT = BOOT      // 0x000-0x1FF protegido: a aplicacao nao apaga o bootloader
#pragma config VCAPEN = OFF    // sem capacitor no VCAP; RA0/RA5/RA6 livres
#pragma config PLLEN = OFF     // PLL 4x desligado; a aplicacao liga pelo OSCCONbits.SPLLEN (32 MHz)
#pragma config STVREN = ON     // estouro da pilha (16 niveis) causa reset
#pragma config BORV = HI       // brown-out em ~2,5 V (o LO, ~1,9 V, e baixo demais para 5 V)
#pragma config LVP = ON        // gravacao pelo PICkit sem alta tensao (com o JP1 montado)

#include <xc.h>
#include <stdint.h>

#define _XTAL_FREQ 16000000UL
#define VERSAO     1
#define APP_INICIO 0x200u
#define FLASH_FIM  0x2000u
#define LINHA      32u // palavras por linha de apagamento
#define LATCHES    8u  // palavras gravadas de uma vez (latches)

static uint8_t buf[LINHA * 2];

// ---------------------------------------------------------------- UART
static void tx(uint8_t c)
{
    while (!PIR1bits.TXIF)
        ;
    TXREG = c;
}

static void limpa_overrun(void)
{
    if (RCSTAbits.OERR)
    {
        RCSTAbits.CREN = 0;
        RCSTAbits.CREN = 1;
    }
}

static uint8_t rx(void)
{
    while (!PIR1bits.RCIF)
        limpa_overrun();
    return RCREG;
}

static uint16_t rx_endereco(void)
{
    uint16_t a = (uint16_t)rx() << 8;
    return a | rx();
}

// Espera "BL" por ~300 ms. Retorna 1 se recebeu.
static uint8_t espera_sync(void)
{
    uint8_t anterior = 0;
    for (uint16_t n = 0; n < 6000; n++)
    {
        __delay_us(50);
        limpa_overrun();
        if (PIR1bits.RCIF)
        {
            uint8_t c = RCREG;
            if (anterior == 'B' && c == 'L')
                return 1;
            anterior = c;
        }
    }
    return 0;
}

// ---------------------------------------------------------------- Flash
static void desbloqueia(void) // sequencia obrigatoria antes de WR
{
    EECON2 = 0x55;
    EECON2 = 0xAA;
    EECON1bits.WR = 1;
    NOP();
    NOP();
}

static uint16_t le_palavra(uint16_t a)
{
    EEADRL = (uint8_t)a;
    EEADRH = (uint8_t)(a >> 8);
    EECON1 = 0x80; // EEPGD: acessa a flash, nao a EEPROM
    EECON1bits.RD = 1;
    NOP();
    NOP();
    return ((uint16_t)EEDATH << 8) | EEDATL;
}

static void apaga_linha(uint16_t a)
{
    EEADRL = (uint8_t)a;
    EEADRH = (uint8_t)(a >> 8);
    EECON1 = 0x94; // EEPGD | FREE | WREN
    desbloqueia();
    EECON1 = 0;
}

static void grava_linha(uint16_t a)
{
    for (uint8_t i = 0; i < LINHA; i++)
    {
        EECON1 = 0xA4; // EEPGD | LWLO | WREN: carrega os latches
        EEADRL = (uint8_t)(a + i);
        EEADRH = (uint8_t)((a + i) >> 8);
        EEDATL = buf[2 * i];
        EEDATH = buf[2 * i + 1];
        if ((i & (LATCHES - 1)) == LATCHES - 1)
            EECON1bits.LWLO = 0; // ultima palavra do bloco: grava os 8 latches
        desbloqueia();
    }
    EECON1 = 0;
}

// ---------------------------------------------------------------- Saltos
// O vetor de interrupcao (0x004) esta em vetor.S: so repassa para 0x204.
// Nao use __interrupt aqui: o prologo do compilador escreveria na RAM comum
// e corromperia variaveis da aplicacao.

static void executa_app(void)
{
    while (!TXSTAbits.TRMT) // termina de enviar o ultimo byte
        ;
    RCSTA = 0; // devolve a UART e o oscilador ao estado de reset
    TXSTA = 0;
    BAUDCON = 0;
    SPBRGL = 0;
    OSCCON = 0x38;
    asm("ljmp 0x200");
}

// ---------------------------------------------------------------- main
int main(void)
{
    OSCCON = 0x7A; // HFINTOSC 16 MHz

    BAUDCON = 0x08; // BRG16: 16e6 / (4 * (34 + 1)) = 114286 bd (-0,8 %)
    SPBRGH = 0;
    SPBRGL = 34;
    TXSTA = 0x24; // TXEN, BRGH
    RCSTA = 0x90; // SPEN, CREN

    uint8_t app_ok = le_palavra(APP_INICIO) != 0x3FFF;

    if (espera_sync())
    {
        tx('K');
        tx(VERSAO);
    }
    else if (app_ok)
    {
        executa_app();
    }

    uint8_t anterior = 0;
    while (1)
    {
        uint8_t c = rx();
        uint16_t a;

        switch (c)
        {
        case 'L':
            if (anterior == 'B') // host pedindo sincronismo de novo
            {
                tx('K');
                tx(VERSAO);
            }
            break;

        case 'X':
            for (a = APP_INICIO; a < FLASH_FIM; a += LINHA)
                apaga_linha(a);
            tx('K');
            break;

        case 'W':
        {
            a = rx_endereco();
            uint8_t ck = (uint8_t)(a >> 8) + (uint8_t)a;
            for (uint8_t i = 0; i < sizeof buf; i++)
            {
                buf[i] = rx();
                ck += buf[i];
            }
            if (rx() != ck)
                tx('C');
            else if (a < APP_INICIO || a >= FLASH_FIM || (a & (LINHA - 1)))
                tx('A');
            else
            {
                apaga_linha(a);
                grava_linha(a);
                tx('K');
            }
            break;
        }

        case 'R':
            a = rx_endereco();
            for (uint8_t i = 0; i < LINHA; i++)
            {
                uint16_t w = le_palavra(a + i);
                tx((uint8_t)w);
                tx((uint8_t)(w >> 8));
            }
            break;

        case 'G':
            tx('K');
            executa_app();
            break;
        }
        anterior = c;
    }
}
