; Vetor de interrupcao do bootloader: repassa para a aplicacao em 0x204.
; Nao altera nenhuma posicao de RAM. W, STATUS, BSR, FSRs e PCLATH sao salvos
; automaticamente pelo hardware (shadow registers) e restaurados no RETFIE
; da aplicacao.
#include <xc.inc>

PSECT vetorint, class=CODE, delta=2, abs
    ORG 0x004
    movlp   0x02
    goto    0x204 & 0x7FF
