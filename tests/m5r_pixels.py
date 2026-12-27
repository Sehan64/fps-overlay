# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Check isolated draw trials in memory; never store the screen or its background."""
from hashlib import sha256
from io import BytesIO

from PIL import Image


COLORS = ((255, 0, 0), (0, 255, 0), (0, 0, 255), (255, 255, 0))


def _measure(crop):
    # Ignore the outermost pixel of each square. A color must match in
    # every channel, including opacity; averages can hide missing pixels.
    hits = []
    for index, color in enumerate(COLORS):
        x, y = index % 2 * 48, index // 2 * 48
        tile = crop.crop((x + 1, y + 1, x + 47, y + 47))
        hits.append(sum(count for count, rgba in tile.getcolors(46 * 46)
                        if rgba[3] == 255 and all(abs(a-b) <= 24 for a, b in zip(rgba, color))))
    return hits


def verify_pixels(png: bytes, size: tuple[int, int], phase: str) -> str:
    """Require the complete pattern at exactly the expected test position."""
    w, h = size
    # In landscape the native child still positions the layer relative to
    # the lower right of the logical display. Never rotate the screenshot.
    portrait_w, portrait_h = (h, w) if phase == 'landscape' else size
    expected = 'moved' if phase == 'landscape' else phase
    if (portrait_w < 384 or portrait_h < 640 or portrait_w >= portrait_h
            or expected not in ('shown', 'moved', 'removed')):
        raise ValueError(f'invalid display or phase: {size} {phase}')
    results = []
    try:
        with Image.open(BytesIO(png), formats=('PNG',)) as screen:
            if screen.size != size:
                raise ValueError(f'screenshot size {screen.size} != display {size}')
            for label, x, y in [('shown', 64, 192), ('moved', w-160, h-256)]:
                crop = screen.crop((x, y, x+96, y+96)).convert('RGBA')
                hits = _measure(crop)
                # A flat background may match one tile perfectly. Two or
                # more matching tiles suggest a stale or partially hidden layer.
                if label == expected:
                    valid = min(hits) >= 0.98 * 46 * 46
                else:
                    valid = sum(n >= 0.5 * 46 * 46 for n in hits) < 2
                if not valid:
                    raise ValueError(f'{phase}: unexpected pixels at ({x},{y}): {hits} / 2116')
                digest = sha256(crop.tobytes()).hexdigest()
                results.append(f'({x},{y}) matches={hits}/2116 rgba_sha256={digest}')
    except OSError as error:
        raise ValueError(f'invalid screenshot: {error}') from error
    return f'{phase}: ' + ' '.join(results)


def check_pixels():
    """Exercise the PNG decoder and both positions with synthetic frames."""
    size = (384, 640)
    first, second = (64, 192), (224, 384)

    def frame(*positions, colors=COLORS, background='black', display=size):
        screen = Image.new('RGB', display, background)
        for left, top in positions:
            for index, color in enumerate(colors):
                x, y = left + index % 2 * 48, top + index // 2 * 48
                screen.paste(color, (x, y, x+48, y+48))
        png = BytesIO()
        screen.save(png, 'PNG')
        return png.getvalue()

    shifted = tuple(tuple(235 if v else 8 for v in rgb) for rgb in COLORS)
    verify_pixels(frame(first), size, 'shown')
    verify_pixels(frame(second, colors=shifted), size, 'moved')
    verify_pixels(frame(background='red'), size, 'removed')
    wide = size[::-1]
    rotated = frame((480, 128), display=wide)
    verify_pixels(rotated, wide, 'landscape')
    for png, display, phase in [
        (frame(first), size, 'moved'), (frame(first, second), size, 'moved'),
        (frame(second), size, 'removed'), (frame(first, colors=COLORS[:2]), size, 'removed'),
        (frame((72, 192)), size, 'shown'), (frame(first, colors=COLORS[:3]), size, 'shown'),
        (frame(first), (384, 800), 'shown'), (b'bad PNG', size, 'removed'),
        (rotated, wide, 'moved'), (frame(second), size, 'landscape'),
        (frame(second), wide, 'landscape'), (frame(first, display=wide), wide, 'landscape'),
        (frame(first, (480, 128), display=wide), wide, 'landscape'),
        (frame((480, 127), display=(640, 383)), (640, 383), 'landscape'),
    ]:
        try:
            verify_pixels(png, display, phase)
        except ValueError:
            continue
        raise AssertionError(f'{phase}: invalid screenshot accepted')
    print('PASS M5r/M5t pixels: colors, movement, landscape, stale/partial layers, removal and screenshot errors')
