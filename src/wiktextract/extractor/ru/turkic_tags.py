from .misc_types import TagTranslations

# # Row labels whose meaning depends on the language of the table.
# # In Russian grammars of Turkic languages "Прит." (притяжательный падеж) is the
# # genitive case, not a possessive form, and Yakut "Ср." is the comparative case.
# LANG_CASE_TAGS = {
#     "прит.": {lang: "genitive" for lang in ["tt", "ba", "ky", "kjh", "alt"]},
#     "ср.": {"sah": "comparative"},
#     "н.": {"kum": "dative", "kjh": "directive"},
# }
TURKIC_LANGUAGES: TagTranslations = {
    "прит.": "genitive",
}

# tt
TATAR: TagTranslations = TURKIC_LANGUAGES

# ba
BASHKIR: TagTranslations = TURKIC_LANGUAGES

# ky
KYRGYZ: TagTranslations = TURKIC_LANGUAGES

# kjh
KHAKAS: TagTranslations = {
    "н.": "directive",
    "оруд.": "instrumental",  # орудийный
    "прич.": "causal-final",  # причинный
    "п.-с.": "prolative",  # продольно-сравнительный
    **TURKIC_LANGUAGES,
}

# alt
ALTAI: TagTranslations = {
    "м.": "locative",  # местный
    **TURKIC_LANGUAGES,
}

# cjs
SHOR: TagTranslations = {
    "п.-р.": "genitive",  # притяжательно-родительный
    "н.-д.": "dative",  # направительно-дательный
    "м.-в.": "locative",  # местно-временной
    "с.-о.": ["comitative", "instrumental"],  # совместно-орудийный
}

# sah
YAKUT: TagTranslations = {
    "ср.": "comparative",
}

# kum
KUMYK: TagTranslations = {"н.": "dative"}
