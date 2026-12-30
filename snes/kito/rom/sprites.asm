; ------------------------------------------------------------------ sprites. slots: 0-11 signs, 12-39 text, 40-48 Kito, 49-52 his shade, 56-95 large, 96-127 small
Sprites:
 rep #$30
 lda.w !dlshow                 ; nothing painted yet?
 bne +
 lda.w #!DLB0
 sta.w !dlshow
 lda.w #$ffff
 sta.w !DLB0
+
 lda.w #!LARGE0
 sta.b !oil
 lda.w #!SMALL0
 sta.b !ois
 lda.b !wf
 jsr .s8
 sep #$20
 sta.b !wfb
 rep #$20
 lda.b !wl
 jsr .s8
 sep #$20
 sta.b !wlb
 rep #$20
 lda.b !wfb
 and.w #$00ff
 lsr a
 sta.b !t0
 lda.b !dlin
 sec
 sbc.b !t0
 sta.b !cfy
 lda.b !wt                     ; turn since the picture was painted, dots
 %asr()
 %asr()
 clc
 adc.b !t0
 eor.w #$ffff
 inc a
 sta.b !cfx
 stz.b !stp
 lda.b !frame
 lsr a
 lsr a
 lsr a
 and.w #3
 sta.b !stp+2
 asl a
 sta.b !stp+4
 lda.b !mode
 and.w #$00ff
 cmp.w #1
 beq .play
 jsr NoHero
 jsr Logo
 bra .sky
.play:
 jsr Place
 jsr Hero
 jsr Sparkle
 jsr Things
.sky:
 jsr Sky
 ; park what is left over
 lda.w #$f0f0
 ldx.b !oil
 bra ++
-
 sta.w $0000,x
 inx
 inx
 inx
 inx
++
 cpx.w !PREVL
 bcc -
 ldx.b !oil
 stx.w !PREVL
 ldx.b !ois
 bra ++
-
 sta.w $0000,x
 inx
 inx
 inx
 inx
++
 cpx.w !PREVS
 bcc -
 ldx.b !ois
 stx.w !PREVS
 rts
.s8:                           ; 8.8 cells -> 1/32 cells, one signed byte
 %asr()
 %asr()
 %asr()
 cmp.w #127
 bmi +
 lda.w #127
+
 cmp.w #-127
 bpl +
 lda.w #-127
+
 clc
 adc.w #128
 rts

NoHero:
 stz.w !HATTR
 lda.w #$f0f0
 ldx.w #13*4-4
-
 sta.w !OAM+(40*4),x
 dex
 dex
 dex
 dex
 bpl -
 rts

Hero:
 lda.b !step
 clc
 adc.b !sp
 sta.b !step
 lda.b !face
 sta.b !t5
 lda.b !swim
 and.w #$00ff
 beq +
 lda.b !frame
 lsr a
 lsr a
 and.w #7
 clc
 adc.w #!HF_SWIM
 jmp .got
+
 lda.b !roll
 and.w #$00ff
 beq +
 lda.b !step
 lsr a
 lsr a
 lsr a
 lsr a
 lsr a
 lsr a
 and.w #$003f
 tax
 lda.w BallT,x
 and.w #$00ff
 jmp .got
+
 lda.b !spin
 and.w #$00ff
 beq +
 xba                           ; whirls: 70 headings a frame
 lsr a
 lsr a
 clc
 adc.b !face
-
 cmp.w #768
 bcc ++
 sbc.w #768
 bra -
++
 sta.b !t5
 lda.w #!HF_SPIN
 jmp .got
+
 lda.b !air
 and.w #$00ff
 beq .ground
 lda.b !inv
 and.w #$00ff
 cmp.w #80
 bcc +
 lda.w #!HF_HURT
 jmp .got
+
 lda.b !glide
 and.w #$00ff
 beq +
 lda.b !frame
 lsr a
 lsr a
 and.w #3
 tax
 lda.w PingT,x
 and.w #$00ff
 clc
 adc.w #!HF_GLIDE
 jmp .got
+
 lda.b !vz
 ldx.w #!HF_JUMP
 cmp.w #240
 bpl +
 inx
 cmp.w #80
 bpl +
 inx
 cmp.w #-80
 bpl +
 inx
 cmp.w #-240
 bpl +
 inx
