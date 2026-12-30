; ------------------------------------------------------------------ painting one picture
; every heading is a stretch of code. X = cell under the camera, Y = place in the horizon table, dots go out through $2180
Render:
 rep #$30
 %probe2(16)
 php
 sei                           ; a consistent look at the hero's camera
 lda.b !ncx
 clc
 adc.w #$0080
 xba
 and.w #$00ff
 sta.b !qcx
 lda.b !ncy
 clc
 adc.w #$0080
 and.w #$ff00
 sta.b !qcy
 lda.b !nya
 sta.b !qya
 lda.b !nch+1
 and.w #$00ff
 sta.b !qch
 plp
 rep #$30
 lda.b !qch                    ; camera height -> bank and row offset
 sec
 sbc.w #!CH0
 bpl +
 lda.w #0
+
 lsr a
 sta.b !r7
 asl a
 tax
 lda.w ChY,x
 sta.b $f2
 lda.w ChB,x
 sta.b !r6
 lda.b !r7                     ; the height really used
 asl a
 clc
 adc.w #!CH0
 sta.b !qch
 lda.w #!COLS-1
 sta.b $f0
 lda.b !qya                    ; first column = middle - 64
 sec
 sbc.w #!COLS/2
 bpl +
 clc
 adc.w #!NA
+
 sta.b !r5
 asl a
 adc.b !r5
 tax
 lda.w RayA,x
 sta.b !rayp
 lda.w RayA+1,x
 sta.b !rayp+1
 lda.w #!FB0
 ldx.b !wbuf-1
 cpx.w #$0100
 bcc +
 lda.w #!FB1
+
 sta.b !fbp
 sta.w $2181
 lda.b !qcy
 ora.b !qcx
 tax
 sep #$20
 stz.w $2183
 ldy.b $f2
 php
 sei
 rep #$20
 tsc
 sta.b !ssv
 lda.w #!CLIPTOP
 tcs
 sep #$20
 lda.b !r6
 pha
 plb
 rep #$20
 cli
 lda.w #$2100
 tcd
 lda.w #$fe00
 sep #$20
 jml [!rayp]
ExitRender:
 rep #$30
 lda.w #0
 tcd
 sep #$20
 lda.b #$80
 pha
 plb
 rep #$20
 sei
 lda.b !ssv
 tcs
 plp
 rep #$30
 %probe2(8)
 jsr PaintThings
 rep #$30
 %probe2(12)
 sep #$20
-
 lda.b !ready                  ; the last picture is still waiting for its upload
 bne -
 lda.b !wbuf
 sta.b !ubuf
 rep #$20                      ; hand over the picture and the camera it belongs to
 and.w #$0001
 asl a
 asl a
 asl a
 tax
 lda.b !qcx
 sta.w !PC,x
 lda.b !qcy
 xba
 sta.w !PC+2,x
 lda.b !qya
 sta.w !PC+4,x
 lda.b !qch
 sta.w !PC+6,x
 sep #$20
 lda.b #1
 sta.b !ready
 eor.b !wbuf
 sta.b !wbuf
 rts

; ------------------------------------------------------------------ 60 times a second, below the window
Frame:
 rep #$30
 pha
 phx
 phy
 phb
 phd
 lda.w #0
 tcd
 sep #$20
 lda.b #$80
 pha
 plb
 lda.w $4211
 lda.b #$80
 sta.w $2100
 ldx.w $4216                   ; the painter may be waiting for a product
 phx
 lda.b !busy
 beq +
 inc.b !lost
 jmp .out
+
 inc.b !busy
 jsr Regs
 ; sprites, colours
 ldx.w #0
 stx.w $2102
 %dma(0,$00,$04,!OAM,$7e,$220)
 lda.b #1
 sta.w $420b
 ldx.b !sPal                   ; colours only when the hour or the shade has moved on
 cpx.w !palv
 bne .pal
 lda.b !shade
 cmp.w !shv
 beq .nopal
.pal:
 stx.w !palv
 lda.b !shade
 sta.w !shv
 stz.w $2121
 %dma(0,$00,$22,0,!B_PAL,$100)
 ldx.b !sPal
 stx.w $4302
 lda.b #1
 sta.w $420b
 ldy.w #!B_SPAL
 lda.b !shade
 beq +
 ldy.w #!B_SHADE
+
 tya
 sta.w $4304
 stx.w $4302
 ldx.w #$100
 stx.w $4305
 lda.b #1
 sta.w $420b
