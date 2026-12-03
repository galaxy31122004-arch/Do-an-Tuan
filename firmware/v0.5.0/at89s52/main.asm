; =============================================================================
; Do an 2 - Giam sat nhiet do, do am qua Internet
; Firmware AT89S52 v0.5.0, viet hoan toan bang hop ngu 8051 (cu phap ASM51)
;
; Vi dieu khien : AT89S52 (8051 co dien, 12 xung/chu ky may), thach anh 11,0592 MHz
;                 1 chu ky may = 12 / 11,0592 MHz = 1,085 us
; Bien dich     : MCU 8051 IDE, Keil A51, ASEM-51 (mo truc tiep file nay)
;                 hoac build.ps1 (trinh hop dich ma nguon mo sdas8051 cua SDCC)
;
; Chuc nang (giong ban C v0.4.4):
;   - Doc DHT11 (P3.2) moi 2 s, kiem tra tong kiem tra va gioi han.
;   - Hien thi 2 trang tren OLED SSD1315 qua I2C mem (SDA P0.3, SCL P0.4).
;   - Nut P3.3 doi trang (chong doi 50 ms).
;   - Relay P1.0 (muc thap = bat): tu dong bat >= 32,0 C, tat <= 30,0 C,
;     tat khi loi cam bien; hoac theo lenh web (khung R).
;   - UART 9600 baud voi ESP32-C3:
;       gui  $M,<so thu tu>,<epoch>,<nhiet do x10>,<do am x10>,<co>*CC
;       nhan $S,<wifi>,<cloud>,<epoch gui cuoi>*CC   (trang thai mang)
;            $T,<epoch UTC>*CC                          (dong ho)
;            $R,<0 tu dong | 1 tat | 2 bat>*CC          (lenh relay tu web)
;     CC = CRC-8 (da thuc 0x07, gia tri dau 0) cua phan giua '$' va '*', 2 chu so hex.
;   - Co (flags): bit0 cam bien hop le, bit1 gio hop le, bit2 relay bat,
;     bit3 relay dang do web dieu khien.
; =============================================================================

; ----------------------------- Chan phan cung --------------------------------
DHT         BIT     P3.2        ; chan 12, du lieu DHT11
BTN         BIT     P3.3        ; chan 13, nut doi trang, tich cuc muc thap
SDA         BIT     P0.3        ; chan 36, cuc mang ho, R8 10k keo len
SCL         BIT     P0.4        ; chan 35, cuc mang ho, R9 10k keo len
RELAY       BIT     P1.0        ; chan 1 -> LED PC817; 0 = relay bat

OLED_ADDR   EQU     78h         ; dia chi I2C 0x3C dich trai 1 bit (ghi)

; ----------------------------- Bien bit (20h-21h) ----------------------------
RX_READY    BIT     00h         ; da nhan du 1 dong (ket thuc bang LF)
TX_DONE     BIT     01h         ; UART da gui xong 1 byte
AUTO_ON     BIT     02h         ; quyet dinh cua bo dieu nhiet
SHOWN_MODE  BIT     03h         ; che do web dang hien tren OLED
FULL_REDRAW BIT     04h         ; can ve lai cac dong co dinh
CLOCK_NEW   BIT     05h         ; vua nhan khung T hop le
OLED_READY  BIT     06h         ; OLED da khoi tao thanh cong
CLK_VALID   BIT     07h         ; dong ho con hieu luc
REFRESH     BIT     08h         ; can ve lai man hinh
RELAY_ON    BIT     09h         ; trang thai relay
WIFI_OK     BIT     0Ah
CLOUD_OK    BIT     0Bh
PAGE1       BIT     0Ch         ; 0 = trang moi truong, 1 = trang mang
WANT        BIT     0Dh         ; bien tam: relay can bat
MODEB       BIT     0Eh         ; bien tam: relay_mode khac 0
OKB         BIT     0Fh         ; bien tam: ket qua I2C

; ----------------------------- Bien byte (30h-7Fh) ---------------------------
; So 32 bit luu kieu little-endian: dia chi thap = byte thap.
RX_USED     DATA    30h         ; so ky tu trong bo dem nhan
RELAY_MODE  DATA    31h         ; 0 tu dong, 1 web tat, 2 web bat
LAST_SEND   DATA    32h         ; 4 byte: epoch lan gui cloud thanh cong cuoi
STATUS_AGE  DATA    36h         ; 2 byte: so vong 10 ms tu khung S cuoi
CRCV        DATA    38h         ; CRC-8 dang tinh
DHTB        DATA    39h         ; 5 byte doc tu DHT11
TEMP16      DATA    3Eh         ; 2 byte: nhiet do x10
HUM16       DATA    40h         ; 2 byte: do am x10
SEQ         DATA    42h         ; 4 byte: so thu tu ban ghi
EPOCH       DATA    46h         ; 4 byte: epoch gui kem ban ghi
FLAGS       DATA    4Ah
CLK_EPOCH   DATA    4Bh         ; 4 byte: epoch UTC nhan tu khung T
CLK_AGE     DATA    4Fh         ; 2 byte: so vong 10 ms tu khung T cuoi
TICK        DATA    51h         ; dem vong 10 ms, 0..199 (chu ky 2 s)
DEBOUNCE    DATA    52h
ROWV        DATA    53h
CMDB        DATA    54h
TMPA        DATA    55h
TMPB        DATA    56h
N0          DATA    57h         ; so 32 bit dung cho phep chia/doi so
N1          DATA    58h
N2          DATA    59h
N3          DATA    5Ah
YOFF        DATA    5Bh         ; nam - 2000
MONTH       DATA    5Ch
DAY         DATA    5Dh
HOUR        DATA    5Eh
T_MIN       DATA    5Fh
SEC         DATA    60h
LINE        DATA    61h         ; 22 byte (61h-76h): mot dong chu OLED
RXBUF       EQU     80h         ; 48 byte (80h-AFh), chi truy cap gian tiep
STACK_TOP   EQU     0AFh        ; ngan xep tu B0h den FFh

; =============================================================================
            ORG     0000h
            LJMP    MAIN
            ORG     0023h               ; vecto ngat noi tiep
            LJMP    SER_ISR
            ORG     0030h

; =============================================================================
; Ngat UART (dung bank thanh ghi 1). Nhan tung ky tu vao RXBUF:
; '$' bat dau lai dong, bo qua CR, LF ket thuc dong; dong qua dai thi bo.
; =============================================================================
SER_ISR:    PUSH    PSW
            PUSH    ACC
            SETB    RS0                 ; bank 1 (RS1 = 0)
            JNB     TI, SI_RX
            CLR     TI
            SETB    TX_DONE
SI_RX:      JNB     RI, SI_END
            MOV     A, SBUF
            CLR     RI
            JB      RX_READY, SI_END    ; dong truoc chua xu ly xong
            CJNE    A, #'$', SI_NS
            MOV     RX_USED, #0
