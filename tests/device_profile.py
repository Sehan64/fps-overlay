# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Measured expectations for device tests. These do not enable production backends."""
from dataclasses import dataclass
import re
import subprocess

from m5c_device import shell


@dataclass(frozen=True)
class Profile:
    name: str
    fingerprint: str
    width: int
    height: int
    density: int
    cell: int
    layout: str
    pointer: int

    @property
    def attachment(self):
        return f'tier=Profile layout={self.layout} pointerBase=Some({self.pointer})'

    @property
    def pill(self):
        return self.cell * 4

    def crop(self, x, y, cells, landscape=False):
        """Keep only the opaque interior of a circle or pill."""
        import io
        from PIL import Image

        raw = subprocess.check_output(['adb', 'exec-out', 'screencap', '-p'], timeout=15)
        screen = Image.open(io.BytesIO(raw)).convert('RGB')
        size = (self.width, self.height)
        assert screen.size == (size[::-1] if landscape else size), screen.size
        w, h = cells * self.cell, self.cell
        assert 0 <= x <= screen.width-w and 0 <= y <= screen.height-h
        crop = screen.crop((x, y, x+w, y+h))
        mid = (h - 1) / 2
        for j in range(h):
            for i in range(w):
                if max(mid-i, i-(w-1-mid), 0)**2 + (j-mid)**2 > (mid-1)**2:
                    crop.putpixel((i, j), (0, 0, 0))
        return crop

    def preflight(self):
        if not __debug__:
            raise RuntimeError('Device checks require Python assertions')
        actual = shell('getprop ro.build.fingerprint')
        if actual != self.fingerprint:
            raise RuntimeError(f'Expected {self.name} firmware {self.fingerprint}; got {actual}')
        assert 'uid=2000(shell)' in shell('id')
        assert shell('getenforce') == 'Enforcing'
        assert shell('getprop ro.product.cpu.abi') == 'arm64-v8a'
        assert shell('getprop ro.build.version.sdk') == '36'
        sdk_full = shell('getprop ro.build.version.sdk_full')
        assert sdk_full == '36.0' or (self == OPPO and sdk_full == '')
        page = int(shell('getconf PAGE_SIZE'))
        assert page in (4096, 16384)
        assert shell('dumpsys power | grep "^  mWakefulness="') == 'mWakefulness=Awake'
        for field, expected in [('size', f'{self.width}x{self.height}'), ('density', str(self.density))]:
            values = dict(re.findall(rf'^(Physical|Override) {field}: ([0-9x]+)$', shell('wm ' + field), re.M))
            assert values.get('Override', values.get('Physical')) == expected, values
        return page


INFINIX = Profile('infinix', 'Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys',
                  1224, 2720, 356, 125, 'Transsion16', 184)
OPPO = Profile('oppo', 'OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys',
               720, 1570, 320, 112, 'Aosp16/ColorOs16', 168)