+
 txa
 jmp .got
.ground:
 lda.w !FX
 cmp.w #20
 bcc +
 lda.b !yawr                   ; a stone! looks at you
 clc
 adc.w #384
 cmp.w #768
 bcc ++
 sbc.w #768
++
 sta.b !t5
 lda.b !frame
 lsr a
 lsr a
 and.w #3
 tax
 lda.w PingT,x
 and.w #$00ff
 clc
 adc.w #!HF_CHEER
 bra .got
+
 lda.b !sp
 cmp.w #14
 bcc +
 lda.b !step
 lsr a
 lsr a
 lsr a
 lsr a
 lsr a
 lsr a
 and.w #15
 clc
 adc.w #!HF_RUN
 bra .got
+
 lda.b !frame
 lsr a
 lsr a
 lsr a
 and.w #7
.got:
 sta.b !t0                     ; x 17 + heading
 asl a
 asl a
 asl a
 asl a
 adc.b !t0
 sta.b !t0
 lda.b !t5
 sec
 sbc.b !yawr
 clc
 adc.w #12
 bpl +
 clc
 adc.w #768
+
 cmp.w #768
 bcc +
 sbc.w #768
+
 ldx.w #0
-
 cmp.w #96
 bcc +
 sbc.w #96
 inx
 inx
 inx
 inx
 bra -
+
-
 cmp.w #24
 bcc +
 sbc.w #24
 inx
 bra -
+
 ldy.w #$1000                  ; pictures look left. turned right means mirrored
 txa
 beq +
 cmp.w #16
 beq +
 bcs .left
 ldy.w #$5000
 bra +
.left:
 eor.w #$ffff
 sec
 adc.w #32
+
 tax
 clc
 adc.b !t0
 pha
 lda.w HBankT,x
 and.w #$00ff
 sta.w !hfb
 pla
 sta.b !hfr
 sty.b !t4
 lda.w !SWB                    ; something in the way: he shines through it, every other frame
 cmp.w #6
 bcc +
 lda.b !frame
 lsr a
 bcc +
 lda.b !t4
 ora.w #$2000
 sta.b !t4
+
 ; where his feet are
 lda.b !camh
 sec
 sbc.b !hz
 jsr Lines
 jsr Deeper
 clc
 adc.w #33+!HORL
 sta.w !HLINE
 sec
 sbc.w #43
 sta.b !t1
 lda.b !inv
 and.w #4
 beq +
 lda.b !inv
 and.w #$00ff
 cmp.w #85
 bcs +
 lda.w #240
 sta.b !t1
+
 lda.b !t1
 cmp.w #200
 bcc +
 cmp.w #-40
 bcs +
 lda.w #240
 sta.b !t1
+
 lda.w !HOX
 sta.b !t3
 xba
 eor.b !t4                     ; turned over or moved across?
 cmp.w !HATTR
 beq .same
 sta.w !HATTR                  ; turned over: new places and pictures
 ldx.w #0
 lda.b !t4
 and.w #$4000
 beq +
 ldx.w #18
+
 ldy.w #0
-
 lda.w HeroX,x
 clc
 adc.b !t3
 and.w #$00ff
 sta.w !OAM+(40*4),y
 phx
 tyx
 lda.w HeroTl,x
 plx
 ora.b !t4
 sta.w !OAM+(40*4)+2,y
 inx
 inx
 iny
 iny
 iny
 iny
 cpy.w #36
 bne -
.same:
 sep #$20
 lda.b !t1
 sta.w !OAM+(40*4)+1
 sta.w !OAM+(41*4)+1
 sta.w !OAM+(42*4)+1
 clc
 adc.b #16
 sta.w !OAM+(43*4)+1
 sta.w !OAM+(44*4)+1
 sta.w !OAM+(45*4)+1
 clc
 adc.b #16
 sta.w !OAM+(46*4)+1
 sta.w !OAM+(47*4)+1
 sta.w !OAM+(48*4)+1
 rep #$20
 ; the shade under him, or a ring on the water
 lda.b !swim
 and.w #$00ff
 beq +
 lda.w #$f0f0
 sta.w !OAM+(49*4)
 sta.w !OAM+(50*4)
 sta.w !OAM+(51*4)
 sta.w !OAM+(52*4)
 ldx.b !oil
 lda.w !HLINE
 sec
 sbc.w #10
 xba
 and.w #$ff00
 sta.b !t2
 lda.w !HOX
 clc
 adc.w #120
 and.w #$00ff
 ora.b !t2
 sta.w $0000,x
 lda.w #$1c00|(!T_RING)
 sta.w $0002,x
 inx
 inx
 inx
 inx
 stx.b !oil
 rts