SI_NS:      CJNE    A, #0Dh, SI_NCR
            SJMP    SI_END
SI_NCR:     CJNE    A, #0Ah, SI_STORE
            MOV     A, RX_USED          ; LF: ket thuc chuoi bang 0
            ADD     A, #RXBUF
            MOV     R0, A
            MOV     @R0, #0
            SETB    RX_READY
            SJMP    SI_END
SI_STORE:   MOV     R1, A
            MOV     A, RX_USED
            CJNE    A, #47, SI_CHK
SI_CHK:     JNC     SI_OVF              ; da day 47 ky tu
            ADD     A, #RXBUF
            MOV     R0, A
            MOV     A, R1
            MOV     @R0, A
            INC     RX_USED
            SJMP    SI_END
SI_OVF:     MOV     RX_USED, #0
SI_END:     POP     ACC
            POP     PSW
            RETI

; =============================================================================
; Chuong trinh chinh
; =============================================================================
MAIN:       MOV     R0, #0FFh           ; xoa RAM noi 01h-FFh
CLR_RAM:    MOV     @R0, #0
            DJNZ    R0, CLR_RAM
            MOV     SP, #STACK_TOP
            MOV     P1, #0FFh           ; P1.0 = 1: relay tat ngay tu khi reset
            MOV     P2, #0FFh
            MOV     P3, #0FFh
            MOV     TMOD, #21h          ; T1 che do 2 (baud), T0 che do 1 (dem thoi gian)
            ANL     PCON, #7Fh          ; SMOD = 0
            MOV     TH1, #0FDh          ; 9600 baud voi 11,0592 MHz
            MOV     TL1, #0FDh
            MOV     SCON, #50h          ; UART che do 1, cho phep nhan
            CLR     TI
            CLR     RI
            SETB    TR1
            SETB    ES
            SETB    EA
            MOV     STATUS_AGE, #58h    ; 600: chua co lien lac voi ESP32
            MOV     STATUS_AGE+1, #02h
            SETB    FULL_REDRAW
            SETB    REFRESH
            MOV     R7, #100            ; cho OLED va TXS0108E on dinh
            LCALL   DELAY_MS
            LCALL   OLED_INIT

LOOP:       LCALL   CONTROL             ; xu ly khung S/T/R da nhan
            LCALL   CLK_TICK
            ; ---- tuoi khung S: qua 6 s khong co thi coi nhu mat lien lac ----
            CLR     C
            MOV     A, STATUS_AGE
            SUBB    A, #58h
            MOV     A, STATUS_AGE+1
            SUBB    A, #02h
            JNC     LP_LOST
            INC     STATUS_AGE
            MOV     A, STATUS_AGE
            JNZ     LP_BTN
            INC     STATUS_AGE+1
            SJMP    LP_BTN
LP_LOST:    CLR     WIFI_OK
            CLR     CLOUD_OK
            MOV     RELAY_MODE, #0      ; mat lien lac: ve che do tu dong
            ; ---- nut doi trang, chong doi 5 vong (50 ms) ----
LP_BTN:     JB      BTN, LP_BTNUP
            MOV     A, DEBOUNCE
            CJNE    A, #6, LP_B1
LP_B1:      JNC     LP_READ
            INC     DEBOUNCE
            MOV     A, DEBOUNCE
            CJNE    A, #5, LP_READ
            CPL     PAGE1
            SETB    FULL_REDRAW
            SETB    REFRESH
            SJMP    LP_READ
LP_BTNUP:   MOV     DEBOUNCE, #0
            ; ---- moi 2 s: doc DHT11 va cap nhat bo dieu nhiet ----
LP_READ:    MOV     A, TICK
            JNZ     LP_RELAY
            MOV     FLAGS, #0
            CLR     A
            MOV     EPOCH, A
            MOV     EPOCH+1, A
            MOV     EPOCH+2, A
            MOV     EPOCH+3, A
            MOV     TEMP16, A
            MOV     TEMP16+1, A
            MOV     HUM16, A
            MOV     HUM16+1, A
            LCALL   DHT_READ
            JNC     LP_BAD
            ORL     FLAGS, #01h
            CLR     C                   ; nhiet do >= 32,0 C (320) thi bat
            MOV     A, TEMP16
            SUBB    A, #40h
            MOV     A, TEMP16+1
            SUBB    A, #01h
            JC      LP_T2
            SETB    AUTO_ON
            SJMP    LP_RELAY
LP_T2:      CLR     C                   ; nhiet do <= 30,0 C (< 301) thi tat
            MOV     A, TEMP16
            SUBB    A, #2Dh
            MOV     A, TEMP16+1
            SUBB    A, #01h
            JNC     LP_RELAY
LP_BAD:     CLR     AUTO_ON             ; loi cam bien: tat tai
            ; ---- relay: ap dung moi vong de lenh web co tac dung ngay ----
LP_RELAY:   MOV     A, RELAY_MODE
            JZ      LP_AUTO
            CLR     WANT
            CJNE    A, #2, LP_CMP
            SETB    WANT
            SJMP    LP_CMP
LP_AUTO:    MOV     C, AUTO_ON
            MOV     WANT, C
LP_CMP:     CLR     MODEB
            MOV     A, RELAY_MODE
            JZ      LP_C1
            SETB    MODEB
LP_C1:      MOV     C, WANT             ; C = WANT xor RELAY_ON
            JNB     RELAY_ON, LP_C2
            CPL     C
LP_C2:      JC      LP_CHG
            MOV     C, MODEB            ; C = MODEB xor SHOWN_MODE
            JNB     SHOWN_MODE, LP_C3
            CPL     C
LP_C3:      JNC     LP_PIN
LP_CHG:     MOV     C, WANT
            MOV     RELAY_ON, C
            MOV     C, MODEB
            MOV     SHOWN_MODE, C
            SETB    REFRESH
LP_PIN:     MOV     C, RELAY_ON
            CPL     C
            MOV     RELAY, C
            ; ---- moi 2 s: gui khung M ----
            MOV     A, TICK
            JNZ     LP_CLOCK
            ANL     FLAGS, #01h
            MOV     A, RELAY_MODE
            JZ      LP_F1
            ORL     FLAGS, #08h
LP_F1:      JNB     RELAY_ON, LP_F2
            ORL     FLAGS, #04h
LP_F2:      LCALL   CLK_GET             ; EPOCH = gio hien tai hoac 0
            JNC     LP_F3
            ORL     FLAGS, #02h
LP_F3:      MOV     R0, #SEQ            ; SEQ = SEQ + 1
            MOV     R7, #4
            SETB    C
