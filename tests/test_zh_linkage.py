from unittest import TestCase

from wikitextprocessor import Wtp

from wiktextract.config import WiktionaryConfig
from wiktextract.extractor.zh.linkage import extract_linkage_section
from wiktextract.extractor.zh.models import Sense, WordEntry
from wiktextract.extractor.zh.page import parse_page
from wiktextract.wxr_context import WiktextractContext


class TestZhLinkage(TestCase):
    maxDiff = None

    def setUp(self):
        self.wxr = WiktextractContext(
            Wtp(lang_code="zh"),
            WiktionaryConfig(
                capture_language_codes=None, dump_file_lang_code="zh"
            ),
        )

    def tearDown(self):
        self.wxr.wtp.close_db_conn()

    def test_sense_term_list(self):
        self.wxr.wtp.add_page(
            "Template:l",
            10,
            '<span class="Latn" lang="mul">[[cU#跨語言|-{cU}-]]</span>',
        )
        page_data = [
            WordEntry(
                lang="跨語言",
                lang_code="mul",
                word="%",
                senses=[Sense(glosses=["百分比"])],
                pos="symbol",
            )
        ]
        wikitext = "* {{sense|百分比}} {{l|mul|cU}}、[[centiuno]]"
        self.wxr.wtp.add_page("Template:Sense", 10, "{{{1}}}")
        self.wxr.wtp.add_page("Template:L", 10, "{{{2}}}")
        self.wxr.wtp.db_conn.commit()
        self.wxr.wtp.start_page("%")
        node = self.wxr.wtp.parse(wikitext)
        extract_linkage_section(self.wxr, page_data, node, "synonyms")
        self.assertEqual(
            [
                s.model_dump(exclude_defaults=True)
                for s in page_data[0].synonyms
            ],
            [
                {"sense": "百分比", "word": "cU"},
                {"sense": "百分比", "word": "centiuno"},
            ],
        )

    def test_ja_r_template(self):
        self.wxr.wtp.start_page("大家")
        self.wxr.wtp.add_page("Template:s", 10, "{{{1}}}")
        self.wxr.wtp.add_page(
            "Template:ja-r",
            10,
            '<span class="Jpan" lang="ja">[[家主#日語|-{<ruby>家<rp>(</rp><rt>や</rt><rp>)</rp></ruby><ruby>主<rp>(</rp><rt>ぬし</rt><rp>)</rp></ruby>}-]]</span> <span class="mention-gloss-paren annotation-paren">(</span><span class="tr"><span class="mention-tr tr">yanushi</span></span><span class="mention-gloss-paren annotation-paren">)</span>',
        )
        node = self.wxr.wtp.parse("{{s|房東}}\n* {{ja-r|家%主|や%ぬし}}")
        page_data = [
            WordEntry(word="大家", lang_code="zh", lang="漢語", pos="noun")
        ]
        extract_linkage_section(self.wxr, page_data, node, "synonyms")
        self.assertEqual(
            page_data[0].synonyms[0].model_dump(exclude_defaults=True),
            {
                "roman": "yanushi",
                "ruby": [("家", "や"), ("主", "ぬし")],
                "sense": "房東",
                "word": "家主",
            },
        )

    def test_qual_tag(self):
        page_data = [
            WordEntry(lang="漢語", lang_code="zh", word="駱駝", pos="noun")
        ]
        self.wxr.wtp.add_page("Template:qual", 10, "({{{1}}})")
        self.wxr.wtp.add_page(
            "Template:zh-l",
            10,
            '<span class="Hani" lang="zh">-{<!---->[[沙漠之舟#漢語|沙漠之舟]]<!---->}-</span>[[Category:漢語紅鏈/zh-l]]',
        )
        self.wxr.wtp.start_page("駱駝")
        node = self.wxr.wtp.parse("* {{qual|比喻}} {{zh-l|沙漠之舟}}")
        extract_linkage_section(self.wxr, page_data, node, "synonyms")
        self.assertEqual(
            [
                s.model_dump(exclude_defaults=True)
                for s in page_data[0].synonyms
            ],
            [
                {"tags": ["figuratively"], "word": "沙漠之舟"},
            ],
        )

    def test_linkage_above_pos(self):
        self.wxr.wtp.add_page(
            "Template:alter",
            10,
            '<span class="Latn" lang="en">[[Tec#英語|-{Tec}-]]</span>',
        )
        self.assertEqual(
            parse_page(
                self.wxr,
                "'Tec",
                """==英語==
===替代形式===
* {{alter|en|Tec}}

===專有名詞===

# 偵探漫畫""",
            ),
            [
                {
                    "lang": "英語",
                    "lang_code": "en",
                    "pos": "name",
                    "pos_title": "專有名詞",
                    "senses": [{"glosses": ["偵探漫畫"]}],
                    "forms": [{"form": "Tec", "tags": ["alternative"]}],
                    "word": "'Tec",
                }
            ],
        )

    def test_zh_l(self):
        page_data = [
            WordEntry(lang="漢語", lang_code="zh", word="發音", pos="noun")
        ]
        self.wxr.wtp.add_page("Template:qual", 10, "{{{1}}}")
        self.wxr.wtp.add_page(
            "Template:zh-l",
            10,
            '<span class="Hant" lang="zh-Hant">-{<!---->[[讀音#漢語|讀音]]<!---->}-</span><span class="Hani" lang="zh">-{<!---->／<!---->}-</span><span class="Hans" lang="zh-Hans">-{<!---->[[读音#漢語|读音]]<!---->}-</span> (<i><span class="tr Latn" lang="la">-{<!---->dúyīn<!---->}-</span></i>)',
        )
        self.wxr.wtp.start_page("發音")
        node = self.wxr.wtp.parse("* {{qual|漢字發音}} {{zh-l|讀音}}")
        extract_linkage_section(self.wxr, page_data, node, "synonyms")
        self.assertEqual(
            [
                s.model_dump(exclude_defaults=True)
                for s in page_data[0].synonyms
            ],
            [
                {
                    "raw_tags": ["漢字發音"],
                    "word": "讀音",
                    "tags": ["Traditional-Chinese"],
                    "roman": "dúyīn",
                },
                {
                    "raw_tags": ["漢字發音"],
                    "word": "读音",
                    "tags": ["Simplified-Chinese"],
                    "roman": "dúyīn",
                },
            ],
        )

