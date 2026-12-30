; ------------------------------------------------------------------ the game, 60 times a second
!STEPUP = 6
GameInit:
 rep #$30
 ldx.w #$1fe
 lda.w #$f0f0
-
 sta.w !OAM,x
 dex
 dex
 bpl -
 ldx.w #$1e
-
 lda.w OhiT,x
 sta.w !OHI,x
 dex
 dex
 bpl -
 lda.w #$1234
 sta.w !RND
 sep #$20
 stz.b !bri
 rep #$20
 lda.w #$5400
 sta.b !tod
 lda.w #$ffff                  ; nothing of him in video ram yet
 sta.b !hfv
 jsr TitleStart
 jsr Follow
 jsr Warp
 sep #$20
 rts
OhiT:
 db $02,$02,0,0,0,0,0,0,0,0,$aa,$aa,$02,0,$aa,$aa,$aa,$aa,$aa,$aa,$aa,$aa,$aa,$aa,0,0,0,0,0,0,0,0

GameDma:                       ; a new picture of Kito: 36 words, each a tile of the alphabet, straight from the cartridge to video ram
 rep #$20
 lda.b !hfr
 cmp.b !hfv
 bne +
 sep #$20
 rts
+
 sta.b !hfv
 ldy.w #!B_HIDX                ; 910 pictures a bank
 cmp.w #910
 bcc +
 sbc.w #910
 iny
+
 sta.b !t0                     ; x 72
 asl a
 asl a
 asl a
 clc
 adc.b !t0
 asl a
 asl a
 asl a
 tax
 lda.w !hfb
 phb
 phd
 pea $4350                     ; channel 5: its trigger bit is 32, and so is a tile. A can stay as it is
 pld
 sep #$20
 sta.b $04
 lda.b #1
 sta.b $00
 lda.b #$18
 sta.b $01
 stz.b $06
 tya
 pha
 plb
!r = 0
while !r < 6
 rep #$20
 lda.w #$4000+(!r*$100)
 sta.l $002116
 sep #$20
 lda.b #32
 !c = 0
 while !c < 6
 ldy.w (!r*12)+(!c*2),x
 sty.b $02
 sta.b $05
 sta.l $00420b
 !c #= !c+1
 endwhile
!r #= !r+1
endwhile
 pld
 plb
 rts

Rnd:
 lda.w !RND
 asl a
 bcc +
 eor.w #$1d87
+
 eor.b !frame
 sta.w !RND
 rts

HeightAt:                      ; cell under X = 8.8 x, Y = 8.8 y -> A
 tya
 and.w #$ff00
 sta.b !t0
 txa
 xba
 and.w #$00ff
 ora.b !t0
 tax
 lda.l !B_H<<16,x
 and.w #$00ff
 rts

Logic:
 rep #$30
 lda.b !pad
 eor.w #$ffff
 sta.b !t0
 lda.w $4218
 sta.b !pad
 and.b !t0
 sta.b !new
 lda.b !yaw
 sta.b !lyaw
 jsr Fade
 lda.b !mode
 and.w #$00ff
 asl a
 tax
 jsr (Modes,x)
 rep #$30
 %probew(3)
 jsr Follow
 %probew(4)
 jsr Warp
 %probew(5)
 jsr Sprites
 rts
Modes:
 dw Title,Play,Ending

; ---- fades: FADE 0 = none, 1 = up, 2 = down then mode NEXTM
Fade:
 lda.w !FADE
 beq .r
 cmp.w #1
 bne .down
 lda.b !frame
 and.w #1
 bne .r
 lda.b !bri
 and.w #$00ff
 bne +
 inc.w !BLK
 lda.w !BLK
 cmp.w #11
 bcc .r
 stz.w !BLK
+
 sep #$20
 inc.b !bri
 lda.b !bri
 cmp.b #15
 bcc +
 lda.b #15
 sta.b !bri
 stz.w !FADE
+
 rep #$20
.r:
 rts
.down:
 lda.b !frame
 and.w #1
 bne .r
 sep #$20
 lda.b !bri
 beq +
 dec.b !bri
 rep #$20
 rts
+
 rep #$20
 lda.w #1
 sta.w !FADE
 lda.w !NEXTM
 asl a
 tax
 jmp (Starts,x)
Starts:
 dw TitleStart,PlayStart,EndStart

; ---- title: the camera walks round the island while the day runs
TitleStart:
 sep #$20
 stz.b !mode
 stz.b !air
 rep #$20
 lda.w #1
 sta.w !FADE
 stz.b !mt
 jsr ClearText
 lda.w #96*256
 sta.b !camh
 stz.b !vx
 stz.b !vy
 lda.w #$8000
 sta.b !hx
 lda.w #$c800
 sta.b !hy
 stz.b !yaw
 ldx.w #TxStart
 lda.w #148
 jmp Say
