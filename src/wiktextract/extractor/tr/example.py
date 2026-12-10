import re

from wikitextprocessor import LevelNode, NodeKind, TemplateNode, WikiNode

from ...page import clean_node
from ...wxr_context import WiktextractContext
from ..share import calculate_bold_offsets
from .linkage import (
    GLOSS_LIST_LINKAGE_TEMPLATES,
    extract_gloss_list_linkage_template,
)
from .models import Example, Sense, WordEntry


def extract_example_list_item(
    wxr: WiktextractContext,
    word_entry: WordEntry,
    list_item: WikiNode,
    example: Example,
) -> None:
    seen_text = False
    trailing_text_parts: list[str] = []
    plain_string_parts: list[str] = []
    has_text_node = False
    for node in list_item.children:
        if isinstance(node, TemplateNode):
            if node.template_name in ["ux", "uxi"]:
                extract_ux_template(wxr, word_entry.lang_code, node, example)
                has_text_node = True
            elif node.template_name == "örnek":
                extract_örnek_template(wxr, word_entry.lang_code, node, example)
                has_text_node = True
            elif node.template_name in ("kt", "mt"):
                extract_kt_template(wxr, node, example)
                has_text_node = True
            elif node.template_name in GLOSS_LIST_LINKAGE_TEMPLATES:
                extract_gloss_list_linkage_template(wxr, word_entry, node)
            elif node.template_name.startswith("AT:"):
                extract_at_template(wxr, example, node)
                has_text_node = True
        elif isinstance(node, WikiNode):
            match node.kind:
                case NodeKind.LIST:
                    for child_list_item in node.find_child(NodeKind.LIST_ITEM):
                        extract_example_list_item(
                            wxr, word_entry, child_list_item, example
                        )
                case NodeKind.ITALIC:
                    italic_str = clean_node(wxr, None, node)
                    if italic_str != "":
                        if example.text == "":
                            example.text = italic_str
                            calculate_bold_offsets(
                                wxr,
                                node,
                                italic_str,
                                example,
                                "bold_text_offsets",
                            )
                        else:
                            example.translation = italic_str
                            calculate_bold_offsets(
                                wxr,
                                node,
                                italic_str,
                                example,
                                "bold_translation_offsets",
                            )
                        seen_text = True
                        has_text_node = True
        elif isinstance(node, str):
            if seen_text:
                trailing_text_parts.append(node)
            else:
                plain_string_parts.append(node)

    if not has_text_node and plain_string_parts:
        extract_quoted_plain_example(
            "".join(plain_string_parts), example
        )
    elif example.ref == "" and trailing_text_parts:
        trailing = "".join(trailing_text_parts).strip()
        trailing = trailing.lstrip("-–—").strip("()").strip()
        if trailing != "":
            example.ref = trailing

def extract_ux_template(
    wxr: WiktextractContext,
    lang_code: str,
    t_node: TemplateNode,
    example: Example,
) -> None:
    # https://tr.wiktionary.org/wiki/Şablon:ux
    e_lang_code = clean_node(wxr, None, t_node.template_parameters.get(1, ""))
    second_arg = t_node.template_parameters.get(2, "")
    second_arg_text = clean_node(wxr, None, second_arg)
    if e_lang_code == lang_code:
        example.text = second_arg_text
        calculate_bold_offsets(
            wxr,
            wxr.wtp.parse(wxr.wtp.node_to_wikitext(second_arg)),
            second_arg_text,
            example,
            "bold_text_offsets",
        )
    elif e_lang_code == "tr":
        example.translation = second_arg_text
        calculate_bold_offsets(
            wxr,
            wxr.wtp.parse(wxr.wtp.node_to_wikitext(second_arg)),
            second_arg_text,
            example,
            "bold_translation_offsets",
        )
    for index in [4, 5]:
        ref = clean_node(wxr, None, t_node.template_parameters.get(index, ""))
        if ref != "":
            example.ref = ref
    third_arg = t_node.template_parameters.get(3, "")
    tr_value = clean_node(wxr, None, third_arg)
    if tr_value != "":
        example.translation = tr_value
        calculate_bold_offsets(
            wxr,
            wxr.wtp.parse(wxr.wtp.node_to_wikitext(third_arg)),
            tr_value,
            example,
            "bold_translation_offsets",
        )