LP_INC:     MOV     A, @R0
            ADDC    A, #0
            MOV     @R0, A
            INC     R0
            DJNZ    R7, LP_INC
            LCALL   MEASURE
            SETB    REFRESH
            MOV     A, SEQ              ; 10 ban ghi (~20 s) ve lai toan bo
            MOV     B, #10
            DIV     AB
            MOV     A, B
            JNZ     LP_DRAW
            SETB    FULL_REDRAW
            SJMP    LP_DRAW
            ; ---- giua hai lan do: chi ve lai dong gio khi co khung T moi ----
LP_CLOCK:   JB      PAGE1, LP_DRAW
            MOV     A, FLAGS
            JNB     ACC.1, LP_DRAW
            JNB     OLED_READY, LP_DRAW
            JB      REFRESH, LP_DRAW
            JNB     CLOCK_NEW, LP_DRAW
            CLR     CLOCK_NEW
            LCALL   CLK_GET
            JNC     LP_DRAW
            MOV     R0, #EPOCH
            LCALL   LOADN32
            LCALL   TO_TIME
            JNC     LP_DRAW
            LCALL   CLOCK_TEXT
            MOV     A, #6
            LCALL   OLED_LINE
LP_DRAW:    JNB     REFRESH, LP_WAIT
            LCALL   SCREEN
            CLR     REFRESH
LP_WAIT:    MOV     R7, #10
            LCALL   DELAY_MS
            INC     TICK
            MOV     A, TICK
            CJNE    A, #200, LP_END
            MOV     TICK, #0
LP_END:     LJMP    LOOP

; =============================================================================
; Tre R7 mili giay bang Timer0 (925 xung x 1,085 us ~ 1,004 ms moi lan)
; =============================================================================
DELAY_MS:   CLR     TR0
            CLR     TF0
            MOV     TH0, #0FCh          ; 65536 - 925 = FC63h
            MOV     TL0, #63h
            SETB    TR0
            JNB     TF0, $
            CLR     TR0
            CLR     TF0
            DJNZ    R7, DELAY_MS
            RET

; =============================================================================
; UART va khung M
; =============================================================================
UART_RAW:   CLR     TX_DONE             ; gui A, cho ngat bao gui xong
            MOV     SBUF, A
UR_WAIT:    JNB     TX_DONE, UR_WAIT
            RET

UART_BODY:  PUSH    ACC                 ; gui A va cong vao CRC
            LCALL   CRC_UPD
            POP     ACC
            LJMP    UART_RAW

; CRC-8 (da thuc 07h): CRCV = CRC8(CRCV, A). Dung A, B.
CRC_UPD:    XRL     A, CRCV
            MOV     B, #8
CU_LOOP:    CLR     C
            RLC     A
            JNC     CU_NEXT
            XRL     A, #07h
CU_NEXT:    DJNZ    B, CU_LOOP
            MOV     CRCV, A
            RET

; Gui so 32 bit N3:N2:N1:N0 dang thap phan, khong co so 0 o dau.
UART_NUM:   MOV     R7, #0
UN_DIV:     MOV     R4, #10
            LCALL   DIVN
            ADD     A, #'0'
            PUSH    ACC
            INC     R7
            MOV     A, N0
            ORL     A, N1
            ORL     A, N2
            ORL     A, N3
            JNZ     UN_DIV
UN_OUT:     POP     ACC
            LCALL   UART_BODY
            DJNZ    R7, UN_OUT
            RET

COMMA_N32:  MOV     A, #','             ; gui ',' va so 32 bit tai @R0
            LCALL   UART_BODY
            LCALL   LOADN32
            LJMP    UART_NUM

COMMA_N16:  MOV     A, #','             ; gui ',' va so 16 bit tai @R0
            LCALL   UART_BODY
            MOV     A, @R0
            MOV     N0, A
            INC     R0
            MOV     A, @R0
            MOV     N1, A
            MOV     N2, #0
            MOV     N3, #0
            LJMP    UART_NUM

LOADN32:    MOV     A, @R0              ; N = 4 byte tai @R0
            MOV     N0, A
            INC     R0
            MOV     A, @R0
            MOV     N1, A
            INC     R0
            MOV     A, @R0
            MOV     N2, A
            INC     R0
            MOV     A, @R0
            MOV     N3, A
            RET

HEXCH:      MOV     DPTR, #HEXTAB       ; A (0-15) -> ky tu hex
            MOVC    A, @A+DPTR
            RET

; $M,<seq>,<epoch>,<temp x10>,<hum x10>,<flags>*CC
MEASURE:    MOV     A, #'$'
            LCALL   UART_RAW
            MOV     CRCV, #0
            MOV     A, #'M'
            LCALL   UART_BODY
            MOV     R0, #SEQ
            LCALL   COMMA_N32
            MOV     R0, #EPOCH
            LCALL   COMMA_N32
            MOV     R0, #TEMP16
            LCALL   COMMA_N16
            MOV     R0, #HUM16
            LCALL   COMMA_N16
            MOV     A, #','
            LCALL   UART_BODY
            MOV     N0, FLAGS
            MOV     N1, #0
            MOV     N2, #0
            MOV     N3, #0
            LCALL   UART_NUM
            MOV     A, #'*'
            LCALL   UART_RAW
            MOV     A, CRCV
            SWAP    A
            ANL     A, #0Fh
            LCALL   HEXCH
            LCALL   UART_RAW
            MOV     A, CRCV
            ANL     A, #0Fh
            LCALL   HEXCH
            LCALL   UART_RAW
            MOV     A, #0Ah
            LJMP    UART_RAW

; =============================================================================
; Phep chia: N (32 bit) = N / R4, A = phan du. R4 <= 128. Dung R2, R3.
; =============================================================================
DIVN:       MOV     R2, #32
            MOV     R3, #0
DV_LOOP:    CLR     C
            MOV     A, N0
            RLC     A
            MOV     N0, A
            MOV     A, N1
            RLC     A
            MOV     N1, A
            MOV     A, N2
            RLC     A
            MOV     N2, A
            MOV     A, N3
            RLC     A
            MOV     N3, A
            MOV     A, R3
            RLC     A
            MOV     R3, A
            CLR     C
            SUBB    A, R4
            JC      DV_SKIP
            MOV     R3, A
            INC     N0
DV_SKIP:    DJNZ    R2, DV_LOOP
            MOV     A, R3
            RET

; N = N * 10 + R6. Tra ve A = 0 neu khong tran 32 bit. Dung R1, R5, R6, B.
MUL10ADD:   MOV     R1, #N0
            MOV     R5, #4
M10_LOOP:   MOV     A, @R1
            MOV     B, #10
            MUL     AB
            ADD     A, R6
            MOV     @R1, A
            CLR     A
            ADDC    A, B
            MOV     R6, A
            INC     R1
            DJNZ    R5, M10_LOOP
            MOV     A, R6
            RET

; =============================================================================
; Phan tich khung nhan
; =============================================================================
; A la chu so '0'-'9'? C = 1 va A = gia tri; nguoc lai C = 0, A giu nguyen.
ISDIG:      CJNE    A, #'0', ID_1
ID_1:       JC      ID_NO
            CJNE    A, #'9'+1, ID_2