Title:
 inc.b !mt
 lda.b !tod
 clc
 adc.w #40
 sta.b !tod
 lda.b !yaw                    ; round and round
 clc
 adc.w #4
 cmp.w #12288
 bcc +
 sbc.w #12288
+
 sta.b !yaw
 lsr a
 lsr a
 lsr a
 lsr a
 asl a
 tax
 lda.w SinT,x                  ; stands 62 cells out, looks in
 jsr .q
 eor.w #$ffff
 clc
 adc.w #$8001
 sta.b !hx
 lda.w SinT+384,x
 jsr .q
 clc
 adc.w #$8000
 sta.b !hy
 lda.b !frame                  ; over whatever stands in the way, now and in a moment
 and.w #1
 beq +
 ldx.b !cx
 ldy.b !cy
 bra ++
+
 lda.b !yaw
 clc
 adc.w #90*16
 jsr WrapYaw
 lsr a
 lsr a
 lsr a
 lsr a
 asl a
 tax
 lda.w SinT,x
 jsr .q2
 eor.w #$ffff
 clc
 adc.w #$8001
 pha
 lda.w SinT+384,x
 jsr .q2
 clc
 adc.w #$8000
 tay
 plx
++
 jsr HeightAt
 clc
 adc.w #26
 cmp.w #92
 bcs +
 lda.w #92
+
 cmp.w #250
 bcc +
 lda.w #250
+
 xba
 sec
 sbc.b !camh
 bcs .rise
 sec
 ror a
 %asr()
 %asr()
 %asr()
 %asr()
 bra +
.rise:
 lsr a
 lsr a
 lsr a
 lsr a
 lsr a
+
 clc
 adc.b !camh
 sta.b !camh
 lda.w !FADE
 bne +
 lda.b !new
 bit.w #$9080
 beq +
 lda.w #2
 sta.w !FADE
 lda.w #1
 sta.w !NEXTM
 lda.w #1
 sta.b !sfx
+
 rts
.q2:                           ; x 62
 asl a
 sta.b !t0
 asl a
 asl a
 asl a
 asl a
 asl a
 sec
 sbc.b !t0
 rts
.q:                            ; x 40
 asl a
 asl a
 asl a
 sta.b !t0
 asl a
 asl a
 clc
 adc.b !t0
 rts

; ---- play
PlayStart:
 ldx.w #$2e
-
 stz.w !SEEDB,x
 dex
 dex
 bpl -
 lda.w #1
 sta.w !FADE
 lda.w #!LARGE1                ; whatever the title left behind gets parked
 sta.w !PREVL
 lda.w #!SMALL1
 sta.w !PREVS
 lda.w #$2f5b
 sta.w !RND
 stz.b !seedn
 stz.b !stoneb
 lda.w #$5000
 sta.b !tod
 ldx.w #(!N_CRAB-1)*2
-
 txa
 lsr a
 tay
 lda.w CrabX,y
 and.w #$00ff
 xba
 sta.w !CX,x
 lda.w CrabY,y
 and.w #$00ff
 xba
 sta.w !CY,x
 lda.w #1
 sta.w !CS,x
 stz.w !CT,x
 dex
 dex
 bpl -
 sep #$20
 lda.b #1
 sta.b !mode
 stz.w !SECS
 rep #$20
 stz.w !SECS
 stz.w !TSEC
 lda.w #$8000
 sta.w !SAFEX
 lda.w #$d400
 sta.w !SAFEY
 jsr ClearText
 jsr Respawn
 stz.b !yaw
 ldx.w #TxHello
 lda.w #148
 jsr Say
 jmp Hud
Respawn:
 lda.w !SAFEX
 sta.b !hx
 lda.w !SAFEY
 sta.b !hy
 stz.b !face
 stz.b !sp
 stz.b !vz
 sep #$20
 lda.b #4
 sta.b !hearts
 lda.b #90
 sta.b !inv
 stz.b !air
 stz.b !roll
 stz.b !spin
 rep #$20
 ldx.b !hx
 ldy.b !hy
 jsr HeightAt
 sta.b !gnd
 xba
 sta.b !hz
 clc
 adc.w #26*256
 sta.b !camh
 lda.b !hx
 sta.w !AX
 lda.b !hy
 sta.w !AY
 stz.w !AVX
 stz.w !AVY
 stz.w !YR
 stz.w !SWG
 stz.w !SWB
 stz.w !SWN
 stz.w !SWL
 jmp Hud

Play:
 lda.b !tod                    ; a day takes four and a half minutes. or as long as you like
 clc
 adc.w #4
 sta.b !tod
 lda.w !SECS
 inc a
 sta.w !SECS
 cmp.w #60
 bcc +
 stz.w !SECS
 inc.w !TSEC
+
 lda.b !pad
 bit.w #$0040                  ; X drags the sun
 beq +
 lda.b !tod
 clc
 adc.w #156
 sta.b !tod