def extract_örnek_template(
    wxr: WiktextractContext,
    lang_code: str,
    t_node: TemplateNode,
    example: Example,
) -> None:
    # https://tr.wiktionary.org/wiki/Şablon:örnek
    e_lang_code = clean_node(
        wxr, None, t_node.template_parameters.get("dil", "")
    )
    first_arg = t_node.template_parameters.get(1, "")
    first_arg_text = clean_node(wxr, None, first_arg)
    if e_lang_code == lang_code:
        example.text = first_arg_text
        calculate_bold_offsets(
            wxr,
            wxr.wtp.parse(wxr.wtp.node_to_wikitext(first_arg)),
            first_arg_text,
            example,
            "bold_text_offsets",
        )
    elif e_lang_code == "tr":
        example.translation = first_arg_text
        calculate_bold_offsets(
            wxr,
            wxr.wtp.parse(wxr.wtp.node_to_wikitext(first_arg)),
            first_arg_text,
            example,
            "bold_translation_offsets",
        )
    for index in [2, 3]:
        ref = clean_node(wxr, None, t_node.template_parameters.get(index, ""))
        if ref != "":
            example.ref = ref
    t_arg = t_node.template_parameters.get("t", "")
    t_value = clean_node(wxr, None, t_arg)
    if t_value != "":
        example.translation = t_value
        calculate_bold_offsets(
            wxr,
            wxr.wtp.parse(wxr.wtp.node_to_wikitext(t_arg)),
            t_value,
            example,
            "bold_translation_offsets",
        )


def extract_at_template(
    wxr: WiktextractContext, example: Example, t_node: TemplateNode
) -> None:
    # Şablon:AT:Kur'an
    if any(
        arg in t_node.template_parameters for arg in ["pasaj", "text", "metin"]
    ):
        for arg in ["pasaj", "text", "metin"]:
            if arg in t_node.template_parameters:
                arg_value = t_node.template_parameters[arg]
                example.text = clean_node(wxr, None, arg_value)
                calculate_bold_offsets(
                    wxr,
                    wxr.wtp.parse(wxr.wtp.node_to_wikitext(arg_value)),
                    example.text,
                    example,
                    "bold_text_offsets",
                )
                break
        for arg in ["anlam", "mana", "mânâ", "t", "tercüme"]:
            if arg in t_node.template_parameters:
                arg_value = t_node.template_parameters[arg]
                example.translation = clean_node(wxr, None, arg_value)
                calculate_bold_offsets(
                    wxr,
                    wxr.wtp.parse(wxr.wtp.node_to_wikitext(arg_value)),
                    example.translation,
                    example,
                    "bold_translation_offsets",
                )
                break
    else:
        for arg in ["anlam", "mana", "mânâ", "t", "tercüme"]:
            if arg in t_node.template_parameters:
                arg_value = t_node.template_parameters[arg]
                example.text = clean_node(wxr, None, arg_value)
                calculate_bold_offsets(
                    wxr,
                    wxr.wtp.parse(wxr.wtp.node_to_wikitext(arg_value)),
                    example.text,
                    example,
                    "bold_text_offsets",
                )
                break

    example.ref = clean_node(wxr, None, t_node).splitlines()[0]


KT_REF_FIELDS = (
    "yazar",
    "başlık",
    "dergi",
    "sayı",
    "yıl",
    "tarih",
    "sayfa",
    "yayıncı",
)


def extract_kt_template(
    wxr: WiktextractContext,
    t_node: TemplateNode,
    example: Example,
) -> None:
    # https://tr.wiktionary.org/wiki/Şablon:kt (book) and Şablon:mt (magazine).
    # tanıklık = example sentence; remaining fields = ref.
    text_arg = t_node.template_parameters.get("tanıklık", "")
    text = clean_node(wxr, None, text_arg)
    if text != "":
        example.text = text
        calculate_bold_offsets(
            wxr,
            wxr.wtp.parse(wxr.wtp.node_to_wikitext(text_arg)),
            text,
            example,
            "bold_text_offsets",
        )
    ref_parts: list[str] = []
    for field in KT_REF_FIELDS:
        value = clean_node(wxr, None, t_node.template_parameters.get(field, ""))
        if value != "":
            ref_parts.append(value)
    if ref_parts and example.ref == "":
        example.ref = ", ".join(ref_parts)


QUOTED_EXAMPLE_RE = re.compile(
    r'^\s*[\"“"]\s*(?P<text>.+?)\s*[\"”"]\s*'
    r'(?:[-–—]\s*)?(?P<ref>.+?)?\s*$',
    re.DOTALL,
)


def extract_quoted_plain_example(raw: str, example: Example) -> None:
    # Plain `"..." - Author` lines that use no italic/template markup.
    raw = raw.strip()
    if raw == "":
        return
    m = QUOTED_EXAMPLE_RE.match(raw)
    if m is None:
        return
    text = (m.group("text") or "").strip()
    if text == "":
        return
    example.text = text
    if example.ref == "":
        ref = (m.group("ref") or "").strip().lstrip("-–—").strip("()").strip()
        if ref != "":
            example.ref = ref


