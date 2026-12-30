; ------------------------------------------------------------------ after the land is painted: palms into the picture, a list of sprites for the frame interrupt
macro smul(val,ab,sg,out)                 ; out = val * sg:ab, 8 x 8 signed. in and out 16-bit A
 sep #$20
 lda.b <val>
 bpl ?p
 eor.b #$ff
 inc a
?p:
 xba
 lda.b <ab>
 rep #$20
 sta.w $4202
 sep #$20
 lda.b <val>
 eor.b <sg>
 rep #$20
 bmi ?n
 lda.w $4216
 bra ?d
?n:
 lda.w #0
 sec
 sbc.w $4216
?d:
 sta.b <out>
endmacro

Proj:                          ; dx dy in cells (or quarter cells with pshift 2) -> zi depth, px dots from the middle. carry = out of sight
 %smul(!dx,!sna,!sns,!fwd)
 %smul(!dy,!csa,!css,!pt0)
 lda.b !fwd
 sec
 sbc.b !pt0
 sta.b !fwd
 db $10,$03 : jmp .outn
 %smul(!dx,!csa,!css,!lat)
 %smul(!dy,!sna,!sns,!pt0)
 lda.b !lat
 clc
 adc.b !pt0
 sta.b !lat
 lda.b !pshift
 beq +
 lsr.b !fwd
 lsr.b !fwd
 lda.b !lat
 cmp.w #$8000
 ror a
 cmp.w #$8000
 ror a
 sta.b !lat
+
 lda.b !fwd
 cmp.w #254*8
 bcc .outn
 lsr a
 lsr a
 lsr a
 lsr a
 lsr a
 sta.b !zi
 asl a
 tax
 lda.b !lat
 bpl +
 eor.w #$ffff
 inc a
+
 sta.b !pt0
 cmp.b !fwd
 bcs .outn
 lda.w InvR,x
 sta.b !pt1
 sep #$20                      ; hi x hi: the high half already holds the reciprocal's
 lda.b !pt0+1
 rep #$20
 sta.w $4202
 sep #$20
 lda.b !pt1
 xba
 lda.b !pt0+1
 rep #$20
 ldx.w $4216
 sta.w $4202                   ; hi x lo
 stx.b !px
 sep #$20
 lda.b !pt1+1
 xba
 lda.b !pt0
 rep #$20
 ldx.w $4216
 sta.w $4202                   ; lo x hi
 stx.b !pt0
 nop
 nop
 lda.b !pt0
 clc
 adc.w $4216
 xba
 and.w #$00ff
 clc
 adc.b !px
 cmp.w #172
 bcs .outn
 tax
 lda.w AtanPx,x
 and.w #$00ff
 bit.b !lat
 bpl +
 eor.w #$ffff
 inc a
+
 sta.b !px
 clc
 rts
.outn:
 sec
 rts
ProjH:                         ; hh = height -> vv lines below the horizon
 lda.b !zi
 asl a
 tax
 lda.w InvV,x
 sta.b !pt1
 lda.b !qch
 sec
 sbc.b !hh
 sta.b !pt0
 bpl +
 eor.w #$ffff
 inc a
+
 sep #$20
 xba
 lda.b !pt1
 rep #$20
 sta.w $4202
 sep #$20
 xba                           ; |d| still in the high half
 lda.b !pt0+1
 bpl +
 lda.b !pt0
 eor.b #$ff
 inc a
 bra ++
+
 lda.b !pt0
++
 xba
 lda.b !pt1+1
 rep #$20
 ldx.w $4216
 sta.w $4202
 txa
 xba
 and.w #$00ff
 clc
 adc.w $4216
 bit.b !pt0
 bpl +
 eor.w #$ffff
 inc a
+
 sta.b !vv
 rts
Free:                          ; rows still open above the land nearer than zi, in the column at px -> A (0..80)
 lda.b !zi
 lsr a
 lsr a
 tax
 lda.w SliceOf,x
 and.w #$00ff
 bne +
 lda.w #80
 rts