+
 ldx.w #0
 lda.b !pad
 bit.w #$0010                  ; R
 beq +
 ldx.w #26
+
 bit.w #$0020                  ; L
 beq +
 ldx.w #-26
+
 stx.w !YT
 jsr Walk
 jsr Fall
 jsr Pickups
 jsr Crabs
 lda.b !inv
 and.w #$00ff
 beq +
 sep #$20
 dec.b !inv
 rep #$20
+
 lda.w !FX
 beq +
 dec.w !FX
+
 lda.w !TT                     ; signs fade away
 beq +
 dec.w !TT
 bne +
 jsr ClearText
+
 rts
WrapYaw:
 bpl +
 clc
 adc.w #12288
+
 cmp.w #12288
 bcc +
 sbc.w #12288
+
 rts

DirT:                          ; pad cross (up 8 down 4 left 2 right 1) -> heading, -1 none
 dw -1,192,576,-1,384,288,480,384,0,96,672,0,-1,192,576,-1
Walk:
 lda.b !pad
 xba
 and.w #$000f
 asl a
 tax
 lda.w DirT,x
 bpl .go
 stz.b !t0                     ; nothing held: slow down
 lda.b !roll
 and.w #$00ff
 db $d0,$03 : jmp .speed
 lda.w #96
 sta.b !t0
 jmp .speed
.go:
 clc
 adc.b !yawr
 cmp.w #768
 bcc +
 sbc.w #768
+
 sec                           ; turn towards it, the short way
 sbc.b !face
 clc
 adc.w #384
 bpl +
 clc
 adc.w #768
+
 cmp.w #768
 bcc +
 sbc.w #768
+
 sec
 sbc.w #384
 cmp.w #44
 bmi +
 lda.w #44
+
 cmp.w #-44
 bpl +
 lda.w #-44
+
 clc
 adc.b !face
 bpl +
 clc
 adc.w #768
+
 cmp.w #768
 bcc +
 sbc.w #768
+
 sta.b !face
 ldx.w !SWG
 bne .nodrift
 sec                           ; the camera drifts round behind him
 sbc.b !yawr
 clc
 adc.w #384
 bpl +
 clc
 adc.w #768
+
 cmp.w #768
 bcc +
 sbc.w #768
+
 sec
 sbc.w #384
 cmp.w #290
 bpl .nodrift
 cmp.w #-290
 bmi .nodrift
 %asr()
 %asr()
 %asr()
 %asr()
 clc
 adc.w !YT
 sta.w !YT
.nodrift:
 lda.w #88
 sta.b !t0
 lda.b !swim
 and.w #$00ff
 beq +
 lda.w #56
 sta.b !t0
+
 lda.b !roll
 and.w #$00ff
 beq .speed
 lda.w #142
 sta.b !t0
.speed:
 lda.b !t0
 sec
 sbc.b !sp
 %asr()
 %asr()
 %asr()
 bne +
 lda.b !t0
 cmp.b !sp
 beq ++
 lda.w #1
 bcs ++
 lda.w #-1
++
+
 clc
 adc.b !sp
 bpl +
 lda.w #0
+
 sta.b !sp
 ; Y rolls into a ball
 sep #$20
 lda.b !swim
 bne .unroll
 lda.b !pad+1
 bit.b #$40
 beq .unroll
 lda.b !roll
 bne +
 lda.b #2
 sta.b !sfx
+
 lda.b #1
 sta.b !roll
 bra .rolled
.unroll:
 stz.b !roll
.rolled:
 lda.b !spin                   ; A swings the tail
 beq +
 dec.b !spin
 bra ++
+
 lda.b !new
 bpl ++
 lda.b !roll
 ora.b !swim
 bne ++
 lda.b #22
 sta.b !spin
 lda.b #3
 sta.b !sfx
++
 rep #$20
 lda.b !face
 asl a
 tax
 lda.w SinT,x
 jsr Pace
 sta.b !vx
 lda.w SinT+384,x
 jsr Pace
 eor.w #$ffff
 inc a
 sta.b !vy
 ; one axis after the other, so walls let him slide
 lda.b !hz
 xba
 and.w #$00ff
 clc
 adc.w #!STEPUP
 sta.b !t3
 lda.b !hx
 clc
 adc.b !vx
 sta.b !t4
 tax
 ldy.b !hy
 jsr HeightAt
 cmp.b !t3
 bcs +
 lda.b !t4
 sta.b !hx
 bra ++
+
 stz.b !vx
++
 lda.b !hy
 clc
 adc.b !vy
 sta.b !t4
 tay
 ldx.b !hx
 jsr HeightAt
 cmp.b !t3
 bcs +
 lda.b !t4
 sta.b !hy
 rts
+
 stz.b !vy
 rts

Pace:                          ; a sine x his speed, / 256
 sta.b !t4
 bpl +
 eor.w #$ffff
 inc a