+
 lda.b !gnd
 xba
 sta.b !t2
 lda.b !camh
 sec
 sbc.b !t2
 jsr Lines
 jsr Deeper
 clc
 adc.w #33+!HORL-4
 cmp.w #220
 bcc +
 lda.w #240
+
 xba
 and.w #$ff00
 sta.b !t3
 lda.w !HOX
 clc
 adc.w #112
 and.w #$00ff
 ora.b !t3
 sta.w !OAM+(49*4)
 clc
 adc.w #8
 sta.w !OAM+(50*4)
 adc.w #8
 sta.w !OAM+(51*4)
 adc.w #8
 sta.w !OAM+(52*4)
 ldx.w #$1800|(!T_SHADE)
 lda.b !hz
 sec
 sbc.b !t2
 cmp.w #10*256
 bmi +
 ldx.w #$1800|(!T_SHADE2)
+
 txa
 sta.w !OAM+(49*4)+2
 inc a
 sta.w !OAM+(50*4)+2
 inc a
 sta.w !OAM+(51*4)+2
 inc a
 sta.w !OAM+(52*4)+2
 ; is he standing in the shade of something? the land's own colour knows
 lda.b !hy
 and.w #$ff00
 sta.b !t0
 lda.b !hx
 xba
 and.w #$00ff
 ora.b !t0
 tax
 lda.l !B_C<<16,x
 and.w #$007f
 sta.b !t0
 lda.b !tod+1
 and.w #$00fc
 asl a
 asl a
 asl a
 asl a
 asl a
 ora.b !t0
 tax
 sep #$20
 lda.l !ShadeT,x
 sta.b !shade
 rep #$20
 rts
HeroX:
 db 104,0,120,0,136,0,104,16,120,16,136,16,104,32,120,32,136,32
 db 136,0,120,0,104,0,136,16,120,16,104,16,136,32,120,32,104,32
HeroTl:
 dw $00,0,$02,0,$04,0,$20,0,$22,0,$24,0,$40,0,$42,0,$44,0

Sparkle:
 lda.w !FX
 beq .r
 and.w #15
 eor.w #15
 asl a
 clc
 adc.w #6
 sta.b !t0
 lda.w !HLINE
 sec
 sbc.w #26
 sta.b !t1
 ldx.b !ois
 ldy.w #0
-
 lda.b !t0
 cpy.w #2
 bcc +
 eor.w #$ffff
 inc a
+
 clc
 adc.b !t1
 xba
 and.w #$ff00
 sta.b !t2
 tya
 lsr a
 lda.b !t0
 bcc +
 eor.w #$ffff
 inc a
+
 clc
 adc.w #124
 clc
 adc.w !HOX
 and.w #$00ff
 ora.b !t2
 sta.w $0000,x
 lda.w #$3400|(!T_SPARK)
 sta.w $0002,x
 inx
 inx
 inx
 inx
 iny
 cpy.w #4
 bne -
 stx.b !ois
.r:
 rts

macro store(pool,lim)
 xba
 ora.b !t0
 ldx.b <pool>
 cpx.w #<lim>
 bcs ?no
 sta.w $0000,x
 lda.b !t2
 sta.w $0002,x
 inx
 inx
 inx
 inx
 stx.b <pool>
?no:
endmacro
Things:                        ; the picture's list, moved the way the picture is bent: three products each
 ldy.w !dlshow
 bra .l
.next:
 tya
 clc
 adc.w #16
 tay
.l:
 lda.w $0000,y
 cmp.w #$ffff
 bne +
 rts
