; text.asm: English text engine (docs/re/text.md, "English engine").
; Every string is a page drawn at build time (tools/vwf.py). When it starts, its tiles are queued for VRAM; the game's
; text task then types it 8 pixels at a time, through the game's own tilemap queue ($03BA, written by $80:996F).
lorom

!upload = $1CE0         ; 8 free bytes (docs/re/text.md): source address, bank, VRAM word address, bytes left
!up_src = !upload
!up_bank = !upload+2
!up_vram = !upload+3
!up_size = !upload+5
!palette = !upload+7    ; the game clears this RAM at reset

!CODE_BANK = $A1        ; string codes; the tables in bank $93 and two LDA # in $92 point into it (tools/build.py)
!CHUNK = $0400         ; bytes a frame: a full line of text is $3C0
!PAGE_TILE = $00CE      ; first tile of the page buffer: $CE-$1BF, where the font had its kana
!PAGE_VRAM = $4000+(!PAGE_TILE*8)
!CELLS = 121            ; 4 lines of 30, and an empty one at tile $100: the game's labels and box clear use it as blank

org $92E574             ; text task: draw a cell, sleep X frames; again at once when Z is set
type:
    jsl step
    beq type
    nop #4
warnpc $92E57F

org $80908E             ; vblank: write the tilemap queue
    jsl flush

org $A08000
step:                   ; M and X are 16-bit
    php
    jsr draw
    plp
    lda $1C86
    beq .instant
    inc                 ; a cell is half as wide as a kana was: half the wait
    lsr
    tax
    rtl
.instant                ; no wait, unless the string is over or 10 cells wait: more don't fit in vblank with a !CHUNK
    lda $1C7A
    and #$00FF
    beq .one
    lda $03B8
    cmp #$0050
    bcs .one
    ldx #$0000
    rtl
.one
    ldx #$0001
    rtl

draw:                   ; one code of the string at $1C80
    rep #$20
    sep #$10
    lda $1C7A
    and #$00FF
    bne .active
    rts
.active
    lda $1C80
    sta $46
    ldx.b #!CODE_BANK
    stx $48
    ldy $1C7B
    bne .read
    stz !up_size        ; vblank may come in between: the size goes last
    lda [$46],y         ; header: tiles' address, bank, size
    sta !up_src
    iny #2
    lda [$46],y
    sta !up_bank
    iny
    ldx #$00
    stx !palette
    lda.w #!PAGE_VRAM
    sta !up_vram
    lda [$46],y
    sta !up_size
    iny #2
    sty $1C7B
.read
    lda [$46],y
    and #$00FF
    cmp #$00FF
    bne +
    jmp .line_end
+   cmp #$00F0
    bcs .control
    cmp #$00A0
    bcs .skip
    pha                 ; cell n: tiles PAGE_TILE+2n over +1
    asl
    adc.w #pairs
    ldx $03B8
    sta $03C0,x
    pla
    cmp.w #($100-!PAGE_TILE)/2
    lda $1C89
    and #$FF00
    bcc +
    ora #$0100          ; tiles from $100 on
+   ora !palette-1
    and #$FF00
    ora.w #bank(step)
    sta $03BC,x
    lda.w #$0102        ; 2 rows, 1 column
    sta $03BA,x
    lda $1C7C
    sta $03BE,x
    inc $1C7C
    txa
    clc
    adc #$0008
    and #$00FF
    sta $03B8
    bra .next
.skip                   ; A0+n: n blank cells
    sbc #$00A0
    clc
    adc $1C7C
    sta $1C7C
    bra .next
.control
    cmp #$00FA
    bcs .timing
    and #$0007          ; F0+n: palette n
    asl #2
    tax
    stx !palette
    bra .next
.timing
    bne +
    lda #$0004          ; FA: typed
    bra .set_wait
+   cmp #$00FC
    bcs +
    lda #$0000          ; FB: drawn at once
.set_wait
    sta $1C86
    bra .next
+   bne +
    lda #$0001          ; FC, FD, FE: 1, 15, 4 frames a cell from here on
    bra .set_speed
+   cmp #$00FE
    lda #$000F
    bcc .set_speed
    lda #$0004
.set_speed
    sta $1C8C
    bra .next
.line_end
    lda $1C7E
    clc
    adc #$0040
    sta $1C7E
    sta $1C7C
    ldx $1C85
    inx
    cpx $1C84
    bne +
    stz $1C7A           ; the last line: done
    rts
+   stx $1C85
.next
    sep #$20
    inc $1C7B
    rts

flush:                  ; after the tilemap, so a cleared box never shows the next page's tiles
    jsl $80996F
    php
    phb
    phk
    plb
    rep #$20
    sep #$10
    lda !up_size
    beq .done
    cmp.w #!CHUNK
    bcc +
    lda.w #!CHUNK
+   sta $4305
    pha
    lda !up_src
    sta $4302
    ldx !up_bank
    stx $4304
    lda.w #$1801
    sta $4300
    ldx #$80
    stx $2115
    lda !up_vram
    sta $2116
    ldx #$01
    stx $420B
    lda !up_src
    clc
    adc $01,s
    sta !up_src
    lda !up_size
    sec
    sbc $01,s
    sta !up_size
    pla
    lsr
    clc
    adc !up_vram
    sta !up_vram
.done
    plb
    plp
    rtl

pairs:                  ; low bytes of each cell's two tiles
    !n = 0
    while !n < !CELLS
        db !PAGE_TILE+(!n*2), !PAGE_TILE+(!n*2)+1
        !n #= !n+1
    endwhile
warnpc $A10000          ; $A1: string codes, $A2 on: page tiles (tools/build.py)