+
 cmp.w #$0100
 bcc +
 lda.w #$00ff
+
 sep #$20
 sta.w $4202
 lda.b !sp
 sta.w $4203
 rep #$20
 nop
 nop
 lda.w $4216
 xba
 and.w #$00ff
 bit.b !t4
 bpl +
 eor.w #$ffff
 inc a
+
 rts

Fall:
 ldx.b !hx
 ldy.b !hy
 jsr HeightAt
 sta.b !gnd
 lda.b !air
 and.w #$00ff
 beq +
 jmp .air
+
 lda.b !gnd
 cmp.w #12
 bne .dry
 lda.b !hz                     ; water: float
 cmp.w #13*256
 bcs .edge
 sep #$20
 lda.b !swim
 bne +
 lda.b #4
 sta.b !sfx
 lda.b #10
 sta.w !FX
+
 lda.b #1
 sta.b !swim
 rep #$20
 lda.w #12*256
 sta.b !hz
 bra .jump
.dry:
 sep #$20
 stz.b !swim
 rep #$20
 lda.b !hz
 xba
 and.w #$00ff
 sec
 sbc.b !gnd
 bmi .stand
 cmp.w #8
 bcs .edge
.stand:                        ; stairs feel like ramps
 lda.b !gnd
 xba
 sec
 sbc.b !hz
 %asr()
 clc
 adc.b !hz
 sta.b !hz
 lda.b !gnd                    ; hot rock?
 jsr Lava
.jump:
 lda.b !new
 bpl .r
 lda.w #570
 sta.b !vz
 sep #$20
 lda.b #1
 sta.b !air
 lda.b #5
 sta.b !sfx
 stz.b !swim
 stz.b !glide
 rep #$20
.r:
 rts
.edge:
 sep #$20
 lda.b #1
 sta.b !air
 stz.b !swim
 stz.b !glide
 rep #$20
 stz.b !vz
.air:
 lda.b !vz
 sec
 sbc.w #26
 cmp.w #-900
 bpl +
 lda.w #-900
+
 sta.b !vz
 lda.b !pad                    ; let go early for a short hop, hold on to glide
 bmi .held
 lda.b !vz
 cmp.w #220
 bmi .move
 lda.w #220
 sta.b !vz
 bra .move
.held:
 lda.b !vz
 cmp.w #-96
 bpl .move
 lda.b !roll
 and.w #$00ff
 bne .move
 lda.w #-96
 sta.b !vz
 sep #$20
 lda.b #1
 sta.b !glide
 rep #$20
.move:
 lda.b !hz
 clc
 adc.b !vz
 sta.b !hz
 bit.b !vz
 bpl .r2
 lda.b !gnd
 xba
 cmp.b !hz
 bcc .r2
 sta.b !hz
 stz.b !vz
 sep #$20
 stz.b !air
 stz.b !glide
 lda.b #6
 sta.b !sfx
 rep #$20
.r2:
 rts
Lava:                          ; the crater floor is no place for feet
 cmp.w #176
 bcc +
 lda.b !hx
 sec
 sbc.w #182*256-1408
 cmp.w #2816
 bcs +
 lda.b !hy
 sec
 sbc.w #74*256-1408
 cmp.w #2816
 bcs +
 jmp Hurt
+
 rts
Hurt:
 lda.w #520
 sta.b !vz
 sep #$20
 lda.b #1
 sta.b !air
 lda.b !inv
 bne .r
 lda.b #110
 sta.b !inv
 lda.b #7
 sta.b !sfx
 dec.b !hearts
 bne .r
 rep #$20
 lda.w #$8000
 sta.w !SAFEX
 lda.w #$d400
 sta.w !SAFEY
 jsr Respawn
 ldx.w #TxOuch
 lda.w #148
 jmp Say
.r:
 rep #$20
 jmp Hud

; ---- seeds and stones
Pickups:
 lda.w !SEEDI                  ; a quarter of them each frame
 tay
 clc
 adc.w #25
 sta.b !t5
 cmp.w #!N_SEED
 bcc +
 lda.w #0
+
 sta.w !SEEDI
 sep #$20
 lda.b !hx+1
 sta.b !t4
.five:                         ; a byte too far west or east? the carry stays set
 sec
!i #= 0
while !i < 5
 lda.w SeedXp+!i,y
 sbc.b !t4
 cmp.b #5
 bcc .h!i
.b!i:
 !i #= !i+1
endif
 iny
 iny
 iny
 iny
 iny
 cpy.b !t5
 bne .five
 jmp .stone
!i #= 0
while !i < 5
.h!i:
 phy
 ldx.w #.b!i-1
 phx
!j #= 0
while !j < !i
 iny
 !j #= !j+1
endif
 jmp .near
 !i #= !i+1