+
 lda.w $0008,y                 ; its x and y grow as it comes nearer
 ora.b !wfb
 and.w #$ff00
 sta.b !t0
 lda.b !wfb
 and.w #$00ff
 ora.b !t0
 sta.w $4202
 ldx.w $0006,y
 lda.b !stp,x
 clc
 adc.w $0000,y
 sta.b !t2
 lda.b !wfb
 and.w #$00ff
 ldx.w $4216
 ora.w $000a,y
 sta.w $4202
 txa
 xba
 and.w #$00ff
 clc
 adc.w $0002,y
 clc
 adc.b !cfx
 sta.b !t0
 lda.b !wlb
 and.w #$00ff
 ldx.w $4216
 ora.w $000c,y
 sta.w $4202
 txa
 xba
 and.w #$00ff
 clc
 adc.w $0004,y
 clc
 adc.b !cfy
 cmp.w #200
 bcs .next
 sta.b !t1
 lda.w $4216
 xba
 and.w #$00ff
 eor.w #$ffff
 sec
 adc.b !t0
 cmp.w #248
 bcs .next
 sta.b !t0
 ldx.w $000e,y
 beq .small
 cpx.w #2
 beq .big
 cmp.w #240
 db $90,$03 : jmp .next
 lda.b !t1
 %store(!oil,!LARGE1)
 jmp .next
.small:
 lda.b !t1
 %store(!ois,!SMALL1)
 jmp .next
.big:
 cmp.w #224
 bcc +
 jmp .next
+
 lda.b !t1                     ; 32 x 32
 xba
 ora.b !t0
 ldx.b !oil
 cpx.w #!LARGE1-12
 bcc +
 jmp .next
+
 sta.w $0000,x
 clc
 adc.w #$0010
 sta.w $0004,x
 adc.w #$1000
 sta.w $000c,x
 sbc.w #$000f
 sta.w $0008,x
 lda.b !t2
 sta.w $0002,x
 inc a
 inc a
 sta.w $0006,x
 clc
 adc.w #$0020
 sta.w $000e,x
 dec a
 dec a
 sta.w $000a,x
 txa
 clc
 adc.w #16
 sta.b !oil
 jmp .next

; ---- behind everything: sun, moon, stars, clouds
SkyX:                          ; heading A x 16 -> dots from the left edge + 8. carry = not in view
 asl a
 asl a
 asl a
 asl a
 clc
 adc.w #1024+128
 clc
 adc.b !skb
-
 cmp.w #12288
 bcc +
 sbc.w #12288
 bra -
+
 cmp.w #2048+128
 bcs +
 lsr a
 lsr a
 lsr a
 clc
+
 rts
Sky:
 lda.w #12288
 sec
 sbc.b !yaw
 sta.b !skb
 lda.b !tod+1
 and.w #$00ff
 tay
 asl a
 tax
 lda.w SunY,y
 and.w #$00ff
 cmp.w #90
 bcs .moon
 sta.b !t1
 lda.w SunHd,x
 jsr SkyX
 bcs .moon
 sbc.w #31
 cmp.w #226
 bcs .moon
 sta.b !t0
 lda.b !t1
 clc
 adc.w #17
 clc
 adc.b !dlin
 xba
 and.w #$ff00
 ora.b !t0
 ldx.b !oil
 cpx.w #!LARGE1-12
 bcs .moon
 sta.w $0000,x
 clc
 adc.w #$0010
 sta.w $0004,x
 adc.w #$1000
 sta.w $000c,x
 sbc.w #$000f
 sta.w $0008,x
 lda.w #$0400|(!T_SUN)
 sta.w $0002,x
 inc a
 inc a
 sta.w $0006,x
 clc
 adc.w #$0020
 sta.w $000e,x
 dec a
 dec a
 sta.w $000a,x
 txa
 clc
 adc.w #16
 sta.b !oil
.moon:
 lda.b !tod+1
 and.w #$00ff
 tay
 asl a
 tax
 lda.w MoonY,y
 and.w #$00ff
 cmp.w #90
 db $90,$03 : jmp .clouds
 sta.b !t1
 lda.w MoonHd,x
 jsr SkyX
 bcs .stars
 sbc.w #16-1
 cmp.w #240
 bcs .stars
 sta.b !t0
 lda.b !t1
 clc
 adc.w #25
 xba
 ora.b !t0
 ldx.b !oil
 cpx.w #!LARGE1
 bcs .stars
 sta.w $0000,x
 lda.w #$0600|(!T_MOON)
 sta.w $0002,x
 inx
 inx
 inx
 inx
 stx.b !oil
