import os
from contextlib import contextmanager
from typing import Generator, List, Optional


def safe_remove(path: Optional[str]) -> None:
    if not path:
        return
    try:
        if os.path.exists(path):
            os.remove(path)
    except OSError:
        pass


def safe_remove_many(paths: List[Optional[str]]) -> None:
    for path in paths:
        safe_remove(path)


@contextmanager
def temp_files(*paths: str) -> Generator[List[str], None, None]:
    created = list(paths)
    try:
        yield created
    finally:
        safe_remove_many(created)
