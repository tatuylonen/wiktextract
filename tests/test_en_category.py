from unittest import TestCase

from wikitextprocessor import Wtp

from wiktextract.config import WiktionaryConfig
from wiktextract.extractor.en.page import parse_page
from wiktextract.thesaurus import close_thesaurus_db
from wiktextract.wxr_context import WiktextractContext


class TestEnCategory(TestCase):
    def setUp(self) -> None:
        self.wxr = WiktextractContext(
            Wtp(lang_code="en"), WiktionaryConfig(dump_file_lang_code="en")
        )

    def tearDown(self) -> None:
        self.wxr.wtp.close_db_conn()
        close_thesaurus_db(
            self.wxr.thesaurus_db_path, self.wxr.thesaurus_db_conn
        )

    def test_filter_language_categories(self):
        # GH issue #537
        from wiktextract.page import process_categories

        page_data = [
            {
                "categories": [
                    "Rhymes:Afrikaans/als",
                    "English phrasal verbs",
                    "A'ou language",
                ],
                "lang_code": "en",
                "lang": "English",
            }
        ]
        process_categories(self.wxr, page_data)
        self.assertEqual(page_data[0]["categories"], ["English phrasal verbs"])

    def test_category_links_from_C_template(self):
        # GH issue #577

        self.wxr.wtp.add_page(
            "Template:C",
            10,
            "[[Category:en:Beetles|BEETLE]][[Category:en:Games|BEETLE]]",
        )
        page_data = parse_page(
            self.wxr,
            "beetle",
            """==English==
===Noun===
# Any of numerous species of insect...

{{C|en|Beetles|Games}}""",
        )
        self.assertEqual(page_data[0]["categories"], ["en:Beetles", "en:Games"])

    def test_category_above_etymology_section(self):

        self.wxr.config.capture_language_codes = None
        self.wxr.wtp.add_page(
            "Template:ar-rootbox",
            10,
            "[[Category:Arabic terms belonging to the root {{{1}}}]]",
        )
        page_data = parse_page(
            self.wxr,
            "تشغيل",
            """==Arabic==
{{ar-rootbox|ش غ ل}}

===Etymology===
Verbal noun of شَغَّلَ.

===Noun===
# operation""",
        )
        self.assertIn(
            "Arabic terms belonging to the root ش غ ل",
            page_data[0]["categories"],
        )
    def test_category_links_with_colons_are_links_not_categories(self):
        from wiktextract.extractor.en.page import parse_page

        self.wxr.wtp.add_page(
            "Template:colon",
            10,
            "[[Category:foo|BAR]][[:Category:bar|BAR]]",
        )
        page_data = parse_page(
            self.wxr,
            "foobar",
            """==English==
===Noun===
# A rendering of FUBAR in programming unit-tests...

{{colon}}""",
        )
        self.assertEqual(page_data[0]["categories"], ["foo"])