#     def test_dial(self):
#         page_data = [
#             WordEntry(lang="漢語", lang_code="zh", word="啤酒", pos="verb")
#         ]
#         self.wxr.wtp.add_page(
#             "Template:dial syn",
#             10,
#             """<div class="inflection-table-wrapper inflection-table-collapsible inflection-table-collapsed no-vc dial-syn tr-alongside" style="width: fit-content" data-wikt-palette-p="green" data-toggle-category="方言用詞">
# {| class="inflection-table"
# |+ class="inflection-table-title" | <i class="Hani mention" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</i> <span class="mention-gloss-paren annotation-paren">(</span><span class="mention-gloss-double-quote">“</span><span class="mention-gloss">以麥芽發酵釀製的酒</span><span class="mention-gloss-double-quote">”</span><span class="mention-gloss-paren annotation-paren">)</span>的各地方言用詞
# |-
# <tr><td colspan="3" style="text-align:right;background-color:var(--wikt-palette-green-0)"><span class="dialect-synonyms-map-overlay-trigger" data-dialect-map-page="Template:dialect map/zh/啤酒">[[Template:dialect map/zh/啤酒|檢視地圖]]</span>；[[Module:dialect synonyms/zh/啤酒|編輯資料]]</td></tr><tr><th style="background-color:var(--wikt-palette-green-0)">語言</th><th style="background-color:var(--wikt-palette-green-0)">地區</th><th style="background-color:var(--wikt-palette-green-0)">詞</th></tr><tr style="background:var(--wikt-palette-grey-scarlet-1)"><th colspan="2">書面語 <small>([[w:官話白話文|白話文]])</small></th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-amber-1)"><th rowspan="15" style="background:var(--wikt-palette-grey-amber-1)"><span>燕京官話</span></th><th>[[w:北京話|北京]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-amber-1)"><th>[[w:中華民國國語|臺灣]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-amber-1)"><th>[[w:承德市|承德]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-amber-1)"><th>[[w:赤峰市|赤峰]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-amber-1)"><th>[[w:海拉爾區|呼倫貝爾 <small>(海拉爾)</small>]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-amber-1)"><th>[[w:黑河市|黑河]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-amber-1)"><th>[[w:齊齊哈爾市|齊齊哈爾]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-amber-1)"><th>[[w:哈爾濱話|哈爾濱]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span>, <span class="Hani" lang="zh">-{<!-- -->[[:啤的#漢語|-{啤的}-]]}-</span>, <span class="Hant" lang="zh">-{<!-- -->[[:畢威#漢語|-{畢威}-]]}-</span> <span class="ib-brac qualifier-brac">(</span><span class="ib-content qualifier-content">過時</span><span class="ib-brac qualifier-brac">)</span>, <span class="Hant" lang="zh">-{<!-- -->[[:畢露#漢語|-{畢露}-]]}-</span> <span class="ib-brac qualifier-brac">(</span><span class="ib-content qualifier-content">過時</span><span class="ib-brac qualifier-brac">)</span></td></tr><tr style="background:var(--wikt-palette-grey-amber-1)"><th>[[w:佳木斯市|佳木斯]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-amber-1)"><th>[[w:白城市|白城]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-amber-1)"><th>[[w:長春話|長春]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-amber-1)"><th>[[w:通化市|通化]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-amber-1)"><th>[[w:沈陽話|瀋陽]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-amber-1)"><th>[[w:錦州市|錦州]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-amber-1)"><th>[[w:新加坡語言|新加坡]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-amber-1)"><th rowspan="7" style="background:var(--wikt-palette-grey-amber-1)"><span>冀魯官話</span></th><th>[[w:天津話|天津]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span>, <span class="Hant" lang="zh">-{<!-- -->[[:馬尿#漢語|-{馬尿}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-amber-1)"><th>[[w:唐山話|唐山]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-amber-1)"><th>[[w:滄州市|滄州]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-amber-1)"><th>[[w:保定話|保定]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-amber-1)"><th>[[w:石家莊話|石家莊]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-amber-1)"><th>[[w:利津縣|利津]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-amber-1)"><th>[[w:濟南話|濟南]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-amber-1)"><th rowspan="5" style="background:var(--wikt-palette-grey-amber-1)"><span>膠遼官話</span></th><th>[[w:大連話|大連]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-amber-1)"><th>[[w:丹東市|丹東]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-amber-1)"><th>[[w:煙臺市|煙台]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-amber-1)"><th>[[w:牟平區|煙台 <small>(牟平)</small>]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-amber-1)"><th>[[w:青島話|青島]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-amber-1)"><th rowspan="15" style="background:var(--wikt-palette-grey-amber-1)"><span>中原官話</span></th><th>[[w:靈寶市|靈寶]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-amber-1)"><th>[[w:濟寧話|濟寧]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-amber-1)"><th>[[w:臨汾市|臨汾]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-amber-1)"><th>[[w:原陽縣|原陽]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-amber-1)"><th>[[w:鄭州話|鄭州]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-amber-1)"><th>[[w:開封話|開封]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-amber-1)"><th>[[w:安康市|安康]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-amber-1)"><th>[[w:白河縣|白河]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-amber-1)"><th>[[w:西安話|西安]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-amber-1)"><th>[[w:寶雞市|寶雞]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-amber-1)"><th>[[w:天水市|天水]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-amber-1)"><th>[[w:西寧市|西寧]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-amber-1)"><th>[[w:敦煌市|敦煌 <small>(河東話)</small>]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-amber-1)"><th>[[w:徐州話|徐州]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-amber-1)"><th>[[w:阜陽市|阜陽]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-amber-1)"><th rowspan="4" style="background:var(--wikt-palette-grey-amber-1)"><span>蘭銀官話</span></th><th>[[w:銀川市|銀川]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-amber-1)"><th>[[w:蘭州話|蘭州]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-amber-1)"><th>[[w:哈密市|哈密]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:格瓦斯#漢語|-{格瓦斯}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-amber-1)"><th>[[w:烏魯木齊話|烏魯木齊]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-amber-1)"><th rowspan="23" style="background:var(--wikt-palette-grey-amber-1)"><span>西南官話</span></th><th>[[w:成都話|成都]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-amber-1)"><th>[[w:南充市|南充]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-amber-1)"><th>[[w:達州市|達州]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-amber-1)"><th>[[w:漢源縣|漢源]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-amber-1)"><th>[[w:西昌市|西昌]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-amber-1)"><th>[[w:自貢市|自貢]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-amber-1)"><th>[[w:重慶話|重慶]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-amber-1)"><th>[[w:武漢話|武漢]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-amber-1)"><th>[[w:宜昌市|宜昌]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-amber-1)"><th>[[w:襄陽市|襄陽]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-amber-1)"><th>[[w:天門市|天門]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-amber-1)"><th>[[w:貴陽話|貴陽]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-amber-1)"><th>[[w:遵義話|遵義]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-amber-1)"><th>[[w:畢節市|畢節]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-amber-1)"><th>[[w:黎平縣|黎平]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-amber-1)"><th>[[w:昭通市|昭通]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-amber-1)"><th>[[w:大理市|大理]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-amber-1)"><th>[[w:昆明話|昆明]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-amber-1)"><th>[[w:蒙自市|蒙自]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-amber-1)"><th>[[w:桂林話|桂林]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-amber-1)"><th>[[w:吉首市|吉首]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-amber-1)"><th>[[w:常德市|常德]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-amber-1)"><th>[[w:漢中市|漢中]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-amber-1)"><th rowspan="10" style="background:var(--wikt-palette-grey-amber-1)"><span>江淮官話</span></th><th>[[w:南京話|南京]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-amber-1)"><th>[[w:揚州話|揚州]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-amber-1)"><th>[[w:連雲港市|連雲港]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-amber-1)"><th>[[w:漣水縣|漣水]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-amber-1)"><th>[[w:南通話|南通]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-amber-1)"><th>[[w:安慶市|安慶]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-amber-1)"><th>[[w:蕪湖市|蕪湖]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-amber-1)"><th>[[w:合肥話|合肥]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-amber-1)"><th>[[w:黃岡市|黃岡]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-amber-1)"><th>[[w:紅安縣|紅安]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-cyan-1)"><th rowspan="10" style="background:var(--wikt-palette-grey-cyan-1)"><span>粵語</span></th><th>[[w:廣州話|廣州]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span>, <span class="Hant" lang="zh">-{<!-- -->[[:老番涼茶#漢語|-{老番涼茶}-]]}-</span> <span class="ib-brac qualifier-brac">(</span><span class="ib-content qualifier-content">幽默</span><span class="ib-brac qualifier-brac">)</span>, <span class="Hant" lang="zh">-{<!-- -->[[:番鬼佬涼茶#漢語|-{番鬼佬涼茶}-]]}-</span> <span class="ib-brac qualifier-brac">(</span><span class="ib-content qualifier-content">幽默</span><span class="ib-brac qualifier-brac">)</span>, <span class="Hant" lang="zh">-{<!-- -->[[:鬼佬涼茶#漢語|-{鬼佬涼茶}-]]}-</span> <span class="ib-brac qualifier-brac">(</span><span class="ib-content qualifier-content">幽默</span><span class="ib-brac qualifier-brac">)</span></td></tr><tr style="background:var(--wikt-palette-grey-cyan-1)"><th>[[w:香港粵語|香港]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span>, <span class="Hant" lang="zh">-{<!-- -->[[:鬼佬涼茶#漢語|-{鬼佬涼茶}-]]}-</span> <span class="ib-brac qualifier-brac">(</span><span class="ib-content qualifier-content">幽默</span><span class="ib-brac qualifier-brac">)</span>, <span class="Hant" lang="zh">-{<!-- -->[[:番鬼佬涼茶#漢語|-{番鬼佬涼茶}-]]}-</span> <span class="ib-brac qualifier-brac">(</span><span class="ib-content qualifier-content">幽默</span><span class="ib-brac qualifier-brac">)</span></td></tr><tr style="background:var(--wikt-palette-grey-cyan-1)"><th>[[w:臺山話|台山]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-cyan-1)"><th>[[w:東莞市|東莞]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-cyan-1)"><th>[[w:僑港鎮|北海 <small>(僑港 — 姑蘇群島)</small>]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-cyan-1)"><th>[[w:僑港鎮|北海 <small>(僑港 — 吉婆島)</small>]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-cyan-1)"><th>[[w:防城鎮|防城港 <small>(防城)</small>]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-cyan-1)"><th>[[w:新加坡語言|新加坡 <small>(廣府)</small>]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-cyan-1)"><th>[[w:胡志明市|胡志明市 <small>(廣府)</small>]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-cyan-1)"><th>[[w:芒街|芒街]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-teal-1)"><th style="background:var(--wikt-palette-grey-teal-1)"><span>贛語</span></th><th>[[w:彭澤縣|彭澤]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-red-1)"><th rowspan="8" style="background:var(--wikt-palette-grey-red-1)"><span>客家語</span></th><th>[[w:梅縣話|梅縣]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-red-1)"><th>[[w:雩都話|于都]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-red-1)"><th>[[w:四縣話|苗栗 <small>(北四縣腔)</small>]]</th><td><span class="Hant" lang="zh">-{<!-- -->[[:麥酒#漢語|-{麥酒}-]]}-</span>, <span class="Hani" lang="zh">-{<!-- -->[[:啤露#漢語|-{啤露}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-red-1)"><th>[[w:四縣話|屏東 <small>(內埔，南四縣腔)</small>]]</th><td><span class="Hant" lang="zh">-{<!-- -->[[:麥酒#漢語|-{麥酒}-]]}-</span>, <span class="Hani" lang="zh">-{<!-- -->[[:啤露#漢語|-{啤露}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-red-1)"><th>[[w:海陸客語|新竹縣 <small>(竹東，海陸腔)</small>]]</th><td><span class="Hant" lang="zh">-{<!-- -->[[:麥酒#漢語|-{麥酒}-]]}-</span>, <span class="Hani" lang="zh">-{<!-- -->[[:啤露#漢語|-{啤露}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-red-1)"><th>[[w:東勢區|臺中 <small>(東勢，大埔腔)</small>]]</th><td><span class="Hant" lang="zh">-{<!-- -->[[:麥酒#漢語|-{麥酒}-]]}-</span>, <span class="Hani" lang="zh">-{<!-- -->[[:啤露#漢語|-{啤露}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-red-1)"><th>[[w:饒平客家語|新竹縣 <small>(芎林，饒平腔)</small>]]</th><td><span class="Hant" lang="zh">-{<!-- -->[[:麥酒#漢語|-{麥酒}-]]}-</span>, <span class="Hani" lang="zh">-{<!-- -->[[:啤露#漢語|-{啤露}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-red-1)"><th>[[w:詔安客語|雲林 <small>(崙背，詔安腔)</small>]]</th><td><span class="Hant" lang="zh">-{<!-- -->[[:麥子酒#漢語|-{麥子酒}-]]}-</span>, <span class="Hani" lang="zh">-{<!-- -->[[:啤露#漢語|-{啤露}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-yellow-1)"><th style="background:var(--wikt-palette-grey-yellow-1)"><span>徽語</span></th><th>[[w:歙縣|歙縣]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-orange-1)"><th rowspan="15" style="background:var(--wikt-palette-grey-orange-1)"><span>晉語</span></th><th>[[w:太原話|太原]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-orange-1)"><th>[[w:陽原縣|陽原]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-orange-1)"><th>[[w:大同話|大同]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-orange-1)"><th>[[w:忻州話|忻州]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-orange-1)"><th>[[w:離石區|呂梁 <small>(離石)</small>]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-orange-1)"><th>[[w:長治市|長治]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-orange-1)"><th>[[w:臨河區|臨河]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-orange-1)"><th>[[w:集寧區|集寧]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-orange-1)"><th>[[w:張呼片|呼和浩特]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-orange-1)"><th>[[w:二連浩特市|二連浩特]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-orange-1)"><th>[[w:平山縣|平山]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-orange-1)"><th>[[w:張呼片|張家口]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-orange-1)"><th>[[w:邯鄲市|邯鄲]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-orange-1)"><th>[[w:林州市|林州]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-orange-1)"><th>[[w:綏德縣|綏德]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-green-1)"><th rowspan="2" style="background:var(--wikt-palette-grey-green-1)"><span>閩東語</span></th><th>[[w:福州話|福州]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-green-1)"><th>[[w:馬祖話|馬祖]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-green-1)"><th rowspan="21" style="background:var(--wikt-palette-grey-green-1)"><span>閩南語</span></th><th>[[w:廈門話|廈門]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span>, <span class="Hani" lang="zh">-{<!-- -->[[:米仔酒#漢語|-{米仔酒}-]]}-</span>, <span class="Hani" lang="zh">-{<!-- -->[[:啤仔酒#漢語|-{啤仔酒}-]]}-</span>, <span class="Hant" lang="zh">-{<!-- -->[[:麥仔酒#漢語|-{麥仔酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-green-1)"><th>[[w:同安區|廈門 <small>(同安)</small>]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-green-1)"><th>[[w:泉州話|泉州]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-green-1)"><th>[[w:漳州話|漳州]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-green-1)"><th>[[w:臺灣話|臺北]]</th><td><span class="Hant" lang="zh">-{<!-- -->[[:米魯#漢語|-{米魯}-]]}-</span>, <span class="Hant" lang="zh">-{<!-- -->[[:麥仔酒#漢語|-{麥仔酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-green-1)"><th>[[w:臺灣話|新北 <small>(三峽)</small>]]</th><td><span class="Hant" lang="zh">-{<!-- -->[[:米魯#漢語|-{米魯}-]]}-</span>, <span class="Hant" lang="zh">-{<!-- -->[[:麥仔酒#漢語|-{麥仔酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-green-1)"><th>[[w:臺灣話|高雄]]</th><td><span class="Hant" lang="zh">-{<!-- -->[[:米魯#漢語|-{米魯}-]]}-</span>, <span class="Hant" lang="zh">-{<!-- -->[[:麥仔酒#漢語|-{麥仔酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-green-1)"><th>[[w:臺灣話|宜蘭]]</th><td><span class="Hant" lang="zh">-{<!-- -->[[:米魯#漢語|-{米魯}-]]}-</span>, <span class="Hant" lang="zh">-{<!-- -->[[:麥仔酒#漢語|-{麥仔酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-green-1)"><th>[[w:臺灣話|彰化 <small>(鹿港)</small>]]</th><td><span class="Hant" lang="zh">-{<!-- -->[[:米魯#漢語|-{米魯}-]]}-</span>, <span class="Hant" lang="zh">-{<!-- -->[[:麥仔酒#漢語|-{麥仔酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-green-1)"><th>[[w:臺灣話|臺中]]</th><td><span class="Hant" lang="zh">-{<!-- -->[[:麥仔酒#漢語|-{麥仔酒}-]]}-</span>, <span class="Hant" lang="zh">-{<!-- -->[[:米魯#漢語|-{米魯}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-green-1)"><th>[[w:臺灣話|臺南]]</th><td><span class="Hant" lang="zh">-{<!-- -->[[:米魯#漢語|-{米魯}-]]}-</span>, <span class="Hant" lang="zh">-{<!-- -->[[:麥仔酒#漢語|-{麥仔酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-green-1)"><th>[[w:臺灣話|新竹]]</th><td><span class="Hant" lang="zh">-{<!-- -->[[:麥仔酒#漢語|-{麥仔酒}-]]}-</span>, <span class="Hant" lang="zh">-{<!-- -->[[:米魯#漢語|-{米魯}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-green-1)"><th>[[w:臺灣話|嘉義]]</th><td><span class="Hant" lang="zh">-{<!-- -->[[:麥仔酒#漢語|-{麥仔酒}-]]}-</span>, <span class="Hant" lang="zh">-{<!-- -->[[:米魯#漢語|-{米魯}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-green-1)"><th>[[w:臺灣話|嘉義縣 <small>(東石)</small>]]</th><td><span class="Hant" lang="zh">-{<!-- -->[[:麥仔#漢語|-{麥仔}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-green-1)"><th>[[w:金門話|金門]]</th><td><span class="Hant" lang="zh">-{<!-- -->[[:麥仔酒#漢語|-{麥仔酒}-]]}-</span>, <span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-green-1)"><th>[[w:臺灣話|澎湖 <small>(馬公)</small>]]</th><td><span class="Hant" lang="zh">-{<!-- -->[[:麥仔酒#漢語|-{麥仔酒}-]]}-</span>, <span class="Hant" lang="zh">-{<!-- -->[[:米魯#漢語|-{米魯}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-green-1)"><th>[[w:咱人話|馬尼拉 <small>(泉漳)</small>]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span>, <span class="Hant" lang="zh">-{<!-- -->[[:麥仔酒#漢語|-{麥仔酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-green-1)"><th>[[w:龍岩話|龍巖]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-green-1)"><th>[[w:揭陽市|揭陽]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-green-1)"><th>[[w:海豐話|海豐]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-green-1)"><th>[[w:坤甸|坤甸 <small>(潮汕)</small>]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr><tr style="background:var(--wikt-palette-grey-purple-1)"><th style="background:var(--wikt-palette-grey-purple-1)"><span>吳語</span></th><th>[[w:上海話|上海]]</th><td><span class="Hani" lang="zh">-{<!-- -->[[:啤酒#漢語|-{啤酒}-]]}-</span></td></tr>
# |}