ID_2:       JNC     ID_NO
            CLR     C
            SUBB    A, #'0'
            SETB    C
            RET
ID_NO:      CLR     C
            RET

; A la chu so hex? C = 1 va A = 0-15.
HEXDIG:     LCALL   ISDIG
            JC      HD_RET
            ORL     A, #20h             ; 'A'-'F' -> 'a'-'f'
            CJNE    A, #'a', HD_1
HD_1:       JC      HD_NO
            CJNE    A, #'f'+1, HD_2
HD_2:       JNC     HD_NO
            CLR     C
            SUBB    A, #57h             ; 'a' - 10
            SETB    C
            RET
HD_NO:      CLR     C
HD_RET:     RET

; Doc so thap phan tai @R0 den ky tu R7. C = 1 neu hop le; R0 qua ky tu R7.
READ_U32:   CLR     A
            MOV     N0, A
            MOV     N1, A
            MOV     N2, A
            MOV     N3, A
            MOV     A, @R0
            LCALL   ISDIG
            JNC     RU_FAIL             ; phai co it nhat 1 chu so
RU_LOOP:    MOV     A, @R0
            LCALL   ISDIG
            JNC     RU_END
            INC     R0
            MOV     R6, A
            LCALL   MUL10ADD
            JNZ     RU_FAIL             ; tran 32 bit
            SJMP    RU_LOOP
RU_END:     XRL     A, R7
            JNZ     RU_FAIL
            INC     R0
            SETB    C
            RET
RU_FAIL:    CLR     C
            RET

; Kiem tra dong trong RXBUF: '$' ... '*' hai chu so hex, CRC khop. C = 1 neu dung.
FRAME_OK:   MOV     R0, #RXBUF
            CJNE    @R0, #'$', FV_FAIL
            INC     R0
            MOV     CRCV, #0
FV_LOOP:    MOV     A, @R0
            JZ      FV_FAIL
            CJNE    A, #'*', FV_CRC
            SJMP    FV_STAR
FV_CRC:     LCALL   CRC_UPD
            INC     R0
            SJMP    FV_LOOP
FV_STAR:    INC     R0
            MOV     A, @R0
            LCALL   HEXDIG
            JNC     FV_FAIL
            SWAP    A
            MOV     R6, A
            INC     R0
            MOV     A, @R0
            LCALL   HEXDIG
            JNC     FV_FAIL
            ORL     A, R6
            MOV     R6, A
            INC     R0
            MOV     A, @R0
            JNZ     FV_FAIL
            MOV     A, R6
            CJNE    A, CRCV, FV_FAIL
            SETB    C
            RET
FV_FAIL:    CLR     C
            RET

; N <= 1 ? (C = 1)
N_LE1:      MOV     A, N3
            ORL     A, N2
            ORL     A, N1
            JNZ     NL_NO
            MOV     A, N0
            CJNE    A, #2, NL_1
NL_1:       RET
NL_NO:      CLR     C
            RET

CONTROL:    JNB     RX_READY, CT_RET
            LCALL   FRAME_OK
            JNC     CT_DONE
            MOV     R0, #RXBUF+2
            CJNE    @R0, #',', CT_DONE
            DEC     R0
            MOV     A, @R0              ; loai khung
            MOV     R0, #RXBUF+3
            CJNE    A, #'T', CT_NOT_T
            MOV     R7, #'*'            ; $T,<epoch>*CC
            LCALL   READ_U32
            JNC     CT_DONE
            LCALL   CLK_SET
            SJMP    CT_DONE
CT_NOT_T:   CJNE    A, #'R', CT_NOT_R
            MOV     A, @R0              ; $R,<0..2>*CC
            CLR     C
            SUBB    A, #'0'
            JC      CT_DONE
            CJNE    A, #3, CT_R1
CT_R1:      JNC     CT_DONE
            MOV     R6, A
            INC     R0
            CJNE    @R0, #'*', CT_DONE
            MOV     RELAY_MODE, R6
            SJMP    CT_DONE
CT_NOT_R:   CJNE    A, #'S', CT_DONE
            MOV     R7, #','            ; $S,<wifi>,<cloud>,<epoch>*CC
            LCALL   READ_U32
            JNC     CT_DONE
            LCALL   N_LE1
            JNC     CT_DONE
            MOV     TMPA, N0
            LCALL   READ_U32
            JNC     CT_DONE
            LCALL   N_LE1
            JNC     CT_DONE
            MOV     TMPB, N0
            MOV     R7, #'*'
            LCALL   READ_U32
            JNC     CT_DONE
            MOV     A, TMPA
            RRC     A
            MOV     WIFI_OK, C
            MOV     A, TMPB
            RRC     A
            MOV     CLOUD_OK, C
            MOV     LAST_SEND, N0
            MOV     LAST_SEND+1, N1
            MOV     LAST_SEND+2, N2
            MOV     LAST_SEND+3, N3
            MOV     STATUS_AGE, #0
            MOV     STATUS_AGE+1, #0
CT_DONE:    MOV     RX_USED, #0
            CLR     RX_READY
CT_RET:     RET

; =============================================================================
; Dong ho phan chieu (ESP32 gui khung T moi giay; khong co pin du phong)
; =============================================================================
; Nhan N lam gio moi neu 1704067200 (2024-01-01) <= N < 4102444800 (2100-01-01).
CLK_SET:    MOV     CLK_AGE, #0
            MOV     CLK_AGE+1, #0
            CLR     CLK_VALID
            CLR     CLOCK_NEW
            CLR     C                   ; N - 65920080h
            MOV     A, N0
            SUBB    A, #80h
            MOV     A, N1
            SUBB    A, #00h
            MOV     A, N2
            SUBB    A, #92h
            MOV     A, N3
            SUBB    A, #65h
            JC      CS_BAD
            CLR     C                   ; N - F4865700h
            MOV     A, N0
            SUBB    A, #00h
            MOV     A, N1
            SUBB    A, #57h
            MOV     A, N2
            SUBB    A, #86h
            MOV     A, N3
            SUBB    A, #0F4h
            JNC     CS_BAD
            MOV     CLK_EPOCH, N0
            MOV     CLK_EPOCH+1, N1
            MOV     CLK_EPOCH+2, N2
            MOV     CLK_EPOCH+3, N3
            SETB    CLK_VALID
            SETB    CLOCK_NEW
            RET
CS_BAD:     CLR     A
            MOV     CLK_EPOCH, A
            MOV     CLK_EPOCH+1, A
            MOV     CLK_EPOCH+2, A
            MOV     CLK_EPOCH+3, A
            RET

; Sau 600 vong (~6 s) khong co khung T thi gio het hieu luc.
CLK_TICK:   CLR     C
            MOV     A, CLK_AGE
            SUBB    A, #58h
            MOV     A, CLK_AGE+1
            SUBB    A, #02h
            JNC     CK_OLD
            INC     CLK_AGE
            MOV     A, CLK_AGE
            JNZ     CK_CHK
            INC     CLK_AGE+1
