from unittest import TestCase

from wikitextprocessor import Wtp

from wiktextract.config import WiktionaryConfig
from wiktextract.extractor.ru.models import WordEntry
from wiktextract.extractor.ru.page import (
    extract_morphological_section,
    parse_page,
)
from wiktextract.wxr_context import WiktextractContext


class TestLinkage(TestCase):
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

    def test_adj_forms_table(self):
        self.wxr.wtp.add_page(
            "Шаблон:прил ru 3aX~",
            10,
            """<table>
<tr>
<th colspan="2" rowspan="2">[[падеж]]</th>
<th colspan="3"> [[единственное число|ед. ч.]]</th>
<th rowspan="2"> [[множественное число|мн. ч.]]</th>
</tr>
<tr>
<th> [[мужской род|муж.&nbsp;р.]] </th>
<th> [[средний род|ср.&nbsp;р.]] </th>
<th> [[женский род|жен.&nbsp;р.]] </th>
</tr>
<tr>
<th rowspan="2">[[винительный|В.]]&nbsp;&nbsp;&nbsp;</th>
<th>[[одушевлённый|одуш.]]</th><td>ру́сского</td><td rowspan="2">ру́сское</td><td rowspan="2">ру́сскую</td><td>ру́сских</td>
</tr>
<tr>
<th>[[неодушевлённый|неод.]]</th>
<td>ру́сский</td>
<td>ру́сские</td>
</tr>
<tr>
<th colspan="2"> [[творительный|Тв.]]</th><td>ру́сской<br>ру́сскою</td>
</tr>
</table>""",
        )
        self.wxr.wtp.start_page("русский")
        root = self.wxr.wtp.parse("{{прил ru 3aX~}}")
        word_entry = WordEntry(
            word="русский", pos="adj", lang_code="ru", lang="Русский"
        )
        extract_morphological_section(self.wxr, [word_entry], root)
        self.assertEqual(
            [f.model_dump(exclude_defaults=True) for f in word_entry.forms],
            [
                {
                    "form": "ру́сского",
                    "tags": ["singular", "masculine", "accusative", "animate"],
                },
                {
                    "form": "ру́сское",
                    "tags": [
                        "singular",
                        "neuter",
                        "accusative",
                        "animate",
                        "inanimate",
                    ],
                },
                {
                    "form": "ру́сскую",
                    "tags": [
                        "singular",
                        "feminine",
                        "accusative",
                        "animate",
                        "inanimate",
                    ],
                },
                {
                    "form": "ру́сских",
                    "tags": ["plural", "accusative", "animate"],
                },
                {
                    "form": "ру́сский",
                    "tags": [
                        "singular",
                        "masculine",
                        "accusative",
                        "inanimate",
                    ],
                },
                {
                    "form": "ру́сские",
                    "tags": ["plural", "accusative", "inanimate"],
                },
                {
                    "form": "ру́сской",
                    "tags": ["singular", "masculine", "instrumental"],
                },
                {
                    "form": "ру́сскою",
                    "tags": ["singular", "masculine", "instrumental"],
                },
            ],
        )

    def test_noun_forms_table(self):
        self.wxr.wtp.add_page(
            "Шаблон:сущ bg 7",
            10,
            """{| class="morfotable bg" cellpadding="2" rules="all"
! [[форма]]
! [[единственное число|ед.&nbsp;ч.]]
! [[множественное число|мн.&nbsp;ч.]]
|-
! [[неопределённый|общая]]
| публицист
| публицисти
|-
! [[определённый|опред.]]
| публициста <br>публицистът
| публицистите
|-
! [[счётная форма|счётн.]]
| colspan="2"  | публициста
|-
! [[звательный|зват.]]
| colspan="2" align="center" | —
|}[[Категория:Болгарские существительные]]
<b>публицист</b>

Существительное, мужской род, склонение 7.[[Категория:Болгарские существительные, склонение 7]][[Категория:Мужской род/bg]]""",  # noqa: E501
        )
        self.wxr.wtp.start_page("публицист")
        root = self.wxr.wtp.parse("{{сущ bg 7|публицист}}")
        word_entry = WordEntry(
            word="публицист", pos="noun", lang_code="bg", lang="Болгарский"
        )
        extract_morphological_section(self.wxr, [word_entry], root)
        self.assertEqual(
            [f.model_dump(exclude_defaults=True) for f in word_entry.forms],
            [
                {"form": "публицисти", "tags": ["plural", "indefinite"]},
                {"form": "публициста", "tags": ["singular", "definite"]},
                {"form": "публицистът", "tags": ["singular", "definite"]},
                {"form": "публицистите", "tags": ["plural", "definite"]},
                {
                    "form": "публициста",
                    "tags": ["singular", "plural", "count-form"],
                },
            ],
        )

    def test_падежи_cu(self):
        self.wxr.wtp.add_page(
            "Шаблон:сущ cu (-а)",
            10,
            """{|
! [[падеж]]
! [[единственное число|ед. ч.]]
! [[двойственное число|дв. ч.]]
! [[множественное число|мн. ч.]]
|-
! [[местный|М.]]
| lang="cu" | водѣ
| lang="cu" | водѹ
| lang="cu" | водахъ
|-
! [[звательный|Зв.]]
| lang="cu" | водо
| align="center" | —
| align="center" | —
|}""",
        )
        self.wxr.wtp.start_page("вода")
        root = self.wxr.wtp.parse("{{сущ cu (-а)}}")
        word_entry = WordEntry(
            word="вода", pos="noun", lang_code="cu", lang="Старославянский"
        )
        extract_morphological_section(self.wxr, [word_entry], root)
        self.assertEqual(
            [f.model_dump(exclude_defaults=True) for f in word_entry.forms],
            [
                {"form": "водѣ", "tags": ["singular", "locative"]},
                {"form": "водѹ", "tags": ["dual", "locative"]},
                {"form": "водахъ", "tags": ["plural", "locative"]},
                {"form": "водо", "tags": ["singular", "vocative"]},
            ],
        )

    def test_comparative_forms(self):
        self.wxr.wtp.add_page("Шаблон:-ru-", 10, "Русский")
        self.wxr.wtp.add_page(
            "Шаблон:прил ru 1*a",
            10,
            "[[прилагательное|Прилагательное]], [[качественное прилагательное|качественное]], тип склонения по [[Викисловарь:Использование словаря Зализняка|классификации А.&#160;Зализняка]]&#160;— 1*a. Сравнительная степень&nbsp;— ''[[опаснее#опа́снее|опа́снее]], [[опасней#опа́сней|опа́сней]].''",
        )
        data = parse_page(
            self.wxr,
            "опасный",
            """= {{-ru-}} =
=== Морфологические и синтаксические свойства ===
{{прил ru 1*a
|основа=опа́сн
|основа1=опа́сен
|тип=качественное
|слоги={{по слогам|о|.|па́с|ный}}
|степень=1
|краткая=
}}
=== Семантические свойства ===
==== Значение ====
# [[способный]] причинить [[вред]], угрожающий [[несчастье]]м {{пример|}}""",
        )
        self.assertEqual(
            data[0]["forms"],
            [
                {"form": "опа́снее", "tags": ["comparative"]},
                {"form": "опа́сней", "tags": ["comparative"]},
            ],
        )

    def test_спряжения(self):
        self.wxr.wtp.add_page("Шаблон:-ru-", 10, "Русский")
        self.wxr.wtp.add_page(
            "Шаблон:гл ru 1a",
            10,
            """<table class="morfotable ru" cellpadding="2" rules="all">
<tr>
<th colspan="3">[[настоящее время|Настоящее время]]</th>
</tr><tr>
<th></th>
<th align="center">[[единственное число|ед. число]]</th>
<th align="center">[[множественное число|мн. число]]</th>
</tr>
<tr>
<th>[[первое лицо|1-е лицо]]</th>
<td>пры́гаю</td>
<td>пры́гаем</td>
</tr>
<tr>
<th colspan="3">[[деепричастие|Деепричастия]]</th>
</tr>
<tr><th align="right">[[настоящее время|наст. вр.]]</th>
<td colspan="2">[[прыгая#пры́гая|пры́гая]]</td>
</tr>
<tr>
<th align="right">[[прошедшее время|прош. вр.]]</th>
<td colspan="2">[[прыгав#пры́гав|пры́гав]], [[прыгавши#пры́гавши|пры́гавши]]</td>
</tr>
</table>""",
        )
        data = parse_page(
            self.wxr,
            "прыгать",
            """= {{-ru-}} =
=== Морфологические и синтаксические свойства ===
{{гл ru 1a
|основа=пры́га
|слоги={{по-слогам|пры́|гать}}
|НП=1
|соотв={{без ссылок|приставочные типа}} запры́гать, пропры́гать
|дореф=
}}
=== Семантические свойства ===
==== Значение ====
# совершать прыжок""",
        )
        self.assertEqual(
            data[0]["forms"],
            [
                {
                    "form": "пры́гаю",
                    "tags": ["present", "singular", "first-person"],
                },
                {
                    "form": "пры́гаем",
                    "tags": ["present", "plural", "first-person"],
                },
                {
                    "form": "пры́гая",
                    "tags": ["adverbial", "participle", "present"],
                },
                {"form": "пры́гав", "tags": ["adverbial", "participle", "past"]},
                {
                    "form": "пры́гавши",
                    "tags": ["adverbial", "participle", "past"],
                },
            ],
        )

    def test_гл_es_блок(self):
        self.wxr.wtp.add_page(
            "Шаблон:гл es 1 reg",
            10,
            """{| class="morfotable es" cellpadding="2" rules="all"
! &#160;
! colspan="3"|[[modo indicativo|Modo indicativo]]
! style="width:5em" rowspan="2"| [[presente de subjuntivo|Presente de subjuntivo]]
|-
! &#160;
! style="width:5em" | [[presente|Presente]]
! style="width:5em" | [[futuro|Futuro]]
! style="width:5em" | [[pretérito indefinido|Pretérito indefinido]]
|-
! [[yo|Yo]]
| nado
| nadaré
| nadé
| nade
|-
! colspan="5"| [[participio|Participio]]
|-
| align="center" colspan="5"| nadado
|}""",
        )
        data = parse_page(
            self.wxr,
            "nadar",
            """= {{-es-}} =
=== Морфологические и синтаксические свойства ===
{{гл es 1 reg|основа=nad
|слоги={{по-слогам|na|dar}}}}
=== Семантические свойства ===
==== Значение ====
# [[плавать]]""",
        )
        self.assertEqual(
            data[0]["forms"],
            [
                {
                    "form": "nado",
                    "tags": [
                        "indicative",
                        "present",
                        "first-person",
                        "singular",
                    ],
                },
                {
                    "form": "nadaré",
                    "tags": [
                        "indicative",
                        "future",
                        "first-person",
                        "singular",
                    ],
                },
                {
                    "form": "nadé",
                    "tags": [
                        "indicative",
                        "past",
                        "indefinite",
                        "first-person",
                        "singular",
                    ],
                },
                {
                    "form": "nade",
                    "tags": [
                        "present",
                        "subjunctive",
                        "first-person",
                        "singular",
                    ],
                },
                {"form": "nadado", "tags": ["participle"]},
            ],
        )

    def test_sup_title_tag(self):
        self.wxr.wtp.add_page(
            "Шаблон:гл ru 5c'^-т-ся",
            10,
            """<table class="morfotable ru" cellpadding="2" rules="all">
<tr>
<th colspan="3">[[настоящее время|Настоящее время]]</th>
</tr><tr>
<th></th>
<th align="center">[[единственное число|ед. число]]</th>
<th align="center">[[множественное число|мн. число]]</th>
</tr>
<tr>
<th> [[третье лицо|3-е лицо]]</th>
<td>хо́чется<span style="color:#c0a300; cursor:help; font-size:x-small;" title="эта форма слова или ударение является нестандартной для данной схемы словоизменения"><sup>△</sup></span></td>
<td align="center">—</td>
</tr>
</table>""",
        )
        data = parse_page(
            self.wxr,
            "хотеться",
            """= {{-ru-}} =
=== Морфологические и синтаксические свойства ===
{{гл ru 5c'^-т-ся}}
=== Семантические свойства ===
==== Значение ====
# [[иметь]]""",
        )
        self.assertEqual(
            data[0]["forms"],
            [
                {
                    "form": "хо́чется",
                    "tags": [
                        "present",
                        "singular",
                        "third-person",
                        "nonstandard",
                    ],
                }
            ],
        )

    def test_turkic_raw_tags(self):
        self.wxr.wtp.add_page(
            "Шаблон:-tt-", 10, "Татарский[[Категория:Татарский язык|китап]]"
        )
        self.wxr.wtp.add_page(
            "Шаблон:сущ tt задн согласн озвонч",
            10,
            """
{| class="morfotable tt" cellpadding="2" rules="all"
! width="30%" | [[падеж]]
! width="35%" style="min-width: 70px" | ед.&nbsp;ч.
! width="35%" style="min-width: 70px" | мн.&nbsp;ч.
|-
! [[именительный|Им.]]
| китап
| китаплар
|-
! [[притяжательный|Прит.]]
| китапның
| китапларның
|-
! [[дательный|Д.]]
| китапка
| китапларга
|-
! [[винительный|В.]]
| китапны
| китапларны
|-
! [[местный|М.]]
| китапта
| китапларда
|-
! [[исходный|Исх.]]
| китаптан
| китаплардан
|-
| colspan=3 style="padding: 0;" |
{| class ="collapsible collapsed" style="border: 1px solid #6699СС; border-collapse:collapse;" cellpadding="2" rules="all" width="100%"
|-
! style="width: 30%; border-right: 0; font-size:smaller; vertical-align: middle; text-align:left; font-weight: normal;" | 
! colspan="2" style="border-left: 0" | Принадлежность
|-
! width="30%" | [[лицо]]
! width="35%" | ед. ч.
! width="35%" | мн. ч.
|-
! [[первое лицо|1-е]]
| китабым
| китабыбыз
|-
! [[второе лицо|2-е]]
| китабың
| китабыгыз
|-
! [[третье лицо|3-е]]
| китабы
| китаплары
|}
|-
|}<b>ки<span class="hyph" style="color:lightgreen;">-</span>та́п</b>

Существительное.[[Категория:Татарские существительные]]""",  # noqa: E501
        )
        word_entry = parse_page(
            self.wxr,
            "китап",
            """= {{-tt-}} =

=== Морфологические и синтаксические свойства ===
{{сущ tt задн согласн озвонч|китап|китаб|слоги={{по слогам|ки|та́п}}}}

==== Значение ====
# [[книга]]
""",
        )
        assert len(word_entry) == 1
        forms = word_entry[0]["forms"]
        print(forms)
        self.assertEqual(
            forms,
            [
                {"form": "китаплар", "tags": ["plural", "nominative"]},
                {"form": "китапның", "tags": ["singular", "genitive"]},
                {"form": "китапларның", "tags": ["plural", "genitive"]},
                {"form": "китапка", "tags": ["singular", "dative"]},
                {"form": "китапларга", "tags": ["plural", "dative"]},
                {"form": "китапны", "tags": ["singular", "accusative"]},
                {"form": "китапларны", "tags": ["plural", "accusative"]},
                {"form": "китапта", "tags": ["singular", "locative"]},
                {"form": "китапларда", "tags": ["plural", "locative"]},
                {"form": "китаптан", "tags": ["singular", "ablative"]},
                {"form": "китаплардан", "tags": ["plural", "ablative"]},
                {
                    "form": "китабым",
                    "tags": ["possessive", "singular", "first-person"],
                },
                {
                    "form": "китабыбыз",
                    "tags": ["possessive", "plural", "first-person"],
                },
                {
                    "form": "китабың",
                    "tags": ["possessive", "singular", "second-person"],
                },
                {
                    "form": "китабыгыз",
                    "tags": ["possessive", "plural", "second-person"],
                },
                {
                    "form": "китабы",
                    "tags": ["possessive", "singular", "third-person"],
                },
                {
                    "form": "китаплары",
                    "tags": ["possessive", "plural", "third-person"],
                },
            ],
        )

    def test_turkic_case_labels(self):
        # https://ru.wiktionary.org/wiki/китап (Tatar)
        # "Прит." is the genitive here, not a possessive form
        self.wxr.wtp.add_page(
            "Шаблон:сущ tt задн согласн озвонч",
            10,
            """{| class="morfotable tt" cellpadding="2" rules="all"
! width="30%" | [[падеж]]
! width="35%" | ед.&nbsp;ч.
! width="35%" | мн.&nbsp;ч.
|-
! [[притяжательный|Прит.]]
| китапның
| китапларның
|-
! [[исходный|Исх.]]
| китаптан
| китаплардан
|-
| colspan=3 style="padding: 0;" |
{| class ="collapsible collapsed" cellpadding="2" rules="all" width="100%"
|-
! style="border-right: 0;" |
! colspan="2" style="border-left: 0" | Принадлежность
|-
! width="30%" | [[лицо]]
! width="35%" | ед. ч.
! width="35%" | мн. ч.
|-
! [[первое лицо|1-е]]
| китабым
| китабыбыз
|}
|}""",
        )
        self.wxr.wtp.start_page("китап")
        root = self.wxr.wtp.parse("{{сущ tt задн согласн озвонч}}")
        word_entry = WordEntry(
            word="китап", pos="noun", lang_code="tt", lang="Татарский"
        )
        extract_morphological_section(self.wxr, [word_entry], root)
        self.assertEqual(
            [f.model_dump(exclude_defaults=True) for f in word_entry.forms],
            [
                {"form": "китапның", "tags": ["singular", "genitive"]},
                {"form": "китапларның", "tags": ["plural", "genitive"]},
                {"form": "китаптан", "tags": ["singular", "ablative"]},
                {"form": "китаплардан", "tags": ["plural", "ablative"]},
                {
                    "form": "китабым",
                    "tags": ["possessive", "singular", "first-person"],
                },
                {
                    "form": "китабыбыз",
                    "tags": ["possessive", "plural", "first-person"],
                },
            ],
        )

    def test_yakut_case_labels(self):
        # https://ru.wiktionary.org/wiki/муоста
        # "Ср." is the comparative case here, not the neuter gender
        self.wxr.wtp.add_page(
            "Шаблон:сущ sah decl-v0 01",
            10,
            """{| class="wikitable"
|-
! colspan="2" | [[падеж|Падеж]]
! colspan="3" | [[единственное число|ед. ч.]]
! colspan="3" | [[множественное число|мн. ч.]]
|-
! colspan="2" | [[дательный падеж|Дт.]]
| colspan="3" | муостаҕа
| colspan="3" | муосталарга
|-
! colspan="2" | [[сравнительный падеж|Ср.]]
| colspan="3" | муостатааҕар
| colspan="3" | муосталардааҕар
|}""",
        )
        self.wxr.wtp.start_page("муоста")
        root = self.wxr.wtp.parse("{{сущ sah decl-v0 01}}")
        word_entry = WordEntry(
            word="муоста", pos="noun", lang_code="sah", lang="Якутский"
        )
        extract_morphological_section(self.wxr, [word_entry], root)
        self.assertEqual(
            [f.model_dump(exclude_defaults=True) for f in word_entry.forms],
            [
                {"form": "муостаҕа", "tags": ["singular", "dative"]},
                {"form": "муосталарга", "tags": ["plural", "dative"]},
                {"form": "муостатааҕар", "tags": ["singular", "comparative"]},
                {"form": "муосталардааҕар", "tags": ["plural", "comparative"]},
            ],
        )

    def test_label_cells(self):
        # https://github.com/tatuylonen/wiktextract/issues/1758
        # https://ru.wiktionary.org/wiki/от (Shor)
        # Case labels are "|" cells with the header color, not "!" cells
        self.wxr.wtp.add_page(
            "Шаблон:сущ cjs",
            10,
            """{| style="float:right;" cellpadding="3" rules="all" width="210"
! bgcolor="#eef9ff" width="30%" | [[падеж]]
! bgcolor="#eef9ff" width="35%" | ед.&nbsp;ч.
! bgcolor="#eef9ff" width="35%" | мн.&nbsp;ч.
|-
| bgcolor="#eef9ff" | [[притяжательно-родительный|П.-Р.]]
| bgcolor="#ffffff" | оттың
| bgcolor="#ffffff" | оттардың
|-
| bgcolor="#EEF9FF" | [[совместно-орудийный|С.-О.]]
| bgcolor="#ffffff" | отпа
| bgcolor="#ffffff" | оттарба
|}""",
        )
        self.wxr.wtp.start_page("от")
        root = self.wxr.wtp.parse("{{сущ cjs}}")
        word_entry = WordEntry(
            word="от", pos="noun", lang_code="cjs", lang="Шорский"
        )
        extract_morphological_section(self.wxr, [word_entry], root)
        self.assertEqual(
            [f.model_dump(exclude_defaults=True) for f in word_entry.forms],
            [
                {"form": "оттың", "tags": ["singular", "genitive"]},
                {"form": "оттардың", "tags": ["plural", "genitive"]},
                {
                    "form": "отпа",
                    "tags": ["singular", "comitative", "instrumental"],
                },
                {
                    "form": "оттарба",
                    "tags": ["plural", "comitative", "instrumental"],
                },
            ],
        )
