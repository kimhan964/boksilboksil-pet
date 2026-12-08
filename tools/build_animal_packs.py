"""Package installed Godot 4.7 packs locally; never patch or upload the input.

Uses the PCK v4 layout from build_small_packs.py/hotpatch_pack.py, without
their historical source overlays, art conversion or publication behavior.
"""
import argparse
import hashlib
import json
import re
import shutil
import struct
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def read_table(path):
    with path.open('rb') as stream:
        header = stream.read(128)
        if len(header) != 128 or struct.unpack_from('<6I', header) != (0x43504447, 4, 4, 7, 2, 2):
            raise ValueError(f'Unsupported PCK (requires unencrypted Godot 4.7.2 v4): {path}')
        base, directory = struct.unpack_from('<QQ', header, 24)
        if not 128 <= base <= directory < path.stat().st_size:
            raise ValueError(f'Invalid PCK directory: {path}')
        stream.seek(directory)
        count = struct.unpack('<I', stream.read(4))[0]
        entries = {}
        for _ in range(count):
            length = struct.unpack('<I', stream.read(4))[0]
            if not 0 < length <= 65536:
                raise ValueError('Invalid resource name length')
            name = stream.read(length).rstrip(b'\0').decode('utf-8')
            offset, size, digest, flags = struct.unpack('<QQ16sI', stream.read(36))
            if name in entries or flags or base + offset + size > directory:
                raise ValueError(f'Invalid PCK resource: {name}')
            entries[name] = (base + offset, size, digest)
    return header, entries


def resource(path, entry):
    offset, size, digest = entry
    with path.open('rb') as stream:
        stream.seek(offset)
        data = stream.read(size)
    if len(data) != size or hashlib.md5(data).digest() != digest:
        raise ValueError(f'Resource digest mismatch: {path} at {offset}')
    return data


def write_pack(target, source, entries, header):
    header = bytearray(header)
    struct.pack_into('<Q', header, 24, 128)
    table = []
    with target.open('xb') as stream:
        stream.write(header)
        for name, entry in sorted(entries.items()):
            data = resource(source, entry)
            stream.write(b'\0' * (-stream.tell() % 32))
            offset = stream.tell() - 128
            stream.write(data)
            table.append((name, offset, len(data), hashlib.md5(data).digest()))
        stream.write(b'\0' * (-stream.tell() % 32))
        directory = stream.tell()
        stream.write(struct.pack('<I', len(table)))
        for name, offset, size, digest in table:
            encoded = name.encode('utf-8')
            encoded += b'\0' * (-len(encoded) % 4)
            stream.write(struct.pack('<I', len(encoded)) + encoded + struct.pack('<QQ16sI', offset, size, digest, 0))
        struct.pack_into('<Q', header, 32, directory)
        stream.seek(0)
        stream.write(header)


def owner(name, ids):
    parts = name.removeprefix('res://').split('/')
    if len(parts) >= 3 and parts[0] == 'assets':
        if parts[1] == 'rabbit-frame-pilot-v9':
            return 'rabbit'
        if parts[2] in ids:
            return parts[2]
    return None


def describe(path):
    return {'file': path.name, 'size': path.stat().st_size, 'sha256': sha(path)}