endif
.near:                         ; Y = seed. returns to where the search stopped
 jsr .take1
 sep #$20
 rep #$10
 plx
 ply
 phx
 sec
 rts
.take1:
 lda.w SeedY,y
 sec
 sbc.b !hy+1
 clc
 adc.b #2
 cmp.b #5
 bcs .no
 lda.w SeedZ,y
 sec
 sbc.b !hz+1
 clc
 adc.b #14
 cmp.b #30
 bcs .no
 rep #$20
 tya
 lsr a
 lsr a
 lsr a
 tax
 phy
 tya
 and.w #7
 tay
 sep #$20
 lda.w !SEEDB,x
 pha
 and.w BitT,y
 beq .take
 pla
 rep #$20
 ply
 bra .no
.take:
 pla
 ora.w BitT,y
 sta.w !SEEDB,x
 inc.b !seedn
 lda.b #8
 sta.b !sfx
 rep #$20
 ply
 lda.w #14
 sta.w !FX
 phy
 jsr Hud
 ply
 lda.b !seedn
 and.w #$00ff
 cmp.w #!N_SEED
 bne .no
 ldx.w #TxAll
 lda.w #148
 jsr Say
.no:
 rep #$20
 rts
.stone:
 rep #$20
 lda.b !frame                  ; one stone a frame
 and.w #7
 tay
 lda.b !stoneb
 and.w BitT,y
 and.w #$00ff
 db $f0,$03 : jmp .r
 jsr StoneOpen
 bcs .r
 sep #$20
 lda.w StoneX,y
 sec
 sbc.b !hx+1
 clc
 adc.b #3
 cmp.b #7
 bcs .r
 lda.w StoneY,y
 sec
 sbc.b !hy+1
 clc
 adc.b #3
 cmp.b #7
 bcs .r
 lda.w StoneZ,y
 sec
 sbc.b !hz+1
 clc
 adc.b #16
 cmp.b #34
 bcs .r
 lda.b !stoneb
 ora.w BitT,y
 sta.b !stoneb
 inc.b !stonen
 lda.b #9
 sta.b !sfx
 lda.b #4
 sta.b !hearts
 rep #$20
 lda.b !hx                     ; come back here if things go wrong
 sta.w !SAFEX
 lda.b !hy
 sta.w !SAFEY
 lda.w #70
 sta.w !FX
 jsr Hud
 lda.b !stonen
 and.w #$00ff
 cmp.w #!N_STONE
 bcs .won
 ldx.w #TxStone
 lda.w #148
 jmp Say
.won:
 lda.w #2
 sta.w !FADE
 sta.w !NEXTM
.r:
 rep #$20
 rts

; ---- crabs: one of them thinks each frame
Crabs:
 lda.w !CRI
 inc a
 inc a
 cmp.w #!N_CRAB*2
 bcc +
 lda.w #0
+
 sta.w !CRI
 tax
 lda.w !CS,x
 bne +
 rts
+
 lda.b !hx
 sec
 sbc.w !CX,x
 sta.b !t1
 lda.b !hy
 sec
 sbc.w !CY,x
 sta.b !t2
 lda.b !t1
 clc
 adc.w #$0c00
 cmp.w #$1800
 bcs .wander
 lda.b !t2
 clc
 adc.w #$0c00
 cmp.w #$1800
 bcs .wander
 lda.b !hz                     ; not when he is far above
 xba
 and.w #$00ff
 sbc.b !gnd
 cmp.w #12
 bcs +
+
 lda.w #230                    ; after him
 bit.b !t1
 bpl +
 lda.w #-230
+
 sta.b !t3
 lda.w #230
 bit.b !t2
 bpl +
 lda.w #-230
+
 sta.b !t4
 bra .step
.wander:
 dec.w !CT,x
 bpl +
 phx
 jsr Rnd
 plx
 and.w #15
 clc
 adc.w #4
 sta.w !CT,x
 lda.w !RND
 xba
 and.w #$000e
 sta.w !CD,x
+
 ldy.w !CD,x
 lda.w CrDX,y
 sta.b !t3
 lda.w CrDY,y
 sta.b !t4
.step:
 stx.b !t6
 lda.w !CX,x
 clc
 adc.b !t3
 sta.b !t3
 lda.w !CY,x
 clc
 adc.b !t4
 sta.b !t4
 ldy.w !CY,x
 lda.w !CX,x
 tax
 jsr HeightAt
 sta.b !t5
 ldx.b !t3
 ldy.b !t4
 jsr HeightAt
 cmp.w #13
 bcc .stay
 sec
 sbc.b !t5
 clc
 adc.w #5
 cmp.w #11
 bcs .stay
 ldx.b !t6
 lda.b !t3
 sta.w !CX,x
 lda.b !t4
 sta.w !CY,x