+
 dec a
 sta.b !pj
 lda.b !px
 cmp.w #$8000
 ror a
 clc
 adc.w #64
 sta.b !pt0
 asl a
 adc.b !pt0
 asl a
 asl a
 adc.b !pj
 asl a
 eor.w #$ffff
 sec
 adc.w #!CLIPTOP-1
 tax
 lda.w $0000,x
 sec
 sbc.b $f2
 clc
 adc.w #!R
 rts

PaintThings:
 rep #$30
 lda.b !qya                    ; the camera's sine and cosine
 tax
 sep #$20
 lda.w Sin8,x
 sta.b !sns
 bpl +
 eor.b #$ff
 inc a
+
 sta.b !sna
 lda.w Sin8+192,x
 sta.b !css
 bpl +
 eor.b #$ff
 inc a
+
 sta.b !csa
 rep #$20
 stz.b !pshift
 lda.w #!DLB0
 ldx.b !wbuf-1
 cpx.w #$0100
 bcc +
 lda.w #!DLB1
+
 sta.b !dl
 sta.b !dle
 lda.b !mode
 and.w #$00ff
 beq .nolist                   ; the title shows the island alone
 jsr ListStones
 jsr ListCrabs
 jsr ListSeeds
.nolist:
 ldx.b !dle
 lda.w #$ffff
 sta.w $0000,x
 jmp Palms

macro bias(val,at,pos)             ; val x pw / 256 + 128, a byte. and half of it off the place
 lda.b <val>
 bpl ?a
 eor.w #$ffff
 inc a
?a:
 cmp.w #255
 bcc ?b
 lda.w #255
?b:
 sep #$20
 xba
 lda.b !pw
 rep #$20
 sta.w $4202
 nop
 nop
 lda.b <val>
 asl a
 lda.w $4216
 xba
 and.w #$00ff
 bcc ?c
 eor.w #$ffff
 inc a
?c:
 clc
 adc.w #128
 sep #$20
 sta.w <at>,x
 rep #$20
 and.w #$00ff
 lsr a
 eor.w #$ffff
 sec
 adc.w <pos>,x
 sta.w <pos>,x
endmacro
Put:                           ; one sprite for the list. A = tile and colours, Y = size (0 8 dots, 1 16, 2 32), pt1 = turning step
 ldx.b !dle                    ; how it moves when the camera does is worked out here, once, so the frame interrupt needs three products and no more
 sta.w $0000,x
 lda.b !pt1
 asl a
 sta.w $0006,x
 tya
 sta.w $000e,x
 asl a
 tay
 lda.b !px
 clc
 adc.w PutX,y
 sta.w $0002,x
 lda.b !vv
 clc
 adc.w PutY,y
 sta.w $0004,x
 ldy.b !zi
 sep #$20
 lda.w InvL,y
 sta.w $000d,x
 stz.w $000c,x
 stz.w $0008,x
 stz.w $000a,x
 lda.w InvA,y
 sta.b !pw
 rep #$20
 %bias(!px,$0009,$0002)
 %bias(!vv,$000b,$0004)
 lda.w $000c,x                 ; + side / 2
 xba
 lsr a
 clc
 adc.w $0002,x
 sta.w $0002,x
 txa
 clc
 adc.w #16
 sta.b !dle
 rts
PutX:
 dw 128+64-4,128+64-8,128+64-16
PutY:
 dw 33+!HORL+64-7,33+!HORL+64-15,33+!HORL+64-31
Full:                          ; carry = the list is full
 lda.b !dle
 sec
 sbc.b !dl
 cmp.w #!DLMAX*16
 rts
Seen:                          ; is the middle of a thing (A dots tall) above the land in front of it? carry = no
 lsr a
 sta.b !pt1
 lda.b !vv
 sec
 sbc.b !pt1
 cmp.w #$8000
 ror a
 clc
 adc.w #!HORL/2
 bmi .y
 sta.b !pt1
 jsr Free
 cmp.b !pt1
 beq .n
 bcc .n
