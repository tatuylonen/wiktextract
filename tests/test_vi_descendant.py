from unittest import TestCase

from wikitextprocessor import Wtp

from wiktextract.config import WiktionaryConfig
from wiktextract.extractor.vi.descendant import extract_descendant_section
from wiktextract.extractor.vi.models import WordEntry
from wiktextract.wxr_context import WiktextractContext


class TestViDescendant(TestCase):
    maxDiff = None

    def setUp(self) -> None:
        self.wxr = WiktextractContext(
            Wtp(lang_code="vi"),
            WiktionaryConfig(
                dump_file_lang_code="vi", capture_language_codes=None
            ),
        )

    def tearDown(self):
        self.wxr.wtp.close_db_conn()

    def test_lists_split_by_column_templates(self):
        self.wxr.wtp.start_page("你好")
        root = self.wxr.wtp.parse(
            """{{top2}}
* Tiếng Nhật: <span class="Jpan" lang="ja">[[你好#Tiếng Nhật|你好]]</span>
{{mid2}}
* Tiếng Triều Tiên: <span class="Kore" lang="ko">[[니하오#Tiếng Triều Tiên|니하오]]</span>
{{bottom}}"""
        )
        word_entry = WordEntry(
            word="你好", lang_code="zh", lang="Tiếng Trung Quốc", pos="intj"
        )
        extract_descendant_section(self.wxr, word_entry, root)
        self.assertEqual(
            [d.word for d in word_entry.descendants], ["你好", "니하오"]
        )
