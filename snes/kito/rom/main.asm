; KITO - ISLE OF SUNS. stock Super Nintendo, HiROM + FastROM, 4 MB, no add-on chip.
; bank $C0 is this file. everything else is worked out by gen/romdata.py
hirom
math pri on
warnings disable Wfeature_deprecated
incsrc "../build/defs.inc"
incsrc "vars.asm"
macro a8()
 sep #$20
endmacro
macro a16()
 rep #$20
endmacro
macro dma(ch,mode,reg,src,bank,len)       ; 8-bit A, 16-bit X, DB $80
 lda.b #<mode>
 sta.w $4300+(<ch>*16)
 lda.b #<reg>
 sta.w $4301+(<ch>*16)
 ldx.w #<src>
 stx.w $4302+(<ch>*16)
 lda.b #<bank>
 sta.w $4304+(<ch>*16)
 ldx.w #<len>
 stx.w $4305+(<ch>*16)
endmacro

; where does the time go: beam positions for tools/prof.py, only with -DPROBE=1
macro probe(n)
if defined("PROBE")
 lda.w $2137
 lda.w $213d
 sta.w $04a0+(<n>*2)
 lda.w $213d
 and.b #1
 sta.w $04a1+(<n>*2)
endif
endmacro
macro probew(n)
if defined("PROBE")
 sep #$20
 %probe(<n>)
 rep #$20
endif
endmacro
macro probe2(n)                ; painter: frame counter and line
if defined("PROBE")
 sei
 lda.b !frame
 sta.w $04b0+<n>-8
 lda.b !lost
 sep #$20
 lda.w $2137
 lda.w $213d
 sta.w $04b2+<n>-8
 lda.w $213d
 and.b #1
 sta.w $04b3+<n>-8
 cli
 rep #$20
endif
endmacro
org $C08000
Reset0:
 sei
 clc
 xce
 jml Reset
warnpc $C08040
org $C08040
ExitR:
 jmp ExitRender
Irq0:
 jml Frame
Nmi0:
 rti

Reset:
 rep #$38
 ldx.w #$01ff
 txs
 lda.w #0
 tcd
 sep #$20
 lda.b #$80
 pha
 plb
 lda.b #$01
 sta.w $420d
 stz.w $4200
 lda.b #$8f
 sta.w $2100
 stz.w $420b
 stz.w $420c
 ; clear the low 8 KB (but the stack) and 64 KB of $7e, $7f through the write port
 ldx.w #$2101
-
 stz.w $0000,x
 inx
 cpx.w #$2134
 bne -
 rep #$20
 ldx.w #$00fe
-
 stz.b $00,x
 dex
 dex
 bpl -
 ldx.w #$1dfe
-
 stz.w $0200,x
 dex
 dex
 bpl -
 sep #$20
 ldx.w #$2000
 stx.w $2181
 stz.w $2183
 %dma(0,$08,$80,Zero,Zero>>16,$e000)
 lda.b #1
 sta.w $420b
 ; video ram: all zero, then the codebook into the high bytes of words 0-$3fff
 lda.b #$80
 sta.w $2115
 ldx.w #0
 stx.w $2116
 %dma(0,$09,$18,Zero,Zero>>16,0)
 lda.b #1
 sta.w $420b
 ldx.w #0
 stx.w $2116
 %dma(0,$00,$19,!Tiles7,!Tiles7>>16,$4000)
 lda.b #1
 sta.w $420b
 ; mode 7 with its second layer: bit 7 of a dot lifts it in front of the hero
 lda.b #$07
 sta.w $2105
 stz.w $211a                   ; beyond the picture's edge comes its other edge: land next to land
 lda.b #$40
 sta.w $2133
 lda.b #$13
 sta.w $212c
 lda.b #$02                    ; sprites: 8x8 and 16x16, tiles at word $4000
 sta.w $2101
 stz.w $211b
 stz.w $211b
 stz.w $211e
 stz.w $211e
 lda.b #$02                    ; shade is half see-through, and eight dots at each edge stay black
 sta.w $2130
 lda.b #$42
 sta.w $2130
 lda.b #$50
 sta.w $2131
 lda.b #$03
 sta.w $212d
 lda.b #$20
 sta.w $2125
 lda.b #8
 sta.w $2126
 lda.b #247
 sta.w $2127
 lda.b #$e0
 sta.w $2132
 lda.b #$80
 sta.w $2115
 ldx.w #$4000                  ; sprite pictures
 stx.w $2116
 %dma(0,$01,$18,0,!B_OBJ,$4000)
 lda.b #1
 sta.w $420b
 jsr SoundBoot
 jsr GameInit
 ; tables that HDMA reads
 lda.b #32
 sta.w !HBri
 lda.b #$80
 sta.w !HBri+1
 sta.w !HBri+7
 lda.b #127
 sta.w !HBri+2
 lda.b #25
 sta.w !HBri+4
 lda.b #1
 sta.w !HBri+6
 stz.w !HBri+8
 lda.b #32+!HORL
 sta.w !HD
 stz.w !HD+1
 stz.w !HD+2
 lda.b #1
 sta.w !HD+3
 stz.w !HD+6
 %dma(1,$00,$00,!HBri,$7e,0)
 %dma(2,$03,$21,!Sky0,!Sky0>>16,0)
 %dma(3,$03,$1c,!Warp0,!Warp0>>16,0)
 %dma(4,$02,$1e,!HD,$7e,0)
 lda.b #193
 sta.w $4209
 stz.w $420a
 stz.w $4207
 stz.w $4208
 lda.b #$21
 sta.w $4200
 lda.w $4211
 cli
Main:
 rep #$30
 jsr Render
 jmp Main

incsrc "engine.asm"
incsrc "things.asm"
incsrc "game.asm"
incsrc "sound.asm"
incsrc "../build/tables.inc"
incsrc "../build/tables2.inc"
Zero:
 dw 0

org $C0FFB0
 db "KI","KITO",0,0,0,0,0,0,0,0,0,0
org $C0FFC0
 db "KITO ISLE OF SUNS    "
 db $31,$00,$0c,$00,$01,$33,$00
 dw $ffff,$0000
org $C0FFE4
 dw Nmi0,Nmi0,Nmi0,Nmi0,Nmi0,Irq0
org $C0FFF4
 dw Nmi0,Nmi0,Nmi0,Nmi0,Reset0,Irq0
