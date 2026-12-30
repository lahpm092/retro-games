; sound driver, SPC700. seven parts and one voice for noises. two sets of parts, day and night, share the bars: the hour picks one at every bar line
norom
arch spc700
incsrc "../build/music.inc"
org $000000
base $0200
!seq = $00
!tk = $01          ; tick in the bar
!bar = $02
!night = $03
!kon = $04
!kof = $05
!p = $06           ; pointer, 2
!v = $08           ; voice
!r = $09           ; its first register
!a = $0a
!b = $0b
!n = $0c
!mute = $0d        ; the lead bows out for a fanfare
!set = $0e
!pL = $10
!pH = $18
!wt = $20
!du = $28
!in = $30
!vo = $38
!lg = $40
macro dsp(r,v)
 mov $f2,#<r>
 mov $f3,#<v>
endmacro
start:
 clrp
 mov x,#$ef
 mov sp,x
 mov a,#0
 mov x,#0
.z:
 mov (x+),a
 cmp x,#$e0
 bne .z
 %dsp($6c,$20)
 %dsp($5c,$ff)
 %dsp($0c,$58)
 %dsp($1c,$58)
 %dsp($2c,$00)
 %dsp($3c,$00)
 %dsp($2d,$00)
 %dsp($3d,$00)
 %dsp($4d,!ECHO)
 %dsp($5d,!DIR>>8)
 %dsp($6d,$d8)
 %dsp($7d,$05)
 %dsp($0d,$38)
 %dsp($0f,$50)
 %dsp($1f,$18)
 %dsp($2f,$0c)
 %dsp($3f,$06)
 %dsp($4f,$04)
 %dsp($5f,$02)
 %dsp($6f,$00)
 %dsp($7f,$00)
 mov a,#0                      ; silence where the echo lives
 mov y,#0
 mov !p,#0
 mov !p+1,#$d8
.e:
 mov (!p)+y,a
 inc y
 bne .e
 inc !p+1
 mov x,!p+1
 cmp x,#$ff
 bne .e
 %dsp($6c,$00)
 %dsp($2c,$1e)
 %dsp($3c,$1e)
 %dsp($5c,$00)
 mov $fa,#!TEMPO
 mov $f1,#1
 mov !seq,$f4
 mov $f4,!seq
 mov $f5,#$a5
main:
 mov a,$f6
 mov !night,a
 mov a,$f4
 cmp a,!seq
 beq .t
 mov !seq,a
 mov a,$f5                     ; a noise: its own little tune on voice 7
 asl a
 mov x,a
 mov a,Sfx-2+x
 mov !pL+7,a
 mov a,Sfx-1+x
 mov !pH+7,a
 mov !wt+7,#1
 mov !lg+7,#0
 mov $f4,!seq
.t:
 mov a,$fd
 beq main
.again:
 push a
 call tick
 pop a
 dec a
 bne .again
 bra main

tick:
 mov !kon,#0
 mov !kof,#0
 mov a,!tk
 bne .run
 ; a new bar: seven pointers from the order list
 mov a,!night
 beq +
 mov a,#14
+
 mov !set,a
 mov y,!bar
 mov a,#28
 mul ya
 movw !p,ya
 mov a,#Order&$ff
 mov y,#Order>>8
 addw ya,!p
 movw !p,ya
 mov a,!set
 mov y,#0
 addw ya,!p
 movw !p,ya
 mov y,#0
 mov x,#0
.ptr:
 mov a,(!p)+y
 mov !pL+x,a
 inc y
 mov a,(!p)+y
 mov !pH+x,a
 inc y
 mov a,#1
 mov !wt+x,a
 inc x
 cmp x,#7
 bne .ptr
.run:
 inc !tk
 cmp !tk,#96
 bne +
 mov !tk,#0
 inc !bar
 cmp !bar,#!BARS
 bne +
 mov !bar,#0
+
 mov !v,#0
.voice:
 mov x,!v
 mov a,!pH+x
 beq .nextv
 dec !wt+x
 bne .nextv
 call parse
.nextv:
 inc !v
 cmp !v,#8
 bne .voice
 mov a,!kof
 beq +
 mov $f2,#$5c
 mov $f3,a
+
 mov a,!kon
 beq +
 mov $f2,#$5c
 mov $f3,#0
 mov $f2,#$4c
 mov $f3,a
+
 ret

parse:
 mov a,!pL+x
 mov !p,a
 mov a,!pH+x
 mov !p+1,a
 mov a,x
 xcn a
 mov !r,a
.more:
 mov y,#0
 mov a,(!p)+y
 incw !p
 cmp a,#$ff
 bne +
 mov a,#0
 mov !pH+x,a
 ret
+
 cmp a,#$fe                    ; slide: the next notes only move the pitch
 bne +
 mov a,#1
 mov !lg+x,a
 bra .more
+
 cmp a,#$e0
 bcc +
 and a,#$1f
 asl a
 asl a
 mov !vo+x,a
 bra .more
+
 cmp a,#$c0
 bcc +
 and a,#$1f
 mov !in+x,a
 mov a,#0
 mov !lg+x,a
 bra .more
+
 cmp a,#$80
 bcc +
 and a,#$3f
 mov !du+x,a
 bra .more
+
 cmp a,#$60
 beq .hold
 cmp a,#$61
 bne .note
 mov a,bits+x
 or a,!kof
 mov !kof,a
.hold:
 bra .done
.note:
 mov !n,a
 mov y,!in+x                   ; pitch = its instrument's table + 2 x note
 mov a,InsPL+y
 clrc
 adc a,!n
 mov !a,a
 mov a,InsPH+y
 adc a,#0
 mov !b,a
 mov a,!a
 clrc
 adc a,!n
 mov !a,a
 mov a,!b
 adc a,#0
 mov !b,a
 mov a,!r
 or a,#2
 mov $f2,a
 mov y,#0
 mov a,(!a)+y
 mov $f3,a
 inc $f2
 inc y
 mov a,(!a)+y
 mov $f3,a
 mov a,!lg+x
 cmp a,#2
 beq .done
 asl a                         ; the first note of a slide still strikes
 mov !lg+x,a
 mov y,!in+x
 mov $f2,!r
 mov a,InsL+y
 push y
 mov y,!vo+x
 mul ya
 mov a,y
 asl a
 mov $f3,a
 pop y
 inc $f2
 mov a,InsR+y
 push y
 mov y,!vo+x
 mul ya
 mov a,y
 asl a
 mov $f3,a
 pop y
 mov a,!r
 or a,#4
 mov $f2,a
 mov a,InsS+y
 mov $f3,a
 inc $f2
 mov a,InsA+y
 mov $f3,a
 inc $f2
 mov a,InsD+y
 mov $f3,a
 mov a,bits+x
 or a,!kon
 mov !kon,a
.done:
 mov a,!du+x
 mov !wt+x,a
 mov a,!p
 mov !pL+x,a
 mov a,!p+1
 mov !pH+x,a
 ret
bits:
 db 1,2,4,8,16,32,64,128
incsrc "../build/music.asm"
