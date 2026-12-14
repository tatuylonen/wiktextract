import re

from mediawiki_langcodes import code_to_name, name_to_code
from wikitextprocessor import NodeKind, TemplateNode, WikiNode

from ...page import clean_node
from ...wxr_context import WiktextractContext
from .models import Descendant, WordEntry
from .tags import translate_raw_tags

# "Şablon:uğradığı değişim" and its redirect, "Şablon:mir" (inherited)
DESCENDANT_TEMPLATES = frozenset(["uğradığı değişim", "değişim", "mir"])
LINK_TEMPLATES = frozenset(["l", "b", "bağlantı"])
QUALIFIER_TEMPLATES = frozenset(["belirtici", "şerh"])


def extract_descendant_section(
    wxr: WiktextractContext, word_entry: WordEntry, level_node: WikiNode
) -> None:
    # https://tr.wiktionary.org/wiki/دولة
    for list_node in level_node.find_child(NodeKind.LIST):
        for list_item in list_node.find_child(NodeKind.LIST_ITEM):
            word_entry.descendants.extend(
                extract_descendant_list_item(wxr, word_entry, list_item)
            )


def extract_descendant_list_item(
    wxr: WiktextractContext, word_entry: WordEntry, list_item: WikiNode
) -> list[Descendant]:
    descendants = []
    lang_text = ""  # "→ Türkçe: " before words in links
    raw_tags = []
    for index, node in enumerate(list_item.children):
        if isinstance(node, TemplateNode):
            name = node.template_name.lower().strip()
            if name in ["ja-b", "ja-r"]:
                # compound words of Japanese entries, not descendants
                return []
            elif name in DESCENDANT_TEMPLATES:
                descendants.extend(
                    extract_descendant_template(wxr, word_entry, node)
                )
            elif name in LINK_TEMPLATES:
                descendants.extend(
                    extract_link_template(wxr, word_entry, node, lang_text)
                )
            elif name in QUALIFIER_TEMPLATES:
                raw_tag = clean_node(wxr, None, node).strip("() ")
                if raw_tag == "":
                    continue
                elif len(descendants) > 0:
                    descendants[-1].raw_tags.append(raw_tag)
                else:
                    raw_tags.append(raw_tag)
        elif isinstance(node, WikiNode) and node.kind == NodeKind.LINK:
            word = clean_node(wxr, None, node)
            next_node = (
                list_item.children[index + 1]
                if index + 1 < len(list_item.children)
                else ""
            )
            if (
                len(descendants) == 0
                and ":" not in lang_text
                and isinstance(next_node, str)
                and ":" in next_node
            ):
                # "**→ [[Batı Ermenicesi]]: [[լոխումճի]]"
                lang_text += word
            elif word not in ["", "-", "–"]:
                descendants.append(new_descendant(word, "", lang_text))
        elif isinstance(node, str) and len(descendants) == 0:
            lang_text += node

    child_descendants = []
    for child_list in list_item.find_child(NodeKind.LIST):
        for child_item in child_list.find_child(NodeKind.LIST_ITEM):
            child_descendants.extend(
                extract_descendant_list_item(wxr, word_entry, child_item)
            )
    if len(child_descendants) == 0:
        descendants = [d for d in descendants if d.word != ""]
    elif all(d.word == "" for d in descendants) and len(descendants) > 1:
        descendants = descendants[:1]
    if len(descendants) == 0:
        if len(child_descendants) == 0:
            return []
        # language name without words: "* Kürtçe:"
        descendants.append(new_descendant("", "", lang_text))
    for desc in descendants:
        desc.raw_tags = raw_tags + desc.raw_tags
        desc.descendants = child_descendants
        for child in child_descendants:
            if child.lang_code == desc.lang_code and desc.lang != "":
                # words in other scripts: "*: {{uğradığı değişim|alfabe=1}}"
                child.lang = desc.lang
        translate_raw_tags(desc)
    return descendants


