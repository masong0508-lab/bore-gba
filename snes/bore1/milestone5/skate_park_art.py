"""Side-view skate park using the resident SNES 4bpp BG and OBJ character bank."""

import struct

from build_milestone6 import avatar_frame
from build_prototype import picture, planar, tile


# A 16x16 OBJ fetches its lower row 16 tile IDs after its upper row.
# These three poses use the blank space after the font and before the M2 props.
SKATE_ROLL, SKATE_OLLIE, SKATE_GRIND = 42, 44, 46
MOON = 41
(RAIL_END, RAIL_BEAM, RAIL_POST, SLAB, SLAB_JOINT, FINISH_LINE,
 FLAG_HEAD, FLAG_TAIL, FLAG_POLE, CURB) = range(48, 58)
ARROW, BOARD_RACK = 126, 127
(ROOF, PARAPET, WINDOWS, DARK_WINDOWS, FENCE_TOP, FENCE_BOTTOM,
 VERGE, CLOUD) = range(168, 176)
H_FLIP = 0x4000

PARK_TILES = {
    MOON:         '000dd000 00dd7d00 0ddd77d0 0dddd7d0 0dddddd0 00dddd00 000dd000 00000000',
    CLOUD:        '00000000 00000000 00000000 00055000 00555550 55555555 00000000 00000000',
    ROOF:         '00000000 00000000 00000000 00000000 00000000 00000000 55555555 44444444',
    PARAPET:      '00000000 00000000 00000000 00055000 00055000 00555500 55555555 44444444',
    WINDOWS:      '55555555 54455445 54455445 55555555 55555555 54455595 54455545 55555555',
    DARK_WINDOWS: '55555555 54455555 54455555 55555555 55555555 55555445 55555445 55555555',
    FENCE_TOP:    '44444444 55555555 05500005 50050050 05005500 00505500 00055050 00500505',
    FENCE_BOTTOM: '55000055 05500550 00555500 00555500 05500550 55000055 55225255 22222222',
    VERGE:        '22222222 22222222 25222252 55555555 00000000 00000000 00000000 00000000',
    RAIL_END:     '00c11111 0c999999 00555555 00094000 00094000 00094000 00094000 00599500',
    RAIL_BEAM:    '11111111 99999999 55555555 00000000 00000000 00000000 00000000 00000000',
    RAIL_POST:    '11111111 99999999 55555555 00094000 00094000 00094000 00094000 00599500',
    SLAB:         'cccccccc 99999999 44444444 44444444 44444444 44444444 44444444 44444444',
    SLAB_JOINT:   'cccccc99 99999949 44444454 44444454 44444544 44444544 44444544 44445444',
    FINISH_LINE:  '11115555 11115555 11115555 11115555 55551111 55551111 55551111 55551111',
    FLAG_HEAD:    '00cd0000 00c51155 00c51155 00c55511 00c55511 00c51155 00c51155 00c50000',
    FLAG_TAIL:    '00000000 11551100 11551100 55110000 55110000 11551100 11551100 00000000',
    FLAG_POLE:    '00c50000 00c50000 00c50000 00c50000 00c50000 00c50000 00c50000 00c50000',
    CURB:         '99999999 55555555 44444444 44444444 44444444 55555555 00000000 00000000',
    BOARD_RACK:   '22223222 23222222 17222271 27777772 22d22d22 22522522 25555552 22222232',
    ARROW:        'cccccccc 99999999 4444d444 4444dd44 4dddddd4 4444dd44 4444d444 44444444',
}

# Board, shoes, arms, and bent knees under the existing resident's right-facing head.
# Orange urethane wheels and the coral underside read against both the sky and steel.
POSES = {
    SKATE_ROLL: (0, 0, (
        '00000cccccc00000',
        '00007ccc7cca0000',
        '000d00777aad0000',
        '000000766a000000',
        '0000066006600000',
        '0000cc0000cc0000',
        '07dddddddddddd70',
        '000dd000000dd000',
    )),
    SKATE_OLLIE: (1, 1, (
        '000007ccc7cadd00',
        '000dd0777aa00000',
        '000d006660660000',
        '00000006600cc070',
        '000000cc00007dd0',
        '000000007dddd000',
        '007dddddd00d0000',
    )),
    SKATE_GRIND: (-1, 1, (
        '0dd777ccc7caddd0',
        '00000777aa000000',
        '0000666666600000',
        '0000660006600000',
        '000cc00000cc0000',
        '07dddddddddddd70',
        '000dd000000dd000',
    )),
}