EXAMPLE_TEMPLATES = ("ux", "uxi", "örnek", "kt", "mt")
SECTION_QUOTE_RE = re.compile(
    r"""^["“„”](?P<text>[^"“„”]+)["“„”]\s*(?:[-–—]\s*(?P<ref>.*))?$""",
    re.DOTALL,
)


def extract_example_section(
    wxr: WiktextractContext, word_entry: WordEntry, level_node: LevelNode
) -> None:
    # "Örnekler" section
    # examples and the numbers of the senses they belong to
    examples: list[tuple[Example, list[int]]] = []
    for list_node in level_node.find_child(NodeKind.LIST):
        for list_item in list_node.find_child(NodeKind.LIST_ITEM):
            extract_example_section_list_item(
                wxr, word_entry, list_item, examples
            )

    other_examples = []
    for example, sense_nums in examples:
        sense_nums = [n for n in sense_nums if n <= len(word_entry.senses)]
        if len(sense_nums) == 0 and len(word_entry.senses) == 1:
            sense_nums = [1]
        for sense_num in sense_nums:
            word_entry.senses[sense_num - 1].examples.append(example)
        if len(sense_nums) == 0:
            other_examples.append(example)
    if len(other_examples) > 0:
        word_entry.senses.append(
            Sense(tags=["no-gloss"], examples=other_examples)
        )


def extract_example_section_list_item(
    wxr: WiktextractContext,
    word_entry: WordEntry,
    list_item: WikiNode,
    examples: list[tuple[Example, list[int]]],
) -> None:
    example = Example(text="")
    sense_nums: list[int] = []
    if any(
        t_node.template_name in EXAMPLE_TEMPLATES
        or t_node.template_name.startswith("AT:")
        for t_node in list_item.find_child(NodeKind.TEMPLATE)
    ):
        extract_example_list_item(wxr, word_entry, list_item, example)
        if example.text == "":
            # "örnek" template without the "dil" argument
            for t_node in list_item.find_child(NodeKind.TEMPLATE):
                if t_node.template_name == "örnek":
                    extract_example_text(
                        wxr,
                        word_entry.lang_code,
                        [t_node.template_parameters.get(1, "")],
                        example,
                    )
        if example.text != "":
            examples.append((example, sense_nums))
        return

    nodes = list(
        list_item.invert_find_child(NodeKind.LIST, include_empty_str=True)
    )
    if (
        list_item.sarg == "::"
        and word_entry.lang_code != "tr"
        and len(examples) > 0
        and examples[-1][0].translation == ""
        and not clean_node(wxr, None, nodes).startswith("[")
    ):
        set_example_field(wxr, nodes, examples[-1][0], "translation")
        return

    sense_nums = extract_example_text(
        wxr, word_entry.lang_code, nodes, example
    )
    if example.text != "":
        examples.append((example, sense_nums))
    for child_list in list_item.find_child(NodeKind.LIST):
        for child_list_item in child_list.find_child(NodeKind.LIST_ITEM):
            extract_example_section_list_item(
                wxr, word_entry, child_list_item, examples
            )


def extract_example_text(
    wxr: WiktextractContext,
    lang_code: str,
    nodes: list[WikiNode | str],
    example: Example,
) -> list[int]:
    # Returns the sense numbers at the start of the text: "[1, 2] text"
    sense_nums = []
    text = clean_node(wxr, None, nodes)
    m = re.match(r"\[(\d+(?:\s*,\s*\d+)*)\]\s*", text)
    if m is not None:
        sense_nums = [int(n) for n in m.group(1).split(",") if int(n) > 0]
        text = text[m.end() :]

    if lang_code != "tr":
        parts = re.split(r"\s*→\s*|\s+:\s+", text)
        if len(parts) == 2 and "" not in parts:
            text = parts[0]
            set_example_field(wxr, nodes, example, "translation", parts[1])

    m = SECTION_QUOTE_RE.match(text)
    if m is not None:
        text = m.group("text").strip()
        ref = (m.group("ref") or "").strip()
        if ref != "" and ref != ".":
            example.ref = ref
    set_example_field(wxr, nodes, example, "text", text)
    return sense_nums


def set_example_field(
    wxr: WiktextractContext,
    nodes: list[WikiNode | str],
    example: Example,
    field: str,
    text: str | None = None,
) -> None:
    if text is None:
        text = clean_node(wxr, None, nodes)
    setattr(example, field, text)
    calculate_bold_offsets(
        wxr,
        wxr.wtp.parse(wxr.wtp.node_to_wikitext(nodes)),
        text,
        example,
        f"bold_{field}_offsets",
    )