.stay:
 ldx.b !t6
 ; do they touch?
 lda.b !hx
 sec
 sbc.w !CX,x
 clc
 adc.w #$0300
 cmp.w #$0600
 db $90,$03 : jmp .r
 lda.b !hy
 sec
 sbc.w !CY,x
 clc
 adc.w #$0300
 cmp.w #$0600
 db $90,$03 : jmp .r
 lda.b !hz
 xba
 and.w #$00ff
 sec
 sbc.b !t5
 clc
 adc.w #8
 cmp.w #22
 bcs .r
 lda.b !roll                   ; ball, tail or feet first
 ora.b !spin
 and.w #$00ff
 bne .kill
 lda.b !roll
 bne .kill
 lda.b !air
 and.w #$00ff
 beq .ouch
 bit.b !vz
 bmi .kill
.ouch:
 lda.b !inv
 and.w #$00ff
 bne .r
 jmp Hurt
.kill:
 stz.w !CS,x
 txa
 lsr a
 cmp.w #6
 bcs +
 tay
 lda.w !CKILL
 ora.w BitT,y
 and.w #$00ff
 sta.w !CKILL
 cmp.w #$003f
 bne +
 ldx.w #TxCrab
 lda.w #148
 jsr Say
+
 lda.w #18
 sta.w !FX
 lda.w #10
 sep #$20
 sta.b !sfx
 rep #$20
 lda.b !air
 and.w #$00ff
 beq .r
 lda.w #440
 sta.b !vz
.r:
 rts
CrDX:
 dw 0,110,160,110,0,-110,-160,-110
CrDY:
 dw -160,-110,0,110,160,110,0,-110

; ---- the end: the whole day races over the island
EndStart:
 sep #$20
 lda.b #2
 sta.b !mode
 stz.b !air
 rep #$20
 stz.b !mt
 lda.w #1
 sta.w !FADE
 jsr ClearText
 lda.w #11
 sep #$20
 sta.b !sfx
 rep #$20
 ldx.w #TxEnd1
 lda.w #148
 jmp Say
Ending:
 jsr Title_orbit
 lda.b !mt
 cmp.w #420
 bne +
 ldx.w #TxEnd2
 lda.w #148
 jsr Say
+
 lda.b !mt
 cmp.w #840
 bne +
 ldx.w #TxEnd3
 lda.w #148
 jsr Say
+
 lda.b !mt
 cmp.w #1500
 bcc +
 lda.w !FADE
 bne +
 lda.w #2
 sta.w !FADE
 stz.w !NEXTM
+
 rts
Title_orbit:
 lda.b !tod
 clc
 adc.w #150
 sta.b !tod
 lda.b !new
 pha
 stz.b !new
 jsr Title
 pla
 sta.b !new
 rts

Spring:                        ; X = 0 or 2. A = his speed: damping 1/8, pull 1/128
 asl a
 asl a
 asl a
 asl a
 sec
 sbc.w !AVX,x
 sta.b !t1
 lda.b !hx,x
 sec
 sbc.w !AX,x
 clc
 adc.b !t1
 %asr()
 %asr()
 %asr()
 clc
 adc.w !AVX,x
 sta.w !AVX,x
 clc
 adc.w #8
 %asr()
 %asr()
 %asr()
 %asr()
 clc
 adc.w !AX,x
 sta.w !AX,x
 rts
Place:                         ; Kito against the weight, seen along the wanted heading
 lda.b !yawr
 asl a
 tax
 lda.w SinT,x
 sta.w !sny
 lda.w SinT+384,x
 sta.w !csy
 %magw(!sny,!smy)
 %magw(!csy,!cmy)
 lda.b !hx
 sec
 sbc.w !AX
 sta.b !t1
 %mulw(!cmy,!csy)
 sta.b !t3
 lda.b !hy
 sec
 sbc.w !AY
 sta.b !t2
 %mulw(!smy,!sny)
 clc
 adc.b !t3                     ; cells to the right, x 11 dots
 sta.b !t3
 asl a
 sta.b !t4
 asl a
 asl a
 clc
 adc.b !t4
 clc
 adc.b !t3
 clc
 adc.w #$0080
 xba
 and.w #$00ff
 cmp.w #$0080
 bcc +
 ora.w #$ff00
+
 cmp.w #80
 bmi +
 lda.w #80
+
 cmp.w #-80
 bpl +
 lda.w #-80
+
 sta.w !HOX
 lda.b !t2
 %mulw(!cmy,!csy)
 sta.b !t3
 lda.b !t1
 %mulw(!smy,!sny)
 sec
 sbc.b !t3
 %asr()
 %asr()
 %asr()
 sta.w !HOF
 rts
Deeper:                        ; A = lines below the horizon at 22 cells -> where he really is
 sta.b !t2
 ldx.w !HOF
 stx.b !t3
 eor.b !t3
 sta.b !t6                     ; sign of the shift
 lda.b !t2
 bpl +
 eor.w #$ffff
 inc a
