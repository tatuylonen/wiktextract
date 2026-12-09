import re

from mediawiki_langcodes import code_to_name, name_to_code
from wikitextprocessor import HTMLNode, NodeKind, TemplateNode, WikiNode
from wikitextprocessor.parser import LEVEL_KIND_FLAGS

from ...page import clean_node
from ...wxr_context import WiktextractContext
from .models import Descendant, WordEntry
from .tags import translate_raw_tags

# "*: Кириллица: [[азъ]]" lines under a language name
SCRIPT_NAMES = frozenset(["кириллица", "глаголица", "латиница"])


def extract_descendant_section(
    wxr: WiktextractContext,
    word_entry: WordEntry,
    level_node: WikiNode,
    tags: list[str],
) -> None:
    # https://ru.wiktionary.org/wiki/ager
    for list_node in find_top_lists(wxr, level_node):
        for list_item in list_node.find_child(NodeKind.LIST_ITEM):
            descendants, _ = extract_descendant_list_item(
                wxr, list_item, tags, "", ""
            )
            word_entry.descendants.extend(descendants)


def find_top_lists(wxr: WiktextractContext, node: WikiNode):
    # Lists can be wrapped in "NavFrame" `<div>` tags or in the table of
    # "Шаблон:праслав:потомки". Subsections are parsed on their own.
    for child in node.children:
        if not isinstance(child, WikiNode):
            continue
        if isinstance(child, TemplateNode):
            if child.template_name.startswith("праслав:потомки"):
                # https://ru.wiktionary.org/wiki/*otьcь
                yield from find_top_lists(
                    wxr,
                    wxr.wtp.parse(
                        wxr.wtp.node_to_wikitext(child), expand_all=True
                    ),
                )
        elif child.kind == NodeKind.LIST:
            yield child
        elif child.kind not in LEVEL_KIND_FLAGS:
            yield from find_top_lists(wxr, child)


def extract_descendant_list_item(
    wxr: WiktextractContext,
    list_item: WikiNode,
    tags: list[str],
    parent_lang: str,
    parent_lang_code: str,
) -> tuple[list[Descendant], bool]:
    """Return the item's descendants, and True if the item only gives the
    parent language's word in another script."""
    item_nodes = []
    child_lists = []
    for node in list_item.children:
        if isinstance(node, WikiNode) and node.kind == NodeKind.LIST:
            child_lists.append(node)
        else:
            item_nodes.append(node)
    expanded = wxr.wtp.parse(
        wxr.wtp.node_to_wikitext(item_nodes), expand_all=True
    )
    state = {"lang_text": "", "lang_code": "", "paren": 0, "raw_tags": []}
    descendants = []
    walk_list_item(wxr, expanded, "", state, descendants)

    lang_text = state["lang_text"].strip()
    item_tags = list(tags)
    if lang_text.startswith("→") and "borrowed" not in item_tags:
        item_tags.append("borrowed")
    lang, _, label = lang_text.partition(":")
    # "()" is left from links in parentheses, "†" marks dead languages
    lang = lang.replace("()", "").strip("→†,; ")
    # "*немецкий: устар. [[warm]]"
    label = re.sub(r"\(\s*\)|&#(?:\d+|[xX][0-9a-fA-F]+);", "", label).strip(
        " ,;"
    )
    if label != "" and len(descendants) > 0:
        descendants[0].raw_tags.insert(0, label)
    lang_code = state["lang_code"] or name_to_code(lang, "ru")
    is_script_item = lang.lower() in SCRIPT_NAMES and parent_lang != ""
    if is_script_item:
        for desc in descendants:
            desc.raw_tags.insert(0, lang)
        lang = parent_lang
        lang_code = parent_lang_code

    child_descendants = []
    for child_list in child_lists:
        for child_item in child_list.find_child(NodeKind.LIST_ITEM):
            child_data, child_is_script = extract_descendant_list_item(
                wxr, child_item, [], lang, lang_code
            )
            if child_is_script and len(child_descendants) == 0:
                # the parent's words written in other scripts
                descendants.extend(child_data)
            else:
                child_descendants.extend(child_data)
    if len(descendants) == 0 and len(child_descendants) > 0:
        # language name without words, like "*старофранцузский:"
        descendants.append(Descendant())
    for desc in descendants:
        desc.lang = lang
        if desc.lang_code == "":
            desc.lang_code = lang_code
        if desc.lang == "" and desc.lang_code != "":
            # "*{{lang|fr|speed}}"
            desc.lang = code_to_name(desc.lang_code, "ru")
        for tag in item_tags:
            if tag not in desc.tags:
                desc.tags.append(tag)
        translate_raw_tags(desc)
        desc.descendants = child_descendants
    return descendants, is_script_item


def walk_list_item(
    wxr: WiktextractContext,
    node: WikiNode,
    span_lang: str,
    state: dict,
    descendants: list[Descendant],
) -> None:
    for index, child in enumerate(node.children):
        if isinstance(child, str):
            state["paren"] += child.count("(") - child.count(")")
            if len(descendants) == 0:
                state["lang_text"] += child
        elif child.kind == NodeKind.LINK:
            word = clean_node(wxr, None, child)
            next_node = (
                node.children[index + 1]
                if index + 1 < len(node.children)
                else ""
            )
            if word == "":
                continue
            elif state["paren"] > 0:
                # "*норвежский ([[нюнорск]]):" or
                # "*{{с|la|phaseolus}} ([[диминутив]])"
                raw_tags = (
                    descendants[-1].raw_tags
                    if len(descendants) > 0
                    else state["raw_tags"]
                )
                if word not in raw_tags:
                    raw_tags.append(word)
            elif (
                len(descendants) == 0
                and state["lang_text"].strip("→ ") == ""
                and isinstance(next_node, str)
                and next_node.lstrip().startswith(":")
            ):
                # language name as a link: "*[[Ток-писин]]: [[spit]]"
                state["lang_text"] += word
            else:
                descendants.append(
                    Descendant(
                        word=word,
                        lang_code=span_lang,
                        raw_tags=state["raw_tags"],
                    )
                )
                state["raw_tags"] = []
        elif isinstance(child, HTMLNode):
            class_names = child.attrs.get("class", "").split()
            if "label" in class_names:
                raw_tag = clean_node(wxr, None, child)
                if raw_tag != "":
                    state["raw_tags"].append(raw_tag)
            elif child.tag == "sub" and len(descendants) == 0:
                # language code after the name in "Шаблон:праслав:потомки"
                # (`clean_node()` would turn it into subscript letters)
                state["lang_code"] = "".join(
                    c for c in child.children if isinstance(c, str)
                ).strip()
            elif child.tag != "sup":  # "†" after dead language names
                walk_list_item(
                    wxr,
                    child,
                    child.attrs.get("lang", span_lang),
                    state,
                    descendants,
                )
        else:
            walk_list_item(wxr, child, span_lang, state, descendants)