.stars:
 ldy.w #23*2
-
 lda.w StarHd,y
 clc
 adc.b !skb
 cmp.w #12288
 bcc +
 sbc.w #12288
+
 cmp.w #1984
 bcs +
 lsr a
 lsr a
 lsr a
 sta.b !t0
 phy
 tya
 lsr a
 tay
 lda.w StarY,y
 and.w #$00ff
 clc
 adc.w #33
 xba
 ora.b !t0
 ldx.b !ois
 cpx.w #!SMALL1
 bcs ++
 sta.w $0000,x
 tya
 and.w #1
 clc
 adc.w #$0600|(!T_STAR)
 sta.w $0002,x
 inx
 inx
 inx
 inx
 stx.b !ois
++
 ply
+
 dey
 dey
 bpl -
.clouds:
 lda.b !frame                  ; they drift
 lsr a
 bcs ++
 lda.w !DRIFT
 inc a
 cmp.w #12288
 bcc +
 lda.w #0
+
 sta.w !DRIFT
++
 lda.w !DRIFT
 clc
 adc.b !skb
 cmp.w #12288
 bcc +
 sbc.w #12288
+
 sta.b !skb
 ldy.w #6*2
.cl:
 lda.w CloudHd,y
 clc
 adc.b !skb
 cmp.w #12288
 bcc +
 sbc.w #12288
+
 cmp.w #208*8
 bcs .cn
 lsr a
 lsr a
 lsr a
 sta.b !t0
 phy
 tya
 lsr a
 tay
 lda.w CloudY,y
 and.w #$00ff
 clc
 adc.w #33
 xba
 ora.b !t0
 ply
 ldx.b !oil
 cpx.w #!LARGE1-8
 bcs .cn
 sta.w $0000,x
 clc
 adc.w #16
 sta.w $0004,x
 adc.w #16
 sta.w $0008,x
 tya
 and.w #2
 sta.b !t0
 asl a
 adc.b !t0
 adc.w #$0a00|(!T_CLOUD)
 sta.w $0002,x
 inc a
 inc a
 sta.w $0006,x
 inc a
 inc a
 sta.w $000a,x
 txa
 clc
 adc.w #12
 sta.b !oil
.cn:
 dey
 dey
 bpl .cl
 rts

; ---- the name, four letters that sway
Logo:
 lda.b !mode
 and.w #$00ff
 beq +
 rts
+
 stz.b !t5
.let:
 lda.b !t5
 asl a
 asl a
 asl a
 sta.b !t0
 asl a
 asl a
 adc.b !t0                     ; 40 dots a letter
 adc.w #52
 sta.b !t0
 lda.b !t5
 asl a
 asl a
 asl a
 asl a
 asl a
 asl a
 asl a
 sta.b !t1
 lda.b !frame
 asl a
 asl a
 asl a
 clc
 adc.b !t1
-
 cmp.w #768
 bcc +
 sbc.w #768
 bra -
+
 asl a
 tax
 lda.w SinT,x
 %asr()
 %asr()
 %asr()
 %asr()
 %asr()
 %asr()
 %asr()
 clc
 adc.w #46
 sta.b !t1
 lda.b !t5
 asl a
 asl a
 clc
 adc.w #$3400|(!T_LOGO)
 sta.b !t2
 ldx.b !oil
 ldy.w #3
-
 lda.b !t1
 xba
 and.w #$ff00
 ora.b !t0
 sta.w $0000,x
 clc
 adc.w #16
 sta.w $0004,x
 lda.b !t2
 sta.w $0002,x
 inc a
 inc a
 sta.w $0006,x
 clc
 adc.w #$1e
 sta.b !t2
 lda.b !t1
 clc
 adc.w #16
 sta.b !t1
 txa
 clc
 adc.w #8
 tax
 dey
 bne -
 stx.b !oil
 inc.b !t5
 lda.b !t5
 cmp.w #4
 beq +
 jmp .let
+
 ldy.w #0                      ; ISLE OF SUNS
 ldx.b !ois
