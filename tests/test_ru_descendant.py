from unittest import TestCase

from wikitextprocessor import Wtp

from wiktextract.config import WiktionaryConfig
from wiktextract.extractor.ru.models import WordEntry
from wiktextract.extractor.ru.page import parse_section
from wiktextract.wxr_context import WiktextractContext


class TestRuDescendant(TestCase):
    maxDiff = None

    def setUp(self) -> None:
        self.wxr = WiktextractContext(
            Wtp(lang_code="ru"),
            WiktionaryConfig(
                dump_file_lang_code="ru", capture_language_codes=None
            ),
        )

    def tearDown(self) -> None:
        self.wxr.wtp.close_db_conn()

    def get_descendants(self, title: str, lang_code: str, wikitext: str):
        self.wxr.wtp.start_page(title)
        word_entry = WordEntry(
            word=title, lang_code=lang_code, lang="Латинский"
        )
        root = self.wxr.wtp.parse(wikitext)
        parse_section(self.wxr, [word_entry], root.children[0])
        return [
            d.model_dump(exclude_defaults=True) for d in word_entry.descendants
        ]

    def test_nested_list(self):
        # https://ru.wiktionary.org/wiki/ager
        self.wxr.wtp.add_page(
            "Шаблон:с",
            10,
            '<span lang="{{{1}}}">[[{{{2}}}#Испанский|{{{2}}}]]</span>',
        )
        self.assertEqual(
            self.get_descendants(
                "ager",
                "la",
                """=== Потомки ===
*румынский: [[agru]]
*галисийский: [[agro]], [[agra]]
*древнеиспанский:
**испанский: {{с|es|agro}}""",
            ),
            [
                {"lang": "румынский", "lang_code": "ro", "word": "agru"},
                {"lang": "галисийский", "lang_code": "gl", "word": "agro"},
                {"lang": "галисийский", "lang_code": "gl", "word": "agra"},
                {
                    "lang": "древнеиспанский",
                    "descendants": [
                        {"lang": "испанский", "lang_code": "es", "word": "agro"}
                    ],
                },
            ],
        )

    def test_lang2_and_label(self):
        # https://ru.wiktionary.org/wiki/warm
        self.wxr.wtp.add_page(
            "Шаблон:lang2",
            10,
            '<span lang="{{{1}}}">[[{{{2}}}|{{{2}}}]]</span>'
            "{{#if:{{{add|}}}|&#32;{{{add}}}}}",
        )
        self.wxr.wtp.add_page(
            "Шаблон:помета",
            10,
            '<span class="label mark">{{{1}}}</span>',
        )
        self.assertEqual(
            self.get_descendants(
                "warm",
                "goh",
                """=== Потомки ===
*средневерхненемецкий: {{lang2|gmh|скр=1|warm}}
**идиш: {{lang2|yi|скр=1|וואַרעם|add=(varem)}}
**английский: {{lang2|en|скр=1|die}}, {{помета|устар.}} [[dye]]
*греческий {{lang2|el|скр=1|καθαρός}}""",
            ),
            [
                {
                    "lang": "средневерхненемецкий",
                    "lang_code": "gmh",
                    "word": "warm",
                    "descendants": [
                        {"lang": "идиш", "lang_code": "yi", "word": "וואַרעם"},
                        {
                            "lang": "английский",
                            "lang_code": "en",
                            "word": "die",
                        },
                        {
                            "lang": "английский",
                            "lang_code": "en",
                            "word": "dye",
                            "tags": ["obsolete"],
                        },
                    ],
                },
                {"lang": "греческий", "lang_code": "el", "word": "καθαρός"},
            ],
        )

    def test_character_references_in_label(self):
        self.assertEqual(
            self.get_descendants(
                "warm",
                "goh",
                """=== Потомки ===
*идиш:&#32;[[וואַרעם]]
*английский:&#x20;[[warm]]
*немецкий:&#X2C;&#x0a;[[warm]]""",
            ),
            [
                {"lang": "идиш", "lang_code": "yi", "word": "וואַרעם"},
                {"lang": "английский", "lang_code": "en", "word": "warm"},
                {"lang": "немецкий", "lang_code": "de", "word": "warm"},
            ],
        )

    def test_borrowings_subsection_and_navframe(self):
        # https://ru.wiktionary.org/wiki/zanahoria
        self.assertEqual(
            self.get_descendants(
                "zanahoria",
                "es",
                """=== Потомки ===
<div class="NavFrame">
<div class="NavHead">Потомки</div>
<div class="NavContent">
* каталанский: [[safanòria]]
</div>
</div>

==== Заимствования ====
*→ астурийский: [[cenahoria]]""",
            ),
            [
                {"lang": "каталанский", "lang_code": "ca", "word": "safanòria"},
                {
                    "lang": "астурийский",
                    "lang_code": "ast",
                    "word": "cenahoria",
                    "tags": ["borrowed"],
                },
            ],
        )

    def test_proto_slavic_table_and_scripts(self):
        # https://ru.wiktionary.org/wiki/*(j)azъ
        self.wxr.wtp.add_page(
            "Шаблон:праслав:потомки:*(j)azъ",
            10,
            """{| class="wikitable"
! Южнославянские
|-
|
* Старославянский<sup title="мёртвый язык">†</sup><sub>cu</sub>:
*: Кириллица: [[азъ]]
*: Глаголица: [[ⰰⰸⱏ]]
** → Древнерусский<sup>†</sup><sub>orv</sub>: [[азъ]]
|}""",
        )
        self.assertEqual(
            self.get_descendants(
                "*(j)azъ",
                "sla-pro",
                """=== Потомки ===
{{праслав:потомки:*(j)azъ}}""",
            ),
            [
                {
                    "lang": "Старославянский",
                    "lang_code": "cu",
                    "word": "азъ",
                    "tags": ["Cyrillic"],
                    "descendants": [
                        {
                            "lang": "Древнерусский",
                            "lang_code": "orv",
                            "word": "азъ",
                            "tags": ["borrowed"],
                        }
                    ],
                },
                {
                    "lang": "Старославянский",
                    "lang_code": "cu",
                    "word": "ⰰⰸⱏ",
                    "tags": ["Glagolitic"],
                    "descendants": [
                        {
                            "lang": "Древнерусский",
                            "lang_code": "orv",
                            "word": "азъ",
                            "tags": ["borrowed"],
                        }
                    ],
                },
            ],
        )

    def test_link_lang_name_and_notes(self):
        # https://ru.wiktionary.org/wiki/speed
        # https://ru.wiktionary.org/wiki/warm
        # https://ru.wiktionary.org/wiki/phaselus
        self.wxr.wtp.add_page(
            "Шаблон:lang",
            10,
            '<span lang="{{{1}}}">[[{{{2}}}]]</span>',
        )
        self.assertEqual(
            self.get_descendants(
                "speed",
                "en",
                """=== Потомки ===
*[[Ток-писин]]: [[spit]]
*{{lang|fr|speed}}
*норвежский ([[нюнорск]]): [[varm]]
*немецкий: устар. [[warm]]
* [[phaseolus]] ([[диминутив]])""",
            ),
            [
                {"lang": "Ток-писин", "lang_code": "tpi", "word": "spit"},
                {"lang": "Французский", "lang_code": "fr", "word": "speed"},
                {
                    "lang": "норвежский",
                    "lang_code": "no",
                    "word": "varm",
                    "raw_tags": ["нюнорск"],
                },
                {
                    "lang": "немецкий",
                    "lang_code": "de",
                    "word": "warm",
                    "tags": ["obsolete"],
                },
                {"word": "phaseolus", "raw_tags": ["диминутив"]},
            ],
        )
