# Let's try to slowly shift to using Protocols.
# Most `translate_raw_tags()` functions take `WordEntry` currently accept
# their respective Pydantic `WordEntry` models, but we can use something like
# HasRawTags instead.
from typing import Protocol


class HasRawTags(Protocol):
    raw_tags: list[str]
    tags: list[str]
