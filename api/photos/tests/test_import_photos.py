import io
from unittest import mock

from django.core.management import CommandError, call_command
from django.test import TestCase

from photos.models import Photo

VALID_CSV = """id,width,height,url,photographer,photographer_url,photographer_id,avg_color,src.original,alt
1,800,600,http://example.com/photo1,John,http://example.com/john,123,#ffffff,http://example.com/photo1.jpg,Sample
2,1024,768,http://example.com/photo2,Jane,http://example.com/jane,456,#000000,http://example.com/photo2.jpg,Another
"""

# invalid (broken quote)
INVALID_CSV = """id,width,height,url,photographer
1,800,600,"http://example.com/photo1
2,1024,768,http://example.com/photo2,Jane
"""

# missing width column
MISSING_COLUMN_CSV = """id,height,url,photographer,photographer_url,photographer_id,avg_color,src.original,alt
1,600,http://example.com/photo1,John,http://example.com/john,123,#ffffff,http://example.com/photo1.jpg,Sample
"""


class ImportPhotosCommandTest(TestCase):
    def _run_command_with_file(self, file_obj):
        # Mock both open() and os.path.isfile() so no real file access occurs
        with mock.patch("builtins.open", return_value=file_obj), mock.patch(
            "os.path.isfile", return_value=True
        ):
            call_command("import_photos", file="fakepath.csv")

    def test_import_creates_new_rows(self):
        self._run_command_with_file(io.StringIO(VALID_CSV))
        self.assertEqual(Photo.objects.count(), 2)

    def test_import_with_existing_data_creates_no_new_rows(self):
        self._run_command_with_file(io.StringIO(VALID_CSV))
        count_before = Photo.objects.count()
        self._run_command_with_file(io.StringIO(VALID_CSV))
        self.assertEqual(Photo.objects.count(), count_before)

    def test_file_not_found_raises(self):
        with self.assertRaises(CommandError) as cm:
            call_command("import_photos", file="does_not_exist.csv")
        self.assertIn("File not found at:", str(cm.exception))

    def test_invalid_csv_syntax_raises(self):
        bad_file = io.StringIO(INVALID_CSV)
        with mock.patch("builtins.open", return_value=bad_file), mock.patch(
            "os.path.isfile", return_value=True
        ):
            with self.assertRaises(CommandError) as cm:
                call_command("import_photos", file="fake.csv")
            # generic check for any missing column or bad CSV
            self.assertIn("Missing required CSV column or data", str(cm.exception))

    def test_missing_column_raises_commanderror(self):
        missing_col_file = io.StringIO(MISSING_COLUMN_CSV)
        with mock.patch("builtins.open", return_value=missing_col_file), mock.patch(
            "os.path.isfile", return_value=True
        ):
            with self.assertRaises(CommandError) as cm:
                call_command("import_photos", file="fake.csv")
            # generic check for missing column
            self.assertIn("Missing required CSV column or data", str(cm.exception))