.y:
 clc
 rts
.n:
 sec
 rts

ListSeeds:
 ldy.w #!N_SEED-1
.l:
 jsr Full
 db $90,$03 : jmp .end
 sep #$20
 lda.w SeedX,y
 sec
 sbc.b !qcx
 sta.b !dx
 clc
 adc.b #52
 cmp.b #104
 db $90,$03 : jmp .no
 lda.w SeedY,y
 sec
 sbc.b !qcy+1
 sta.b !dy
 clc
 adc.b #52
 cmp.b #104
 bcs .no
 rep #$20
 phy
 tya
 lsr a
 lsr a
 lsr a
 tax
 tya
 and.w #7
 tay
 lda.w !SEEDB,x
 and.w BitT,y
 and.w #$00ff
 bne .drop
 jsr Proj
 bcs .drop
 lda $01,s
 tay
 lda.w SeedZ,y
 and.w #$00ff
 sta.b !hh
 jsr ProjH
 lda.w #12
 jsr Seen
 bcs .drop
 lda.b !zi
 cmp.w #225
 bcs +
 lda.w #2
 sta.b !pt1
 ldy.w #1
 lda.w #$1400|(!T_SEED16)
 bra .put
+
 cmp.w #290
 bcs +
 lda.w #2
 sta.b !pt1
 ldy.w #1
 lda.w #$1400|(!T_SEED12)
 bra .put
+
 ldx.w #1
 stx.b !pt1
 ldy.w #0
 cmp.w #400
 lda.w #$1400|(!T_SEED8)
 bcc .put
 lda.w #$1400|(!T_SEED6)
.put:
 jsr Put
.drop:
 ply
.no:
 rep #$20
 dey
 db $30,$03 : jmp .l
.end:
 rts
BitT:
 db 1,2,4,8,16,32,64,128,0

ListStones:
 ldy.w #!N_STONE-1
.l:
 lda.b !stoneb
 and.w BitT,y
 and.w #$00ff
 bne .next
 jsr StoneOpen
 bcs .next
 sep #$20
 lda.w StoneX,y
 sec
 sbc.b !qcx
 sta.b !dx
 bvs .next
 lda.w StoneY,y
 sec
 sbc.b !qcy+1
 sta.b !dy
 bvs .next
 rep #$20
 phy
 jsr Proj
 bcs .drop
 lda $01,s
 tay
 lda.w StoneZ,y
 and.w #$00ff
 sta.b !hh
 jsr ProjH
 lda.w #24
 jsr Seen
 bcs .drop
 stz.b !pt1
 lda.b !zi
 cmp.w #240
 bcs +
 ldy.w #2
 lda.b !frame                  ; it turns
 and.w #$0010
 beq ++
 lda.w #$1400|(!T_STONEB)
 bra .put
++
 lda.w #$1400|(!T_STONE32)
 bra .put
+
 cmp.w #330
 bcs +
 ldy.w #2
 lda.w #$1400|(!T_STONE24)
 bra .put
+
 cmp.w #620
 bcs +
 ldy.w #1
 lda.w #$1400|(!T_STONE16)
 bra .put
+
 ldy.w #0
 lda.w #$1400|(!T_STONE8)
.put:
 jsr Put
.drop:
 ply
.next:
 rep #$20
 dey
 db $30,$03 : jmp .l
 rts
StoneOpen:                     ; two stones have to be earned: one by moonlight, one from the crabs. carry = hidden
 cpy.w #3
 bne +
 lda.b !tod+1
 and.w #$00ff
 sec
 sbc.w #48
 cmp.w #164
 bcc .no
 bra .yes
+
 cpy.w #7
 bne .yes
 lda.w !CKILL
 and.w #$003f
 cmp.w #$003f
 bne .no
.yes:
 clc
 rts
.no:
 sec
 rts

ListCrabs:
 lda.w #2
 sta.b !pshift
 ldy.w #(!N_CRAB-1)*2
