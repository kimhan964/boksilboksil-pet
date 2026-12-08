"""Focused regression tests for PCK integrity and non-destructive output guards."""
import hashlib
import struct
import tempfile
import unittest
from pathlib import Path

from build_animal_packs import build, owner, read_table, resource, write_pack


class PackTests(unittest.TestCase):
    def test_extract_and_detect_corruption(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / 'raw'
            payload = b'animal image bytes'
            source.write_bytes(payload)
            header = bytearray(128)
            struct.pack_into('<6I', header, 0, 0x43504447, 4, 4, 7, 2, 2)
            entries = {'assets/rabbit-frame-pilot-v9/adult.webp':
                       (0, len(payload), hashlib.md5(payload).digest())}
            target = root / 'pet-rabbit.pck'
            write_pack(target, source, entries, header)
            _, table = read_table(target)
            self.assertEqual(resource(target, next(iter(table.values()))), payload)
            self.assertEqual(source.read_bytes(), payload)
            with target.open('r+b') as stream:
                stream.seek(next(iter(table.values()))[0])
                stream.write(b'X')
            with self.assertRaisesRegex(ValueError, 'digest mismatch'):
                resource(target, next(iter(table.values())))

    def test_reject_input_output_overlap_and_existing_output(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            runtime = root / 'runtime'
            runtime.mkdir()
            base = runtime / 'DesktopFriends.pck'
            base.write_bytes(b'original')
            for output in [runtime, runtime / 'generated', runtime / 'animal-packs']:
                with self.assertRaisesRegex(ValueError, 'outside the input'):
                    build(runtime, output, 'test')
            output = root / 'output'
            output.mkdir()
            marker = output / 'existing.zip'
            marker.write_bytes(b'keep me')
            with self.assertRaisesRegex(ValueError, 'never overwritten'):
                build(base, output, 'test')
            self.assertEqual(marker.read_bytes(), b'keep me')
            self.assertEqual(base.read_bytes(), b'original')

    def test_species_ownership(self):
        ids = ['rabbit', 'cat']
        self.assertEqual(owner('assets/rabbit-frame-pilot-v9/adult.webp', ids), 'rabbit')
        self.assertEqual(owner('assets/new-family/cat/adult.webp', ids), 'cat')
        self.assertIsNone(owner('assets/image-storage.json', ids))
        self.assertIsNone(owner('scripts/cat.gd', ids))


if __name__ == '__main__':
    unittest.main()