CK_CHK:     CLR     C
            MOV     A, CLK_AGE
            SUBB    A, #58h
            MOV     A, CLK_AGE+1
            SUBB    A, #02h
            JC      CK_RET
CK_OLD:     CLR     CLK_VALID
CK_RET:     RET

; EPOCH = gio hien tai neu con hieu luc, nguoc lai 0. C = CLK_VALID.
CLK_GET:    JNB     CLK_VALID, CG_ZERO
            MOV     EPOCH, CLK_EPOCH
            MOV     EPOCH+1, CLK_EPOCH+1
            MOV     EPOCH+2, CLK_EPOCH+2
            MOV     EPOCH+3, CLK_EPOCH+3
            SETB    C
            RET
CG_ZERO:    CLR     A
            MOV     EPOCH, A
            MOV     EPOCH+1, A
            MOV     EPOCH+2, A
            MOV     EPOCH+3, A
            CLR     C
            RET

; =============================================================================
; Doi epoch UTC trong N sang ngay gio Viet Nam (UTC+7).
; Ket qua: YOFF (nam-2000), MONTH, DAY, HOUR, T_MIN, SEC. C = 1 neu hop le.
; =============================================================================
TT_EARLY:   CLR     C                   ; ngoai pham vi
            RET
TO_TIME:    MOV     A, N0               ; N = N + 25200 (7 gio)
            ADD     A, #70h
            MOV     N0, A
            MOV     A, N1
            ADDC    A, #62h
            MOV     N1, A
            MOV     A, N2
            ADDC    A, #0
            MOV     N2, A
            MOV     A, N3
            ADDC    A, #0
            MOV     N3, A
            JC      TT_EARLY
            CLR     C                   ; N >= 946684800 (386D4380h, nam 2000)
            MOV     A, N0
            SUBB    A, #80h
            MOV     A, N1
            SUBB    A, #43h
            MOV     A, N2
            SUBB    A, #6Dh
            MOV     A, N3
            SUBB    A, #38h
            JC      TT_EARLY
            CLR     C                   ; N < 4102444800 (F4865700h, nam 2100)
            MOV     A, N0
            SUBB    A, #00h
            MOV     A, N1
            SUBB    A, #57h
            MOV     A, N2
            SUBB    A, #86h
            MOV     A, N3
            SUBB    A, #0F4h
            JNC     TT_BAD
            MOV     R4, #60
            LCALL   DIVN
            MOV     SEC, A
            MOV     R4, #60
            LCALL   DIVN
            MOV     T_MIN, A
            MOV     R4, #24
            LCALL   DIVN
            MOV     HOUR, A
            CLR     C                   ; so ngay tu 2000-01-01: tru 10957 (2ACDh)
            MOV     A, N0
            SUBB    A, #0CDh
            MOV     N0, A
            MOV     A, N1
            SUBB    A, #2Ah
            MOV     N1, A
            MOV     YOFF, #0
TT_YEAR:    MOV     R6, #6Dh            ; 365 = 016Dh
            MOV     A, YOFF
            ANL     A, #03h
            JNZ     TT_Y1
            MOV     R6, #6Eh            ; nam nhuan: 366
TT_Y1:      CLR     C
            MOV     A, N0
            SUBB    A, R6
            MOV     R7, A
            MOV     A, N1
            SUBB    A, #01h
            JC      TT_MONTH
            MOV     N1, A
            MOV     N0, R7
            INC     YOFF
            SJMP    TT_YEAR
TT_MONTH:   MOV     MONTH, #1
TT_M1:      MOV     A, MONTH
            DEC     A
            MOV     DPTR, #MDAYS
            MOVC    A, @A+DPTR
            MOV     R6, A
            MOV     A, MONTH
            CJNE    A, #2, TT_M2
            MOV     A, YOFF
            ANL     A, #03h
            JNZ     TT_M2
            INC     R6                  ; thang 2 nam nhuan
TT_M2:      CLR     C
            MOV     A, N0
            SUBB    A, R6
            MOV     R7, A
            MOV     A, N1
            SUBB    A, #0
            JC      TT_DAY
            MOV     N1, A
            MOV     N0, R7
            INC     MONTH
            SJMP    TT_M1
TT_DAY:     MOV     A, N0
            INC     A
            MOV     DAY, A
            SETB    C
            RET
TT_BAD:     CLR     C
            RET

; Ghi A (0-99) thanh 2 chu so tai @R1, R1 tang 2.
PUT2:       MOV     B, #10
            DIV     AB
            ADD     A, #'0'
            MOV     @R1, A
            INC     R1
            MOV     A, B
            ADD     A, #'0'
            MOV     @R1, A
            INC     R1
            RET

; Ghi A (0-255) thanh 3 chu so tai @R1.
PUT3:       MOV     B, #100
            DIV     AB
            ADD     A, #'0'
            MOV     @R1, A
            INC     R1
            MOV     A, B
            LJMP    PUT2

; LINE = "YYYY-MM-DD HH:MM:SS"
CLOCK_TEXT: MOV     R1, #LINE
            MOV     @R1, #'2'
            INC     R1
            MOV     @R1, #'0'
            INC     R1
            MOV     A, YOFF
            LCALL   PUT2
            MOV     @R1, #'-'
            INC     R1
            MOV     A, MONTH
            LCALL   PUT2
            MOV     @R1, #'-'
            INC     R1
            MOV     A, DAY
            LCALL   PUT2
            MOV     @R1, #' '
            INC     R1
; Ghi "HH:MM:SS" va ky tu ket thuc tai @R1.
HMS_TEXT:   MOV     A, HOUR
            LCALL   PUT2
            MOV     @R1, #':'
            INC     R1
            MOV     A, T_MIN
            LCALL   PUT2
            MOV     @R1, #':'
            INC     R1
            MOV     A, SEC
            LCALL   PUT2
            MOV     @R1, #0
            RET

; =============================================================================
; DHT11. C = 1 neu doc dung; DHTB = 5 byte, TEMP16, HUM16 = gia tri x10.
; =============================================================================
DHT_READ:   CLR     DHT                 ; keo xuong 18 ms de danh thuc cam bien
            MOV     R7, #18
            LCALL   DELAY_MS
            CLR     ES                  ; tat ngat UART trong luc do xung
            MOV     RX_USED, #0
            CLR     RX_READY
            LCALL   DHT_CAP
            CLR     RI
            SETB    ES
            JNC     DR_FAIL
            MOV     A, DHTB             ; tong kiem tra
            ADD     A, DHTB+1
            ADD     A, DHTB+2
            ADD     A, DHTB+3
            CJNE    A, DHTB+4, DR_FAIL
            MOV     A, DHTB             ; do am <= 100
            CJNE    A, #101, DR_1