+
 sep #$20
 sta.w $4202
 rep #$20
 lda.b !t3
 bpl +
 eor.w #$ffff
 inc a
+
 cmp.w #$00ff
 bcc +
 lda.w #$00ff
+
 sep #$20
 sta.w $4203
 rep #$20
 nop
 nop
 lda.w $4216
 xba
 and.w #$00ff
 lsr a
 lsr a
 sta.b !t7
 lsr a
 clc
 adc.b !t7
 bit.b !t6
 bmi +
 eor.w #$ffff
 inc a
+
 clc
 adc.b !t2
 rts
; ---- the camera: behind him, above the land, and where it will be in a moment
Follow:
 rep #$30
 lda.b !mode
 and.w #$00ff
 cmp.w #1
 beq .spring
 lda.b !hx                     ; on the walk round the island it is the point itself
 sec
 sbc.w !AX
 sta.b !vx
 lda.b !hy
 sec
 sbc.w !AY
 sta.b !vy
 lda.b !hx
 sta.w !AX
 lda.b !hy
 sta.w !AY
 lda.w #4
 sta.w !YT
 asl a
 asl a
 asl a
 asl a
 sta.w !YR
 jmp .hung
.spring:
 lda.b !pad                    ; the player turns: then he turns
 and.w #$0030
 beq +
 stz.w !SWG
 stz.w !SWB
+
 lda.w !SWG
 clc
 adc.w !YT
 sta.w !YT
 lda.b !vx
 ldx.w #0
 jsr Spring
 lda.b !vy
 ldx.w #2
 jsr Spring
 lda.w !YT                     ; the turn has weight too
 asl a
 asl a
 asl a
 asl a
 sec
 sbc.w !YR
 %asr()
 %asr()
 %asr()
 clc
 adc.w !YR
 sta.w !YR
 %asr()
 %asr()
 %asr()
 %asr()
 clc
 adc.b !yaw
 jsr WrapYaw
 sta.b !yaw
.hung:
 lda.b !yaw
 lsr a
 lsr a
 lsr a
 lsr a
 sta.b !yawr
 asl a
 tax
 lda.w !AX
 sec
 sbc.w DhX,x
 sta.b !cx
 lda.w !AY
 sec
 sbc.w DhY,x
 sta.b !cy
 lda.b !mode
 and.w #$00ff
 cmp.w #1
 db $f0,$03 : jmp .ahead
 lda.b !gnd                    ; the ground he left counts, not every hop
 sta.b !t1
 lda.b !hz
 xba
 and.w #$00ff
 sec
 sbc.b !t1
 cmp.w #30
 bmi +
 clc
 adc.b !t1
 sec
 sbc.w #30
 sta.b !t1
+
 lda.b !t1
 clc
 adc.w #26
 sta.b !t1
 jsr Behind                    ; anything high between him and the lens?
 ldx.w !SWP                    ; odd frames look half a step further: together sixteen looks
 sta.w !SWP
 cpx.b !t6
 bcc +
 txa
 sta.b !t6
+
 cmp.b !t1
 bcc +
 sta.b !t1
+
 lda.b !hz                     ; look over it, but he stays in the picture
 xba
 and.w #$00ff
 clc
 adc.w #38
 cmp.b !t1
 bcs +
 sta.b !t1
+
 clc
 adc.w #2
 cmp.b !t6
 bcs .clear
 stz.w !SWL                    ; too high for that: swing round it
 lda.w !SWG
 bne .swing
 inc.w !SWB
 lda.w !SWB
 cmp.w #6
 bcc .seen
 lda.w !SWN
 cmp.w #260
 bcs .seen
 jsr Choose
.swing:
 inc.w !SWN
 lda.w !SWN
 cmp.w #260
 bcc .seen
 stz.w !SWG
 bra .seen
.clear:
 lda.w !SWG
 beq +
 inc.w !SWL
 lda.w !SWL
 cmp.w #10
 bcc .seen
 stz.w !SWG
+
 stz.w !SWB
 stz.w !SWN
 stz.w !SWL
.seen:
 lda.b !t1
 cmp.w #250
 bcc +
 lda.w #250
+
 xba
 sta.b !nch                    ; where the camera will be by the time a picture is done
 sec
 sbc.b !camh
 ror a
 eor.w #$8000
 %asr()
 %asr()
 clc
 adc.b !camh
 sta.b !camh
.ahead:                        ; a picture takes six frames to paint and stays for six: aim about ten ahead
 lda.w !YR
 clc
 adc.w #8
 %asr()
 %asr()
 %asr()
 %asr()
 clc
 adc.w !YT
 sta.b !t1
 asl a
 asl a
 adc.b !t1
 clc
 adc.b !yaw
 jsr WrapYaw
 lsr a
 lsr a
 lsr a
 lsr a
 sta.b !nya
 asl a
 tax
 lda.b !face                   ; running away from the camera the picture may only grow, running at it only shrink back: its lower edge must never show
 sec
 sbc.b !yawr
 bpl +
 clc
 adc.w #768
