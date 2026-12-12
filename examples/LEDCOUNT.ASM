; LEDCOUNT.ASM - CP/M program to count on the RC2040 LED latch.
; Assemble with: z80asm -o LEDCOUNT.COM LEDCOUNT.ASM

LED_PORT        EQU     30h
HBIOS_CALL      EQU     0FFF0h
SYSGET_TIMER    EQU     0F8D0h

                ORG     0100h

START:          XOR     A
                LD      (COUNT_VALUE),A

COUNT_LOOP:     LD      A,(COUNT_VALUE)
                OUT     (LED_PORT),A
                CALL    DELAY_SECOND
                LD      A,(COUNT_VALUE)
                INC     A
                AND     0Fh
                LD      (COUNT_VALUE),A
                JR      COUNT_LOOP

; RomWBW SYSGET timer returns the tick count in DEHL and its frequency in C.
; Use the low 16 bits; modulo subtraction is sufficient for a one-second wait.
DELAY_SECOND:   LD      BC,SYSGET_TIMER
                CALL    HBIOS_CALL
                OR      A
                JR      NZ,TIMER_ERROR
                LD      (START_TICK),HL
                LD      A,C
                OR      A
                JR      Z,TIMER_ERROR
                LD      (TICKS_PER_SECOND),A

WAIT_TICK:      LD      BC,SYSGET_TIMER
                CALL    HBIOS_CALL
                OR      A
                JR      NZ,TIMER_ERROR
                LD      DE,(START_TICK)
                OR      A
                SBC     HL,DE
                LD      A,(TICKS_PER_SECOND)
                LD      E,A
                LD      D,0
                OR      A
                SBC     HL,DE
                JR      C,WAIT_TICK
                RET

TIMER_ERROR:    XOR     A
                OUT     (LED_PORT),A
                LD      DE,NO_TIMER_MSG
                LD      C,9
                CALL    5
                JP      0

COUNT_VALUE:    DB      0
TICKS_PER_SECOND: DB    0
START_TICK:     DW      0
NO_TIMER_MSG:   DB      "LEDCOUNT requires an active RomWBW HBIOS timer.",13,10,"$"
