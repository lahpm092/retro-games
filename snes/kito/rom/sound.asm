; ------------------------------------------------------------------ sound, console side
SoundBoot:                     ; hand the block to the sound chip through its start-up program. 8-bit A
 rep #$20
 lda.w #$bbaa
-
 cmp.w $2140
 bne -
 lda.l !Spc
 tay                           ; bytes to send
 lda.w #$0200
 sta.w $2142
 sep #$20
 lda.b #1
 sta.w $2141
 lda.b #$cc
 sta.w $2140
-
 cmp.w $2140
 bne -
 ldx.w #0
.byte:
 lda.l !Spc+2,x
 sta.w $2141
 txa
 sta.w $2140
-
 cmp.w $2140
 bne -
 inx
 dey
 bne .byte
 rep #$20
 lda.w #$0200
 sta.w $2142
 sep #$20
 stz.w $2141
 txa
 clc
 adc.b #2
 bne +
 inc a
+
 sta.w $2140
 sta.w !SNC
-
 lda.w $2141                   ; the driver says hello
 cmp.b #$a5
 bne -
 stz.w $2142
 rts

SoundTick:                     ; once a frame: is it night, and does anything make a noise? 8-bit A
 lda.b !tod+1
 sec
 sbc.b #50
 cmp.b #156
 lda.b #0
 adc.b #0
 sta.w $2142
 lda.b !sfx
 beq .r
 sta.w $2141
 stz.b !sfx
 inc.w !SNC
 lda.w !SNC
 sta.w $2140
.r:
 rts
