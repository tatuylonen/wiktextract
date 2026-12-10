from unittest import TestCase

from wikitextprocessor import Wtp

from wiktextract.config import WiktionaryConfig
from wiktextract.extractor.it.page import parse_page
from wiktextract.wxr_context import WiktextractContext


class TestItGloss(TestCase):
    maxDiff = None

    def setUp(self) -> None:
        self.wxr = WiktextractContext(
            Wtp(lang_code="it"),
            WiktionaryConfig(
                dump_file_lang_code="it", capture_language_codes=None
            ),
        )

    def tearDown(self):
        self.wxr.wtp.close_db_conn()

    def test_gloss_list(self):
        self.wxr.wtp.add_page("Template:-it-", 10, "Italiano")
        self.wxr.wtp.add_page(
            "Template:Term",
            10,
            "<small>(<i>[[mammalogia]]</i>)</small>[[Categoria:Mammalogia-IT]]",
        )
        data = parse_page(
            self.wxr,
            "cane",
            """== {{-it-}} ==
===[[Image:Open_book_01.svg|30px|]]''[[sostantivo|Sostantivo]]''===
[[Categoria:Sostantivi in italiano]]

# {{Term|mammalogia|it}} [[animale]]""",
        )
        self.assertEqual(
            data,
            [
                {
                    "categories": ["Sostantivi in italiano"],
                    "lang": "Italiano",
                    "lang_code": "it",
                    "word": "cane",
                    "pos": "noun",
                    "pos_title": "Sostantivo",
                    "senses": [
                        {
                            "glosses": ["animale"],
                            "topics": ["mammalogy"],
                            "categories": ["Mammalogia-IT"],
                        }
                    ],
                }
            ],
        )

    def test_double_pos_subsection_templates(self):
        self.wxr.wtp.add_page("Template:-la-", 10, "Latino")
        self.wxr.wtp.add_page(
            "Template:Intransitivo",
            10,
            """====[[intransitivo|Intransitivo]]====
[[Categoria:Verbi intransitivi_in_latino]]""",
        )
        self.wxr.wtp.add_page(
            "Template:Deponente",
            10,
            """====[[deponente|Deponente]]====
[[Categoria:Verbi deponenti_in_latino]]""",
        )
        data = parse_page(
            self.wxr,
            "aboriscor",
            """== {{-la-}} ==
===[[Image:Open_book_01.svg|30px|]]''[[verbo|Verbo]]''===
[[Categoria:Verbi in latino]]
{{Intransitivo|la}}
{{Deponente|la}}
'''ăbŏriscor'''

# [[venir]] [[meno]]""",
        )
        self.assertEqual(
            data,
            [
                {
                    "lang": "Latino",
                    "lang_code": "la",
                    "word": "aboriscor",
                    "pos": "verb",
                    "pos_title": "Verbo",
                    "categories": [
                        "Verbi in latino",
                        "Verbi intransitivi_in_latino",
                        "Verbi deponenti_in_latino",
                    ],
                    "senses": [{"glosses": ["venir meno"]}],
                    "tags": ["intransitive", "deponent"],
                }
            ],
        )

    def test_subsecton_template_add_new_word_entry(self):
        self.wxr.wtp.add_page("Template:-it-", 10, "Italiano")
        self.wxr.wtp.add_page(
            "Template:Ausiliare",
            10,
            """====[[ausiliare|Ausiliare]]====
[[Categoria:Verbi ausiliari_in_italiano]]""",
        )
        self.wxr.wtp.add_page(
            "Template:Intransitivo",
            10,
            """====[[intransitivo|Intransitivo]]====
[[Categoria:Verbi intransitivi_in_latino]]""",
        )
        data = parse_page(
            self.wxr,
            "essere",
            """== {{-it-}} ==
===[[Image:Open_book_01.svg|30px|]]''[[verbo|Verbo]]''===
[[Categoria:Verbi in italiano]]
{{Ausiliare|it}}
# serve per la coniugazione

{{Intransitivo|it}}
# Questo verbo serve per dire""",
        )
        self.assertEqual(
            data,
            [
                {
                    "lang": "Italiano",
                    "lang_code": "it",
                    "word": "essere",
                    "pos": "verb",
                    "pos_title": "Verbo",
                    "categories": [
                        "Verbi in italiano",
                        "Verbi ausiliari_in_italiano",
                    ],
                    "senses": [{"glosses": ["serve per la coniugazione"]}],
                    "tags": ["auxiliary"],
                },
                {
                    "lang": "Italiano",
                    "lang_code": "it",
                    "word": "essere",
                    "pos": "verb",
                    "pos_title": "Verbo",
                    "categories": [
                        "Verbi in italiano",
                        "Verbi intransitivi_in_latino",
                    ],
                    "senses": [{"glosses": ["Questo verbo serve per dire"]}],
                    "tags": ["intransitive"],
                },
            ],
        )

    def test_form_of(self):
        self.wxr.wtp.add_page("Template:-it-", 10, "Italiano")
        data = parse_page(
            self.wxr,
            "cani",
            """== {{-it-}} ==
===Sostantivo, forma flessa===
# plurale di [[cane]]""",
        )
        self.assertEqual(
            data[0]["senses"],
            [
                {
                    "glosses": ["plurale di cane"],
                    "form_of": [{"word": "cane"}],
                    "tags": ["form-of"],
                }
            ],
        )

    def test_nested_list(self):
        self.wxr.wtp.add_page("Template:-it-", 10, "Italiano")
        data = parse_page(
            self.wxr,
            "gufo",
            """== {{-it-}} ==
===Sostantivo===
# [[uccello]] [[rapace]]
## gufo comune""",
        )
        self.assertEqual(
            data[0]["senses"],
            [
                {"glosses": ["uccello rapace"]},
                {"glosses": ["uccello rapace", "gufo comune"]},
            ],
        )

    def test_double_tags(self):
        self.wxr.wtp.add_page(
            "Template:Term",
            10,
            "<small>(<i>[[{{{1}}}]]</i>)</small>[[Categoria:Parole disusate-IT]]",
        )
        data = parse_page(
            self.wxr,
            "ammortare",
            """== {{-it-}} ==
===Verbo===
# {{Term|obsoleto|it}}, {{Term|letterario|it}} [[portare]] alla [[morte]], [[causare]] la [[morte]] di""",
        )
        self.assertEqual(
            data[0]["senses"],
            [
                {
                    "categories": ["Parole disusate-IT"],
                    "glosses": ["portare alla morte, causare la morte di"],
                    "tags": ["obsolete", "literary"],
                }
            ],
        )

    def test_nested_gloss_not_copy_parent_examples(self):
        self.wxr.wtp.add_page("Template:-it-", 10, "Italiano")
        data = parse_page(
            self.wxr,
            "mela",
            """== {{-it-}} ==
===Sostantivo===
# frutto del [[melo]]
#* ''Ho mangiato una mela.''
## [[melo]]""",
        )
        self.assertEqual(
            data[0]["senses"],
            [
                {
                    "glosses": ["frutto del melo"],
                    "examples": [{"text": "Ho mangiato una mela."}],
                },
                {"glosses": ["frutto del melo", "melo"]},
            ],
        )