.l:
 tyx
 lda.w !CS,x
 and.w #$00ff
 db $d0,$03 : jmp .next
 lda.b !qcx
 xba
 sta.b !pt0
 lda.w !CX,y
 sec
 sbc.b !pt0
 clc
 adc.w #$1f00
 cmp.w #$3e00
 db $90,$03 : jmp .next
 sbc.w #$1eff
 asl a
 asl a
 xba
 sep #$20
 sta.b !dx
 rep #$20
 lda.w !CY,y
 sec
 sbc.b !qcy
 clc
 adc.w #$1f00
 cmp.w #$3e00
 bcs .next
 sbc.w #$1eff
 asl a
 asl a
 xba
 sep #$20
 sta.b !dy
 rep #$20
 phy
 jsr Proj
 bcs .drop
 lda $01,s
 tay
 lda.w !CY,y                   ; stands on the ground
 and.w #$ff00
 sta.b !pt0
 lda.w !CX,y
 xba
 and.w #$00ff
 ora.b !pt0
 tax
 lda.l !B_H<<16,x
 and.w #$00ff
 sta.b !hh
 jsr ProjH
 lda.w #20
 jsr Seen
 bcs .drop
 stz.b !pt1
 lda $01,s                     ; two steps of a walk
 asl a
 asl a
 adc.b !frame
 and.w #8
 lsr a
 sta.b !pw
 lda.b !zi
 cmp.w #225
 bcs +
 ldy.w #2
 lda.w #$1200|(!T_CRAB32)
 clc
 adc.b !pw
 bra .put
+
 cmp.w #300
 bcs +
 ldy.w #2
 lda.w #$1200|(!T_CRAB24)
 clc
 adc.b !pw
 bra .put
+
 lsr.b !pw
 ldy.w #1
 lda.w #$1200|(!T_CRAB16)
 clc
 adc.b !pw
.put:
 jsr Put
.drop:
 ply
.next:
 dey
 dey
 db $30,$03 : jmp .l
 stz.b !pshift
 rts

; ---- palms are part of the picture: every dot column knows how high the land in front of it stands
Palms:
if defined("NOPALM")
 rts
endif
 stz.b !pn
 ldy.w #!N_PALM-1
.l:
 sep #$20
 lda.w PalmX,y
 sec
 sbc.b !qcx
 sta.b !dx
 db $50,$03 : jmp .no
 lda.w PalmY,y
 sec
 sbc.b !qcy+1
 sta.b !dy
 bvs .no
 rep #$20
 phy
 jsr Proj
 bcs .drop
 lda.b !zi
 cmp.w #108
 bcc .drop
 lsr a
 lsr a
 tax
 lda.w PalmOf,x
 and.w #$00ff
 cmp.w #$00ff
 beq .drop
 sta.b !pw
 lda $01,s
 tay
 lda.w PalmZ,y
 and.w #$00ff
 sta.b !hh
 jsr ProjH
 ldx.b !pn                     ; far ones first
 cpx.w #14*8
 bcs .drop
-
 cpx.w #0
 beq +
 lda.w !PLS-8,x
 cmp.b !zi
 bcs +
 sta.w !PLS,x
 lda.w !PLS-6,x
 sta.w !PLS+2,x
 lda.w !PLS-4,x
 sta.w !PLS+4,x
 lda.w !PLS-2,x
 sta.w !PLS+6,x
 txa
 sec
 sbc.w #8
 tax
 bra -
+
 lda.b !zi
 sta.w !PLS,x
 lda.b !px
 sta.w !PLS+2,x
 lda.b !vv
 sta.w !PLS+4,x
 lda.b !pw
 sta.w !PLS+6,x
 lda.b !pn
 clc
 adc.w #8
 sta.b !pn
.drop:
 ply
.no:
 rep #$20
 dey
 db $30,$03 : jmp .l
 lda.b $f2                     ; row 0 of the horizon table
 sec
 sbc.w #!R
 sta.b !pj
 ldx.w #0