DR_1:       JNC     DR_FAIL
            MOV     A, DHTB+2           ; nhiet do <= 50
            CJNE    A, #51, DR_2
DR_2:       JNC     DR_FAIL
            MOV     A, DHTB+1           ; phan thap phan <= 9
            CJNE    A, #10, DR_3
DR_3:       JNC     DR_FAIL
            MOV     A, DHTB+3
            CJNE    A, #10, DR_4
DR_4:       JNC     DR_FAIL
            MOV     A, DHTB             ; HUM16 = b0 * 10 + b1
            MOV     B, #10
            MUL     AB
            ADD     A, DHTB+1
            MOV     HUM16, A
            MOV     A, B
            ADDC    A, #0
            MOV     HUM16+1, A
            MOV     A, DHTB+2           ; TEMP16 = b2 * 10 + b3
            MOV     B, #10
            MUL     AB
            ADD     A, DHTB+3
            MOV     TEMP16, A
            MOV     A, B
            ADDC    A, #0
            MOV     TEMP16+1, A
            SETB    C
            RET
DR_FAIL:    CLR     C
            RET

; Bat 40 bit. Timer0 dem 0,921 6 MHz: muc cao > 40 xung (~43 us) la bit 1
; (DHT11: 26-28 us = 0, 70 us = 1). Moi canh cho toi da 110 xung (~119 us).
DHT_CAP:    MOV     R0, #DHTB
            MOV     R5, #5
            CLR     TR0
            MOV     TH0, #0
            MOV     TL0, #0
            SETB    TR0
            SETB    DHT                 ; tha duong du lieu
DC_W1:      JNB     DHT, DC_A           ; cho DHT11 keo xuong (phan hoi)
            LCALL   DC_TOUT
            JNC     DC_W1
            SJMP    DC_FAIL
DC_A:       MOV     TH0, #0
            MOV     TL0, #0
DC_W2:      JB      DHT, DC_B           ; 80 us muc thap
            LCALL   DC_TOUT
            JNC     DC_W2
            SJMP    DC_FAIL
DC_B:       MOV     TH0, #0
            MOV     TL0, #0
DC_W3:      JNB     DHT, DC_BYTE        ; 80 us muc cao
            LCALL   DC_TOUT
            JNC     DC_W3
            SJMP    DC_FAIL
DC_BYTE:    MOV     R6, #8
            MOV     R7, #0
DC_BIT:     MOV     TH0, #0
            MOV     TL0, #0
DC_W4:      JB      DHT, DC_HIGH        ; 50 us muc thap dau moi bit
            LCALL   DC_TOUT
            JNC     DC_W4
            SJMP    DC_FAIL
DC_HIGH:    MOV     TH0, #0
            MOV     TL0, #0
DC_W5:      JNB     DHT, DC_END         ; do do dai muc cao
            LCALL   DC_TOUT
            JNC     DC_W5
            SJMP    DC_FAIL
DC_END:     MOV     A, TL0
            CLR     C
            SUBB    A, #40
            CPL     C                   ; C = 1 neu muc cao >= 40 xung
            MOV     A, R7
            RLC     A
            MOV     R7, A
            DJNZ    R6, DC_BIT
            MOV     @R0, A
            INC     R0
            DJNZ    R5, DC_BYTE
            CLR     TR0
            SETB    C
            RET
DC_TOUT:    MOV     A, TH0              ; C = 1 neu da qua 110 xung
            JNZ     DC_T1
            MOV     A, TL0
            CLR     C
            SUBB    A, #110
            CPL     C
            RET
DC_T1:      SETB    C
            RET
DC_FAIL:    CLR     TR0
            CLR     C
            RET

; =============================================================================
; I2C bang phan mem. Cong P0 cuc mang ho: ghi 1 = tha, ghi 0 = keo xuong.
; Moi lenh 8051 o 11,0592 MHz mat >= 1,085 us nen SCL da cham hon I2C 100 kHz;
; them 4 NOP (~4,3 us) sau khi doi SDA va khi SCL o muc cao de tin hieu qua
; TXS0108E (HW-221) on dinh (bai hoc tu ban v0.4.2/v0.4.4).
; =============================================================================
; Tha SCL va cho no len cao (toi da 255 lan thu). C = 1 neu thanh cong. Dung B.
SCL_REL:    SETB    SCL
            MOV     B, #255
SR_LOOP:    JB      SCL, SR_OK
            DJNZ    B, SR_LOOP
            CLR     C
            RET
SR_OK:      SETB    C
            RET

I2C_START:  SETB    SDA
            LCALL   SCL_REL
            JNC     IS_RET
            NOP
            NOP
            NOP
            NOP
            JNB     SDA, IS_FAIL        ; bus dang bi giu
            CLR     SDA
            NOP
            NOP
            NOP
            NOP
            CLR     SCL
            SETB    C
            RET
IS_FAIL:    CLR     C
IS_RET:     RET

I2C_STOP:   CLR     SDA
            LCALL   SCL_REL
            NOP
            NOP
            NOP
            NOP
            SETB    SDA
            NOP
            NOP
            NOP
            NOP
            RET

; Ghi byte A. C = 1 neu thiet bi tra ACK. Dung A, B, R2.
I2C_WRITE:  MOV     R2, #8
IW_BIT:     RLC     A
            MOV     SDA, C
            NOP
            NOP
            NOP
            NOP
            LCALL   SCL_REL
            JNC     IW_FAIL
            NOP
            NOP
            NOP
            NOP
            CLR     SCL
            DJNZ    R2, IW_BIT
            SETB    SDA                 ; tha SDA de doc ACK
            NOP
            NOP
            NOP
            NOP
            LCALL   SCL_REL
            JNC     IW_FAIL
            NOP
            NOP
            NOP
            NOP
            MOV     C, SDA
            CPL     C                   ; ACK = SDA muc thap
            CLR     SCL
            RET
IW_FAIL:    CLR     C
            RET

; =============================================================================
; OLED SSD1315 128x64, che do dia chi trang. Phong 5x7 trong bo nho chuong trinh.
; =============================================================================
; Gui lenh A. C = 1 neu thanh cong. Dung A, B, R2.
OLED_CMD:   MOV     CMDB, A
            LCALL   I2C_START
            JNC     OC_END
            MOV     A, #OLED_ADDR
            LCALL   I2C_WRITE
            JNC     OC_END
            CLR     A                   ; byte dieu khien: lenh
            LCALL   I2C_WRITE
            JNC     OC_END
            MOV     A, CMDB
            LCALL   I2C_WRITE
OC_END:     MOV     OKB, C
            LCALL   I2C_STOP
            MOV     C, OKB
            RET

; Gui R3 lenh tu bang DPTR; dung o lenh dau tien bi loi. C = 1 neu gui du.
SEND_CMDS:  CLR     A
            MOVC    A, @A+DPTR
            INC     DPTR
            LCALL   OLED_CMD
            JNC     SC_RET
            DJNZ    R3, SEND_CMDS
            SETB    C