.nopal:
 %probe(0)
 jsr GameDma
 %probe(1)
 lda.b !willup
 beq +
 jsr Upload
 stz.b !willup
 inc.b !pics
+
 jsr SoundTick
 cli
 %probe(2)
 jsr Logic
 sep #$20
 %probe(7)
 stz.b !busy
.out:
 rep #$30
 inc.b !frame
 pla                           ; x / 0 leaves x where a product is read
 sta.w $4204
 sep #$20
 stz.w $4206
 rep #$20
 pld
 plb
 ply
 plx
 pla
 rti

Regs:                          ; what the last frame's logic worked out
 lda.b !bri
 sta.w !HBri+3
 sta.w !HBri+5
 rep #$20
 lda.b !sD
 sta.w !HD+4
 lda.b !sSky
 sta.w $4322
 lda.b !sWarp
 sta.w $4332
 sep #$20
 lda.b !sH
 sta.w $210d
 lda.b !sH+1
 sta.w $210d
 lda.b !sV
 sta.w $210e
 lda.b !sV+1
 sta.w $210e
 lda.b !sX0
 sta.w $211f
 lda.b !sX0+1
 sta.w $211f
 lda.b !sY0
 sta.w $2120
 lda.b !sY0+1
 sta.w $2120
 lda.b #$1e
 sta.w $420c
 rts

Upload:                        ; 128 columns of 80 dots, each into its own row of the map
 stz.w $2115
 %dma(0,$00,$18,!FB0,$7e,!R)
 lda.b !ubuf
 beq +
 ldx.w #!FB1
 stx.w $4302
+
 rep #$20
 lda.w #$2100
 tcd
 sep #$20
 lda.b #1
 ldy.w #!R
!c #= 0
while !c < !COLS
 ldx.w #!c*128
 stx.b $16
 sty.w $4305
 sta.w $420b
 !c #= !c+1
endif
 rep #$20
 lda.w #0
 tcd
 lda.w !ubuf
 and.w #1
 asl a
 asl a
 asl a
 tax
 sep #$20
 stz.b !ready
 lda.b #$80
 sta.w $2115
 rts

; A x a sine: signed 8.8 x (byte with its sign in bit 15 of a word), / 256
macro mul(mag,sgn)
 sta.b !t7
 eor.w <sgn>
 sta.b !t6
 lda.b !t7
 bpl ?p
 eor.w #$ffff
 inc a
 sta.b !t7
?p:
 sep #$20
 sta.w $4202
 lda <mag>
 sta.w $4203
 lda.b !t7+1
 nop
 ldx.w $4216
 sta.w $4202
 lda <mag>
 sta.w $4203
 rep #$20
 txa
 xba
 and.w #$00ff
 clc
 adc.w $4216
 bit.b !t6
 bpl ?q
 eor.w #$ffff
 inc a
?q:
endmacro
macro asr()
 cmp.w #$8000
 ror a
endmacro
macro mulw(mag,sgn)            ; the same with both in low ram
 %mul(<mag>,<sgn>)
endmacro
macro magw(from,to)
 lda.w <from>
 bpl ?a
 eor.w #$ffff
 inc a
?a:
 cmp.w #$0100
 bcc ?b
 lda.w #$00ff
?b:
 sep #$20
 sta.w <to>
 rep #$20
endmacro
macro mag(from,to)             ; 8.8 sine -> its size as a byte
 lda.w <from>
 bpl ?a
 eor.w #$ffff
 inc a
?a:
 cmp.w #$0100
 bcc ?b
 lda.w #$00ff
?b:
 sep #$20
 sta.b <to>
 rep #$20
endmacro
Lines:                         ; A = 8.8 height difference -> lines at the hero's depth: x 2.78, rounded
 cmp.w #45*256
 bmi +
 lda.w #45*256
+
 sta.b !t6
 %asr()
 sta.b !t7
 %asr()
 clc
 adc.b !t7
 sta.b !t7
 lda.b !t6
 asl a
 adc.b !t7
 clc
 adc.w #$0080
 xba
 and.w #$00ff
 cmp.w #$0080
 bcc +
 ora.w #$ff00
+
 rts

; from the wanted camera and the painted one: how to bend the painted picture until the next one is ready
Warp:
 rep #$30
 lda.b !ready                  ; does the next frame show a new picture?
 and.w #$00ff
 beq +
 lda.b !ubuf
 and.w #1
 asl a
 asl a
 asl a
 tax
 lda.w !PC,x
 sta.b !rcx
 lda.w !PC+2,x
 sta.b !rcy
 lda.w !PC+4,x
 sta.b !rya
 lda.w !PC+6,x
 sta.b !rch
 txa                           ; the sprites that belong to it
 beq ++
 lda.w #!DLB1-!DLB0
