"""Reusable pagination query parameters."""

from typing import Annotated

from fastapi import Query

MAX_PAGE_SIZE = 100


def pagination_params(
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=MAX_PAGE_SIZE)] = 20,
) -> tuple[int, int]:
    return page, page_size
