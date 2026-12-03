from unittest import TestCase

from wikitextprocessor import Wtp

from wiktextract.config import WiktionaryConfig
from wiktextract.extractor.fr.inflection import extract_inflection
from wiktextract.extractor.fr.models import WordEntry
from wiktextract.extractor.fr.page import parse_page
from wiktextract.wxr_context import WiktextractContext


class TestInflection(TestCase):
    maxDiff = None

    def setUp(self) -> None:
        self.wxr = WiktextractContext(
            Wtp(lang_code="fr"),
            WiktionaryConfig(
                dump_file_lang_code="fr", capture_language_codes=None
            ),
        )

    def tearDown(self) -> None:
        self.wxr.wtp.close_db_conn()

    def test_fr_reg(self):
        page_data = [
            WordEntry(word="productrice", lang_code="fr", lang="Français")
        ]
        self.wxr.wtp.add_page(
            "Modèle:fr-rég",
            10,
            """
{|
! Singulier !! Pluriel
|-
|'''<span><bdi>productrice</bdi></span>'''
| <bdi>[[productrices#fr|productrices]]</bdi>
|-
|[[Annexe:Prononciation/français|<span>\\pʁɔ.dyk.tʁis\\</span>]]
|}""",
        )
        self.wxr.wtp.start_page("productrice")
        root = self.wxr.wtp.parse("{{fr-rég|pʁɔ.dyk.tʁis}}")
        extract_inflection(self.wxr, page_data, root.children[0])
        self.assertEqual(
            [d.model_dump(exclude_defaults=True) for d in page_data[-1].forms],
            [
                {"form": "productrice", "tags": ["singular"]},
                {
                    "form": "productrices",
                    "tags": ["plural"],
                    "ipas": ["\\pʁɔ.dyk.tʁis\\"],
                },
            ],
        )

    def test_fr_accord_al(self):
        # https://fr.wiktionary.org/wiki/animal#Adjectif
        page_data = [WordEntry(word="animal", lang_code="fr", lang="Français")]
        self.wxr.wtp.add_page(
            "Modèle:fr-accord-al",
            10,
            """{|class="flextable flextable-fr-mfsp"
|-
!class="invisible"|
!scope="col"| Singulier
!scope="col"| Pluriel
|- class="flextable-fr-m"
!scope="row"| Masculin
|[[animal]]<br>[[Annexe:Prononciation/français|<span>\\a.ni.mal\\</span>]]
|[[animaux]]<br>[[Annexe:Prononciation/français|<span>\\a.ni.mo\\</span>]]
|- class="flextable-fr-f"
!scope="row"| Féminin
|[[animale]]<br>[[Annexe:Prononciation/français|<span>\\a.ni.mal\\</span>]]
|[[animales]]<br>[[Annexe:Prononciation/français|<span>\\a.ni.mal\\</span>]]
|}""",
        )
        self.wxr.wtp.start_page("animal")
        root = self.wxr.wtp.parse("{{fr-accord-al|a.ni.m}}")
        extract_inflection(self.wxr, page_data, root.children[0])
        self.assertEqual(
            [d.model_dump(exclude_defaults=True) for d in page_data[-1].forms],
            [
                {
                    "form": "animal",
                    "tags": ["singular", "masculine"],
                    "ipas": ["\\a.ni.mal\\"],
                },
                {
                    "form": "animaux",
                    "tags": ["plural", "masculine"],
                    "ipas": ["\\a.ni.mo\\"],
                },
                {
                    "form": "animale",
                    "tags": ["singular", "feminine"],
                    "ipas": ["\\a.ni.mal\\"],
                },
                {
                    "form": "animales",
                    "tags": ["plural", "feminine"],
                    "ipas": ["\\a.ni.mal\\"],
                },
            ],
        )

    def test_multiple_lines_ipa(self):
        # https://fr.wiktionary.org/wiki/ration#Nom_commun_2
        # template "en-nom-rég"
        page_data = [WordEntry(word="ration", lang_code="en", lang="Anglais")]
        self.wxr.wtp.add_page(
            "Modèle:en-nom-rég",
            10,
            """{| class='flextable flextable-en'
! Singulier !! Pluriel
|-
| '''<span lang='en' xml:lang='en' class='lang-en'><bdi>ration</bdi></span>'''<br />[[Annexe:Prononciation/anglais|<span>\\ˈɹæʃ.ən\\</span>]]<br /><small>ou</small> [[Annexe:Prononciation/anglais|<span>\\ˈɹeɪʃ.ən\\</span>]]
|  <bdi lang='en' xml:lang='en' class='lang-en'>[[rations#en-flex-nom|rations]]</bdi><br />[[Annexe:Prononciation/anglais|<span>\\ˈɹæʃ.ənz\\</span>]]<br /><small>ou</small> [[Annexe:Prononciation/anglais|<span>\\ˈɹeɪʃ.ənz\\</span>]]
|}""",  # noqa: E501
        )
        self.wxr.wtp.start_page("ration")
        root = self.wxr.wtp.parse("{{en-nom-rég|ˈɹæʃ.ən|ˈɹeɪʃ.ən}}")
        extract_inflection(self.wxr, page_data, root.children[0])
        self.assertEqual(
            [d.model_dump(exclude_defaults=True) for d in page_data[-1].forms],
            [
                {
                    "form": "ration",
                    "tags": ["singular"],
                    "ipas": ["\\ˈɹæʃ.ən\\", "\\ˈɹeɪʃ.ən\\"],
                },
                {
                    "form": "rations",
                    "tags": ["plural"],
                    "ipas": ["\\ˈɹæʃ.ənz\\", "\\ˈɹeɪʃ.ənz\\"],
                },
            ],
        )

    def test_single_line_multiple_ipa(self):
        # https://fr.wiktionary.org/wiki/ration#Verbe
        # template "en-conj-rég"
        page_data = [WordEntry(word="ration", lang_code="en", lang="Anglais")]
        self.wxr.wtp.add_page(
            "Modèle:en-conj-rég",
            10,
            """{|class='flextable'
! Temps
! Forme
|-
! Infinitif
| <span lang='en' xml:lang='en' class='lang-en'><bdi>to</bdi></span> '''<span lang='en' xml:lang='en' class='lang-en'><bdi>ration</bdi></span>'''<br />[[Annexe:Prononciation/anglais|<span>\\ˈɹæʃ.ən\\</span>]]<small> ou </small>[[Annexe:Prononciation/anglais|<span>\\ˈɹeɪʃ.ən\\</span>]]
|}""",  # noqa: E501
        )
        self.wxr.wtp.start_page("ration")
        root = self.wxr.wtp.parse(
            "{{en-conj-rég|inf.pron=ˈɹæʃ.ən|inf.pron2=ˈɹeɪʃ.ən}}"
        )
        extract_inflection(self.wxr, page_data, root.children[0])
        self.assertEqual(
            [d.model_dump(exclude_defaults=True) for d in page_data[-1].forms],
            [
                {
                    "ipas": ["\\ˈɹæʃ.ən\\", "\\ˈɹeɪʃ.ən\\"],
                    "tags": ["infinitive"],
                    "form": "to ration",
                }
            ],
        )

    def test_invalid_ipa(self):
        # https://fr.wiktionary.org/wiki/animal#Nom_commun_3
        page_data = [WordEntry(word="animal", lang_code="en", lang="Français")]
        self.wxr.wtp.add_page(
            "Modèle:ast-accord-mf",
            10,
            """{|
! '''Singulier'''
! '''Pluriel'''
|-
| [[animal]]<span><br /><span>\\<small><span>[//fr.wiktionary.org/w/index.php?title=ration&action=edit Prononciation ?]</span></small>\\</span></span>
| [[animales]]<span><br /><span>\\<small><span>[//fr.wiktionary.org/w/index.php?title=ration&action=edit Prononciation ?]</span></small>\\</span></span>
|}""",  # noqa: E501
        )
        self.wxr.wtp.start_page("animal")
        root = self.wxr.wtp.parse(
            "{{ast-accord-mf|s=animal|ps=|p=animales|pp=}}"
        )
        extract_inflection(self.wxr, page_data, root.children[0])
        self.assertEqual(
            [d.model_dump(exclude_defaults=True) for d in page_data[-1].forms],
            [
                {"form": "animal", "tags": ["singular"]},
                {"form": "animales", "tags": ["plural"]},
            ],
        )

    def test_no_column_headers(self):
        # https://fr.wiktionary.org/wiki/一万#Nom_commun
        # template "zh-formes"
        page_data = [WordEntry(word="一万", lang_code="zh", lang="Chinois")]
        self.wxr.wtp.add_page(
            "Modèle:zh-formes",
            10,
            """{| class="flextable"
|-
! Simplifié
| <bdi lang="zh-Hans" xml:lang="zh-Hans" class="lang-zh-Hans">[[一万#zh|一万]]</bdi>
|-
! Traditionnel
| <bdi lang="zh-Hant" xml:lang="zh-Hant" class="lang-zh-Hant">[[一萬#zh|一萬]]</bdi>
|}""",  # noqa: E501
        )
        self.wxr.wtp.start_page("一万")
        root = self.wxr.wtp.parse("{{zh-formes|一万|一萬}}")
        extract_inflection(self.wxr, page_data, root.children[0])
        self.assertEqual(
            [d.model_dump(exclude_defaults=True) for d in page_data[-1].forms],
            [
                {"form": "一万", "tags": ["Simplified-Chinese"]},
                {"tags": ["Traditional-Chinese"], "form": "一萬"},
            ],
        )

    def test_fr_accord_s(self):
        page_data = [WordEntry(word="aastais", lang_code="fr", lang="Français")]
        self.wxr.wtp.add_page(
            "Modèle:fr-accord-s",
            10,
            """{|class="flextable flextable-fr-mfsp"

|-
! class="invisible" |
! scope="col" | Singulier
! scope="col" | Pluriel
|- class="flextable-fr-m"
! scope="row" | Masculin
|colspan="2"| [[aastais]]<br
/>[[Annexe:Prononciation/français|<span>\\a.a.stɛ\\</span>]]

|- class="flextable-fr-f"
! scope="row" | Féminin
| [[aastaise]]<br
/>[[Annexe:Prononciation/français|<span>\\a.a.stɛz\\</span>]]
| [[aastaises]]<br
/>[[Annexe:Prononciation/français|<span>\\a.a.stɛz\\</span>]]
|}""",
        )
        self.wxr.wtp.start_page("aastais")
        root = self.wxr.wtp.parse("{{fr-accord-s|a.a.stɛ|ms=aastais}}")
        extract_inflection(self.wxr, page_data, root.children[0])
        self.assertEqual(
            [d.model_dump(exclude_defaults=True) for d in page_data[-1].forms],
            [
                {
                    "form": "aastais",
                    "tags": ["singular", "plural", "masculine"],
                    "ipas": ["\\a.a.stɛ\\"],
                },
                {
                    "form": "aastaise",
                    "tags": ["singular", "feminine"],
                    "ipas": ["\\a.a.stɛz\\"],
                },
                {
                    "form": "aastaises",
                    "tags": ["plural", "feminine"],
                    "ipas": ["\\a.a.stɛz\\"],
                },
            ],
        )

    def test_fr_accord_personne(self):
        # https://fr.wiktionary.org/wiki/enculé_de_ta_race
        page_data = [
            WordEntry(word="enculé de ta race", lang_code="fr", lang="Français")
        ]
        self.wxr.wtp.add_page(
            "Modèle:fr-accord-personne",
            10,
            """{| class="flextable"
! colspan="2" class="invisible" |
! Singulier !! Pluriel
|-
! rowspan="2" | 1<sup>e</sup> personne
! Masculin
| [[enculé de ma race]]<br/>[[Annexe:Prononciation/français|<span>\\ɑ̃.ky.ˌle.də.ma.ˈʁas\\</span>]]
| [[enculés de notre race]]<br/>[[Annexe:Prononciation/français|<span>\\ɑ̃.ky.ˌle.də.nɔ.tʁə.ˈʁas\\</span>]]
|-
! Féminin
| [[enculée de ma race]]<br/>[[Annexe:Prononciation/français|<span>\\ɑ̃.ky.ˌle.də.ma.ˈʁas\\</span>]]
| [[enculées de notre race]]<br/>[[Annexe:Prononciation/français|<span>\\ɑ̃.ky.ˌle.də.ma.ˈʁas\\</span>]]
|}""",  # noqa: E501
        )
        self.wxr.wtp.start_page("enculé de ta race")
        root = self.wxr.wtp.parse(
            "{{fr-accord-personne|1ms = enculé de ma race}}"
        )
        extract_inflection(self.wxr, page_data, root.children[0])
        self.assertEqual(
            [d.model_dump(exclude_defaults=True) for d in page_data[-1].forms],
            [
                {
                    "form": "enculé de ma race",
                    "ipas": ["\\ɑ̃.ky.ˌle.də.ma.ˈʁas\\"],
                    "tags": ["singular", "first-person", "masculine"],
                },
                {
                    "form": "enculés de notre race",
                    "ipas": ["\\ɑ̃.ky.ˌle.də.nɔ.tʁə.ˈʁas\\"],
                    "tags": ["plural", "first-person", "masculine"],
                },
                {
                    "form": "enculée de ma race",
                    "ipas": ["\\ɑ̃.ky.ˌle.də.ma.ˈʁas\\"],
                    "tags": ["singular", "first-person", "feminine"],
                },
                {
                    "form": "enculées de notre race",
                    "ipas": ["\\ɑ̃.ky.ˌle.də.ma.ˈʁas\\"],
                    "tags": ["plural", "first-person", "feminine"],
                },
            ],
        )

    def test_ro_nom_tab(self):
        # https://fr.wiktionary.org/wiki/fenil#Nom_commun_4
        page_data = [WordEntry(word="fenil", lang_code="fr", lang="Français")]
        self.wxr.wtp.add_page(
            "Modèle:ro-nom-tab",
            10,
            """{| class="flextable"
! <span class="ligne-de-forme"  ><i>masculin</i></span>
! colspan=2 | Singulier
! colspan=2 | Pluriel
|-
! cas || non articulé || articulé || non articulé || articulé
|-
! Nominatif<br />Accusatif
| <bdi lang="ro" xml:lang="ro" class="lang-ro">[[fenil#ro-nom|fenil]]</bdi>
| <bdi lang="ro" xml:lang="ro" class="lang-ro">[[fenilul#ro-nom|fenilul]]</bdi>
| <bdi lang="ro" xml:lang="ro" class="lang-ro">[[fenili#ro-nom|fenili]]</bdi>
| <bdi lang="ro" xml:lang="ro" class="lang-ro">[[fenilii#ro-nom|fenilii]]</bdi>
|-
! Vocatif
| colspan=2| <bdi lang="ro" xml:lang="ro" class="lang-ro">[[fenilule#ro-nom|fenilule]]</bdi>
| colspan=2| <bdi lang="ro" xml:lang="ro" class="lang-ro">[[fenililor#ro-nom|fenililor]]</bdi>
|}""",  # noqa: E501
        )
        self.wxr.wtp.start_page("fenil")
        root = self.wxr.wtp.parse(
            """{{ro-nom-tab|gen=masculin
|ns=fenil |np=fenili
|as=fenilul |ap=fenilii
|ds=fenilului |dp=fenililor
|vs=fenilule |vp=fenililor
}}""",
        )
        extract_inflection(self.wxr, page_data, root.children[0])
        self.assertEqual(
            [d.model_dump(exclude_defaults=True) for d in page_data[-1].forms],
            [
                {
                    "form": "fenil",
                    "tags": [
                        "singular",
                        "indefinite",
                        "nominative",
                        "accusative",
                    ],
                },
                {
                    "form": "fenilul",
                    "tags": [
                        "singular",
                        "definite",
                        "nominative",
                        "accusative",
                    ],
                },
                {
                    "form": "fenili",
                    "tags": [
                        "plural",
                        "indefinite",
                        "nominative",
                        "accusative",
                    ],
                },
                {
                    "form": "fenilii",
                    "tags": ["plural", "definite", "nominative", "accusative"],
                },
                {
                    "form": "fenilule",
                    "tags": ["singular", "indefinite", "definite", "vocative"],
                },
                {
                    "form": "fenililor",
                    "tags": ["plural", "indefinite", "definite", "vocative"],
                },
            ],
        )

    def test_sv_nom_c_ar(self):
        # https://fr.wiktionary.org/wiki/robot#Nom_commun_7
        page_data = [WordEntry(word="robot", lang_code="fr", lang="Français")]
        self.wxr.wtp.add_page(
            "Modèle:sv-nom-c-ar",
            10,
            """{| class="flextable flextable-sv"
! class="invisible" |
|-
! Commun
! Indéfini
! Défini
|-
! Singulier
| class="sing-indef" |<bdi lang="sv" xml:lang="sv" class="lang-sv">[[robot|robot]]</bdi>
| class="sing-def" |<bdi lang="sv" xml:lang="sv" class="lang-sv">[[roboten#sv|roboten]]</bdi>
|-
! Pluriel
| class="plur-indef" |<bdi lang="sv" xml:lang="sv" class="lang-sv">[[robotar#sv|robotar]]</bdi>
| class="plur-def" |<bdi lang="sv" xml:lang="sv" class="lang-sv">[[robotarna#sv|robotarna]]</bdi>
|}""",  # noqa: E501
        )
        self.wxr.wtp.start_page("robot")
        root = self.wxr.wtp.parse("{{sv-nom-c-ar}}")
        extract_inflection(self.wxr, page_data, root.children[0])
        self.assertEqual(
            [d.model_dump(exclude_defaults=True) for d in page_data[-1].forms],
            [
                {"form": "robot", "tags": ["indefinite", "singular"]},
                {"form": "roboten", "tags": ["definite", "singular"]},
                {"form": "robotar", "tags": ["indefinite", "plural"]},
                {"form": "robotarna", "tags": ["definite", "plural"]},
            ],
        )

    def test_cs_decl_nom_ma_dur(self):
        # https://fr.wiktionary.org/wiki/robot#Nom_commun_1_2
        page_data = [WordEntry(word="robot", lang_code="fr", lang="Français")]
        self.wxr.wtp.add_page(
            "Modèle:cs-décl-nom-ma-dur",
            10,
            """{|class="flextable"
|-
!scope="col"| Cas<nowiki />
!scope="col"| Singulier<nowiki />
!scope="col"| Pluriel
|-
!scope="row"| Nominatif<nowiki />
| [[robot#cs-nom|robot''' ''']]<nowiki />
| [[roboti#cs-flex-nom|robot'''i ''']]<br /><small>''ou''</small> [[robotové#cs-flex-nom|robot'''ové ''']]<nowiki />
|}""",  # noqa: E501
        )
        self.wxr.wtp.start_page("robot")
        root = self.wxr.wtp.parse("{{cs-décl-nom-ma-dur|rad=robot}}")
        extract_inflection(self.wxr, page_data, root.children[0])
        self.assertEqual(
            [d.model_dump(exclude_defaults=True) for d in page_data[-1].forms],
            [
                {"form": "robot", "tags": ["singular", "nominative"]},
                {"form": "roboti", "tags": ["plural", "nominative"]},
                {"form": "robotové", "tags": ["plural", "nominative"]},
            ],
        )

    def test_en_adj(self):
        # https://fr.wiktionary.org/wiki/new
        page_data = [WordEntry(word="new", lang_code="en", lang="Anglais")]
        self.wxr.wtp.start_page("new")
        self.wxr.wtp.add_page(
            "Modèle:en-adj-er",
            10,
            """{| class="flextable"
! Nature
! Forme
|-
! class="titre" | Positif
| '''<span lang="en" xml:lang="en" class="lang-en"><bdi>new</bdi></span>'''<br />[[Annexe:Prononciation/anglais|<span class="API" title="Prononciation API">\\ˈnu\\</span>]]<small> ou </small>[[Annexe:Prononciation/anglais|<span class="API" title="Prononciation API">\\ˈnjuː\\</span>]]
|-
! class="titre" | Comparatif
| <bdi lang="en" xml:lang="en" class="lang-en">[[newer#en|newer]]</bdi><br />[[Annexe:Prononciation/anglais|<span class="API" title="Prononciation API">\\ˈnu.ɚ\\</span>]]<small> ou </small>[[Annexe:Prononciation/anglais|<span class="API" title="Prononciation API">\\ˈnjuː.ə\\</span>]]
|-
! class="titre" | Superlatif
| <bdi lang="en" xml:lang="en" class="lang-en">[[newest#en|newest]]</bdi><br />[[Annexe:Prononciation/anglais|<span class="API" title="Prononciation API">\\ˈnu.ɪst\\</span>]]<small> ou </small>[[Annexe:Prononciation/anglais|<span class="API" title="Prononciation API">\\ˈnjuː.ɪst\\</span>]]
|}""",  # noqa: E501
        )
        root = self.wxr.wtp.parse("{{en-adj-er|pron=ˈnu|pronGB=ˈnjuː}}")
        extract_inflection(self.wxr, page_data, root.children[0])
        self.assertEqual(
            [d.model_dump(exclude_defaults=True) for d in page_data[-1].forms],
            [
                {
                    "form": "new",
                    "tags": ["positive"],
                    "ipas": ["\\ˈnu\\", "\\ˈnjuː\\"],
                },
                {
                    "form": "newer",
                    "tags": ["comparative"],
                    "ipas": ["\\ˈnu.ɚ\\", "\\ˈnjuː.ə\\"],
                },
                {
                    "form": "newest",
                    "tags": ["superlative"],
                    "ipas": ["\\ˈnu.ɪst\\", "\\ˈnjuː.ɪst\\"],
                },
            ],
        )

    def test_fr_verbe_flexion(self):
        page_data = [WordEntry(word="dièse", lang_code="fr", lang="Français")]
        self.wxr.wtp.start_page("dièse")
        self.wxr.wtp.add_page(
            "Modèle:fr-verbe-flexion",
            10,
            """{|
!colspan="3"| <small>[[Conjugaison:français/diéser|Voir la conjugaison du verbe ''diéser'']]</small>
|-
!rowspan="2" | '''Indicatif'''
!rowspan="2" | '''Présent'''
|| je <nowiki />dièse
|-
|| il/elle/on dièse
|}""",
        )
        root = self.wxr.wtp.parse("{{fr-verbe-flexion|diéser}}")
        extract_inflection(self.wxr, page_data, root.children[0])
        self.assertEqual(
            [d.model_dump(exclude_defaults=True) for d in page_data[-1].forms],
            [
                {
                    "form": "je dièse",
                    "tags": ["indicative", "present"],
                },
                {
                    "form": "il/elle/on dièse",
                    "tags": ["indicative", "present"],
                },
            ],
        )

    def test_it_enclise(self):
        page_data = [
            WordEntry(word="abbacarla", lang_code="it", lang="Italien")
        ]
        self.wxr.wtp.start_page("abbacarla")
        self.wxr.wtp.add_page(
            "Modèle:it-enclise",
            10,
            """{| class="flextable"
! Infinitif
| colspan=2| '''<bdi>[[abbacare#it|abbacare]]</bdi>'''
|-
! pronom<br />personnel || singulier || pluriel
|-
! masculin
| <bdi>[[abbacarlo#it|abbacarlo]]</bdi>
| <bdi>[[abbacargli#it|abbacargli]]</bdi>
|}""",
        )
        root = self.wxr.wtp.parse("{{it-enclise|abbacare|abbacar|abbacando}}")
        extract_inflection(self.wxr, page_data, root.children[0])
        self.assertEqual(
            [d.model_dump(exclude_defaults=True) for d in page_data[-1].forms],
            [
                {
                    "form": "abbacare",
                    "tags": ["infinitive"],
                },
                {
                    "form": "abbacarlo",
                    "tags": ["singular", "masculine"],
                },
                {
                    "form": "abbacargli",
                    "tags": ["plural", "masculine"],
                },
            ],
        )

    def test_br_nom(self):
        page_data = [WordEntry(word="poltron", lang_code="br", lang="Breton")]
        self.wxr.wtp.start_page("poltron")
        self.wxr.wtp.add_page(
            "Modèle:br-nom",
            10,
            """{| class="flextable"
! Mutation
! Singulier
! Pluriel 1
! Pluriel 2
|-
! Non muté
| [[poltron#br|poltron]]
| [[poltroned#br|poltroned]]
| [[poltronien#br|poltronien]]
|}""",
        )
        root = self.wxr.wtp.parse("{{br-nom|poltron|poltroned|poltronien}}")
        extract_inflection(self.wxr, page_data, root.children[0])
        self.assertEqual(
            [d.model_dump(exclude_defaults=True) for d in page_data[-1].forms],
            [
                {"form": "poltron", "tags": ["singular", "unmutated"]},
                {"form": "poltroned", "tags": ["plural", "unmutated"]},
                {"form": "poltronien", "tags": ["plural", "unmutated"]},
            ],
        )

    def test_avk_tab_conjug(self):
        page_data = [WordEntry(word="aalar", lang_code="avk", lang="Kotava")]
        self.wxr.wtp.start_page("aalar")
        root = self.wxr.wtp.parse("{{avk-tab-conjug|aalá|aala}}")
        self.wxr.wtp.add_page(
            "Modèle:avk-tab-conjug",
            10,
            """{| class="flextable"
|-
! class="titre" colspan="4" align="center" | '''Conjugaison Présent Indicatif'''
|-
! Personne
! Singulier
! Personne
! Pluriel
|-
! 1
| [[aalá]]
! 1
| [[aalat|aala'''t''']]
|}""",
        )
        extract_inflection(self.wxr, page_data, root.children[0])
        self.assertEqual(
            [d.model_dump(exclude_defaults=True) for d in page_data[-1].forms],
            [
                {
                    "form": "aalá",
                    "tags": [
                        "present",
                        "indicative",
                        "singular",
                        "first-person",
                    ],
                },
                {
                    "form": "aalat",
                    "tags": ["present", "indicative", "plural", "first-person"],
                },
            ],
        )

    def test_eo_conj(self):
        page_data = [
            WordEntry(word="abdikanta", lang_code="eo", lang="Espéranto")
        ]
        self.wxr.wtp.start_page("abdikanta")
        self.wxr.wtp.add_page(
            "Modèle:eo-conj",
            10,
            """{| class="flextable"
|-
! Temps
! Passé
! Présent
! Futur
|-
!Substantif<br />actif
| [[abdikinto#eo|abdikinto(j,n)]]<br>[[abdikintino#eo|abdikintino(j,n)]]
|-
! Mode
! Conditionnel
! Volitif
! Infinitif
|-
! Présent
| [[abdikus#eo|abdikus]] || [[abdiku#eo|abdiku]]
|}""",
        )
        root = self.wxr.wtp.parse("{{eo-conj|abdik|adp=1|sub=mf|subp=}}")
        extract_inflection(self.wxr, page_data, root.children[0])
        self.assertEqual(
            [d.model_dump(exclude_defaults=True) for d in page_data[-1].forms],
            [
                {
                    "form": "abdikinto(j,n)",
                    "tags": ["past", "subsuntive", "active"],
                },
                {
                    "form": "abdikintino(j,n)",
                    "tags": ["past", "subsuntive", "active"],
                },
                {
                    "form": "abdikus",
                    "tags": ["conditional", "present"],
                },
                {
                    "form": "abdiku",
                    "tags": ["volitive", "present"],
                },
            ],
        )

    def test_fro_adj(self):
        self.wxr.wtp.add_page(
            "Modèle:fro-adj",
            10,
            """{| class="wikitable flextable"
! Nombre
! Cas
! Masculin
! Féminin
! Neutre
|-
! rowspan="2" | Singulier
! class="sous-titre" | Sujet
| <bdi lang="fro" xml:lang="fro" class="lang-fro">[[morz#fro|morz]]</bdi>
| rowspan="2" | <bdi lang="fro" xml:lang="fro" class="lang-fro">[[morte#fro|morte]]</bdi>
| rowspan="4" | '''<span lang="fro" xml:lang="fro" class="lang-fro"><bdi>mort</bdi></span>'''
|-
! class="sous-titre" | Régime
| '''<span lang="fro" xml:lang="fro" class="lang-fro"><bdi>mort</bdi></span>'''
|-
! rowspan="2" | Pluriel
! class="sous-titre" | Sujet
| '''<span lang="fro" xml:lang="fro" class="lang-fro"><bdi>mort</bdi></span>'''
| rowspan="2" | <bdi lang="fro" xml:lang="fro" class="lang-fro">[[mortes#fro|mortes]]</bdi>
|-
! class="sous-titre" | Régime
| <bdi lang="fro" xml:lang="fro" class="lang-fro">[[morz#fro|morz]]</bdi>
|}""",
        )
        data = parse_page(
            self.wxr,
            "mort",
            """== {{langue|fro}} ==
=== {{S|adjectif|fro}} ===
{{fro-adj|mss=morz|msp=mort|mrs=mort|mrp=morz|fs=morte|fp=mortes|n=mort}}
'''mort'''
# [[mort#fr|Mort]].""",
        )
        self.assertEqual(
            data[0]["forms"],
            [
                {"form": "morz", "tags": ["masculine", "singular", "subject"]},
                {
                    "form": "morte",
                    "tags": ["feminine", "singular", "subject", "oblique"],
                },
                {
                    "form": "mort",
                    "tags": [
                        "neuter",
                        "singular",
                        "subject",
                        "oblique",
                        "plural",
                    ],
                },
                {"form": "mort", "tags": ["masculine", "singular", "oblique"]},
                {"form": "mort", "tags": ["masculine", "plural", "subject"]},
                {
                    "form": "mortes",
                    "tags": ["feminine", "plural", "subject", "oblique"],
                },
                {"form": "morz", "tags": ["masculine", "plural", "oblique"]},
            ],
        )

    def test_ignore_hidden_table_cell(self):
        self.wxr.wtp.add_page(
            "Modèle:es-verbe-flexion",
            10,
            """{| class="wikitable flextable"<nowiki />
!colspan="3"|<small>[[Conjugaison:espagnol/amar|Voir la conjugaison du verbe ''<span lang="es" xml:lang="es" class="lang-es"><bdi>amar</bdi></span>'']]</small><nowiki />
|- style="vertical-align:top"
! rowspan="32" style="font-variant:small-caps;text-align:right"| '''Subjonctif'''
! rowspan="8" style="background-color:#FFDDBB" style="display:none"| '''Présent'''
|style="display:none"|que (yo) amare
|- style="vertical-align:top"
! rowspan="8" style="background-color:#FFDDBB" | '''Futur'''
||que (yo) amare
|- style="vertical-align:top"
|style="display:none"|que (tú) amare
|- style="vertical-align:top"
|style="display:none"|que (vos) amare
|- style="vertical-align:top"
||que (él/ella/ello/usted) amare
|}""",
        )
        data = parse_page(
            self.wxr,
            "amare",
            """== {{langue|es}} ==
=== {{S|verbe|es|flexion}} ===
{{es-verbe-flexion|amar|sub.f.1s=oui|sub.f.3s=oui}}
'''amare'''
# ''Première personne du singulier du futur du subjonctif de ''[[amar#es|amar]]''.''""",
        )
        self.assertEqual(
            data[0]["forms"],
            [
                {"form": "que (yo) amare", "tags": ["subjunctive", "future"]},
                {
                    "form": "que (él/ella/ello/usted) amare",
                    "tags": ["subjunctive", "future"],
                },
            ],
        )

    def test_ignore_empty_theoretical_ipa(self):
        self.wxr.wtp.add_page(
            "Modèle:osp-nom",
            10,
            """{| class="wikitable flextable"
! Singulier !! Pluriel
|-
| '''<span lang="osp" xml:lang="osp" class="lang-osp"><bdi>coraçon</bdi></span>'''<br /><abbr title="Prononciation théorique">*</abbr><span title="Prononciation à préciser">\\<small><span class="plainlinks stubedit">[//fr.wiktionary.org/w/index.php?title=cora%C3%A7on&action=edit Prononciation ?]</span></small>\\</span>[[Catégorie:Wiktionnaire:Prononciations  manquantes en vieil espagnol]]
|  <bdi lang="osp" xml:lang="osp" class="lang-osp">[[coraçones#osp-flex-nom|coraçones]]</bdi><br /><abbr title="Prononciation théorique">*</abbr><span title="Prononciation à préciser">\\<small><span class="plainlinks stubedit">[//fr.wiktionary.org/w/index.php?title=cora%C3%A7on&action=edit Prononciation ?]</span></small>\\</span>[[Catégorie:Wiktionnaire:Prononciations  manquantes en vieil espagnol]]
|}""",
        )
        data = parse_page(
            self.wxr,
            "coraçon",
            """== {{langue|osp}} ==
=== {{S|nom|osp}} ===
{{osp-nom|p=coraçones}}
'''coraçon'''
# [[cœur|Cœur]].""",
        )
        self.assertEqual(
            data[0]["forms"],
            [
                {"form": "coraçon", "tags": ["singular"]},
                {"form": "coraçones", "tags": ["plural"]},
            ],
        )

    def test_ancient_greek_article(self):
        self.wxr.wtp.add_page(
            "Modèle:grc-décl-nomf-1-α-ης",
            10,
            """{| class="wikitable flextable"
! Cas
! colspan="2" | Singulier
! colspan="2" | Pluriel
! colspan="2" | Duel
|-
! Nominatif
| class="droite article" | ἡ
| class="gauche" | [[Μοῦσα|Μοῦσ<span class="blue ">α</span>]]
| class="droite article" | αἱ
| class="gauche" | [[Μοῦσαι|Μοῦσ<span class="blue ">αι</span>]]
| class="droite article" | τὼ
| class="gauche" | [[Μούσ|Μούσ<span class="blue ">α</span>]]
|}""",
        )
        data = parse_page(
            self.wxr,
            "Μοῦσα",
            """== {{langue|grc}} ==
=== {{S|nom propre|grc}} ===
{{grc-décl-nomf-1-α-ης|Μοῦσ|Μούσ|Μουσ}}
# [[Muse#fr-nom|Muse]].""",
        )
        self.assertEqual(
            data[0]["forms"],
            [
                {
                    "form": "Μοῦσα",
                    "tags": ["singular", "nominative"],
                    "article": "ἡ",
                },
                {
                    "form": "Μοῦσαι",
                    "tags": ["plural", "nominative"],
                    "article": "αἱ",
                },
                {
                    "form": "Μούσα",
                    "tags": ["dual", "nominative"],
                    "article": "τὼ",
                },
            ],
        )

    def test_fi_décl_ihminen(self):
        self.wxr.wtp.add_page(
            "Modèle:fi-décl-ihminen",
            10,
            """<div class="inflection-table mw-collapsible">
<div>Déclinaison</div>
<div class="mw-collapsible-content">
{| class="wikitable flextable"
|-
! Cas
! Singulier
! Pluriel
|-
! [[accusatif|Accusatif]]
| '''<span lang="fi" xml:lang="fi" class="lang-fi"><bdi>ikäinen</bdi></span>'''<span id="ref-1">&#x202F;<sup>[[#reference-1|&#91;1&#93;]]</sup></span><br
/><bdi lang="fi" xml:lang="fi" class="lang-fi">[[ikäisen#fi|ikäisen]]</bdi><span id="ref-2">&#x202F;<sup>[[#reference-2|&#91;2&#93;]]</sup></span>
|-
| colspan="3" bgcolor="#EEEEF7" |
<div class="mw-collapsible mw-collapsed">''Notes''
<div class="mw-collapsible-content">
</div>
</div>
|}
</div>
</div>
{| class="wikitable flextable"
! scope="col" | Avec suffixes<br>possessifs
! scope="col" | Singulier
! scope="col" | Pluriel
|-
! scope="row" | 1<sup style="font-size:83.33%;line-height:1">re</sup> personne
|<bdi lang="fi" xml:lang="fi" class="lang-fi">[[ikäiseni#fi|ikäiseni]]</bdi>
|}""",
        )
        data = parse_page(
            self.wxr,
            "ikäinen",
            """== {{langue|fi}} ==
=== {{S|adjectif|fi|clé=ikz€€inen}} ===
{{fi-décl-ihminen|ikäi|ä}}
'''ikäinen'''
# Qui est de tel âge""",
        )
        self.assertEqual(
            data[0]["forms"],
            [
                {"form": "ikäinen", "tags": ["singular", "accusative"]},
                {"form": "ikäisen", "tags": ["singular", "accusative"]},
                {"form": "ikäiseni", "tags": ["singular", "first-person"]},
            ],
        )