SC_RET:     RET

OLED_INIT:  CLR     OLED_READY
            MOV     DPTR, #INIT_TAB
            MOV     R3, #25
            LCALL   SEND_CMDS
            JNC     OI_RET
            SETB    OLED_READY
            SETB    FULL_REDRAW
OI_RET:     RET

; Tra ve trong A cot R4 (0-4) cua ky tu R5. Giu nguyen R0, R3, R4, R5.
GLYPH:      MOV     A, R5
            CJNE    A, #'0', GL_1
GL_1:       JC      GL_SYM
            CJNE    A, #'9'+1, GL_2
GL_2:       JNC     GL_ALPHA
            CLR     C
            SUBB    A, #'0'             ; chu so: chi so 0-9
            SJMP    GL_TAB
GL_ALPHA:   CJNE    A, #'A', GL_3
GL_3:       JC      GL_SYM
            CJNE    A, #'Z'+1, GL_4
GL_4:       JNC     GL_SYM
            CLR     C
            SUBB    A, #'A'-10          ; chu cai: chi so 10-35
GL_TAB:     MOV     B, #5
            MUL     AB
            ADD     A, R4
            MOV     DPTR, #FONT
            MOVC    A, @A+DPTR
            RET
GL_SYM:     CJNE    A, #':', GL_5
            MOV     A, R4
            CJNE    A, #2, GL_ZERO
            MOV     A, #36h
            RET
GL_5:       CJNE    A, #'.', GL_6
            MOV     A, R4
            CJNE    A, #2, GL_ZERO
            MOV     A, #60h
            RET
GL_6:       CJNE    A, #'-', GL_7
            MOV     A, #08h
            RET
GL_7:       CJNE    A, #'/', GL_8
            MOV     A, R4
            MOV     DPTR, #SLASH
            MOVC    A, @A+DPTR
            RET
GL_8:       CJNE    A, #'%', GL_ZERO
            MOV     A, R4
            MOV     DPTR, #PERCENT
            MOVC    A, @A+DPTR
            RET
GL_ZERO:    CLR     A
            RET

; Ve chuoi trong LINE len dong (trang) A: 21 ky tu x 6 cot, het chuoi thi ve khoang trang.
OLED_LINE:  ADD     A, #0B0h            ; chon trang
            LCALL   OLED_CMD
            JNC     OL_RET
            CLR     A                   ; cot thap = 0
            LCALL   OLED_CMD
            JNC     OL_RET
            MOV     A, #10h             ; cot cao = 0
            LCALL   OLED_CMD
            JNC     OL_RET
            LCALL   I2C_START
            JNC     OL_END
            MOV     A, #OLED_ADDR
            LCALL   I2C_WRITE
            JNC     OL_END
            MOV     A, #40h             ; byte dieu khien: du lieu
            LCALL   I2C_WRITE
            JNC     OL_END
            MOV     R0, #LINE
            MOV     R3, #21
OL_CHAR:    MOV     A, @R0
            JZ      OL_SPACE
            INC     R0
            SJMP    OL_SET
OL_SPACE:   MOV     A, #' '
OL_SET:     MOV     R5, A
            MOV     R4, #0
OL_COL:     LCALL   GLYPH
            LCALL   I2C_WRITE
            JNC     OL_END
            INC     R4
            CJNE    R4, #5, OL_COL
            CLR     A                   ; cot trong giua hai ky tu
            LCALL   I2C_WRITE
            JNC     OL_END
            DJNZ    R3, OL_CHAR
            CLR     A                   ; 2 cot cuoi (126, 127)
            LCALL   I2C_WRITE
            CLR     A
            LCALL   I2C_WRITE
OL_END:     LCALL   I2C_STOP
OL_RET:     RET

; Chep chuoi trong bo nho chuong trinh (DPTR) vao LINE, ke ca ky tu 0.
COPY_STR:   MOV     R0, #LINE
CS_LOOP:    CLR     A
            MOVC    A, @A+DPTR
            MOV     @R0, A
            INC     DPTR
            INC     R0
            JNZ     CS_LOOP
            RET

; Ve chuoi hang (DPTR) len dong A.
SHOW_STR:   MOV     ROWV, A
            LCALL   COPY_STR
            MOV     A, ROWV
            LJMP    OLED_LINE

; Ve lai man hinh theo trang hien tai.
SCREEN:     JB      OLED_READY, SN_OK
            LCALL   OLED_INIT           ; ESP32 co the bat TXS0108E sau AT89S52
            JB      OLED_READY, SN_OK
            RET
SN_OK:      JNB     FULL_REDRAW, SN_PAGE
            MOV     DPTR, #REINIT_TAB   ; gui lai lenh dia chi, khong tat man hinh
            MOV     R3, #7
            LCALL   SEND_CMDS
            MOV     DPTR, #S_TITLE0
            JNB     PAGE1, SN_T
            MOV     DPTR, #S_TITLE1
SN_T:       MOV     A, #0
            LCALL   SHOW_STR
            MOV     DPTR, #S_EMPTY
            MOV     A, #1
            LCALL   SHOW_STR
            MOV     DPTR, #S_EMPTY
            MOV     A, #3
            LCALL   SHOW_STR
            MOV     DPTR, #S_FOOT
            MOV     A, #7
            LCALL   SHOW_STR
            JNB     PAGE1, SN_FR
            MOV     DPTR, #S_EMPTY
            MOV     A, #5
            LCALL   SHOW_STR
SN_FR:      CLR     FULL_REDRAW
SN_PAGE:    JNB     PAGE1, SN_P0
            LJMP    SN_P1
            ; ---------------- trang 0: moi truong ----------------
SN_P0:      MOV     A, FLAGS
            JNB     ACC.0, SN_ERR
            MOV     DPTR, #S_TEMP       ; "TEMP: 00.0 C"
            LCALL   COPY_STR
            MOV     R1, #LINE+6
            MOV     A, DHTB+2
            LCALL   PUT2
            INC     R1                  ; bo qua dau '.'
            MOV     A, DHTB+3
            ADD     A, #'0'
            MOV     @R1, A
            MOV     A, #2
            LCALL   OLED_LINE
            MOV     DPTR, #S_HUM        ; "HUM:  000.0 %"
            LCALL   COPY_STR
            MOV     R1, #LINE+6
            MOV     A, DHTB
            LCALL   PUT3
            INC     R1
            MOV     A, DHTB+1
            ADD     A, #'0'
            MOV     @R1, A
            MOV     A, #4
            LCALL   OLED_LINE
            SJMP    SN_RELAY
SN_ERR:     MOV     DPTR, #S_SERR
            MOV     A, #2
            LCALL   SHOW_STR
            MOV     DPTR, #S_CHECK
            MOV     A, #4
            LCALL   SHOW_STR