def build(source, output, version, product='복슬복슬펫', pack_dir=None):
    source = source.resolve()
    base = source / 'DesktopFriends.pck' if source.is_dir() else source
    pack_dir = (pack_dir or base.parent / 'animal-packs').resolve()
    output = output.resolve()
    if output == base.parent or output.is_relative_to(pack_dir) or output.is_relative_to(base.parent):
        raise ValueError('Output must be outside the input runtime and animal-packs directory')
    for label in (version, product):
        if not re.fullmatch(r'[\w.-]+', label) or label in ('.', '..'):
            raise ValueError('Product and version must be safe filename components')
    if output.exists() and any(output.iterdir()):
        raise ValueError('Output must be empty; existing outputs are never overwritten')
    header, table = read_table(base)
    catalog = resource(base, table['scripts/animal_catalog.gd']).decode('utf-8-sig')
    match = re.search(r'const\s+IDS\s*=\s*(\[[^\]]+\])', catalog)
    ids = json.loads(match.group(1)) if match else []
    if len(ids) != 16 or len(set(ids)) != 16 or any(not re.fullmatch('[a-z_]+', x) for x in ids):
        raise ValueError('Expected 16 unique species IDs in runtime animal_catalog.gd')
    embedded = json.loads(resource(base, table['assets/animal-packs.json']))
    inputs = {base: sha(base)}
    plans = {}
    # Preflight every source and required manifest before creating outputs.
    for species in ids:
        spec = embedded.get('animals', {}).get(species)
        if spec:
            if Path(spec['file']).name != spec['file']:
                raise ValueError('Unsafe source pack filename')
            path = pack_dir / spec['file']
            digest = sha(path)
            if path.stat().st_size != spec['size'] or digest != spec['sha256']:
                raise ValueError(f'Installed manifest mismatch: {species}')
            inputs[path] = digest
            _, entries = read_table(path)
            if any(owner(n, ids) != species for n in entries):
                raise ValueError(f'Unexpected shared/other-species resource in {path}')
        else:
            path = base
            entries = {n: e for n, e in table.items() if owner(n, ids) == species}
        walk = 'assets/rabbit-frame-pilot-v9/manifest.json' if species == 'rabbit' else f'assets/walk-v14/{species}/manifest.json'
        required = [f'assets/species-v3/{species}/manifest.json', walk]
        if not entries or any(n not in entries for n in required):
            raise ValueError(f'Missing species resources: {species}')
        for entry in entries.values():
            resource(path, entry)
        plans[species] = (path, entries, required)
    output.mkdir(parents=True, exist_ok=True)
    report = {'schema_version': 1, 'product': product, 'version': version,
              'base': describe(base), 'default_in_base': embedded.get('default'),
              'delivery': '/api/game/pet-pack?animal=<id>', 'animals': {}}
    sums = []
    for species, (path, entries, required) in plans.items():
        target = output / f'pet-{species}.pck'
        if path == base:
            write_pack(target, base, entries, header)
        else:
            shutil.copyfile(path, target)  # Preserve exact runtime manifest hashes.
        _, written = read_table(target)
        for entry in written.values():
            resource(target, entry)
        archive = output / f'{product}-{version}-{species}.zip'
        readme = (f'{product} {version} — {species}\n\n'
                  f'기본 게임을 별도로 설치하고 게임을 종료하세요.\n'
                  f'pet-{species}.pck를 DesktopFriends.exe 옆 animal-packs 폴더에 넣으세요.\n'
                  '다시 실행하고 구매 계정을 연결하세요. 동물 1종 이용권은 2,900원이며 파일만으로 권한이 부여되지 않습니다.\n'
                  '구매 다운로드는 홈페이지 인증 경로로만 제공합니다. 재배포하지 마세요.\n')
        with zipfile.ZipFile(archive, 'x', zipfile.ZIP_DEFLATED, compresslevel=6) as zipped:
            zipped.write(target, target.name)
            zipped.writestr('INSTALL.txt', readme.encode('utf-8'))
        with zipfile.ZipFile(archive) as zipped:
            if zipped.testzip() is not None or hashlib.sha256(zipped.read(target.name)).hexdigest() != sha(target):
                raise ValueError(f'ZIP verification failed: {archive}')
        pack_info, zip_info = describe(target), describe(archive)
        report['animals'][species] = {**pack_info, 'zip': zip_info,
            'required_paths': ['res://' + n for n in required],
            'source': 'base-extraction' if path == base else 'byte-identical-copy'}
        sums.extend(f"{info['sha256']}  {info['file']}" for info in (pack_info, zip_info))
        print(f'VERIFIED {species}: {pack_info["size"]} bytes', flush=True)
    if any(sha(path) != digest for path, digest in inputs.items()):
        raise ValueError('Input changed during build; discard this output and retry with a stable input')
    report['inputs_unchanged'] = True
    manifest = output / 'manifest.json'
    manifest.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    sums.append(f'{sha(manifest)}  manifest.json')
    (output / 'SHA256SUMS.txt').write_text('\n'.join(sums) + '\n', encoding='utf-8')
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', type=Path, required=True, help='Runtime folder or base PCK')
    parser.add_argument('--output', type=Path, required=True, help='New or empty output folder')
    parser.add_argument('--version', required=True, help='Explicit artifact label; does not change runtime version')
    parser.add_argument('--product', default='복슬복슬펫')
    parser.add_argument('--pack-dir', type=Path, help='Defaults to animal-packs next to base PCK')
    args = parser.parse_args()
    build(args.input, args.output, args.version, args.product, args.pack_dir)


if __name__ == '__main__':
    main()