++
 clc
 adc.w #!DLB0
 sta.w !dlshow
 sep #$20
 lda.b #1
 sta.b !willup
 rep #$20
 lda.b !rya
 asl a
 tax
 lda.w SinT,x
 sta.w !sinv
 lda.w SinT+384,x
 sta.w !cosv
 %mag(!sinv,!sinm)
 %mag(!cosv,!cosm)
+
 lda.b !rcx                    ; offset of the wanted camera, 8.8 cells
 xba
 sta.b !t1
 lda.b !cx
 sec
 sbc.b !t1
 sta.b !t1
 lda.b !rcy
 xba
 sta.b !t2
 lda.b !cy
 sec
 sbc.b !t2
 sta.b !t2
 ; forward = dx sin - dy cos. sideways = dx cos + dy sin
 %mul(!cosm,!cosv)
 sta.b !t3
 lda.b !t1
 %mul(!sinm,!sinv)
 sec
 sbc.b !t3
 cmp.w #-$0080                 ; never so small that its lower edge shows
 bpl +
 lda.w #-$0080
+
 sta.b !wf
 lda.b !t1
 %mul(!cosm,!cosv)
 sta.b !wl
 lda.b !t2
 %mul(!sinm,!sinv)
 clc
 adc.b !wl
 cmp.w #$0140                  ; a sudden turn may not tip the houses over: past 1.2 cells only half of it
 bmi +
 lsr a
 adc.w #$00a0
 bra ++
+
 cmp.w #-$0140
 bpl ++
 sec
 ror a
 clc
 adc.w #-$00a0
++
 sta.b !wl
 lda.b !rch                    ; the picture's camera height against the wanted one
 xba
 sta.b !t2
 lda.b !camh
 sec
 sbc.b !t2
 jsr Lines
 cmp.w #10
 bmi +
 lda.w #10
+
 cmp.w #-4
 bpl +
 lda.w #-4
+
 sta.b !dlin
 lda.b !wf                     ; forward, sixteenths, picks a table
 clc
 adc.w #$0188
 bpl +
 lda.w #0
+
 lsr a
 lsr a
 lsr a
 lsr a
 cmp.w #64
 bcc +
 lda.w #63
+
 asl a
 tax
 lda.w WarpA,x
 sta.b !sWarp
 lda.b !wl                     ; sideways: a shear below the horizon, x .61
 %asr()
 sta.b !t1
 %asr()
 %asr()
 sta.b !t2
 clc
 adc.b !t1
 sta.b !t1
 lda.b !t2
 %asr()
 %asr()
 %asr()
 eor.w #$ffff
 sec
 adc.b !t1
 sta.b !sD
 lda.b !yaw                    ; turn, in half texels: 16 steps = 1 column = 8 texels
 lsr a
 sta.b !t1
 lda.b !rya
 asl a
 asl a
 asl a
 eor.w #$ffff
 sec
 adc.b !t1
 cmp.w #-3072
 bpl +
 clc
 adc.w #6144
+
 cmp.w #3072
 bmi +
 sec
 sbc.w #6144
+
 sta.b !wt
 lda.b !frame                  ; the 16 sampling phases of a tile run the waves
 lsr a
 lsr a
 lsr a
 sta.b !t1
 and.w #3
 clc
 adc.w #(159-!HORL)*4
 sta.b !t2
 lda.b !dlin
 asl a
 asl a
 clc
 adc.b !t2
 sta.b !sX0
 sec
 sbc.w #128
 sta.b !sH
 lda.b !t1
 lsr a
 lsr a
 and.w #3
 clc
 adc.w #512
 adc.b !wt
 sta.b !sY0
 sec
 sbc.w #33+!HORL
 sta.b !sV
 lda.b !tod+1                  ; light and sky
 and.w #$00ff
 xba
 sta.b !sPal
 xba
 lsr a
 lsr a
 asl a
 tax
 lda.w SkyA,x
 sta.b !sSky
 rts
WarpA:
!i #= 0
while !i < 64
 dw (!Warp0&$ffff)+(!i*!WarpLen)
 !i #= !i+1
endif
SkyA:
!i #= 0
while !i < 64
 dw (!Sky0&$ffff)+(!i*!SkyLen)
 !i #= !i+1
endif
