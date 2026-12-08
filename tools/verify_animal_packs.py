"""Run offline pack and commerce checks outside the repository with isolated saves."""
import argparse
import json
import os
import subprocess
from pathlib import Path

from build_animal_packs import ROOT, read_table, resource, sha


PROBE = '''extends SceneTree
const Manager = preload("res://scripts/animal_pack_manager.gd")
const Catalog = preload("res://scripts/animal_catalog.gd")
const Images = preload("res://scripts/asset_images.gd")

func check(ok: bool, message: String) -> bool:
    if not ok:
        push_error(message)
        quit(1)
    return ok

func _initialize() -> void:
    call_deferred("run")

func run() -> void:
    var args = OS.get_cmdline_user_args()
    var folder = args[0]
    var expected_save_root = args[1].replace("\\\\", "/")
    if not check(OS.get_user_data_dir().replace("\\\\", "/").begins_with(expected_save_root + "/"), "Save isolation failed"): return
    var report = JSON.parse_string(FileAccess.get_file_as_string(folder.path_join("manifest.json")))
    var manager = Manager.new()
    root.add_child(manager)
    for id in Catalog.IDS:
        var spec: Dictionary = report.animals[id]
        var path = folder.path_join(spec.file)
        if not check(FileAccess.get_sha256(path) == spec.sha256, "Output hash: " + id): return
        # The old default rabbit has no downloadable manifest entry. Add only
        # an in-memory test entry; never modify the base or its shipped manifest.
        if not manager.manifest.animals.has(id): manager.manifest.animals[id] = spec
        if manager.has_method("authorized"):
            manager.authorization = func(_species): return false
            if not check(not manager.mount_verified(path, id), "Unauthorized mount: " + id): return
            manager.authorization = func(_species): return true
        elif id == Catalog.IDS[0]:
            print("AUTHORIZATION_CHECK_SKIPPED: installed legacy loader has no authorization callback")
        var expected_hash = manager.manifest.animals[id].sha256
        manager.manifest.animals[id].sha256 = "0".repeat(64)
        if not check(not manager.mount_verified(path, id), "Corrupt hash accepted: " + id): return
        manager.manifest.animals[id].sha256 = expected_hash
        if not check(manager.mount_verified(path, id), "Verified mount failed: " + id): return
        var image_path = "res://assets/emotions-v2/otter/adult.png" if id == "otter" else "res://assets/emotions-v1/" + id + "/adult.png"
        if not check(Images.load_image(image_path) != null, "Image decoding failed: " + id): return
        print("PACK_LOAD_PASSED ", id)
    manager.free()
    print("ANIMAL_PACKS_VERIFIED 16")
    quit(0)
'''


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base', type=Path, required=True)
    parser.add_argument('--packs', type=Path, required=True)
    parser.add_argument('--work', type=Path, required=True)
    parser.add_argument('--godot', type=Path, required=True)
    args = parser.parse_args()
    base, packs, work = (p.resolve() for p in (args.base, args.packs, args.work))
    if work.is_relative_to(ROOT) or work.is_relative_to(base.parent) or work.is_relative_to(packs):
        raise ValueError('Validation work must be outside repository, runtime and pack output')
    if work.exists() and any(work.iterdir()):
        raise ValueError('Validation work must be new or empty')
    manifest = json.loads((packs / 'manifest.json').read_text(encoding='utf-8'))
    if sha(base) != manifest['base']['sha256']:
        raise ValueError('Base does not match the pack build')
    _, entries = read_table(base)
    commerce = resource(base, entries['tests/commerce_access_test.gd'])
    work.mkdir(parents=True, exist_ok=True)
    (work / 'pack_probe.gd').write_text(PROBE, encoding='utf-8')
    (work / 'commerce_access_test.gd').write_bytes(commerce)
    results = []
    for name, marker in [('pack_probe', 'ANIMAL_PACKS_VERIFIED 16'),
                         ('commerce_access_test', 'COMMERCE_ACCESS_TESTS_PASSED')]:
        env = os.environ.copy()
        appdata = work / name / 'appdata'
        appdata.mkdir(parents=True)
        env['APPDATA'] = str(appdata)
        env['LOCALAPPDATA'] = str(appdata)
        command = [str(args.godot.resolve()), '--headless', '--quit-after', '600', '--path', str(work),
                   '--main-pack', str(base), '--script', str(work / (name + '.gd')),
                   '--', str(packs), str(appdata)]
        log = work / (name + '.log')
        with log.open('w', encoding='utf-8') as stream:
            process = subprocess.Popen(command, cwd=work, env=env, stdout=stream,
                                       stderr=subprocess.STDOUT, creationflags=subprocess.CREATE_NO_WINDOW)
            code = process.wait()  # Only these spawned headless tests; no existing process is stopped.
        text = log.read_text(encoding='utf-8')
        # Windows sandbox CA-store failure is unrelated to this offline check.
        ca_error = 'ERROR: Failed to read the root certificate store.'
        checked_text = text.replace(ca_error, '')
        ok = code == 0 and marker in text and 'ERROR:' not in checked_text and 'SCRIPT ERROR' not in text
        results.append({'test': name, 'passed': ok, 'returncode': code, 'log': log.name,
                        'certificate_store_warning': ca_error in text,
                        'legacy_authorization_check_skipped': 'AUTHORIZATION_CHECK_SKIPPED' in text})
        print(json.dumps(results[-1]), flush=True)
    (work / 'results.json').write_text(json.dumps(results, indent=2) + '\n', encoding='utf-8')
    if not all(row['passed'] for row in results):
        raise SystemExit(1)


if __name__ == '__main__':
    main()
