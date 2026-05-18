from typing import Annotated

from pydantic import AfterValidator, StringConstraints


def strip_not_empty(value: str) -> str:
    value = value.strip()
    if not value:
        raise ValueError("Value must not be empty")
    return value


NonEmptyStr200 = Annotated[
    str,
    StringConstraints(min_length=1, max_length=200),
    AfterValidator(strip_not_empty),
]