.each:
 cpx.b !pn
 bcs .done
 phx
 jsr Palm
 pla
 clc
 adc.w #8
 tax
 bra .each
.done:
 rts

Palm:
 lda.w !PLS,x
 sta.b !zi
 lda.w !PLS+2,x
 sta.b !px
 lda.w !PLS+4,x                ; dots between the picture's lower edge and the foot, + 256
 cmp.w #$8000
 ror a
 eor.w #$ffff
 sec
 adc.w #!R-1-(!HORL/2)+256
 sta.b !pib
 lda.w !PLS+6,x
 asl a
 asl a
 tax
 lda.l !B_PALM<<16,x
 sta.b !ppc
 lda.l (!B_PALM<<16)+2,x
 sta.b !pw
 lsr a
 sta.b !pt0
 lda.b !px
 cmp.w #$8000
 ror a
 clc
 adc.w #64
 sec
 sbc.b !pt0
 sta.b !pl
 asl a                         ; its column in the picture: x 80
 asl a
 adc.b !pl
 asl a
 asl a
 asl a
 asl a
 clc
 adc.b !fbp
 sta.b !pcb
 lda.b !zi
 lsr a
 lsr a
 tax
 lda.w SliceOf,x
 and.w #$00ff
 sta.b !pt1                    ; 0 = nothing stands in front
 dec a
 sta.b !pt0
 lda.b !pl
 asl a
 adc.b !pl
 asl a
 asl a
 clc
 adc.b !pt0
 asl a
 eor.w #$ffff
 sec
 adc.w #!CLIPTOP-1
 sta.b !prec
.col:
 lda.b !pl
 cmp.w #!COLS
 db $90,$03 : jmp .next
 lda.w #256
 sta.b !pic
 lda.b !pt1
 beq +
 ldx.b !prec                   ; dots already covered by nearer land, + 256
 lda.w $0000,x
 sec
 sbc.b !pj
 eor.w #$ffff
 sec
 adc.w #!R+256
 sta.b !pic
+
 ldx.b !ppc
 lda.l !B_PALM<<16,x
 tax
.run:
 lda.l !B_PALM<<16,x
 cmp.w #$ffff
 db $d0,$03 : jmp .next
 phx
 pha
 and.w #$00ff
 clc
 adc.b !pib
 sta.b !pa0
 pla
 xba
 and.w #$00ff
 clc
 adc.b !pa0
 sta.b !pe0
 lda.b !pa0
 cmp.b !pic
 bcs +
 lda.b !pic
+
 cmp.b !pe0
 bcs .skip
 cmp.w #!R+256
 bcs .skip
 sta.b !pst
 and.w #$00ff
 clc
 adc.b !pcb
 sta.w $2181
 lda.b !pst
 sec
 sbc.b !pa0
 sta.b !pt0
 asl a
 asl a
 adc.b !pt0
 clc
 adc.l (!B_PALM<<16)+2,x
 sta.b !jp
 lda.b !pe0
 cmp.w #!R+256+1
 bcs .slow
 sep #$20
 lda.b #!B_PALM
 sta.b !jp+2
 phk
 pea .ret-1
 jml [!jp]
.ret:
 rep #$20
 bra .skip
.slow:                         ; it sticks out at the top: dot by dot, read from the code itself
 lda.w #!R+256
 sec
 sbc.b !pst
 tay
 ldx.b !jp
 sep #$20
-
 lda.l (!B_PALM<<16)+1,x
 sta.w $2180
 inx
 inx
 inx
 inx
 inx
 dey
 bne -
 rep #$20
.skip:
 pla
 clc
 adc.w #4
 tax
 jmp .run
.next:
 inc.b !pl
 inc.b !ppc
 inc.b !ppc
 lda.b !pcb
 clc
 adc.w #!R
 sta.b !pcb
 lda.b !prec
 sec
 sbc.w #!NSL*2
 sta.b !prec
 dec.b !pw
 beq +
 jmp .col
+
 rts