# </div>
# """,
#         )
#         self.wxr.wtp.start_page("啤酒")
#         node = self.wxr.wtp.parse("{{dial syn|zh}}")
#         extract_linkage_section(self.wxr, page_data, node, "synonyms")
#         data = [
#             s.model_dump(exclude_defaults=True) for s in page_data[0].synonyms
#         ]
#         self.assertTrue(False)
#         self.assertEqual(
#             data,
#             []
#         )

    def test_level_3_linkage_section(self):
        self.wxr.wtp.add_page(
            "Template:col3",
            10,
            """<div><div><ul><li><span class="Hani" lang="zh">[[愚民政策#漢語|愚民政策]]</span></li></ul></div></div>""",
        )
        self.wxr.wtp.add_page(
            "Template:CJKV",
            10,
            """<div>[[w:漢字詞|漢字詞]]（-{<!----><span class="Hani" lang="zh">愚民</span><!---->}-）：
* <span class="desc-arr" title="借詞">→</span> 日語: <span class="Jpan" lang="ja">[[愚民#日語|<ruby>愚<rp>(</rp><rt>ぐ</rt><rp>)</rp></ruby><ruby>民<rp>(</rp><rt>みん</rt><rp>)</rp></ruby>]]</span> <span class="mention-gloss-paren annotation-paren">(</span><span class="tr"><span class="mention-tr tr">gumin</span></span><span class="mention-gloss-paren annotation-paren">)</span></div>""",
        )
        page_data = parse_page(
            self.wxr,
            "愚民",
            """==漢語==
===名詞===
# [[愚昧]]的[[人民]]

===動詞===
# 使[[人民]][[愚昧]]

====衍生詞====
{{col3|zh|愚民政策}}

===派生詞===
{{CJKV||j=愚%民|ぐ%みん}}""",
        )
        self.assertEqual(
            page_data,
            [
                {
                    "descendants": [
                        {
                            "lang_code": "ja",
                            "lang": "日語",
                            "roman": "gumin",
                            "ruby": [("愚", "ぐ"), ("民", "みん")],
                            "word": "愚民",
                            "raw_tags": ["借詞"],
                        }
                    ],
                    "lang": "漢語",
                    "lang_code": "zh",
                    "pos": "noun",
                    "pos_title": "名詞",
                    "senses": [{"glosses": ["愚昧的人民"]}],
                    "word": "愚民",
                },
                {
                    "lang": "漢語",
                    "lang_code": "zh",
                    "pos": "verb",
                    "pos_title": "動詞",
                    "descendants": [
                        {
                            "lang_code": "ja",
                            "lang": "日語",
                            "roman": "gumin",
                            "ruby": [("愚", "ぐ"), ("民", "みん")],
                            "word": "愚民",
                            "raw_tags": ["借詞"],
                        }
                    ],
                    "senses": [{"glosses": ["使人民愚昧"]}],
                    "derived": [{"word": "愚民政策"}],
                    "word": "愚民",
                },
            ],
        )

    def test_ja_r_multi(self):
        self.wxr.wtp.add_page(
            "Template:ja-r/multi",
            10,
            """* <span class="Jpan" lang="ja">-{[[月よ星よ#日語|-{<ruby>月<rp>(</rp><rt>つき</rt><rp>)</rp></ruby>よ<ruby>星<rp>(</rp><rt>ほし</rt><rp>)</rp></ruby>よ}-]]}-</span> <span class="mention-gloss-paren annotation-paren">(</span><span class="tr">-{<!----><span class="mention-tr tr">-{<!---->tsuki yo hoshi yo<!---->}-</span><!---->}-</span><span class="mention-gloss-paren annotation-paren">)</span>""",
        )
        data = parse_page(
            self.wxr,
            "月",
            """==日語==
===詞源1===
====名詞====
# [[月亮]]
=====俗語=====
{{ja-r/multi|data=
* {{ja-r/args|月 よ 星 よ|つき よ ほし よ}}
}}""",
        )
        self.assertEqual(
            data,
            [
                {
                    "lang": "日語",
                    "lang_code": "ja",
                    "pos": "noun",
                    "pos_title": "名詞",
                    "senses": [{"glosses": ["月亮"]}],
                    "related": [
                        {
                            "word": "月よ星よ",
                            "roman": "tsuki yo hoshi yo",
                            "ruby": [("月", "つき"), ("星", "ほし")],
                        }
                    ],
                    "word": "月",
                }
            ],
        )

    def test_zh_syn_template(self):
        self.wxr.wtp.add_page(
            "Template:syn",
            10,
            """<span class="nyms 近義詞"><span class="defdate">近義詞：</span><span class="Hant" lang="zh">-{[[:wuu&#58;號頭|-{號頭}-]]}-</span><span class="Zsym mention" style="font-size:100%;">／</span><span class="Hans" lang="zh">-{[[:wuu&#58;号头|-{号头}-]]}-</span></span>""",
        )
        data = parse_page(
            self.wxr,
            "月",
            """==漢語==
===詞源1===
====釋義====
# [[月份]]
#: {{syn|zh|wuu:號頭}}""",
        )
        self.assertEqual(
            data[0]["synonyms"],
            [
                {
                    "word": "號頭",
                    "tags": ["Traditional-Chinese"],
                    "sense": "月份",
                },
                {
                    "word": "号头",
                    "tags": ["Simplified-Chinese"],
                    "sense": "月份",
                },
            ],
        )

    def test_syn_roman(self):
        self.wxr.wtp.add_page(
            "Template:syn",
            10,
            """<span class="nyms 近義詞"><span class="defdate">近義詞：</span><span class="Jpan" lang="ja">-{[[追憶#日語|-{追憶}-]]}-</span> <span class="mention-gloss-paren annotation-paren">(</span><span class="tr">-{<!---->tsuioku<!---->}-</span><span class="mention-gloss-paren annotation-paren">)</span>、<span class="Jpan" lang="ja">-{[[追想#日語|-{追想}-]]}-</span> <span class="mention-gloss-paren annotation-paren">(</span><span class="tr">-{<!---->tsuisō<!---->}-</span><span class="mention-gloss-paren annotation-paren">)</span></span>""",
        )
        data = parse_page(
            self.wxr,
            "記憶",
            """==日語==
===名詞===
# [[個體]]
#: {{syn|ja|追憶|tr1=tsuioku|追想|tr2=tsuisō}}""",
        )
        self.assertEqual(
            data[0]["synonyms"],
            [
                {"word": "追憶", "sense": "個體", "roman": "tsuioku"},
                {"word": "追想", "sense": "個體", "roman": "tsuisō"},
            ],
        )

    def test_syn_qualifier(self):
        self.wxr.wtp.add_page(
            "Template:syn",
            10,
            """<span class="nyms 近義詞"><span class="defdate">近義詞：</span><span class="ib-brac qualifier-brac">(</span><span class="ib-content qualifier-content">俚语，弃用</span><span class="ib-brac qualifier-brac">)</span> <span class="Latn" lang="en">-{[[duck#英語|-{duck}-]]}-</span></span>""",
        )
        data = parse_page(
            self.wxr,
            "faggot",
            """==英语==
===名词===
# [[肉丸]]
#: {{syn|en|duck|q1=俚语，弃用}}""",
        )
        self.assertEqual(
            data[0]["synonyms"],
            [{"word": "duck", "sense": "肉丸", "tags": ["slang", "obsolete"]}],
        )

    def test_syn_saurus(self):
        self.wxr.wtp.add_page(
            "Template:syn-saurus",
            10,
            """<div class="list-switcher-wrapper"><div class="term-list columns-bg"><ul><li><span class="Hani" lang="zh">-{[[世#漢語|-{世}-]]}-</span> <span class="ib-brac qualifier-brac">(</span><span class="ib-content qualifier-content">書面或用於組詞</span><span class="ib-brac qualifier-brac">)</span></li><li><span class="Hani" lang="zh">-{[[天下#漢語|-{天下}-]]}-</span> <span class="ib-brac qualifier-brac">(</span><span class="ib-content qualifier-content">書面、比喻</span><span class="ib-brac qualifier-brac">)</span></li></ul></div></div>""",
        )
        data = parse_page(
            self.wxr,
            "世界",
            """==漢語==
===名词===
# [[地球]]上的[[所有]][[地方]]或[[國家]]
====同義詞====
{{syn-saurus|zh|世界}}""",
        )
        self.assertEqual(
            data[0]["synonyms"],
            [
                {"word": "世", "tags": ["literary"], "raw_tags": ["用於組詞"]},
                {"word": "天下", "tags": ["literary", "figuratively"]},
            ],
        )

    def test_qingming(self):
        self.wxr.wtp.add_page(
            "Template:col3",
            10,
            """<div class="list-switcher-wrapper"><div class="term-list columns-bg"><ul><li><span class="Hani" lang="zh">{{{2}}}</span></li></ul></div></div>""",
        )
        self.wxr.wtp.add_page(
            "Template:zh-pron",
            10,
            """* [[w:官話|官話]]
*:<small>([[w:漢語拼音|拼音]])</small>：<span class="form-of pinyin-ts-form-of" lang="cmn" style="font-family: Consolas, monospace;">[[qīngmíng#官話|qīngmíng]]</span>""",
        )
        data = parse_page(
            self.wxr,
            "清明",
            """==漢語==
===發音1===
{{zh-pron
|m=qīngmíng
|cat=a
}}
====形容詞====
# [[清澈]][[明淨]]
=====衍生詞=====
{{col3|zh|神志清明}}

===發音2===
====專有名詞====
# [[二十四節氣]]之一
====衍生詞====
{{col3|zh|清明菜}}""",
        )
        self.assertEqual(data[0]["derived"], [{"word": "神志清明"}])
        self.assertEqual(data[1]["derived"], [{"word": "清明菜"}])

    def test_l_template(self):
        self.wxr.wtp.add_page(
            "Template:l",
            10,
            """<span class="Kore" lang="ko">-{<!-- -->[[2차원#朝鮮語|-{2차원}-]]}-</span> <span class="mention-gloss-paren annotation-paren">(</span><span lang="ko-Latn" class="tr Latn">-{<!---->ichawon<!---->}-</span>，<span class="mention-gloss-double-quote">“</span><span class="mention-gloss">虚构世界</span><span class="mention-gloss-double-quote">”</span><span class="mention-gloss-paren annotation-paren">)</span>""",
        )
        data = parse_page(
            self.wxr,
            "0차원",
            """==朝鮮語==
===名詞===
# [[零次元]]
====同类词汇====
{{top2}}
* {{l|ko|2차원|tr=ichawon|t=虚构世界}}
{{bottom}}""",
        )
        self.assertEqual(
            data[0]["coordinate_terms"],
            [{"word": "2차원", "roman": "ichawon", "sense": "虚构世界"}],
        )

