import hashlib
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import zipfile
from check_reported_builds import inspect, main, ScanError

class ReportedBuildGuardTests(unittest.TestCase):
    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)

    def test_reported_member_is_detected_without_extracting(self):
        data = b'harmless test fixture'
        archive = self.root / 'bundle.zip'
        with zipfile.ZipFile(archive, 'w') as z:
            z.writestr('assets/test.html', data)
        matches = inspect(archive, {hashlib.sha256(data).hexdigest(): 'test fixture'})
        self.assertEqual(len(matches), 1)
        self.assertIn('assets/test.html', matches[0][0])
        self.assertFalse((self.root / 'assets').exists())

    def test_reported_file_is_detected(self):
        f = self.root / 'sample'
        f.write_bytes(b'fixture')
        self.assertEqual(len(inspect(f, {hashlib.sha256(b'fixture').hexdigest(): 'test'})), 1)

    def test_non_matching_file_is_not_classified_as_safe(self):
        f = self.root / 'sample'
        f.write_bytes(b'fixture')
        self.assertEqual(inspect(f, {}), [])

    def test_nested_archive_rejected_as_incomplete(self):
        archive = self.root / 'outer.zip'
        with zipfile.ZipFile(archive, 'w') as z:
            z.writestr('inner.zip', b'PK\x03\x04nested')
        with self.assertRaises(ScanError):
            inspect(archive, {})

    def test_missing_file_is_an_error(self):
        self.assertEqual(main([str(self.root / 'missing')]), 2)

if __name__ == '__main__':
    unittest.main()
