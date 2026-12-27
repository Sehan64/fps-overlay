# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Bind a successful child to the reports in its freshly allocated M5u stage."""
import json
from pathlib import Path

from m5c_device import ROOT
from m5j_device import ARTIFACTS, MILESTONES
from m5k_checks import ADAPTERS, report_flags
from m5u_artifacts import CALLBACKS, paths


def _text(path):
    if path.is_symlink() or not path.is_file() or not (data := path.read_text()).strip():
        raise ValueError(f'missing or empty evidence: {path}')
    return data


def _report(path, **expected):
    data = json.loads(_text(path))
    if not isinstance(data, dict) or not data or any(data.get(k) != v for k, v in expected.items()):
        raise ValueError(f'incomplete or mismatched evidence: {path}')
    return data


def check(stage: str, folder: Path, sdk: str, identity: tuple, hashes: dict[str, str],
          *, recorded_folder: Path | None = None) -> tuple[Path, ...]:
    """Check provenance and completeness, returning local directories for offline review.

    A copied run's recorded prefix is only for comparing metadata. Always
    locate reports relative to the stage folder supplied by the caller.
    """
    folder = folder.resolve()
    fingerprint, page, _ = identity

    def directory(mode):
        found = list(folder.glob(f'{mode}-{sdk}-*'))
        if len(found) != 1 or found[0].is_symlink() or not found[0].is_dir():
            raise ValueError(f'expected exactly one {mode} report directory in {folder}')
        return found[0]

    def sha(path):
        return hashes[path.relative_to(ROOT).as_posix()]

    def imports(path, artifact):
        _report(path, sdk=sdk, fingerprint=fingerprint, page_size=page, artifact_sha256=sha(artifact))

    try:
        if stage == 'terminal':
            out = directory(MILESTONES[sdk].lower())
            for name, artifact in ARTIFACTS.items():
                imports(out / f'{name}.json', artifact)
            _report(out / 'transaction.json')
            if sdk in ('33', '34'):
                _report(out / 'buffer.json')
            if sdk == '33':
                _report(out / 'android13.json')
            for name in ('compat.txt', 'default.log', 'terminal.log', 'default.maps', 'terminal.maps'):
                _text(out / name)
            return (out,)

        if stage in ('control', 'switches', 'recovery'):
            out = directory('m5n')
            build = f'{fingerprint} sdk={sdk} page={page} mode={stage}\nprobe sha256={sha(CALLBACKS)}\n'
            if sdk != '33' or _text(out / 'build.txt') != build:
                raise ValueError('wrong callback target, mode or probe')
            for name in (('killed', 'restart') if stage == 'recovery' else (stage,)):
                _text(out / f'{name}.trace')
            return (out,)

        adapter = ADAPTERS[sdk]
        mode = {'move': 'm5r', 'stress': 'm5s', 'rotation': 'm5t'}[stage]
        out, exports, factory = directory(mode), directory(adapter.milestone.lower()), directory('m5q')
        groups = paths(sdk)
        native = {p.name: sha(p) for p in groups[stage] if p.suffix != '.json'}
        prefix = folder.relative_to(ROOT) if recorded_folder is None else recorded_folder
        draw = dict(sha256=sha(adapter.candidate), exports=str(prefix / exports.name),
                    factory=str(prefix / factory.name))
        _report(out / 'run.json', mode=mode, identity=list(identity), sdk=sdk,
                variant=adapter.variant, native=native, draw=draw)
        imports(exports / 'imports.json', adapter.candidate)
        for name in report_flags(adapter).keys() - {'imports'}:
            _report(exports / f'{name}.json')
        trial = _report(factory / 'run.json', identity=list(identity), active=True)
        for path in groups['factory']:
            if path.suffix != '.json' and trial['manifest'][path.name] != sha(path):
                raise ValueError(f'wrong factory artifact: {path}')
            if path.name == 'trial':
                imports(factory / 'imports.json', path)
        _report(factory / 'markers.json')
        if not _report(factory / 'result.json', exit=0, stderr='')['stdout']:
            raise ValueError('empty factory result')
        _text(out / 'stdout')
        errors = out / 'stderr'
        if errors.is_symlink() or errors.read_bytes():
            raise ValueError('unexpected graphics stderr')
        result = _report(out / 'result.json')
        if stage == 'move':
            complete = len(result['screenshots']) == 3
        elif stage == 'stress':
            complete = (result['presented'] == 1200 and result['drains'] == 20
                        and len(_text(out / 'cycles.jsonl').splitlines()) == 20)
        else:
            _report(out / 'rotation.json')
            complete = result['drained'] is True and result['restored'] is True and len(result['frames']) == 3
        if not complete:
            raise ValueError(f'incomplete {stage} trial')
        return out, exports, factory
    except (OSError, KeyError, TypeError) as error:
        raise ValueError(f'incomplete {stage} evidence: {error}') from error