#     def test_zh_dial_note_tag(self):
#         self.wxr.wtp.add_page(
#             "Template:zh-dial",
#             10,
#             """	<div class="NavFrame" data-toggle-category="dialectal synonyms">
# 	<div class="NavHead"><span class="Hani" lang="zh">-{<!-- -->[[死#漢語|-{死}-]]}-</span>的各地方言用詞[[Template:zh-dial-map/死|<small>&#91;地圖&#93;</small>]]
# </div>
# 	<div class="NavContent" style="border-top:0">
# 	{| class="wikitable"
# 	|-
# 	! 語言
# 	! 地區
# 	! 詞
# |-
# !rowspan=1 | 冀魯官話
# | [[w:濟南話|濟南]]
# | <span class="Hani" lang="zh">-{<!-- -->[[不在#漢語|-{不在}-]]}-</span>&nbsp;<span style="font-size:60%">†, ‡</span>、<span class="Hant" lang="zh">-{<!-- -->[[歸真#漢語|-{歸真}-]]}-</span>&nbsp;<span style="font-size:60%">回族用語</span>
# |-
# !rowspan=8 | 客家語
# | [[w:四縣話|屏東（內埔，南四縣腔）]]
# | <span class="Hani" lang="zh">-{<!-- -->[[往生#漢語|-{往生}-]]}-</span>&nbsp;<span style="font-size:60%">†</span>
# |-
# ! <small>註解</small>
# | colspan=2|<small>† - 委婉; ‡ - 一般用於長者; ¤ - 幽默用語; § - 貶義/不尊重</small>
# |}</div></div>""",
#         )
#         data = parse_page(
#             self.wxr,
#             "仙遊",
#             """==漢語==
# ===動詞===
# # [[死]]，[[死亡]]
# ====近義詞====
# {{zh-dial|死}}""",
#         )
#         self.assertEqual(
#             data[0]["synonyms"],
#             [
#                 {
#                     "raw_tags": ["一般用於長者"],
#                     "tags": ["Jilu-Mandarin", "Jinan", "euphemistic"],
#                     "word": "不在",
#                 },
#                 {
#                     "raw_tags": ["回族用語"],
#                     "tags": ["Jilu-Mandarin", "Jinan"],
#                     "word": "歸真",
#                 },
#                 {
#                     "raw_tags": ["屏東", "內埔", "南四縣腔"],
#                     "tags": ["Hakka", "euphemistic"],
#                     "word": "往生",
#                 },
#             ],
#         )

    def test_defdate_in_alt_form_section(self):
        self.wxr.wtp.add_page(
            "Template:alt",
            10,
            '<span class="Latn" lang="en">-{<!-- -->[[putchamin#英語|-{putchamin}-]]}-</span> ',
        )
        self.wxr.wtp.add_page(
            "Template:defdate",
            10,
            """<span class="defdate">（17–18世紀）<ref group="">ref 1</ref><ref name="ref name" group="">ref 2</ref></span>""",
        )
        data = parse_page(
            self.wxr,
            "persimmon",
            """==英語==
===替代寫法===
* {{alt|en|putchamin}} {{defdate|17|18世紀|ref=ref 1|ref2=ref 2|ref2n=ref name}}
===名詞===
# [[柿子]]""",
        )
        self.assertEqual(
            data[0]["forms"],
            [
                {
                    "attestations": [
                        {
                            "date": "17–18世紀",
                            "references": [
                                {"text": "ref 1"},
                                {"text": "ref 2", "refn": "ref name"},
                            ],
                        }
                    ],
                    "form": "putchamin",
                    "tags": ["alternative"],
                }
            ],
        )

