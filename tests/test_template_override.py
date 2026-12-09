import unittest

from wiktextract.template_override import egy_glyph, egy_glyph_img


class TestTemplateOverride(unittest.TestCase):
    def test_egy_glyph_no_stdout(self):
        import contextlib
        import io

        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            self.assertEqual(egy_glyph(["egy-glyph", "A1"]), "«A1»")
        self.assertEqual(buf.getvalue(), "")

    def test_egy_glyph_quad(self):
        self.assertEqual(
            egy_glyph(["egy-glyph", "x=1", "quad=A1<br>B1"]), "«A1:B1»"
        )

    def test_egy_glyph_no_args(self):
        self.assertEqual(egy_glyph(["egy-glyph"]), "«EGY-GLYPH-ERROR»")

    def test_egy_glyph_img_no_args(self):
        self.assertEqual(
            egy_glyph_img(["egy-glyph-img"]), "EGY-GLYPH-IMAGE-ERROR"
        )
