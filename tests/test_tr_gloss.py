from unittest import TestCase

from wikitextprocessor import Wtp

from wiktextract.config import WiktionaryConfig
from wiktextract.extractor.tr.page import parse_page
from wiktextract.wxr_context import WiktextractContext


class TestTrGloss(TestCase):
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

    def test_mastar_section(self):
        self.wxr.wtp.add_page(
            "Şablon:eo-çekim",
            10,
            "tekil şimdiki zaman isim-fiil etken çekimi: [[aboni]]",
        )
        page_data = parse_page(
            self.wxr,
            "abonanto",
            """==Esperanto dili==
===Mastar===
# {{eo-çekim|abon|anto}}""",
        )
        self.assertEqual(
            page_data,
            [
                {
                    "word": "abonanto",
                    "lang": "Esperanto dili",
                    "lang_code": "eo",
                    "pos": "noun",
                    "pos_title": "Mastar",
                    "tags": ["participle"],
                    "senses": [
                        {
                            "glosses": [
                                "tekil şimdiki zaman isim-fiil etken çekimi: "
                                "aboni"
                            ]
                        }
                    ],
                }
            ],
        )

    def test_nested_list(self):
        self.wxr.wtp.add_page(
            "Şablon:t",
            10,
            """{{#switch:{{{1}}}
| bilişim = (''bilişim'')[[Kategori:İngilizcede bilişim]]
| #default = (''bazen'', ''özellikle'')
}}""",
        )
        page_data = parse_page(
            self.wxr,
            "FAT",
            """==İngilizce==
===Kısaltma===
# {{t|dil=en|bilişim}} File Allocation Table
## Bir veya
### {{t|dil=en|bazen|özellikle}} [[FAT12]].""",
        )
        self.assertEqual(
            page_data[0]["senses"],
            [
                {
                    "categories": ["İngilizcede bilişim"],
                    "glosses": ["File Allocation Table"],
                    "topics": ["informatics"],
                },
                {
                    "categories": ["İngilizcede bilişim"],
                    "glosses": ["File Allocation Table", "Bir veya"],
                    "topics": ["informatics"],
                },
                {
                    "categories": ["İngilizcede bilişim"],
                    "glosses": ["File Allocation Table", "Bir veya", "FAT12."],
                    "topics": ["informatics"],
                    "tags": ["sometimes", "especially"],
                },
            ],
        )

    def test_ux(self):
        page_data = parse_page(
            self.wxr,
            "Zahn",
            """==Almanca==
===Ad===
# [[diş]]
#: {{ux|de|Der Zahnarzt entfernte ihr drei '''Zähne'''.|Diş hekimi '''dişler'''inden üçünü çıkardı.}}""",
        )
        self.assertEqual(
            page_data[0]["senses"],
            [
                {
                    "examples": [
                        {
                            "text": "Der Zahnarzt entfernte ihr drei Zähne.",
                            "bold_text_offsets": [(32, 37)],
                            "translation": "Diş hekimi dişlerinden üçünü çıkardı.",
                            "bold_translation_offsets": [(11, 17)],
                        }
                    ],
                    "glosses": ["diş"],
                }
            ],
        )

    def test_örnek(self):
        page_data = parse_page(
            self.wxr,
            "game",
            """==İngilizce==
===Ad===
# Oyun oynama [[an|ânı]]; [[maç]].
#: {{örnek|Sally won the '''game'''.|dil=en}}
#:: {{örnek|Sally '''oyunu''' kazandı.|dil=tr}}""",
        )
        self.assertEqual(
            page_data[0]["senses"],
            [
                {
                    "examples": [
                        {
                            "text": "Sally won the game.",
                            "bold_text_offsets": [(14, 18)],
                            "translation": "Sally oyunu kazandı.",
                            "bold_translation_offsets": [(6, 11)],
                        }
                    ],
                    "glosses": ["Oyun oynama ânı; maç."],
                }
            ],
        )

    def test_tr_ad(self):
        self.wxr.wtp.add_page(
            "Şablon:tr-ad",
            10,
            """<strong class="Latn headword" lang="tr">göz</strong> (''belirtme hâli'' <b class="Latn" lang="tr">[[gözü#Türkçe|gözü]]</b>, ''çoğulu'' <b class="Latn" lang="tr">[[gözler#Türkçe|gözler]]</b>)[[Category:Türkçe sözcükler|GÖZ]][[Category:Türkçe adlar|GÖZ]]""",
        )
        page_data = parse_page(
            self.wxr,
            "göz",
            """==Türkçe==
===Ad===
{{tr-ad}}
# [[bakış]], [[görüş]]""",
        )
        self.assertEqual(
            page_data[0]["forms"],
            [
                {"form": "gözü", "tags": ["accusative"]},
                {"form": "gözler", "tags": ["plural"]},
            ],
        )
        self.assertEqual(
            page_data[0]["categories"], ["Türkçe sözcükler", "Türkçe adlar"]
        )

    def test_low_quality(self):
        page_data = parse_page(
            self.wxr,
            "siyah",
            """==Türkçe==
===Ön ad===
:[1] siyah [[renkli]] [[olmak|olan]]
::''Siyah ekmek.''""",
        )
        self.assertEqual(
            page_data[0]["senses"],
            [
                {
                    "glosses": ["siyah renkli olan"],
                    "examples": [{"text": "Siyah ekmek."}],
                }
            ],
        )
    def test_example_trailing_author_ref(self):
        page_data = parse_page(
            self.wxr,
            "azamet",
            """==Türkçe==
===Ad===
{{tr-ad}}
# [[gurur]]
::''Arkadaşlarımdan ayrılıp onun yanına geçmek azametime dokundu.'' - R. N. Güntekin""",
        )
        self.assertEqual(
            page_data[0]["senses"],
            [
                {
                    "glosses": ["gurur"],
                    "examples": [
                        {
                            "text": "Arkadaşlarımdan ayrılıp onun yanına geçmek azametime dokundu.",
                            "ref": "R. N. Güntekin",
                        }
                    ],
                }
            ],
        )

    def test_example_trailing_author_ref_hash_colon(self):
        page_data = parse_page(
            self.wxr,
            "dok",
            """==Türkçe==
===Ad===
{{tr-ad}}
# [[tersane]]
#:''Çekiç sesleri geliyor doklardan. Güzelim bahar rüzgârında ter kokuları. İstanbul'u dinliyorum, gözlerim kapalı.'' - O. V. Kanık""",
        )
        self.assertEqual(
            page_data[0]["senses"],
            [
                {
                    "glosses": ["tersane"],
                    "examples": [
                        {
                            "text": "Çekiç sesleri geliyor doklardan. Güzelim bahar rüzgârında ter kokuları. İstanbul'u dinliyorum, gözlerim kapalı.",
                            "ref": "O. V. Kanık",
                        }
                    ],
                }
            ],
        )

    def test_kt_template_book_citation(self):
        page_data = parse_page(
            self.wxr,
            "mayıs",
            """==Türkçe==
===Ad===
{{tr-ad}}
# [[ay]]
#*'''2006:''' {{kt|başlık=Acı Lokma|yazar=Fahri ERDİNÇ|yayıncı=Yordam Kitap|yıl=2006|sayfa=31|tanıklık=Kalk, ocağın batmasın. '''Mayısın''' üstüne oturmuşsun.|dil=tr}}""",
        )
        self.assertEqual(
            page_data[0]["senses"],
            [
                {
                    "glosses": ["ay"],
                    "examples": [
                        {
                            "text": "Kalk, ocağın batmasın. Mayısın üstüne oturmuşsun.",
                            "bold_text_offsets": [(23, 30)],
                            "ref": "Fahri ERDİNÇ, Acı Lokma, 2006, 31, Yordam Kitap",
                        }
                    ],
                }
            ],
        )

    def test_mt_template_magazine_citation(self):
        page_data = parse_page(
            self.wxr,
            "leylek",
            """==Türkçe==
===Ad===
{{tr-ad}}
# [[kuş]]
#*'''2025:''' {{mt|dergi=Kitap-lık|sayı=239|yıl=2025|başlık=İki|yazar=Yasemin IŞIK|sayfa=112|tanıklık=Adem abi ve Yaren '''leyleğin''' yılda bir kez kavuştuğu bu anda, annem de ellerini göğsüne kavuşturmuş, başını sallayarak ekrana bakıyor.|dil=tr}}""",
        )
        self.assertEqual(
            page_data[0]["senses"],
            [
                {
                    "glosses": ["kuş"],
                    "examples": [
                        {
                            "text": "Adem abi ve Yaren leyleğin yılda bir kez kavuştuğu bu anda, annem de ellerini göğsüne kavuşturmuş, başını sallayarak ekrana bakıyor.",
                            "bold_text_offsets": [(18, 26)],
                            "ref": "Yasemin IŞIK, İki, Kitap-lık, 239, 2025, 112",
                        }
                    ],
                }
            ],
        )

    def test_quoted_plain_example_with_author(self):
        page_data = parse_page(
            self.wxr,
            "göz",
            """==Türkçe==
===Ad===
{{tr-ad}}
# [[organ]]
#* "Asıl felaket bu pınara sırt çevirmek, bu pınarın gözlerine taş tıkamak değil de ne olurdu?" - Tarık Buğra""",
        )
        self.assertEqual(
            page_data[0]["senses"],
            [
                {
                    "glosses": ["organ"],
                    "examples": [
                        {
                            "text": "Asıl felaket bu pınara sırt çevirmek, bu pınarın gözlerine taş tıkamak değil de ne olurdu?",
                            "ref": "Tarık Buğra",
                        }
                    ],
                }
            ],
        )

    def test_form_of_çekim_template_lists(self):
        self.wxr.wtp.add_page(
            "Şablon:karşılaştırma",
            10,
            """<span class='form-of-definition use-with-mention'><span class='cekim-aciklama-bag'><i class="Latn mention" lang="de">[[tauglich#Almanca|tauglich]]</i></span> sözcüğünün [[karşılaştırma derecesi]] çekimi</span>""",
        )
        self.wxr.wtp.add_page(
            "Şablon:çekim",
            10,
            """<span class='form-of-definition use-with-mention'><span class='cekim-aciklama-bag'><i class="Latn mention" lang="de">[[tauglich#Almanca|tauglich]]</i></span> sözcüğünün çekimi:</span>
##<span class='form-of-definition use-with-mention'><span class="inflection-of-conjoined">güçlü<span class="cekim_ayirici">/</span>karma</span> yalın eril tekil</span>
##<span class='form-of-definition use-with-mention'>güçlü <span class="inflection-of-conjoined">tamlayan<span class="cekim_ayirici">/</span>yönelme</span> dişil tekil</span>
##<span class='form-of-definition use-with-mention'>güçlü tamlayan çoğul</span>""",
        )
        page_data = parse_page(
            self.wxr,
            "tauglicher",
            """==Türkçe==
===Ön ad===
# {{karşılaştırma|de|tauglich}}
# {{çekim|dil=de|tauglich||güçlü//karma|nom|e|t|;|güçlü|gen//dat|d|t|;|güçlü|gen|ç}}""",
        )
        self.assertEqual(
            page_data[0]["senses"],
            [
                {
                    "form_of": [{"word": "tauglich"}],
                    "glosses": [
                        "tauglich sözcüğünün karşılaştırma derecesi çekimi"
                    ],
                    "tags": ["form-of"],
                },
                {
                    "form_of": [{"word": "tauglich"}],
                    "glosses": ["tauglich sözcüğünün çekimi:"],
                    "tags": ["form-of"],
                },
                {
                    "form_of": [{"word": "tauglich"}],
                    "glosses": [
                        "tauglich sözcüğünün çekimi:",
                        "güçlü/karma yalın eril tekil",
                    ],
                    "tags": ["form-of"],
                },
                {
                    "form_of": [{"word": "tauglich"}],
                    "glosses": [
                        "tauglich sözcüğünün çekimi:",
                        "güçlü tamlayan/yönelme dişil tekil",
                    ],
                    "tags": ["form-of"],
                },
                {
                    "form_of": [{"word": "tauglich"}],
                    "glosses": [
                        "tauglich sözcüğünün çekimi:",
                        "güçlü tamlayan çoğul",
                    ],
                    "tags": ["form-of"],
                },
            ],
        )

    def test_form_of_kısaltma(self):
        self.wxr.wtp.add_page("Şablon:t", 10, "(''kısa'')")
        self.wxr.wtp.add_page(
            "Şablon:kısaltma",
            10,
            """'''<span class="Latn" lang="de">[[türkisch#Almanca|türkisch]]es [[Restaurant#Almanca|Restaurant]]</span>''' kavramının [[kısaltma]]sı""",
        )
        page_data = parse_page(
            self.wxr,
            "Türke",
            """==Almanca==
===Ad===
# {{t|kısa|dil=de}} {{kısaltma|[[türkisch]]es [[Restaurant]]|dil=de}}
#: ''Gehen wir heute Abend zum '''Türken'''?''
#::''Bu akşam '''Türk restoranına''' gidiyor muyuz?''""",
        )
        self.assertEqual(
            page_data[0]["senses"],
            [
                {
                    "glosses": ["türkisches Restaurant kavramının kısaltması"],
                    "form_of": [
                        {
                            "word": "türkisches Restaurant",
                        }
                    ],
                    "tags": ["abbreviation", "form-of", "short-form"],
                    "examples": [
                        {
                            "text": "Gehen wir heute Abend zum Türken?",
                            "bold_text_offsets": [(26, 32)],
                            "translation": "Bu akşam Türk restoranına gidiyor muyuz?",
                            "bold_translation_offsets": [(9, 25)],
                        }
                    ],
                }
            ],
        )

    def test_kısaltma_bold_node(self):
        self.wxr.wtp.add_page(
            "Şablon:t", 10, "(''eğitim'')[[Kategori:Türkçede eğitim]]"
        )
        self.wxr.wtp.add_page(
            "Şablon:kısaltma",
            10,
            """'''<span class="Latn" lang="tr">Türkçe [[ders#Türkçe|ders]]i</span>''' kavramının [[kısaltma]]sı""",
        )
        page_data = parse_page(
            self.wxr,
            "Türkçe",
            """==Almanca==
===Özel ad===
#{{t|dil=tr|eğitim}} {{kısaltma|dil=tr|Türkçe [[ders]]i}}""",
        )
        self.assertEqual(
            page_data[0]["senses"],
            [
                {
                    "categories": ["Türkçede eğitim"],
                    "glosses": ["Türkçe dersi kavramının kısaltması"],
                    "form_of": [{"word": "Türkçe dersi"}],
                    "tags": ["abbreviation", "form-of"],
                    "topics": ["education"],
                }
            ],
        )

    def test_özel_çoğul(self):
        self.wxr.wtp.add_page(
            "Şablon:tr-özel ad",
            10,
            """<strong class="Latn headword" lang="tr">Türkçe</strong> (''belirtme hâli'' <b class="Latn" lang="tr">[[Türkçeyi#Türkçe|Türkçeyi]]</b>)[[Category:Türkçe sözcükler|TÜRKÇE]][[Category:Türkçe özel adlar|TÜRKÇE]]""",
        )
        self.wxr.wtp.add_page(
            "Şablon:özel çoğul", 10, ", ''çoğulu'' '''[[Türkçeler]]'''"
        )
        self.wxr.wtp.add_page(
            "Şablon:sahiplik",
            10,
            ", ''sahiplik şekli'' '''[[Türkçesi|Türkçe -si]]'''",
        )
        page_data = parse_page(
            self.wxr,
            "Türkçe",
            """==Türkçe==
===Özel ad===
{{tr-özel ad}}{{özel çoğul|tr|e}}{{sahiplik|si}}
# [[Türkiye]] [[ve]]""",
        )
        self.assertEqual(
            page_data[0]["forms"],
            [
                {"form": "Türkçeyi", "tags": ["accusative"]},
                {"form": "Türkçeler", "tags": ["plural"]},
                {"form": "Türkçesi", "tags": ["possessive"]},
            ],
        )
        self.assertEqual(
            page_data[0]["categories"],
            ["Türkçe sözcükler", "Türkçe özel adlar"],
        )

    def test_sahiplik(self):
        self.wxr.wtp.add_page(
            "Şablon:tr-özel ad",
            10,
            """<strong class="Latn headword" lang="tr">Avusturya</strong> (''belirtme hâli'' <b class="Latn" lang="tr">[[Avusturya'yı#Türkçe|Avusturya'yı]]</b>)[[Category:Türkçe sözcükler|AVUSTURYA]][[Category:Türkçe özel adlar|AVUSTURYA]]""",
        )
        self.wxr.wtp.add_page(
            "Şablon:sahiplik",
            10,
            """, ''sahiplik şekli'' '''[[Avusturya'sı|Avusturya -'sı]]'''""",
        )
        page_data = parse_page(
            self.wxr,
            "Avusturya",
            """==Türkçe==
===Özel ad===
{{tr-özel ad|a=1}}{{sahiplik|sı|1}}
# [[Orta Avrupa]]'da""",
        )
        self.assertEqual(
            page_data[0]["forms"],
            [
                {"form": "Avusturya'yı", "tags": ["accusative"]},
                {"form": "Avusturya'sı", "tags": ["possessive"]},
            ],
        )
        self.assertEqual(
            page_data[0]["categories"],
            ["Türkçe sözcükler", "Türkçe özel adlar"],
        )

    def test_two_pos_header_tags(self):
        self.wxr.wtp.add_page(
            "Şablon:başlık başı",
            10,
            """<strong class="Latn headword" lang="it">Aabid</strong>&nbsp;<span class="gender"><abbr title="eril cinsiyet">e</abbr>, <abbr title="dişil cinsiyet">d</abbr></span>[[Category:İtalyanca sözcükler|AABID]]""",
        )
        page_data = parse_page(
            self.wxr,
            "Aabid",
            """==Türkçe==
===Özel ad===
{{başlık başı|it|özel ad|c=e|c2=d}}

# Bir soyadı.""",
        )
        self.assertEqual(page_data[0]["tags"], ["masculine", "feminine"])
        self.assertEqual(page_data[0]["categories"], ["İtalyanca sözcükler"])

    def test_at_template(self):
        self.wxr.wtp.add_page(
            "Şablon:AT:Kur'an",
            10,
            """'''[[Ek:Açıklamalar#MS|M.S.]] 609–632''', ''[[w:tr:Kur'an|Kur'an]]'', [https://quran.com/89/20 89<nowiki/>:20]<br>وَتُحِبُّونَ الْمَالَ '''حُبًّا''' جَمًّا&nbsp;–&nbsp;Ve malı da pek çok '''seviyorsunuz'''.""",
        )
        page_data = parse_page(
            self.wxr,
            "Aabid",
            """==Arapça==
===Ad===
# [[sevgi]]
#* {{AT:Kur'an|89|20|pasaj=وَتُحِبُّونَ الْمَالَ '''حُبًّا''' جَمًّا|t=Ve malı da pek çok '''seviyorsunuz'''.}}""",
        )
        self.assertEqual(
            page_data[0]["senses"],
            [
                {
                    "glosses": ["sevgi"],
                    "examples": [
                        {
                            "text": "وَتُحِبُّونَ الْمَالَ حُبًّا جَمًّا",
                            "bold_text_offsets": [(22, 28)],
                            "translation": "Ve malı da pek çok seviyorsunuz.",
                            "bold_translation_offsets": [(19, 31)],
                            "ref": "M.S. 609–632, Kur'an, 89:20",
                        }
                    ],
                }
            ],
        )

    def test_at_only_has_t(self):
        self.wxr.wtp.add_page(
            "Şablon:AT:Kur'an",
            10,
            """'''[[Ek:Açıklamalar#MS|M.S.]] 609–632''', ''[[w:tr:Kur'an|Kur'an]]'', [https://quran.com/112/1-4 112<nowiki/>:1-4]<br>De ki: "'''Allah''' Ehad'dır. '''Allah''' Samet'tir. Hiç kimse ondan doğmamış ve o doğrulmamıştır. Eşi benzeri olmayan ilahtır.""",
        )
        page_data = parse_page(
            self.wxr,
            "Allah",
            """==Türkçe==
===Özel ad===
# [[Tanrı]]
#* {{AT:Kur'an|112|1-4|t=De ki: "'''Allah''' Ehad'dır. '''Allah''' Samet'tir. Hiç kimse ondan doğmamış ve o doğrulmamıştır. Eşi benzeri olmayan ilahtır.}}""",
        )
        self.assertEqual(
            page_data[0]["senses"],
            [
                {
                    "glosses": ["Tanrı"],
                    "examples": [
                        {
                            "text": """De ki: "Allah Ehad'dır. Allah Samet'tir. Hiç kimse ondan doğmamış ve o doğrulmamıştır. Eşi benzeri olmayan ilahtır.""",
                            "bold_text_offsets": [(8, 13), (24, 29)],
                            "ref": "M.S. 609–632, Kur'an, 112:1-4",
                        }
                    ],
                }
            ],
        )

    def test_at_template_as_ref(self):
        self.wxr.wtp.add_page(
            "Şablon:AT:Kur'an",
            10,
            """'''[[Ek:Açıklamalar#MS|M.S.]] 609–632''', ''[[w:tr:Kur'an|Kur'an]]'', [https://quran.com/4/78 4<nowiki/>:78]<br>""",
        )
        page_data = parse_page(
            self.wxr,
            "موت",
            """==Arapça==
===Ad===
# [[ölüm]]
#* {{AT:Kur'an|4|78}}
#*: {{örnek|dil=ar|‎أَيۡنَمَا تَكُونُوا۟ يُدۡرِككُّمُ '''ٱلۡمَوۡتُ''' وَلَوۡ كُنتُمۡ فِي بُرُوجࣲ مُّشَيَّدَةࣲ|t=
Nerede olursanız olun, sağlam ve tahkim edilmiş kaleler içinde bulunsanız bile '''ölüm''' size ulaşacaktır.}}""",
        )
        self.assertEqual(
            page_data[0]["senses"],
            [
                {
                    "glosses": ["ölüm"],
                    "examples": [
                        {
                            "ref": "M.S. 609–632, Kur'an, 4:78",
                            "text": "أَيۡنَمَا تَكُونُوا۟ يُدۡرِككُّمُ ٱلۡمَوۡتُ وَلَوۡ كُنتُمۡ فِي بُرُوجࣲ مُّشَيَّدَةࣲ",
                            "bold_text_offsets": [(34, 43)],
                            "translation": "Nerede olursanız olun, sağlam ve tahkim edilmiş kaleler içinde bulunsanız bile ölüm size ulaşacaktır.",
                            "bold_translation_offsets": [(79, 83)],
                        }
                    ],
                }
            ],
        )

    def test_en_ad_tags(self):
        self.wxr.wtp.add_page(
            "Şablon:en-ad",
            10,
            """<strong class="Latn headword" lang="en">AIS</strong> (''[[Ek:Açıklamalar#sayılabilen|sayılabilen]] ve [[Ek:Açıklamalar#sayılamayan|sayılamayan]]'', ''çoğulu'' <b class="Latn" lang="en">[[AISs#İngilizce|AISs]]</b> ''veya'' <b class="Latn" lang="en">[[AISes#İngilizce|AISes]]</b> ''veya'' <b class="Latn" lang="en">[[AIS's#İngilizce|AIS's]]</b>)[[Category:İngilizce sözcükler]]""",
        )
        page_data = parse_page(
            self.wxr,
            "AIS",
            """==İngilizce==
===Kısaltma===
{{en-ad|~|s|AISes|AIS's}}
# sense""",
        )
        self.assertEqual(page_data[0]["categories"], ["İngilizce sözcükler"])
        self.assertEqual(
            page_data[0]["forms"],
            [
                {
                    "form": "AISs",
                    "tags": ["countable", "uncountable", "plural"],
                },
                {
                    "form": "AISes",
                    "tags": ["countable", "uncountable", "plural"],
                },
                {
                    "form": "AIS's",
                    "tags": ["countable", "uncountable", "plural"],
                },
            ],
        )

    def test_stressed_form(self):
        self.wxr.wtp.add_page(
            "Şablon:başlık başı",
            10,
            """<strong class="Cyrl headword" lang="ru">аберра́нтен</strong> (<span lang="ru-Latn" class="headword-tr tr Latn" dir="ltr">aberránten</span>)[[Category:Rusça sözcükler|АБЕРРАНТЕН]][[Category:Rusça çekimli ön adlar|АБЕРРАНТЕН]]""",
        )
        page_data = parse_page(
            self.wxr,
            "аберрантен",
            """==Rusça==
===Ön ad===
{{başlık başı|ru|çekimli ön ad|baş=аберра́нтен}}

# {{çekim|dil=ru|аберра́нтный||kısa|e|t}}""",
        )
        self.assertEqual(
            page_data[0]["forms"],
            [
                {"form": "аберра́нтен", "tags": ["canonical"]},
                {"form": "aberránten", "tags": ["transliteration"]},
            ],
        )

    def test_nested_gloss_not_copy_parent_examples(self):
        page_data = parse_page(
            self.wxr,
            "elma",
            """==Türkçe==
===Ad===
# [[elma ağacı]]nın meyvesi
#: ''Elma yedim.''
## [[elma ağacı]]""",
        )
        self.assertEqual(
            page_data[0]["senses"],
            [
                {
                    "glosses": ["elma ağacının meyvesi"],
                    "examples": [{"text": "Elma yedim."}],
                },
                {"glosses": ["elma ağacının meyvesi", "elma ağacı"]},
            ],
        )

    def test_note_section_plain_text(self):
        page_data = parse_page(
            self.wxr,
            "vulva",
            """==Türkçe==
===Ad===
# [[kadın]] [[cinsel]] organlarının [[dış]] [[kısım|kısmı]]

====Açıklamalar====
Dışarıdan görülebilen büyük ve küçük dudaklar, [[klitoris]], [[vajina]] girişi, [[idrar deliği]] gibi yapıların tümünü kapsar""",
        )
        self.assertEqual(
            page_data[0]["notes"],
            [
                "Dışarıdan görülebilen büyük ve küçük dudaklar, klitoris, "
                "vajina girişi, idrar deliği gibi yapıların tümünü kapsar"
            ],
        )

    def test_note_section_only_table_template(self):
        self.wxr.wtp.add_page(
            "Şablon:de-ön ad-tablo",
            10,
            """<div class="NavFrame">
<div class="NavHead">schlecht ön adının çekimi</div>
<div class="NavContent">
{|
|-
! tekil
|-
| schlechter
|}
</div></div>""",
        )
        for section in [
            "{{de-ön ad-tablo}}",
            "{{de-ön ad-tablo}}\nveya\n{{de-ön ad-tablo}}",
        ]:
            with self.subTest(section=section):
                page_data = parse_page(
                    self.wxr,
                    "schlecht",
                    "==Almanca==\n===Ön ad===\n# [[kötü]]\n\n"
                    "====Açıklamalar====\n" + section,
                )
                self.assertNotIn("notes", page_data[0])

    def test_example_section_quote(self):
        page_data = parse_page(
            self.wxr,
            "sismograf",
            """==Türkçe==
===Ad===
# [[depremyazar]]

====Örnekler====
# "Halk sanatçısı, halkın bir '''sismografı''' gibidir."- H. Taner.
# ''"Bu '''sismograf''' bozuk."''- .
# Yeni bir '''sismograf''' aldık.
# """,
        )
        self.assertEqual(
            page_data[0]["senses"],
            [
                {
                    "glosses": ["depremyazar"],
                    "examples": [
                        {
                            "text": "Halk sanatçısı, halkın bir sismografı "
                            "gibidir.",
                            "bold_text_offsets": [(27, 37)],
                            "ref": "H. Taner.",
                        },
                        {
                            "text": "Bu sismograf bozuk.",
                            "bold_text_offsets": [(3, 12)],
                        },
                        {
                            "text": "Yeni bir sismograf aldık.",
                            "bold_text_offsets": [(9, 18)],
                        },
                    ],
                }
            ],
        )

    def test_example_section_translation(self):
        page_data = parse_page(
            self.wxr,
            "mare",
            """==İtalyanca==
===Ad===
# [[deniz]]

====Örnekler====
# ''un '''mare''' di [[preoccupazione|preoccupazioni]]'' → bir sürü kaygı (endişe)
# ''Il '''mare''' è calmo.''
::'''''Deniz''' sakin.''
# mare blu : mavi deniz
::[1] mare nero""",
        )
        self.assertEqual(
            page_data[0]["senses"][0]["examples"],
            [
                {
                    "text": "un mare di preoccupazioni",
                    "bold_text_offsets": [(3, 7)],
                    "translation": "bir sürü kaygı (endişe)",
                },
                {
                    "text": "Il mare è calmo.",
                    "bold_text_offsets": [(3, 7)],
                    "translation": "Deniz sakin.",
                    "bold_translation_offsets": [(0, 5)],
                },
                {"text": "mare blu", "translation": "mavi deniz"},
                {"text": "mare nero"},
            ],
        )

    def test_example_section_several_senses(self):
        page_data = parse_page(
            self.wxr,
            "mirasçı",
            """==Türkçe==
===Ad===
# [[kalıtçı]]
# [[varis]]

====Örnekler====
:[2] "Aradım buldum tarlanın '''mirasçısını'''."- N. Cumalı
: Mirasçı geldi.""",
        )
        self.assertEqual(
            page_data[0]["senses"],
            [
                {"glosses": ["kalıtçı"]},
                {
                    "glosses": ["varis"],
                    "examples": [
                        {
                            "text": "Aradım buldum tarlanın mirasçısını.",
                            "bold_text_offsets": [(23, 34)],
                            "ref": "N. Cumalı",
                        }
                    ],
                },
                {
                    "tags": ["no-gloss"],
                    "examples": [{"text": "Mirasçı geldi."}],
                },
            ],
        )