+
 lsr a
 lsr a
 lsr a
 lsr a
 lsr a
 tay
 lda.w Ahead,y
 and.w #$00ff
 sta.b !t2
 lda.w !AVX
 %asr()
 %asr()
 %asr()
 %asr()
 clc
 adc.b !vx
 %asr()
 jsr Later
 clc
 adc.w !AX
 sta.b !t3
 lda.b !hx
 sec
 sbc.w !AX
 %asr()
 %asr()
 clc
 adc.b !t3
 sec
 sbc.w DhX,x
 sta.b !ncx
 lda.w !AVY
 %asr()
 %asr()
 %asr()
 %asr()
 clc
 adc.b !vy
 %asr()
 jsr Later
 clc
 adc.w !AY
 sta.b !t3
 lda.b !hy
 sec
 sbc.w !AY
 %asr()
 %asr()
 clc
 adc.b !t3
 sec
 sbc.w DhY,x
 sta.b !ncy
 lda.b !mode
 and.w #$00ff
 cmp.w #1
 beq +
 lda.b !camh
 sta.b !nch
+
 rts

Behind:                        ; X = heading x 2 -> A = t6 = how high the lens must hang to see him from there. leaves t1
 lda.w DhX,x
 %asr()
 %asr()
 %asr()
 sta.b !t2
 lda.w DhY,x
 %asr()
 %asr()
 %asr()
 sta.b !t3
 lda.b !vx                     ; from where he will be in twelve frames
 asl a
 clc
 adc.b !vx
 asl a
 asl a
 clc
 adc.b !hx
 sta.b !t4
 lda.b !vy
 asl a
 clc
 adc.b !vy
 asl a
 asl a
 clc
 adc.b !hy
 sta.b !t5
 stz.b !t6                     ; the steepest sight line so far, from his chest: rise over all the way back
 lda.b !hz
 xba
 and.w #$00ff
 clc
 adc.w #8
 sta.b !t7
 ldy.w #0                      ; eight looks, each an eighth of the way
 lda.b !frame
 lsr a
 bcc .look
 lda.b !t2                     ; back half a step first
 %asr()
 clc
 adc.b !t4
 sta.b !t4
 lda.b !t3
 %asr()
 clc
 adc.b !t5
 sta.b !t5
 ldy.w #8
.look:
 phy
 lda.b !t4
 sec
 sbc.b !t2
 sta.b !t4
 tax
 lda.b !t5
 sec
 sbc.b !t3
 sta.b !t5
 tay
 jsr HeightAt
 ply
 sec
 sbc.b !t7
 bmi +
 beq +
 sep #$20
 sta.w $4202
 lda.w .inv,y
 sta.w $4203
 rep #$20
 nop
 nop
 nop
 lda.w $4216
 cmp.b !t6
 bcc +
 sta.b !t6
+
 iny
 cpy.w #8
 beq +
 cpy.w #16
 bne .look
+
 lda.b !t6
 lsr a
 lsr a
 lsr a
 lsr a
 lsr a
 clc
 adc.b !t7
 sta.b !t6
 rts
.inv: db 255,128,86,64,52,43,37,33
 db 255,171,103,74,57,47,40,35
Choose:                        ; which side is the sight clear on, and soonest?
 lda.b !yawr
 clc
 adc.w #80
 jsr .look
 sta.w !SW0
 lda.b !yawr
 clc
 adc.w #160
 jsr .look
 clc
 adc.w #8
 cmp.w !SW0
 bcs +
 sta.w !SW0
+
 lda.b !yawr
 clc
 adc.w #608
 jsr .look
 clc
 adc.w #8
 sta.w !SW1
 lda.b !yawr
 clc
 adc.w #688
 jsr .look
 cmp.w !SW1
 bcs +
 sta.w !SW1
+
 lda.w !SW1
 cmp.w !SW0
 lda.w #30
 bcs +
 lda.w #-30
+
 sta.w !SWG
 rts
.look:
 cmp.w #768
 bcc +
 sbc.w #768
+
 asl a
 tax
 jmp Behind

Ahead:                         ; frames to look ahead, by the way he faces: 0 = away from the camera
 db 8,8,8,9,9,10,10,11,12,13,14,14,14,14,14,13,12,11,10,10,9,9,8,8,8
Later:                         ; a speed of up to 255 either way x t2
 sta.b !t1
 bpl +
 eor.w #$ffff
 inc a
+
 sep #$20
 sta.w $4202
 lda.b !t2
 sta.w $4203
 rep #$20
 lda.b !t1
 asl a
 lda.w $4216
 bcc +
 eor.w #$ffff
 inc a
+
 rts

incsrc "sprites.asm"