def skate_tiles(data: bytes) -> bytes:
    """Install the course and loaner-board poses in unused resident tile slots."""
    tiles = bytearray(data)

    def install(index, pixels):
        pos = index * 32
        assert tiles[pos:pos+32] == bytes(32), f'Skate art tile {index} is in use'
        assert len(pixels) == 8 and all(len(row) == 8 for row in pixels)
        tiles[pos:pos+32] = planar(pixels)

    for index, graphic in PARK_TILES.items():
        install(index, picture(graphic))

    head = avatar_frame(1, 0)[:8]
    for base, (offset_x, offset_y, body) in POSES.items():
        pose = [[0] * 16 for _ in range(16)]
        for y, row in enumerate(head):
            for x, color in enumerate(row):
                if color:
                    pose[y+offset_y][x+offset_x] = color
        pose[8+offset_y:] = picture(' '.join(body))
        assert len(pose) == 16 and all(len(row) == 16 for row in pose)
        for dy in (0, 8):
            for dx in (0, 8):
                index = base + (dy//8)*16 + dx//8
                install(index, [row[dx:dx+8] for row in pose[dy:dy+8]])
    return bytes(tiles)


def skate_map() -> bytes:
    """Build the park's 32x32 BG1 tilemap."""
    cells = [0] * (32*32)

    def write(x, y, label):
        cells[y*32+x:y*32+x+len(label)] = map(tile, label)

    write(1, 1, 'BORE 1 / SKATE PARK')
    write(1, 2, 'COMBO')
    write(9, 2, '00')
    write(17, 2, 'BANKED')
    write(25, 2, '000')

    cells[7*32+22] = MOON
    for x, y in ((2, 8), (11, 7), (29, 9)):
        cells[y*32+x] = CLOUD
        cells[y*32+x+1] = CLOUD | H_FLIP

    # Roof heights and footprints leave gaps between the distant buildings.
    for left, width, roof_y in ((0, 3, 10), (5, 2, 9), (7, 3, 11), (12, 4, 10),
                                (17, 2, 8), (19, 2, 11), (23, 3, 10), (29, 3, 11)):
        for x in range(left, left+width):
            cells[roof_y*32+x] = PARAPET if x == left else ROOF
            for y in range(roof_y+1, 13):
                cells[y*32+x] = WINDOWS if (x+y) % 4 == 0 else DARK_WINDOWS

    for x in range(32):
        cells[13*32+x] = FENCE_TOP
        cells[14*32+x] = FENCE_BOTTOM
        cells[15*32+x] = VERGE
        cells[18*32+x] = SLAB_JOINT if x % 6 == 0 else SLAB
        cells[19*32+x] = CURB
    for x in (5, 6, 21, 22):
        cells[18*32+x] = ARROW

    rail = (RAIL_END, RAIL_BEAM, RAIL_BEAM, RAIL_POST, RAIL_BEAM, RAIL_BEAM, RAIL_END | H_FLIP)
    cells[17*32+12:17*32+19] = rail
    cells[13*32+27:13*32+29] = (FLAG_HEAD, FLAG_TAIL)
    for y in range(14, 18):
        cells[y*32+27] = FLAG_POLE
    cells[18*32+26:18*32+28] = (FINISH_LINE, FINISH_LINE)
    write(2, 20, 'START')
    write(13, 20, 'RAIL')
    write(24, 20, 'FINISH')

    write(2, 23, 'RIGHT ROLL')
    write(18, 23, 'A OLLIE')
    write(2, 25, 'HOLD X GRIND')
    write(18, 25, 'B EXIT')
    return struct.pack('<1024H', *cells)
