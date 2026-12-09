from wikitextprocessor import LevelNode, NodeKind, TemplateNode

from ...page import clean_node
from ...wxr_context import WiktextractContext
from ..share import calculate_bold_offsets
from .models import Example, Sense, WordEntry

EXAMPLE_TEMPLATES = frozenset(["пример", "english surname example"])


def extract_usage_example_section(
    wxr: WiktextractContext, word_entry: WordEntry, level_node: LevelNode
) -> None:
    # "Примеры использования" section, used on Esperanto pages
    # https://ru.wiktionary.org/wiki/apud
    examples = []
    list_items = [
        list_item
        for list_node in level_node.find_child_recursively(NodeKind.LIST)
        if list_node.sarg.endswith("*")
        for list_item in list_node.find_child(NodeKind.LIST_ITEM)
    ]
    for list_item in list_items:
        text = clean_node(
            wxr,
            word_entry,
            list(list_item.invert_find_child(NodeKind.LIST, True)),
        )
        if text == "":
            continue
        example = Example(text=text)
        # "apud vi (около вас)": translation is in the last parentheses
        if text.endswith(")"):
            depth = 0
            for index in range(len(text) - 1, -1, -1):
                if text[index] == ")":
                    depth += 1
                elif text[index] == "(":
                    depth -= 1
                    if depth == 0:
                        if index > 0:
                            example.text = text[:index].strip()
                            example.translation = text[index + 1 : -1].strip()
                        break
        examples.append(example)

    if len(examples) == 0:
        return
    # The examples are not linked to a sense
    if len(word_entry.senses) == 1:
        word_entry.senses[0].examples.extend(examples)
    else:
        word_entry.senses.append(Sense(tags=["no-gloss"], examples=examples))


def process_example_template(
    wxr: WiktextractContext,
    sense: Sense,
    template_node: TemplateNode,
):
    if template_node.template_name == "пример":
        process_пример_template(wxr, sense, template_node)
    elif template_node.template_name == "english surname example":
        process_en_surname_example_template(wxr, sense, template_node)


def process_пример_template(
    wxr: WiktextractContext,
    sense: Sense,
    template_node: TemplateNode,
):
    # https://ru.wiktionary.org/wiki/Шаблон:пример
    example = Example(text="")
    for arg_name, arg_value in template_node.template_parameters.items():
        value = clean_node(wxr, None, arg_value)
        if len(value) == 0:
            continue
        if arg_name == 1:
            example.text = value
        elif arg_name == "текст":
            example.text = value
        elif arg_name == "перевод":
            example.translation = value

    expanded_node = wxr.wtp.parse(
        wxr.wtp.node_to_wikitext(template_node), expand_all=True
    )
    for span_node in expanded_node.find_html_recursively("span"):
        span_class = span_node.attrs.get("class", "")
        if "example-details" in span_class:
            example.ref = clean_node(wxr, None, span_node)
        elif "example-block" in span_class:
            calculate_bold_offsets(
                wxr, span_node, example.text, example, "bold_text_offsets"
            )
        elif "example-translate" in span_class:
            calculate_bold_offsets(
                wxr,
                span_node,
                example.translation,
                example,
                "bold_translation_offsets",
            )

    if len(example.text) > 0:
        sense.examples.append(example)


def process_en_surname_example_template(
    wxr: WiktextractContext,
    sense: Sense,
    template_node: TemplateNode,
) -> None:
    # https://ru.wiktionary.org/wiki/Шаблон:english_surname_example
    expanded_node = wxr.wtp.parse(
        wxr.wtp.node_to_wikitext(template_node),
        additional_expand={"english surname example"},
        pre_expand=True,
    )
    for node in expanded_node.find_child(NodeKind.TEMPLATE):
        if node.template_name == "пример":
            process_пример_template(wxr, sense, node)
