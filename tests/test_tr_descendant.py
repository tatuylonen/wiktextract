from unittest import TestCase

from wikitextprocessor import Wtp

from wiktextract.config import WiktionaryConfig
from wiktextract.extractor.tr.page import parse_page
from wiktextract.wxr_context import WiktextractContext


class TestTrDescendant(TestCase):
    maxDiff = None

    def setUp(self) -> None:
        self.wxr = WiktextractContext(
            Wtp(lang_code="tr"),
            WiktionaryConfig(
                dump_file_lang_code="tr", capture_language_codes=None
            ),
        )

    def tearDown(self):
        self.wxr.wtp.close_db_conn()

    def test_descendant_templates(self):
        self.wxr.wtp.add_page(
            "Şablon:uğradığı değişim",
            10,
            """{{#if:{{{nakil|}}}|<span class="desc-arr" title="Nakledildi">→</span>&#32;}}{{#if:{{{alfabe|}}}|{{#switch:{{{2}}}|хартија=Kiril|Latin}}:&#32;|{{#switch:{{{1}}}|fa=Farsça|ota=Osmanlı Türkçesi|tr=Türkçe|sh=Sırp-Hırvatça}}:&#32;}}<span lang="{{{1}}}">[[{{{2}}}]]</span>""",
        )
        page_data = parse_page(
            self.wxr,
            "حب",
            """==Arapça==
===Ad===
# [[tohum]]
====Uğradığı değişimler====
* {{uğradığı değişim|fa|حب|tr=hab|nakil=1}}
** {{uğradığı değişim|ota|حب|ç=hap|bor=1}}
*** {{uğradığı değişim|tr|hap}}
* {{uğradığı değişim|sh|–|nakil=1}}
*: {{uğradığı değişim|sh|хартија|alfabe=1}}""",
        )
        self.assertEqual(
            page_data[0]["descendants"],
            [
                {
                    "lang_code": "fa",
                    "lang": "Farsça",
                    "word": "حب",
                    "roman": "hab",
                    "tags": ["borrowed"],
                    "descendants": [
                        {
                            "lang_code": "ota",
                            "lang": "Osmanlı Türkçesi",
                            "word": "حب",
                            "roman": "hap",
                            "tags": ["borrowed"],
                            "descendants": [
                                {
                                    "lang_code": "tr",
                                    "lang": "Türkçe",
                                    "word": "hap",
                                }
                            ],
                        }
                    ],
                },
                {
                    "lang_code": "sh",
                    "lang": "Sırp-Hırvatça",
                    "tags": ["borrowed"],
                    "descendants": [
                        {
                            "lang_code": "sh",
                            "lang": "Sırp-Hırvatça",
                            "word": "хартија",
                            "raw_tags": ["Kiril"],
                        }
                    ],
                },
            ],
        )

    def test_language_name_and_link(self):
        self.wxr.wtp.add_page(
            "Şablon:l", 10, '<span lang="{{{1}}}">[[{{{2}}}]]</span>'
        )
        self.wxr.wtp.add_page(
            "Şablon:belirtici", 10, "<span>(</span>{{{1}}}<span>)</span>"
        )
        page_data = parse_page(
            self.wxr,
            "دولة",
            """==Arapça==
===Ad===
# [[devlet]]
====Ardıllar====
* Osmanlıca: {{l|ota|دولت|tr=devlet}} {{belirtici|eskimiş}}
** Türkçe: {{l|tr|devlet}}
*→ Ermenice: [[դովլաթ]]
* Kürtçe:""",
        )
        self.assertEqual(
            page_data[0]["descendants"],
            [
                {
                    "lang_code": "ota",
                    "lang": "Osmanlıca",
                    "word": "دولت",
                    "roman": "devlet",
                    "tags": ["obsolete"],
                    "descendants": [
                        {"lang_code": "tr", "lang": "Türkçe", "word": "devlet"}
                    ],
                },
                {
                    "lang_code": "hy",
                    "lang": "Ermenice",
                    "word": "դովլաթ",
                    "tags": ["borrowed"],
                },
            ],
        )

    def test_mir(self):
        self.wxr.wtp.add_page(
            "Şablon:mir",
            10,
            '<span dir="ltr">Çuvaşça: [[{{{2}}}]] ({{{ç}}})</span>',
        )
        page_data = parse_page(
            self.wxr,
            "جلوخ",
            """==İdil Bulgarcası==
===Ad===
# [[kış]]
====Mirasçılar====
* {{mir|cv|ҫылӑх|ç=śïlăx}}""",
        )
        self.assertEqual(
            page_data[0]["descendants"],
            [
                {
                    "lang_code": "cv",
                    "lang": "Çuvaşça",
                    "word": "ҫылӑх",
                    "roman": "śïlăx",
                }
            ],
        )

    def test_linked_language_name(self):
        page_data = parse_page(
            self.wxr,
            "سیوری سینك",
            """==Osmanlı Türkçesi==
===Ad===
# [[sivrisinek]]
====Uğradığı değişimler====
*→ [[Batı Ermenicesi]] (İstanbul): [[սիվրիսինէկ]]""",
        )
        self.assertEqual(
            page_data[0]["descendants"],
            [
                {
                    "lang": "Batı Ermenicesi",
                    "word": "սիվրիսինէկ",
                    "tags": ["borrowed"],
                    "raw_tags": ["İstanbul"],
                }
            ],
        )

    def test_ignore_japanese_compounds(self):
        self.wxr.wtp.add_page("Şablon:ja-b", 10, "[[{{{1}}}]]")
        page_data = parse_page(
            self.wxr,
            "血",
            """==Japonca==
===Ad===
# [[kan]]
====Uğradığı değişimler====
* {{ja-b|血塗る|ちぬる}}""",
        )
        self.assertNotIn("descendants", page_data[0])