SN_RELAY:   MOV     A, RELAY_MODE
            JB      RELAY_ON, SN_RON
            MOV     DPTR, #S_ROFF
            JZ      SN_RSHOW
            MOV     DPTR, #S_ROFFW
            SJMP    SN_RSHOW
SN_RON:     MOV     DPTR, #S_RON
            JZ      SN_RSHOW
            MOV     DPTR, #S_RONW
SN_RSHOW:   MOV     A, #5
            LCALL   SHOW_STR
            MOV     A, FLAGS
            JNB     ACC.1, SN_NOTIME
            MOV     R0, #EPOCH
            LCALL   LOADN32
            LCALL   TO_TIME
            JNC     SN_NOTIME
            LCALL   CLOCK_TEXT
            MOV     A, #6
            LJMP    OLED_LINE
SN_NOTIME:  MOV     DPTR, #S_NOTIME
            MOV     A, #6
            LJMP    SHOW_STR
            ; ---------------- trang 1: mang ----------------
SN_P1:      MOV     DPTR, #S_WOFF
            JNB     WIFI_OK, SN_W
            MOV     DPTR, #S_WON
SN_W:       MOV     A, #2
            LCALL   SHOW_STR
            MOV     DPTR, #S_COFF
            JNB     CLOUD_OK, SN_C
            MOV     DPTR, #S_CON
SN_C:       MOV     A, #4
            LCALL   SHOW_STR
            MOV     A, LAST_SEND
            ORL     A, LAST_SEND+1
            ORL     A, LAST_SEND+2
            ORL     A, LAST_SEND+3
            JZ      SN_NOSEND
            MOV     R0, #LAST_SEND
            LCALL   LOADN32
            LCALL   TO_TIME
            JNC     SN_NOSEND
            MOV     DPTR, #S_LAST       ; "LAST SEND: HH:MM:SS"
            LCALL   COPY_STR
            MOV     R1, #LINE+11
            LCALL   HMS_TEXT
            MOV     A, #6
            LJMP    OLED_LINE
SN_NOSEND:  MOV     DPTR, #S_NOSEND
            MOV     A, #6
            LJMP    SHOW_STR

; =============================================================================
; Bang hang trong bo nho chuong trinh
; =============================================================================
HEXTAB:     DB      '0123456789ABCDEF'
MDAYS:      DB      31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31
INIT_TAB:   DB      0AEh, 0D5h, 80h, 0A8h, 3Fh, 0D3h, 00h, 40h, 8Dh, 14h
            DB      20h, 02h, 0A1h, 0C8h, 0DAh, 12h, 81h, 7Fh, 0D9h, 0F1h
            DB      0DBh, 40h, 0A4h, 0A6h, 0AFh
REINIT_TAB: DB      40h, 0D3h, 00h, 20h, 02h, 0A1h, 0C8h
SLASH:      DB      40h, 20h, 10h, 08h, 04h
PERCENT:    DB      63h, 13h, 08h, 64h, 63h
FONT:       DB      3Eh, 51h, 49h, 45h, 3Eh     ; 0
            DB      00h, 42h, 7Fh, 40h, 00h     ; 1
            DB      42h, 61h, 51h, 49h, 46h     ; 2
            DB      21h, 41h, 45h, 4Bh, 31h     ; 3
            DB      18h, 14h, 12h, 7Fh, 10h     ; 4
            DB      27h, 45h, 45h, 45h, 39h     ; 5
            DB      3Ch, 4Ah, 49h, 49h, 30h     ; 6
            DB      01h, 71h, 09h, 05h, 03h     ; 7
            DB      36h, 49h, 49h, 49h, 36h     ; 8
            DB      06h, 49h, 49h, 29h, 1Eh     ; 9
            DB      7Eh, 11h, 11h, 11h, 7Eh     ; A
            DB      7Fh, 49h, 49h, 49h, 36h     ; B
            DB      3Eh, 41h, 41h, 41h, 22h     ; C
            DB      7Fh, 41h, 41h, 22h, 1Ch     ; D
            DB      7Fh, 49h, 49h, 49h, 41h     ; E
            DB      7Fh, 09h, 09h, 09h, 01h     ; F
            DB      3Eh, 41h, 49h, 49h, 7Ah     ; G
            DB      7Fh, 08h, 08h, 08h, 7Fh     ; H
            DB      00h, 41h, 7Fh, 41h, 00h     ; I
            DB      20h, 40h, 41h, 3Fh, 01h     ; J
            DB      7Fh, 08h, 14h, 22h, 41h     ; K
            DB      7Fh, 40h, 40h, 40h, 40h     ; L
            DB      7Fh, 02h, 0Ch, 02h, 7Fh     ; M
            DB      7Fh, 04h, 08h, 10h, 7Fh     ; N
            DB      3Eh, 41h, 41h, 41h, 3Eh     ; O
            DB      7Fh, 09h, 09h, 09h, 06h     ; P
            DB      3Eh, 41h, 51h, 21h, 5Eh     ; Q
            DB      7Fh, 09h, 19h, 29h, 46h     ; R
            DB      46h, 49h, 49h, 49h, 31h     ; S
            DB      01h, 01h, 7Fh, 01h, 01h     ; T
            DB      3Fh, 40h, 40h, 40h, 3Fh     ; U
            DB      1Fh, 20h, 40h, 20h, 1Fh     ; V
            DB      3Fh, 40h, 38h, 40h, 3Fh     ; W
            DB      63h, 14h, 08h, 14h, 63h     ; X
            DB      07h, 08h, 70h, 08h, 07h     ; Y
            DB      61h, 51h, 49h, 45h, 43h     ; Z
S_TITLE0:   DB      'ENVIRONMENT MONITOR', 0
S_TITLE1:   DB      'NETWORK STATUS', 0
S_EMPTY:    DB      0
S_FOOT:     DB      'BTN: CHANGE PAGE', 0
S_TEMP:     DB      'TEMP: 00.0 C', 0
S_HUM:      DB      'HUM:  000.0 %', 0
S_SERR:     DB      'SENSOR ERROR', 0
S_CHECK:    DB      'CHECK DHT11', 0
S_RON:      DB      'RELAY: ON', 0
S_RONW:     DB      'RELAY: ON WEB', 0
S_ROFF:     DB      'RELAY: OFF', 0
S_ROFFW:    DB      'RELAY: OFF WEB', 0
S_NOTIME:   DB      'TIME NOT SYNCED', 0
S_WON:      DB      'WIFI: CONNECTED', 0
S_WOFF:     DB      'WIFI: OFFLINE', 0
S_CON:      DB      'CLOUD: HTTP OK', 0
S_COFF:     DB      'CLOUD: WAIT / ERROR', 0
S_LAST:     DB      'LAST SEND: ', 0
S_NOSEND:   DB      'LAST SEND: NONE', 0

            END