-
 lda.w TxIsle,y
 and.w #$00ff
 beq +
 clc
 adc.w #$3600|(!T_FONT)-32
 sta.w $0002,x
 tya
 asl a
 sta.b !t0
 asl a
 asl a
 adc.b !t0
 adc.w #69
 ora.w #102*256
 sta.w $0000,x
 inx
 inx
 inx
 inx
 iny
 bra -
+
 stx.b !ois
 rts

; ---- signs
ClearText:
 lda.w #$f0f0
 ldx.w #27*4
-
 sta.w !OAM+48,x
 dex
 dex
 dex
 dex
 bpl -
 stz.w !TT
 rts
Say:                           ; X = words, A = line. centred
 sta.b !t1
 stx.b !t2
 jsr ClearText
 ldx.b !t2
 ldy.w #0
-
 lda.w $0000,x
 and.w #$00ff
 beq +
 inx
 iny
 bra -
+
 tya
 asl a
 asl a
 eor.w #$ffff
 sec
 adc.w #128
 sta.b !t0
 lda.b !t1
 clc
 adc.w #16
 xba
 ora.b !t0
 sta.b !t0
 ldx.b !t2
 ldy.w #0
-
 lda.w $0000,x
 and.w #$00ff
 beq .end
 cmp.w #32
 beq +
 clc
 adc.w #$3600|(!T_FONT)-32
 sta.w !OAM+50,y
 lda.b !t0
 sta.w !OAM+48,y
 iny
 iny
 iny
 iny
+
 inx
 lda.b !t0
 clc
 adc.w #8
 sta.b !t0
 bra -
.end:
 lda.w #260
 sta.w !TT
 rts

Hud:
 lda.w #37*256+14
 sta.w !OAM
 lda.w #$3400|(!T_SEED16)
 sta.w !OAM+2
 lda.b !seedn
 and.w #$00ff
 ldx.w #0
-
 cmp.w #100
 bcc +
 sbc.w #100
 inx
 bra -
+
 stx.w !DIG
 ldx.w #0
-
 cmp.w #10
 bcc +
 sbc.w #10
 inx
 bra -
+
 stx.w !DIG+2
 clc
 adc.w #$3600|(!T_FONT)+16
 sta.w !OAM+14
 lda.w !DIG+2
 clc
 adc.w #$3600|(!T_FONT)+16
 sta.w !OAM+10
 lda.w !DIG
 clc
 adc.w #$3600|(!T_FONT)+16
 sta.w !OAM+6
 lda.w #42*256+30
 sta.w !OAM+4
 lda.w #42*256+38
 sta.w !OAM+8
 lda.w #42*256+46
 sta.w !OAM+12
 lda.w #37*256+198
 sta.w !OAM+16
 lda.w #$3400|(!T_STONE16)
 sta.w !OAM+18
 lda.b !stonen
 and.w #$00ff
 clc
 adc.w #$3600|(!T_FONT)+16
 sta.w !OAM+22
 lda.w #$3600|(!T_FONT)+15
 sta.w !OAM+26
 lda.w #$3600|(!T_FONT)+24
 sta.w !OAM+30
 lda.w #42*256+216
 sta.w !OAM+20
 lda.w #42*256+224
 sta.w !OAM+24
 lda.w #42*256+232
 sta.w !OAM+28
 lda.b !hearts
 and.w #$00ff
 asl a
 sta.b !t0
 ldy.w #0
 ldx.w #0
-
 lda.w HeartX,x
 sta.w !OAM+32,y
 lda.w #$3600|(!T_HEART)
 cpx.b !t0
 bcc +
 inc a
+
 sta.w !OAM+34,y
 iny
 iny
 iny
 iny
 inx
 inx
 cpx.w #8
 bne -
 rts
HeartX:
 dw 38*256+108,38*256+118,38*256+128,38*256+138

TxStart:
 db "PRESS START",0
TxIsle:
 db "ISLE OF SUNS",0
TxHello:
 db "HOLD X TO DRAG THE SUN",0
TxStone:
 db "SUN STONE!",0
TxAll:
 db "EVERY SEED IS FOUND!",0
TxCrab:
 db "A STONE GLOWS UP NORTH",0
TxOuch:
 db "BACK TO THE BEACH",0
TxEnd1:
 db "ALL EIGHT SUNS SHINE",0
TxEnd2:
 db "KITO THANKS YOU",0
TxEnd3:
 db "THE ISLAND IS YOURS",0