def new_descendant(word: str, lang_code: str, lang_text: str) -> Descendant:
    lang = lang_text.strip().removesuffix(":").strip("→*: ")
    # "[[Batı Ermenicesi]] (İstanbul):"
    raw_tags = [t.strip() for t in re.findall(r"\(([^()]+)\)", lang)]
    lang = re.sub(r"\([^()]*\)", "", lang).strip()
    desc = Descendant(
        word=word,
        lang=lang,
        lang_code=lang_code or name_to_code(lang, "tr"),
        raw_tags=[t for t in raw_tags if t != ""],
    )
    if lang_text.strip().startswith("→"):
        desc.tags.append("borrowed")
    if desc.lang == "" and desc.lang_code != "":
        desc.lang = code_to_name(desc.lang_code, "tr")
    return desc


def extract_descendant_template(
    wxr: WiktextractContext, word_entry: WordEntry, t_node: TemplateNode
) -> list[Descendant]:
    # https://tr.wiktionary.org/wiki/Şablon:uğradığı_değişim
    lang_code = clean_node(wxr, None, t_node.template_parameters.get(1, ""))
    expanded = wxr.wtp.parse(
        wxr.wtp.node_to_wikitext(t_node), expand_all=True
    )
    # "Azerice: israf", "Latin: ćup" for words in another script
    prefix = ""
    for node in expanded.children:
        if isinstance(node, str):
            prefix += node
            if ":" in prefix:
                break
        elif isinstance(node, WikiNode) and node.kind == NodeKind.HTML:
            if node.attrs.get("dir") == "ltr":  # "Şablon:mir"
                prefix = "".join(
                    c for c in node.children if isinstance(c, str)
                )
                break
            elif "desc-arr" not in node.attrs.get("class", "").split():
                break
    lang_name, colon, _ = prefix.partition(":")
    lang_name = clean_node(wxr, None, lang_name).strip("→ ")
    is_script = (
        clean_node(wxr, None, t_node.template_parameters.get("alfabe", ""))
        != ""
    )
    lang = code_to_name(lang_code, "tr")
    if lang == "" or (colon != "" and not is_script and lang_name != ""):
        lang = lang_name
    descendants = []
    if is_script and lang_name != "":
        raw_tags = [lang_name]
    else:
        raw_tags = []
    words = [
        clean_node(wxr, None, link)
        for link in expanded.find_child_recursively(NodeKind.LINK)
    ]
    for word in words:
        if word in ["", "-", "–"]:
            continue
        descendants.append(
            Descendant(
                word=word, lang=lang, lang_code=lang_code, raw_tags=raw_tags
            )
        )
    if len(descendants) == 0 and lang_code != "":
        # "{{uğradığı değişim|sh|–}}" followed by "*:" lines of each script
        descendants.append(Descendant(lang=lang, lang_code=lang_code))
    add_template_data(wxr, t_node, descendants)
    for arg in ["nakil", "bor"]:
        if clean_node(wxr, None, t_node.template_parameters.get(arg, "")):
            for desc in descendants:
                if "borrowed" not in desc.tags:
                    desc.tags.append("borrowed")
    clean_node(wxr, word_entry, expanded)  # categories
    return descendants


def extract_link_template(
    wxr: WiktextractContext,
    word_entry: WordEntry,
    t_node: TemplateNode,
    lang_text: str,
) -> list[Descendant]:
    # "* Türkçe: {{l|tr|devlet}}"
    lang_code = clean_node(wxr, None, t_node.template_parameters.get(1, ""))
    expanded = wxr.wtp.parse(
        wxr.wtp.node_to_wikitext(t_node), expand_all=True
    )
    descendants = []
    for link in expanded.find_child_recursively(NodeKind.LINK):
        word = clean_node(wxr, None, link)
        if word not in ["", "-", "–"]:
            descendants.append(new_descendant(word, lang_code, lang_text))
    add_template_data(wxr, t_node, descendants)
    clean_node(wxr, word_entry, expanded)
    return descendants


def add_template_data(
    wxr: WiktextractContext, t_node: TemplateNode, descendants: list[Descendant]
) -> None:
    roman = ""
    for arg in ["ç", "tr", "translit"]:
        roman = clean_node(wxr, None, t_node.template_parameters.get(arg, ""))
        if roman != "":
            break
    sense = ""
    for arg in [4, "a", "t", "anlam"]:
        sense = clean_node(wxr, None, t_node.template_parameters.get(arg, ""))
        if sense != "":
            break
    for desc in descendants:
        desc.roman = roman
        desc.sense = sense