#     def test_and_tag(self):
#         self.wxr.wtp.add_page(
#             "Template:s",
#             10,
#             '<span class="ib-brac qualifier-brac">(</span><span class="ib-content qualifier-content">說謊</span><span class="ib-brac qualifier-brac">)</span><span class="ib-colon sense-qualifier-colon">：</span>',
#         )
#         self.wxr.wtp.add_page(
#             "Template:zh-dial",
#             10,
#             """	<div class="NavFrame" data-toggle-category="dialectal synonyms">
# 	<div class="NavHead"><span class="Hant" lang="zh">-{<!-- -->[[說謊#漢語|-{說謊}-]]}-</span>（「故意說虛假的話」）的各地方言用詞[[Template:zh-dial-map/說謊|<small>&#91;地圖&#93;</small>]]
# </div>
# 	<div class="NavContent" style="border-top:0">
# 	{| class="wikitable"
# 	|-
# 	! 語言
# 	! 地區
# 	! 詞
# |-
# !rowspan=22 | 閩南語
# | [[w:平和縣|平和]]
# | <span class="Hant" lang="zh">-{<!-- -->[[講白賊#漢語|-{講白賊}-]]}-</span>
# |}</div></div>""",
#         )
#         data = parse_page(
#             self.wxr,
#             "講大話",
#             """==漢語==
# ===動詞===
# # [[說謊]]
# ====近義詞====
# * {{s|說謊}}
# {{zh-dial|說謊}}""",
#         )
#         self.assertEqual(
#             data[0]["synonyms"],
#             [
#                 {
#                     "raw_tags": ["平和"],
#                     "tags": ["Min-Nan"],
#                     "word": "講白賊",
#                     "sense": "說謊",
#                 }
#             ],
#         )

    def test_qual_after_word(self):
        self.wxr.wtp.add_page(
            "Template:l",
            10,
            '<span class="Latn" lang="id">-{<!-- -->[[arsip#印尼語|-{arsip}-]]}-</span>',
        )
        self.wxr.wtp.add_page(
            "Template:qual",
            10,
            '<span class="ib-brac qualifier-brac">(</span><span class="ib-content qualifier-content">印尼語</span><span class="ib-brac qualifier-brac">)</span>',
        )
        data = parse_page(
            self.wxr,
            "arkib",
            """==馬來語==
===其他形式===
* {{l|id|arsip}} {{qual|印尼語}}
===名詞===
# [[檔案]]""",
        )
        self.assertEqual(
            data[0]["forms"],
            [{"form": "arsip", "tags": ["Indonesian", "alternative"]}],
        )

    def test_alt_template_tag(self):
        self.wxr.wtp.add_page(
            "Template:alt",
            10,
            '<span class="Latn" lang="pl">-{<!-- -->[[Mionsik#波蘭語|-{Mionsik}-]]}-</span> <span class="ib-brac">(</span><span class="ib-content">姓氏</span><span class="ib-brac">)</span>',
        )
        data = parse_page(
            self.wxr,
            "Miąsik",
            """==波蘭語==
===其他形式===
* {{alt|pl|Mionsik||姓氏}}
===專有名詞===
# {{surname|pl|g=m}}""",
        )
        self.assertEqual(
            data[0]["forms"],
            [{"form": "Mionsik", "tags": ["surname", "alternative"]}],
        )
