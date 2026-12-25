# Tests for parse_word_head()
#
# Copyright (c) 2021-2022 Tatu Ylonen.  See file LICENSE and https://ylonen.org
# import json
import unittest

from wikitextprocessor import Wtp

from wiktextract.config import WiktionaryConfig
from wiktextract.extractor.en.form_descriptions import parse_word_head
from wiktextract.extractor.en.page import parse_language, parse_page
from wiktextract.thesaurus import close_thesaurus_db
from wiktextract.wxr_context import WiktextractContext


class HeadTests(unittest.TestCase):
    maxDiff = None

    def setUp(self):
        self.wxr = WiktextractContext(
            Wtp(), WiktionaryConfig(capture_language_codes=None)
        )
        self.wxr.wtp.start_page("testpage")
        self.wxr.wtp.start_section("Finnish")

    def tearDown(self) -> None:
        self.wxr.wtp.close_db_conn()
        close_thesaurus_db(
            self.wxr.thesaurus_db_path, self.wxr.thesaurus_db_conn
        )

    def test_reconstruction1(self):
        data = {}
        self.wxr.wtp.start_page("Reconstruction:Proto-Germanic/testpage")
        self.wxr.wtp.start_section("Proto-Germanic")
        parse_word_head(
            self.wxr, "testpage", "noun", "*testpage", data, True, None
        )
        self.assertEqual(self.wxr.wtp.errors, [])
        self.assertEqual(self.wxr.wtp.warnings, [])
        self.assertEqual(self.wxr.wtp.debugs, [])
        self.assertEqual(data, {})

    def test_reconstruction2(self):
        data = {}
        self.wxr.wtp.start_page("Reconstruction:Proto-Germanic/testpage")
        self.wxr.wtp.start_section("Proto-Germanic")
        parse_word_head(
            self.wxr, "testpage", "noun", "*testfoo", data, True, None
        )
        self.assertEqual(self.wxr.wtp.errors, [])
        self.assertEqual(self.wxr.wtp.warnings, [])
        self.assertEqual(self.wxr.wtp.debugs, [])
        self.assertEqual(
            data, {"forms": [{"form": "testfoo", "tags": ["canonical"]}]}
        )

    def test_reconstruction3(self):
        data = {}
        parse_word_head(
            self.wxr, "testpage", "noun", "*testpage", data, False, None
        )
        self.assertEqual(
            data, {"forms": [{"form": "*testpage", "tags": ["canonical"]}]}
        )

    def test_head1(self):
        data = {}
        parse_word_head(self.wxr, "testpage", "noun", "", data, False, None)
        self.assertEqual(self.wxr.wtp.errors, [])
        self.assertEqual(self.wxr.wtp.warnings, [])
        self.assertEqual(self.wxr.wtp.debugs, [])
        self.assertEqual(data, {})

    def test_head2(self):
        data = {}
        parse_word_head(
            self.wxr, "testpage", "noun", "testpage", data, False, None
        )
        self.assertEqual(self.wxr.wtp.errors, [])
        self.assertEqual(self.wxr.wtp.warnings, [])
        self.assertEqual(self.wxr.wtp.debugs, [])
        self.assertEqual(data, {})

    def test_head3(self):
        data = {}
        parse_word_head(
            self.wxr, "testpage", "noun", "testpAge", data, False, None
        )
        self.assertEqual(self.wxr.wtp.errors, [])
        self.assertEqual(self.wxr.wtp.warnings, [])
        self.assertEqual(self.wxr.wtp.debugs, [])
        self.assertEqual(
            data, {"forms": [{"form": "testpAge", "tags": ["canonical"]}]}
        )

    def test_head4(self):
        data = {}
        parse_word_head(
            self.wxr, "testpage", "noun", "testpage f", data, False, None
        )
        self.assertEqual(self.wxr.wtp.errors, [])
        self.assertEqual(self.wxr.wtp.warnings, [])
        self.assertEqual(self.wxr.wtp.debugs, [])
        self.assertEqual(data, {"tags": ["feminine"]})

    def test_head5(self):
        data = {}
        parse_word_head(
            self.wxr, "testpage", "noun", "testpAge m", data, False, None
        )
        self.assertEqual(self.wxr.wtp.errors, [])
        self.assertEqual(self.wxr.wtp.warnings, [])
        self.assertEqual(self.wxr.wtp.debugs, [])
        self.assertEqual(
            data,
            {
                "forms": [
                    {"form": "testpAge", "tags": ["canonical", "masculine"]},
                ]
            },
        )

    def test_head6(self):
        data = {}
        parse_word_head(
            self.wxr, "testpage", "noun", "testpage n", data, False, None
        )
        self.assertEqual(self.wxr.wtp.warnings, [])
        self.assertEqual(self.wxr.wtp.debugs, [])
        self.assertEqual(data, {"tags": ["neuter"]})

    def test_head7(self):
        data = {}
        parse_word_head(
            self.wxr, "testpage", "noun", "testpage c", data, False, None
        )
        self.assertEqual(self.wxr.wtp.warnings, [])
        self.assertEqual(self.wxr.wtp.debugs, [])
        self.assertEqual(data, {"tags": ["common-gender"]})

    def test_head8(self):
        data = {}
        self.wxr.wtp.start_section("Zulu")
        parse_word_head(
            self.wxr, "testpage", "noun", "testpage 1", data, False, None
        )
        self.assertEqual(self.wxr.wtp.warnings, [])
        self.assertEqual(self.wxr.wtp.debugs, [])
        self.assertEqual(data, {"tags": ["class-1"]})

    def test_head8b(self):
        # Trying to parse suffix 1 in English - should not get parsed
        data = {}
        parse_word_head(
            self.wxr, "testpage", "noun", "testpage 1", data, False, None
        )
        self.assertEqual(self.wxr.wtp.errors, [])
        self.assertEqual(self.wxr.wtp.warnings, [])
        self.assertNotEqual(self.wxr.wtp.debugs, [])
        self.assertEqual(
            data, {"forms": [{"form": "testpage 1", "tags": ["canonical"]}]}
        )

    def test_head9(self):
        data = {}
        parse_word_head(
            self.wxr,
            "testpage",
            "noun",
            "testpage f (plurale tantum, inanimate)",
            data,
            False,
            None,
        )
        self.assertEqual(self.wxr.wtp.warnings, [])
        self.assertEqual(self.wxr.wtp.debugs, [])
        self.assertEqual(
            data, {"tags": ["feminine", "inanimate", "plural", "plural-only"]}
        )

    def test_head10(self):
        data = {}
        parse_word_head(
            self.wxr,
            "testpage",
            "noun",
            "testpage f (plurale tantum, stem testpag, inanimate)",
            data,
            False,
            None,
        )
        self.assertEqual(self.wxr.wtp.warnings, [])
        self.assertEqual(self.wxr.wtp.debugs, [])
        self.assertEqual(
            data,
            {
                "tags": ["feminine", "inanimate", "plural", "plural-only"],
                "forms": [{"tags": ["stem"], "form": "testpag"}],
            },
        )

    def test_head11(self):
        data = {}
        parse_word_head(
            self.wxr,
            "testpage",
            "noun",
            "testpage f (plurale tantum, stem testpag, inanimate) (+ dative)",
            data,
            False,
            None,
        )
        self.assertEqual(self.wxr.wtp.warnings, [])
        self.assertEqual(self.wxr.wtp.debugs, [])
        # print(data)
        self.assertEqual(
            data,
            {
                "tags": [
                    "feminine",
                    "inanimate",
                    "plural",
                    "plural-only",
                    "with-dative",
                ],
                "forms": [{"tags": ["stem"], "form": "testpag"}],
            },
        )

    def test_head12(self):
        # McCune-Reischauer is used in Korean characters; we're really testing
        # the hyphen in keyword names
        data = {}
        parse_word_head(
            self.wxr,
            "testpage",
            "noun",
            "foo (McCune-Reischauer bar)",
            data,
            False,
            None,
        )
        self.assertEqual(self.wxr.wtp.warnings, [])
        self.assertEqual(self.wxr.wtp.debugs, [])
        self.assertEqual(
            data,
            {
                "forms": [
                    {"form": "foo", "tags": ["canonical"]},
                    {"form": "bar", "tags": ["McCune-Reischauer"]},
                ]
            },
        )

    def test_head13(self):
        data = {}
        parse_word_head(
            self.wxr, "testpage", "noun", "testpage f or m", data, False, None
        )
        self.assertEqual(self.wxr.wtp.warnings, [])
        self.assertEqual(self.wxr.wtp.debugs, [])
        self.assertEqual(data, {"tags": ["feminine", "masculine"]})

    def test_head14(self):
        data = {}
        parse_word_head(
            self.wxr, "testpage", "noun", "testpage f, m", data, False, None
        )
        self.assertEqual(self.wxr.wtp.warnings, [])
        self.assertEqual(self.wxr.wtp.debugs, [])
        self.assertEqual(data, {"tags": ["feminine", "masculine"]})

    def test_head15(self):
        data = {}
        parse_word_head(
            self.wxr, "testpage", "noun", "testpage f, m, n", data, False, None
        )
        self.assertEqual(self.wxr.wtp.warnings, [])
        self.assertEqual(self.wxr.wtp.debugs, [])
        self.assertEqual(data, {"tags": ["feminine", "masculine", "neuter"]})

    def test_head16(self):
        data = {}
        parse_word_head(
            self.wxr,
            "testpage",
            "noun",
            "testpage f or m or n",
            data,
            False,
            None,
        )
        self.assertEqual(self.wxr.wtp.warnings, [])
        self.assertEqual(self.wxr.wtp.debugs, [])
        self.assertEqual(data, {"tags": ["feminine", "masculine", "neuter"]})

    def test_head17(self):
        data = {}
        self.wxr.wtp.start_page("index")
        self.wxr.wtp.start_section("English")
        self.wxr.wtp.start_subsection("Noun")
        parse_word_head(
            self.wxr, "testpage", "noun", "index n", data, False, None
        )
        self.assertEqual(self.wxr.wtp.warnings, [])
        self.assertEqual(self.wxr.wtp.debugs, [])
        self.assertEqual(data, {"tags": ["neuter"]})

    def test_head18(self):
        data = {}
        self.wxr.wtp.start_page("index")
        self.wxr.wtp.start_section("English")
        self.wxr.wtp.start_subsection("Noun")
        parse_word_head(
            self.wxr,
            "testpage",
            "noun",
            "index m or f (genitive indicis); third declension",
            data,
            False,
            None,
        )
        self.assertEqual(self.wxr.wtp.warnings, [])
        self.assertEqual(self.wxr.wtp.debugs, [])
        self.assertEqual(
            data,
            {
                "tags": ["declension-3", "feminine", "masculine"],
                "forms": [
                    {"tags": ["genitive"], "form": "indicis"},
                ],
            },
        )

    def test_head19(self):
        data = {}
        self.wxr.wtp.start_page("index")
        self.wxr.wtp.start_section("English")
        self.wxr.wtp.start_subsection("Noun")
        parse_word_head(
            self.wxr, "testpage", "noun", "foo f or bar m", data, False, None
        )
        self.assertEqual(self.wxr.wtp.warnings, [])
        self.assertEqual(self.wxr.wtp.debugs, [])
        self.assertEqual(
            data,
            {
                "forms": [
                    {"form": "foo", "tags": ["canonical", "feminine"]},
                    {"form": "bar", "tags": ["canonical", "masculine"]},
                ]
            },
        )

    def test_head20(self):
        data = {}
        self.wxr.wtp.start_page("index")
        self.wxr.wtp.start_section("English")
        self.wxr.wtp.start_subsection("Noun")
        parse_word_head(
            self.wxr, "testpage", "noun", "foo or bar", data, False, None
        )
        self.assertEqual(self.wxr.wtp.warnings, [])
        self.assertEqual(self.wxr.wtp.debugs, [])
        self.assertEqual(
            data,
            {
                "forms": [
                    {"form": "foo", "tags": ["canonical"]},
                    {"form": "bar", "tags": ["canonical"]},
                ]
            },
        )

    def test_head21(self):
        data = {}
        self.wxr.wtp.start_page("index")
        self.wxr.wtp.start_section("English")
        self.wxr.wtp.start_subsection("Noun")
        parse_word_head(
            self.wxr,
            "testpage",
            "noun",
            "foo f or n or bar m or c",
            data,
            False,
            None,
        )
        self.assertEqual(self.wxr.wtp.warnings, [])
        self.assertEqual(self.wxr.wtp.debugs, [])
        self.assertEqual(
            data,
            {
                "forms": [
                    {
                        "form": "foo",
                        "tags": ["canonical", "feminine", "neuter"],
                    },
                    {
                        "form": "bar",
                        "tags": ["canonical", "common-gender", "masculine"],
                    },
                ]
            },
        )

    def test_head22(self):
        data = {}
        parse_word_head(
            self.wxr,
            "testpage",
            "noun",
            "testpage f or testpage2 m; person",
            data,
            False,
            None,
        )
        self.assertEqual(self.wxr.wtp.warnings, [])
        self.assertEqual(self.wxr.wtp.debugs, [])
        self.assertEqual(
            data,
            {
                "tags": ["person"],
                "forms": [
                    {"tags": ["canonical", "feminine"], "form": "testpage"},
                    {"tags": ["canonical", "masculine"], "form": "testpage2"},
                ],
            },
        )

    def test_head23(self):
        data = {}
        self.wxr.wtp.start_page("indubitables")
        self.wxr.wtp.start_section("English")
        self.wxr.wtp.start_subsection("Adjective")
        parse_word_head(
            self.wxr,
            "testpage",
            "adj",
            "indubitables m pl or f pl",
            data,
            False,
            None,
        )
        # print(json.dumps(data, indent=2))
        self.assertEqual(self.wxr.wtp.warnings, [])
        self.assertEqual(self.wxr.wtp.debugs, [])
        self.assertEqual(data, {"tags": ["feminine", "masculine", "plural"]})

    def test_head24(self):
        data = {}
        self.wxr.wtp.start_page("foo")
        self.wxr.wtp.start_section("Japanese")
        self.wxr.wtp.start_subsection("Noun")
        parse_word_head(
            self.wxr, "testpage", "noun", "foo (12 strokes)", data, False, None
        )
        self.assertEqual(self.wxr.wtp.warnings, [])
        self.assertEqual(self.wxr.wtp.debugs, [])
        self.assertEqual(
            data,
            {
                "forms": [
                    {"tags": ["strokes"], "form": "12"},
                ]
            },
        )

    def test_head25(self):
        data = {}
        self.wxr.wtp.start_page("smiley")
        self.wxr.wtp.start_section("English")
        self.wxr.wtp.start_subsection("Noun")
        parse_word_head(
            self.wxr,
            "testpage",
            "noun",
            "smiley m (plural smileys, diminutive smileytje n)",
            data,
            False,
            None,
        )
        self.assertEqual(self.wxr.wtp.warnings, [])
        self.assertEqual(self.wxr.wtp.debugs, [])
        self.assertEqual(
            data,
            {
                "tags": ["masculine"],
                "forms": [
                    {"tags": ["plural"], "form": "smileys"},
                    {"tags": ["diminutive", "neuter"], "form": "smileytje"},
                ],
            },
        )

    def test_head26(self):
        data = {}
        self.wxr.wtp.start_page("foos")
        self.wxr.wtp.start_section("English")
        self.wxr.wtp.start_subsection("Noun")
        parse_word_head(
            self.wxr,
            "testpage",
            "noun",
            "foos (plural of foo)",
            data,
            False,
            None,
        )
        self.assertEqual(self.wxr.wtp.warnings, [])
        self.assertEqual(self.wxr.wtp.debugs, [])
        self.assertEqual(
            data,
            {
                "forms": [
                    {"tags": ["plural-of"], "form": "foo"},
                ]
            },
        )

    def test_head27(self):
        data = {}
        self.wxr.wtp.start_page("أَبْلَعَ")
        self.wxr.wtp.start_section("Arabic")
        self.wxr.wtp.start_subsection("Verb")
        parse_word_head(
            self.wxr,
            "testpage",
            "verb",
            "أَبْلَعَ (ʾablaʿa) IV, non-past يُبْلِعُ‎‎ (yubliʿu)",
            data,
            False,
            None,
        )
        self.assertEqual(self.wxr.wtp.warnings, [])
        self.assertEqual(self.wxr.wtp.debugs, [])
        self.assertEqual(
            data,
            {
                "forms": [
                    {"form": "يُبْلِعُ‎‎", "roman": "yubliʿu", "tags": ["non-past"]},
                    {"form": "ʾablaʿa", "tags": ["romanization"]},
                ],
                "tags": ["form-iv"],
            },
        )

    def test_head28(self):
        data = {}
        self.maxDiff = 10000
        self.wxr.wtp.start_page("tell")
        self.wxr.wtp.start_section("English")
        self.wxr.wtp.start_subsection("Noun")
        parse_word_head(
            self.wxr,
            "testpage",
            "noun",
            "tell (third-person singular simple present tells, present participle telling, simple past and past participle told or (dialectal or nonstandard) telled)",
            data,
            False,
            None,
        )
        # print(json.dumps(data, indent=2, sort_keys=True))
        self.assertEqual(
            data,
            {
                "forms": [
                    {
                        "form": "tells",
                        "tags": ["present", "singular", "third-person"],
                    },
                    {"form": "telling", "tags": ["participle", "present"]},
                    {"form": "told", "tags": ["participle", "past"]},
                    {"form": "told", "tags": ["past"]},
                    {
                        "form": "telled",
                        "tags": ["dialectal", "participle", "past"],
                    },
                    {"form": "telled", "tags": ["dialectal", "past"]},
                ],
            },
        )

    def test_head29(self):
        data = {}
        self.maxDiff = 10000
        self.wxr.wtp.start_page("take")
        self.wxr.wtp.start_section("English")
        self.wxr.wtp.start_subsection("Noun")
        parse_word_head(
            self.wxr,
            "testpage",
            "noun",
            "take (third-person singular simple present takes, present participle taking, simple past took, past participle taken or (archaic or Scotland) tane)",
            data,
            False,
            None,
        )
        # print(json.dumps(data, indent=2, sort_keys=True))
        self.assertEqual(
            data,
            {
                "forms": [
                    {
                        "form": "takes",
                        "tags": ["present", "singular", "third-person"],
                    },
                    {"form": "taking", "tags": ["participle", "present"]},
                    {"form": "took", "tags": ["past"]},
                    {"form": "taken", "tags": ["participle", "past"]},
                    {
                        "form": "tane",
                        "tags": ["Scotland", "archaic", "participle", "past"],
                    },
                ],
            },
        )

    def test_head30(self):
        data = {}
        self.maxDiff = 10000
        self.wxr.wtp.start_page("burn")
        self.wxr.wtp.start_section("English")
        self.wxr.wtp.start_subsection("Noun")
        parse_word_head(
            self.wxr,
            "testpage",
            "noun",
            "burn (third-person singular simple present burns, present participle burning, simple past and past participle burned or (mostly Commonwealth) burnt or (obsolete) brent)",
            data,
            False,
            None,
        )
        # print(json.dumps(data, indent=2, sort_keys=True))
        self.assertEqual(
            data,
            {
                "forms": [
                    {
                        "form": "burns",
                        "tags": ["present", "singular", "third-person"],
                    },
                    {"form": "burning", "tags": ["participle", "present"]},
                    {"form": "burned", "tags": ["participle", "past"]},
                    {"form": "burned", "tags": ["past"]},
                    {
                        "form": "burnt",
                        "tags": ["Commonwealth", "participle", "past"],
                    },
                    {"form": "burnt", "tags": ["Commonwealth", "past"]},
                    {
                        "form": "brent",
                        "tags": ["obsolete", "participle", "past"],
                    },
                    {"form": "brent", "tags": ["obsolete", "past"]},
                ],
            },
        )

    def test_head31(self):
        data = {}
        self.maxDiff = 10000
        self.wxr.wtp.start_page("grind")
        self.wxr.wtp.start_section("English")
        self.wxr.wtp.start_subsection("Noun")
        parse_word_head(
            self.wxr,
            "testpage",
            "noun",
            "grind (third-person singular simple present grinds, present participle grinding, simple past and past participle ground or grinded) (see usage notes below)",
            data,
            False,
            None,
        )
        # print(json.dumps(data, indent=2, sort_keys=True))
        self.assertEqual(
            data,
            {
                "forms": [
                    {
                        "form": "grinds",
                        "tags": ["present", "singular", "third-person"],
                    },
                    {"form": "grinding", "tags": ["participle", "present"]},
                    {"form": "ground", "tags": ["participle", "past"]},
                    {"form": "ground", "tags": ["past"]},
                    {"form": "grinded", "tags": ["participle", "past"]},
                    {"form": "grinded", "tags": ["past"]},
                ],
            },
        )

    def test_head32(self):
        data = {}
        self.maxDiff = 10000
        self.wxr.wtp.start_page("rive")
        self.wxr.wtp.start_section("Danish")
        self.wxr.wtp.start_subsection("Noun")
        parse_word_head(
            self.wxr,
            "testpage",
            "noun",
            "rive (past tense rev, past participle revet, common gender attributive reven, plural or definite attributive revne)",
            data,
            False,
            None,
        )
        # print(json.dumps(data, indent=2, sort_keys=True))
        self.assertEqual(
            data,
            {
                "forms": [
                    {"form": "rev", "tags": ["past"]},
                    {"form": "revet", "tags": ["participle", "past"]},
                    {
                        "form": "reven",
                        "tags": [
                            "attributive",
                            "common-gender",
                            "participle",
                            "past",
                        ],
                    },
                    {
                        "form": "revne",
                        "tags": [
                            "attributive",
                            "definite",
                            "participle",
                            "past",
                            "singular",
                        ],
                    },
                    {
                        "form": "revne",
                        "tags": ["attributive", "participle", "past", "plural"],
                    },
                ],
            },
        )

    def test_head33(self):
        data = {}
        self.maxDiff = 10000
        self.wxr.wtp.start_page("rear admiral (lower half)")
        self.wxr.wtp.start_section("English")
        self.wxr.wtp.start_subsection("Noun")
        parse_word_head(
            self.wxr,
            "testpage",
            "noun",
            "rear admiral (lower half) (plural rear admirals (lower half))",
            data,
            False,
            None,
        )
        # print(json.dumps(data, indent=2, sort_keys=True))
        self.assertEqual(
            data,
            {
                "forms": [
                    {"form": "rear admirals (lower half)", "tags": ["plural"]}
                ]
            },
        )

    def test_head34(self):
        data = {}
        self.wxr.wtp.start_page("foo or baz")
        self.wxr.wtp.start_section("Latin")
        self.wxr.wtp.start_subsection("Noun")
        parse_word_head(
            self.wxr,
            "testpage",
            "noun",
            "foo or baz (plural)",
            data,
            False,
            None,
        )
        # print(json.dumps(data, indent=2, sort_keys=True))
        self.assertEqual(
            data,
            {
                # no 'canonical' because identical to title
                "tags": ["plural"]
            },
        )

    def test_head35(self):
        data = {}
        self.wxr.wtp.start_page("intueor")
        self.wxr.wtp.start_section("Latin")
        self.wxr.wtp.start_subsection("Noun")
        parse_word_head(
            self.wxr, "testpage", "noun", "intueor (plural)", data, False, None
        )
        # print(json.dumps(data, indent=2, sort_keys=True))
        self.assertEqual(
            data,
            {
                # no 'canonical' because identical to title
                "tags": ["plural"]
            },
        )

    def test_head_combining_diacritics1(self):
        # See https://en.wiktionary.org/wiki/-%DC%98#Assyrian_Neo-Aramaic
        # Issue Wiktextract #1034
        # WITHOUT DASH
        data = {}
        # Article title is missing combining diacritic
        self.wxr.wtp.start_page("ܘ")
        self.wxr.wtp.start_section("Assyrian Neo-Aramaic")
        self.wxr.wtp.start_subsection("Suffix")
        # Combining diacritic in head
        parse_word_head(self.wxr, "testpage", "suffix", "ܘܿ", data, False, None)
        # print(json.dumps(data, indent=2, sort_keys=True))
        self.assertEqual(
            data,
            {
                "forms": [
                    {"form": "ܘܿ", "tags": ["canonical"]},
                ],
            },
        )

    def test_head_combining_diacritics2(self):
        # See https://en.wiktionary.org/wiki/-%DC%98#Assyrian_Neo-Aramaic
        # Issue Wiktextract #1034
        # WITH DASH
        data = {}
        # Article title is missing combining diacritic
        self.wxr.wtp.start_page("-ܘ")
        self.wxr.wtp.start_section("Assyrian Neo-Aramaic")
        self.wxr.wtp.start_subsection("Suffix")
        # Combining diacritic in head
        parse_word_head(self.wxr, "testpage", "suffix", "-ܘܿ", data, False, None)
        # print(json.dumps(data, indent=2, sort_keys=True))
        self.assertEqual(
            data,
            {
                "forms": [
                    {"form": "-ܘܿ", "tags": ["canonical"]},
                ],
            },
        )

    def test_head_templates_regex(self):
        # GitHub issue 405
        from wiktextract.extractor.en.page import HEAD_TAG_RE

        self.assertTrue(HEAD_TAG_RE.fullmatch("ru-noun+") is not None)

    def test_head36(self):
        self.wxr.wtp.add_page(
            "Template:en-noun",
            10,
            "[[big]], [[fat]], [[hairy]] [[deal]], "
            "(plural [[big, fat, hairy deals]])",
        )
        self.wxr.wtp.start_page("big, fat, hairy deal")
        self.wxr.wtp.start_section("English")
        # self.wxr.wtp.start_subsection("Noun")
        parsed = self.wxr.wtp.parse(
            """==English==
====Noun====
{{en-noun}}

# test gloss"""
        )
        # print(parsed)
        langret = parse_language(self.wxr, parsed.children[0], "English", "en")
        # print(langret)
        self.assertEqual(self.wxr.wtp.warnings, [])
        self.assertEqual(self.wxr.wtp.debugs, [])
        # print(langret[0]["forms"][0])
        self.assertEqual(
            langret[0]["forms"][0],
            # commas are missing, why?
            {"tags": ["plural"], "form": "big, fat, hairy deals"},
        )

    def test_two_head_lines(self):
        # GH issue #732
        self.wxr.wtp.add_page(
            "Template:de-noun",
            10,
            """{{#switch: {{{1}}}
| f.sg = <span class="headword-line"><strong class="Latn headword" lang="de">Butter</strong>&nbsp;<span class="gender"><abbr title="feminine gender">f</abbr></span></span>
| #default = <span class="headword-line"><strong class="Latn headword" lang="de">Butter</strong>&nbsp;<span class="gender"><span class="ib-brac qualifier-brac">(</span><span class="ib-content qualifier-content">dialectal</span><span class="ib-brac qualifier-brac">)</span> <abbr title="masculine gender">m</abbr></span></span>
}}""",
        )
        self.assertEqual(
            parse_page(
                self.wxr,
                "Butter",
                """==German==
===Noun===
{{de-noun|f.sg}} ''or''<br />
{{de-noun|m[dialectal].sg}}

# [[butter]]""",
            )[0]["senses"][0]["tags"],
            ["feminine", "dialectal", "masculine"],
        )

    def test_converted_topic_is_not_form(self):
        # GH issue #906
        # "fandom slang" -> "slang lifestyle" in "tags.py"
        self.wxr.wtp.add_page(
            "Template:term-label",
            10,
            """<span class="usage-label-term"><span class="ib-brac">(</span><span class="ib-content">[[fandom]] [[slang]]<span class="ib-comma">,</span>&#32;sometimes&#32;[[derogatory]]</span><span class="ib-brac">)</span></span>""",
        )
        self.wxr.wtp.add_page(
            "Template:en-noun",
            10,
            """<span class="headword-line"><strong class="Latn headword" lang="en">chuunibyou</strong> (<i>[[Appendix:Glossary#countable|countable]] and [[Appendix:Glossary#uncountable|uncountable]]</i>, <i>plural</i> <b class="Latn form-of lang-en p-form-of" lang="en">[[chuunibyou#English|chuunibyou]]</b>)</span>""",
        )
        self.assertEqual(
            parse_page(
                self.wxr,
                "chuunibyou",
                """==English==
===Noun===
{{en-noun|~|chuunibyou}} {{term-label|en|fandom slang|sometimes|derogatory}}

# gloss""",
            )[0]["forms"],
            [{"form": "chuunibyou", "tags": ["plural"]}],
        )

    def test_english_forms_that_are_also_tag_words1(self):
        # Issue #967
        # Specifically only for English words
        # "clipping" is in valid tags...
        # Check if language section is "English", then if the checked
        # word starts with the title ([clip]ping) accept that even if
        # the distw is high (in this case, clipping and clip -> 0.5 distw())
        # THIS WORKS WITH A MANUAL WHITELIST
        data = {}
        self.maxDiff = 10000
        self.wxr.wtp.start_page("clip")
        self.wxr.wtp.start_section("English")
        self.wxr.wtp.start_subsection("verb")
        parse_word_head(
            self.wxr,
            "testpage",
            "verb",
            "clip (third-person singular simple present clips, present participle clipping, simple past and past participle clipped)",
            data,
            False,
            None,
        )
        # print(json.dumps(data, indent=2, sort_keys=True))
        self.assertEqual(
            data,
            {
                "forms": [
                    {
                        "form": "clips",
                        "tags": ["present", "singular", "third-person"],
                    },
                    {"form": "clipping", "tags": ["participle", "present"]},
                    {"form": "clipped", "tags": ["participle", "past"]},
                    {"form": "clipped", "tags": ["past"]},
                ],
            },
        )

    def test_english_tags_that_look_like_forms1(self):
        # Issue #1196
        # Specifically only for English words
        # THIS WORKS WITH A MANUAL BLACKLIST
        data = {}
        self.maxDiff = 10000
        self.wxr.wtp.start_page("unaccountability")
        self.wxr.wtp.start_section("English")
        self.wxr.wtp.start_subsection("noun")
        parse_word_head(
            self.wxr,
            "testpage",
            "noun",
            "unaccountability (countable and uncountable, plural unaccountabilities) ",
            data,
            False,
            None,
        )
        # print(json.dumps(data, indent=2, sort_keys=True))
        self.assertEqual(
            data,
            {
                "forms": [
                    {"form": "unaccountabilities", "tags": ["plural"]},
                ],
                "tags": [
                    "countable",
                    "uncountable",
                ],
            },
        )

    def test_vie_reading_template1(self):
        # Issue #1272
        data = {}
        self.maxDiff = 10000
        self.wxr.wtp.start_page("敎")
        self.wxr.wtp.start_section("Vietnamese")
        self.wxr.wtp.start_subsection("Han character")
        data = parse_page(
            self.wxr,
            "敎",
            """==Vietnamese==

===Han character===
{{vi-readings|rs=攴07
|hanviet=giao-test, giáo-test
|nom=dáo, dạy, giáo
}}
""",
        )
        # import json

        # print(json.dumps(data, indent=2, sort_keys=True, ensure_ascii=False))
        self.assertEqual(
            data,
            [
                {
                    "lang": "Vietnamese",
                    "lang_code": "vi",
                    "pos": "character",
                    "related": [
                        {"tags": ["han-viet-reading"], "word": "giao"},
                        {"tags": ["han-viet-reading"], "word": "giáo"},
                        {"tags": ["nom-reading"], "word": "dáo"},
                        {"tags": ["nom-reading"], "word": "dạy"},
                        {"tags": ["nom-reading"], "word": "giáo"},
                    ],
                    "senses": [{"raw_tags": ["han"], "tags": ["no-gloss"]}],
                    "word": "敎",
                }
            ],
        )

    def test_suffixes_at_end_of_form1(self):
        # Issue #1484
        data = {}
        self.wxr.wtp.start_page("foo")
        self.wxr.wtp.start_section("Japanese")
        self.wxr.wtp.start_subsection("Adjective")
        self.wxr.wtp.add_page(
            "Template:ja-adj",
            10,
            """
<p><span class="headword-line"><strong class="Jpan headword" lang="ja"><ruby>楽<rp>(</rp><rt><a href="/wiki/%E3%81%9F%E3%81%AE%E3%81%97%E3%81%84#Japanese" title="たのしい">たの</a></rt><rp>)</rp></ruby>しい</strong> <a href="/wiki/Wiktionary:Japanese_transliteration" title="Wiktionary:Japanese transliteration">•</a> (<span lang="ja-Latn" class="headword-tr tr Latn" dir="ltr"><a href="/wiki/tanoshii#Japanese" title="tanoshii">tanoshii</a></span></span>)&nbsp;<i><abbr title="-i (type I) inflection">-i</abbr></i> (<i>adverbial</i> <b class="Jpan" lang="ja"><a href="/wiki/%E6%A5%BD%E3%81%97%E3%81%8F#Japanese" title="楽しく"><ruby>楽<rp>(</rp><rt>たの</rt><rp>)</rp></ruby>しく</a></b> <span class="mention-gloss-paren annotation-paren">(</span><span class="tr">tanoshiku</span><span class="mention-gloss-paren annotation-paren">)</span>)
</p>""",
        )
        data = parse_page(
            self.wxr,
            "楽しい",
            """
==Japanese==

===Adjective===
{{ja-adj}}

# pleasant
""",
        )
        self.assertEqual(
            data,
            [
                {
                    "forms": [
                        {
                            "form": "楽しい",
                            "ruby": [("楽", "たの")],
                            "tags": ["canonical"],
                        },
                        {"form": "tanoshii", "tags": ["romanization"]},
                        {
                            "form": "楽しく",
                            "roman": "tanoshiku",
                            "ruby": [("楽", "たの")],
                            "tags": ["adverbial"],
                        },
                    ],
                    "head_templates": [
                        {
                            "args": {},
                            "expansion": "楽(たの)しい • (tanoshii) -i (adverbial 楽(たの)しく (tanoshiku))",
                            "name": "ja-adj",
                        }
                    ],
                    "lang": "Japanese",
                    "lang_code": "ja",
                    "pos": "adj",
                    "senses": [
                        {
                            "glosses": ["pleasant"],
                            "raw_glosses": ["pleasant"],
                            "tags": ["-i"],
                        }
                    ],
                    "word": "楽しい",
                }
            ],
        )

    def test_ja_head_end_labels(self):
        # Issue #1484
        for title, ruby, text, forms, tags in [
            (
                "走る",
                [("走", "はし")],
                "走(はし)る intransitive godan",
                ["走る"],
                ["godan", "intransitive"],
            ),
            (
                "給ふ",
                [("給", "たま")],
                "給(たま)ふ transitive or intransitive ^†yodan",
                ["給ふ"],
                ["intransitive", "transitive", "yodan"],
            ),
            (
                "静か",
                [("静", "しず")],
                "静(しず)か ^(←しづか)-na",
                ["静か"],
                ["-na"],
            ),
            (
                "有り得る",
                [("有", "あ"), ("得", "う")],
                "有(あ)り得(う)る intransitive irregular",
                ["有り得る"],
                ["intransitive", "irregular"],
            ),
        ]:
            with self.subTest(title=title):
                data = {}
                self.wxr.wtp.start_page(title)
                self.wxr.wtp.start_section("Japanese")
                parse_word_head(
                    self.wxr, title, "verb", text, data, False, None, ruby=ruby
                )
                self.assertEqual([f["form"] for f in data["forms"]], forms)
                self.assertEqual(data.get("tags"), tags)

    def test_suffixes_at_end_of_form2(self):
        # Don't chop off " -x" stuff if it's part of the word
        data = {}
        self.wxr.wtp.start_page("stand up -koomikko")
        self.wxr.wtp.start_section("Finnish")
        self.wxr.wtp.start_subsection("Noun")
        self.wxr.wtp.add_page(
            "Template:fi-noun",
            10,
            """
[[stand up]] -[[koomikko]]
""",
        )
        data = parse_page(
            self.wxr,
            "stand up -koomikko",
            """
==Finnish==

===Noun===
{{fi-noun}}

# stand-up comedian
""",
        )
        print(data)
        self.assertEqual(
            data,
            [
                {
                    "senses": [
                        {
                            "raw_glosses": ["stand-up comedian"],
                            "glosses": ["stand-up comedian"],
                        }
                    ],
                    "pos": "noun",
                    "head_templates": [
                        {
                            "name": "fi-noun",
                            "args": {},
                            "expansion": "stand up -koomikko",
                        }
                    ],
                    "word": "stand up -koomikko",
                    "lang": "Finnish",
                    "lang_code": "fi",
                }
            ],
        )

    def test_suffixes_at_end_of_form3(self):
        # Don't chop off " -x" stuff if it's part of the word
        data = {}
        self.wxr.wtp.start_page("stand up -koomikko -foo")
        self.wxr.wtp.start_section("Finnish")
        self.wxr.wtp.start_subsection("Noun")
        self.wxr.wtp.add_page(
            "Template:fi-noun",
            10,
            """
[[stand up]] -[[koomikko]] -[[foo]]
""",
        )
        data = parse_page(
            self.wxr,
            "stand up -koomikko -foo",
            """
==Finnish==

===Noun===
{{fi-noun}}

# stand-up comedian
""",
        )
        print(data)
        self.assertEqual(
            data,
            [
                {
                    "senses": [
                        {
                            "raw_glosses": ["stand-up comedian"],
                            "glosses": ["stand-up comedian"],
                        }
                    ],
                    "pos": "noun",
                    "head_templates": [
                        {
                            "name": "fi-noun",
                            "args": {},
                            "expansion": "stand up -koomikko -foo",
                        }
                    ],
                    "word": "stand up -koomikko -foo",
                    "lang": "Finnish",
                    "lang_code": "fi",
                }
            ],
        )

    def test_head_title_with_semicolon(self):
        data = {}
        self.wxr.wtp.title = "test; page"
        parse_word_head(
            self.wxr,
            "testpage",
            "noun",
            "test; page f, m, n",
            data,
            False,
            None,
        )
        self.assertEqual(self.wxr.wtp.warnings, [])
        self.assertEqual(self.wxr.wtp.debugs, [])
        self.assertEqual(data, {"tags": ["feminine", "masculine", "neuter"]})
        self.wxr.wtp.title = "testpage"

    def test_head_with_several_final_tags(self):
        data = {}
        parse_word_head(
            self.wxr,
            "testpage",
            "noun",
            "testpage class III gender m ",
            data,
            False,
            None,
        )
        self.assertEqual(self.wxr.wtp.warnings, [])
        self.assertEqual(self.wxr.wtp.debugs, [])
        self.assertEqual(data, {"tags": ["class-iii", "masculine"]})

    def test_head_link_collection_1(self):
        # Collect form link data (or at least try to) if it's weird
        self.wxr.wtp.start_page("testpage")
        data = parse_page(
            self.wxr,
            "testpage",
            """==Finnish==
===Noun===
'''testpage''', (feminine [[testpaga|testpagà]])
# foo""",
        )
        expected = [
            {
                "form": "testpagà",
                "links": [("testpagà", "testpaga")],
                "tags": ["feminine"],
            }
        ]
        self.assertEqual(len(data), 1)
        self.assertIn("forms", data[0])
        self.assertEqual(expected, data[0]["forms"])

    def test_head_link_collection_2(self):
        # Do not collect form link data that's not "weird"
        self.wxr.wtp.start_page("testpage")
        data = parse_page(
            self.wxr,
            "testpage",
            """==Finnish==
===Noun===
'''testpage''', (feminine [[testpaga|testpaga]])
# foo""",
        )
        expected = [
            {
                "form": "testpaga",
                "tags": ["feminine"],
            }
        ]
        self.assertEqual(len(data), 1)
        self.assertIn("forms", data[0])
        self.assertEqual(expected, data[0]["forms"])

    def test_head_link_collection_3(self):
        # Do not collect form link data that's not "weird"
        self.wxr.wtp.start_page("testpage")
        data = parse_page(
            self.wxr,
            "testpage",
            """==Finnish==
===Noun===
'''testpage''', (feminine [[testpaga#foo|testpagà]])
# foo""",
        )
        expected = [
            {
                "form": "testpagà",
                "links": [("testpagà", "testpaga")],
                "tags": ["feminine"],
            }
        ]
        self.assertEqual(len(data), 1)
        self.assertEqual(expected, data[0]["forms"])

    def test_head_link_collection_4(self):
        # Do not collect form link data that's not "weird"
        self.wxr.wtp.start_page("testpage")
        data = parse_page(
            self.wxr,
            "testpage",
            """==Finnish==
===Noun===
'''testpage''', (feminine [[testpaga#foo|testpaga]])
# foo""",
        )
        expected = [
            {
                "form": "testpaga",
                "tags": ["feminine"],
            }
        ]
        self.assertEqual(len(data), 1)
        self.assertIn("forms", data[0])
        self.assertEqual(expected, data[0]["forms"])

    def test_head_link_collection_long_1(self):
        # Collect multiple links if they match
        self.wxr.wtp.start_page("testpage")
        data = parse_page(
            self.wxr,
            "testpage",
            """==Finnish==
===Noun===
'''testpage''', (feminine [[testpaga|testpagà]] [[foo]])
# foo""",
        )
        expected = [
            {
                "form": "testpagà foo",
                "links": [("testpagà", "testpaga"), ("foo", "foo")],
                "tags": ["feminine"],
            }
        ]
        self.assertEqual(len(data), 1)
        self.assertIn("forms", data[0])
        self.assertEqual(expected, data[0]["forms"])

    def test_head_link_collection_long_2(self):
        # Do not collect form link data that's not "weird"
        self.wxr.wtp.start_page("testpage")
        data = parse_page(
            self.wxr,
            "testpage",
            """==Finnish==
===Noun===
'''testpage''', (feminine [[testpagà]] [[foo]])
# foo""",
        )
        expected = [
            {
                "form": "testpagà foo",
                "tags": ["feminine"],
            }
        ]
        self.assertEqual(len(data), 1)
        self.assertIn("forms", data[0])
        self.assertEqual(expected, data[0]["forms"])

    #     def test_head_link_collection_long_3(self):
    #         # See if we can handle commas in forms
    #         self.wxr.wtp.add_page(
    #             "Template:en-noun",
    #             10,
    #             "[[big]], [[fat]], [[hairy]] [[deal]], "
    #             "(plural [[bíg|big]], [[fat]], [[hairy]] [[deals]])",
    #         )
    #         self.wxr.wtp.start_page("big, fat, hairy deal")
    #         self.wxr.wtp.start_section("English")
    #         parsed = self.wxr.wtp.parse(
    #         """==English==
    # ====Noun====
    # {{en-noun}}
    # # test gloss
    # """)
    #         langret = parse_language(self.wxr, parsed.children[0], "English", "en")
    #         print(langret)
    #         self.assertEqual(self.wxr.wtp.warnings, [])
    #         self.assertEqual(self.wxr.wtp.debugs, [])
    #         print(langret[0])
    #         self.assertEqual(
    #             langret[0]["forms"][0],
    #             {"tags": ["plural"], "form": "big, fat, hairy deals"},
    #         )
    #         self.AssertTrue(False)

    def test_head_link_collection_long_4(self):
        # No commas...
        self.wxr.wtp.add_page(
            "Template:en-noun",
            10,
            "[[big]] [[fat]] [[hairy]] [[deal]], "
            "(plural [[foo|big]] [[fat]] [[hairy]] [[deals]], "
            "paucal [[big]] [[fat]] [[hairy]] [[dealpaucal]],"
            "genitive [[faa|big]] [[fat]] [[hairy]] [[dealiogen]])",
        )
        self.wxr.wtp.start_page("big fat hairy deal")
        self.wxr.wtp.start_section("English")
        parsed = self.wxr.wtp.parse(
            """==English==
====Noun====
{{en-noun}}
# test gloss
"""
        )
        langret = parse_language(self.wxr, parsed.children[0], "English", "en")
        # print(langret)
        self.assertEqual(self.wxr.wtp.warnings, [])
        self.assertEqual(self.wxr.wtp.debugs, [])
        self.assertEqual(len(langret[0]["forms"]), 3)
        plural, paucal, genitive = langret[0]["forms"]
        self.assertEqual(
            plural,
            {
                "tags": ["plural"],
                "form": "big fat hairy deals",
                "links": [
                    ("big", "foo"),
                    ("fat", "fat"),
                    ("hairy", "hairy"),
                    ("deals", "deals"),
                ],
            },
        )
        self.assertEqual(
            paucal,
            {
                "tags": ["paucal"],
                "form": "big fat hairy dealpaucal",
                # Links are not weird
            },
        )
        self.assertEqual(
            genitive,
            {
                "tags": ["genitive"],
                "form": "big fat hairy dealiogen",
                "links": [
                    ("big", "faa"),
                    ("fat", "fat"),
                    ("hairy", "hairy"),
                    ("dealiogen", "dealiogen"),
                ],
            },
        )

    def test_do_not_parse_labels_as_forms(self):
        self.wxr.wtp.add_page(
            "Template:en-noun",
            10,
            "testpage (ergative testpagoo)",
        )
        self.wxr.wtp.add_page(
            "Template:lb",
            10,
            "{{{2|}}}",
        )
        parsed = self.wxr.wtp.parse(
            """==Finnish==
====Noun====
{{en-noun}} {{lb|en|FOO}}
# test gloss
"""
        )
        langret = parse_language(self.wxr, parsed.children[0], "English", "en")
        self.assertEqual(self.wxr.wtp.warnings, [])
        self.assertEqual(self.wxr.wtp.debugs, [])
        self.assertEqual(len(langret[0]["forms"]), 1)
        self.assertEqual(
            langret[0]["forms"][0],
            {
                "tags": ["ergative"],
                "form": "testpagoo",
            },
        )

    def test_etymon_in_sibling_heads(self):
        self.wxr.wtp.add_page("Template:etymon", 10, "<span></span>")
        self.wxr.wtp.add_page("Template:head", 10, "'''{{PAGENAME}}'''")
        for pos in ("Root", "Suffix"):
            with self.subTest(pos=pos):
                entries = parse_page(
                    self.wxr,
                    "Reconstruction:Proto-Indo-European/sep-",
                    f"""==Proto-Indo-European==
==={pos}===
{{{{etymon|ine-pro|id=taste}}}}
{{{{head|ine-pro|{pos.lower()}}}}}
# to taste

==={pos}===
{{{{etymon|ine-pro|id=care}}}}
{{{{head|ine-pro|{pos.lower()}}}}}
# to care
""",
                )
                self.assertEqual(
                    [
                        [t["args"]["id"] for t in e["etymology_templates"]]
                        for e in entries
                    ],
                    [["taste"], ["care"]],
                )

    def test_etymon_in_head(self):
        self.wxr.wtp.add_page(
            "Template:etymon",
            10,
            "<span></span>",  # can't add empty page
        )
        self.wxr.wtp.add_page(
            "Template:ine-root",
            10,
            """<span class="headword-line"><strong class="Latn headword" lang="ine-pro">&#42;bʰeh₂-</strong> (<i>imperfective</i>)</span>[[Category:Proto-Indo-European lemmas|B¯HEH2-]][[Category:Proto-Indo-European roots|B¯HEH2-]][[Category:Proto-Indo-European CeH-shaped roots|B¯HEH2-]][[Category:Proto-Indo-European imperfective roots|B¯HEH2-]][[Category:Proto-Indo-European entries with incorrect language header|B¯HEH2-]][[Category:Pages with entries|BʰEH₂-]][[Category:Pages with 1 entry|BʰEH₂-]]""",
        )
        parsed = self.wxr.wtp.parse(
            """==Proto-Indo-European==

===Root 1===
{{etymon|ine-pro|id=shine|pos=root}}
{{ine-root|impf}}

# to [[shine]], glow [[light]]
"""
        )
        langret = parse_language(
            self.wxr, parsed.children[0], "Proto-Indo-European", "ine-pro"
        )
        self.assertEqual(len(langret[0]["forms"]), 1)
        self.assertEqual(len(langret[0]["etymology_templates"]), 1)
        self.assertEqual(
            langret[0]["etymology_templates"],
            [
                {
                    "name": "etymon",
                    "args": {"1": "ine-pro", "id": "shine", "pos": "root"},
                    "expansion": "",
                }
            ],
        )

    def test_etymon_in_head_with_tree_set(self):
        self.wxr.wtp.add_page(
            "Template:etymon",
            10,
            "<span>{{{foo|}}}{{{tree|}}}</span>",  # can't add empty page
        )
        self.wxr.wtp.add_page(
            "Template:ine-root",
            10,
            """<span class="headword-line"><strong class="Latn headword" lang="ine-pro">&#42;bʰeh₂-</strong> (<i>imperfective</i>)</span>[[Category:Proto-Indo-European lemmas|B¯HEH2-]][[Category:Proto-Indo-European roots|B¯HEH2-]][[Category:Proto-Indo-European CeH-shaped roots|B¯HEH2-]][[Category:Proto-Indo-European imperfective roots|B¯HEH2-]][[Category:Proto-Indo-European entries with incorrect language header|B¯HEH2-]][[Category:Pages with entries|BʰEH₂-]][[Category:Pages with 1 entry|BʰEH₂-]]""",
        )
        parsed = self.wxr.wtp.parse(
            """==Proto-Indo-European==

===Root 1===
{{etymon|ine-pro|id=shine|pos=root|foo=foo|tree=bar}}
{{ine-root|impf}}

# to [[shine]], glow [[light]]
"""
        )
        langret = parse_language(
            self.wxr, parsed.children[0], "Proto-Indo-European", "ine-pro"
        )
        self.assertEqual(len(langret[0]["forms"]), 1)
        print(langret[0]["etymology_templates"])
        self.assertEqual(len(langret[0]["etymology_templates"]), 1)
        self.assertEqual(
            langret[0]["etymology_templates"],
            [
                {
                    "name": "etymon",
                    "args": {
                        "1": "ine-pro",
                        "id": "shine",
                        "pos": "root",
                        "foo": "foo",
                    },
                    "expansion": "foo",
                }
            ],
        )
