# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Exercise the M6l release, including a clean extraction and rejected updates."""
from hashlib import sha256
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import release


def refused(action):
    try:
        action()
    except ValueError:
        return
    raise AssertionError('accepted a changed release')


def check(work):
    original = release.OUTPUT
    archive = original / release.ARCHIVE
    subprocess.run(['sha256sum', '-c', archive.name + '.sha256'], cwd=original, check=True)
    with ZipFile(archive) as z:
        assert len(z.namelist()) == 8 and set(z.namelist()) == {
            'fps-overlay', 'fps-overlay-v1', 'inventory.json', 'SHA256SUMS',
            'install.sh', 'fps_overlay.sh', 'THIRD-PARTY.txt', 'README.md'}
        z.extractall(work)
    subprocess.run(['sha256sum', '-c', 'SHA256SUMS'], cwd=work, check=True)
    for name in ('fps-overlay', 'fps-overlay-v1'):
        path = work / name
        path.chmod(0o700)
        version = 2 if name == 'fps-overlay' else 1
        result = subprocess.run([path, '--compat'], cwd=work, text=True, capture_output=True,
                                timeout=15, check=True)
        assert not result.stderr and f'package={version} abi=4 full=true draw=true' in result.stdout
        assert ('inventory=13 eligibleMask=7 offlineMask=8184' in result.stdout) == (version == 2)
    print('PASS extracted v2 and rollback passive inspection', flush=True)

    def assemble():
        return release.published_files(work)

    files = assemble()
    assert files[archive.name] == archive.read_bytes()
    directory = work / 'out'
    release.publish(directory, files)
    release.publish(directory, files)
    for name in ('fps-overlay', 'fps-overlay-v1', 'inventory.json', 'install.sh', 'fps_overlay.sh'):
        path = work / name
        data = path.read_bytes()
        path.write_bytes(data[:-1])
        refused(assemble)
        path.write_bytes(data)
    print('PASS reproducible ZIP; modified executables, inventory and shell scripts rejected')
    extra = directory / 'personal.log'
    extra.write_bytes(b'local file')
    refused(lambda: release.publish(directory, files))
    assert extra.read_bytes() == b'local file'
    extra.unlink()
    (directory / 'install.sh').write_bytes(b'changed')
    refused(lambda: release.publish(directory, files))
    assert (directory / 'install.sh').read_bytes() == b'changed'
    assert sha256((directory / archive.name).read_bytes()).digest() == sha256(archive.read_bytes()).digest()
    print('PASS extra files and modified installer prevent reuse; prior archive preserved')


if __name__ == '__main__':
    with TemporaryDirectory(dir=release.ROOT / 'target') as tmp:
        check(Path(tmp))
