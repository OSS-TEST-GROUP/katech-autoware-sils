import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import run

class InputGuards(unittest.TestCase):
    def test_archive_bytes_must_match_size_and_digest(self):
        row={'sha256':hashlib.sha256(b'correct').hexdigest(),'archive_member':{'size':7}}
        self.assertTrue(run.valid_source_bytes(b'correct',row))
        self.assertFalse(run.valid_source_bytes(b'corrupt',row))
        self.assertFalse(run.valid_source_bytes(b'correctx',row))

    def test_missing_changed_or_linked_input_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            work=Path(tmp);fixtures=work/'fixtures';fixtures.mkdir()
            locked=work/'lock.json'
            locked.write_text(json.dumps({'cases':[{'id':'C001','file':'C001.jpg','sha256':hashlib.sha256(b'correct').hexdigest()}]}))
            (fixtures/'fixtures.json').write_bytes(locked.read_bytes())
            with patch.object(run,'MANIFEST',locked):
                with self.assertRaises(ValueError):run.verify_inputs(work)
                (fixtures/'C001.jpg').write_bytes(b'corrupt')
                with self.assertRaises(ValueError):run.verify_inputs(work)
                (fixtures/'C001.jpg').write_bytes(b'correct')
                self.assertEqual(run.verify_inputs(work),1)
                (fixtures/'C001.jpg').unlink()
                (work/'actual.jpg').write_bytes(b'correct')
                (fixtures/'C001.jpg').symlink_to(work/'actual.jpg')
                with self.assertRaises(ValueError):run.verify_inputs(work)
                (fixtures/'fixtures.json').write_text('{}')
                with self.assertRaises(ValueError):run.verify_inputs(work)

if __name__=='__main__':unittest.main()
