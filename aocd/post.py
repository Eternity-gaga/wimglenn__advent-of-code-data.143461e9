from __future__ import annotations

import logging
import typing as t

from .get import current_day
from .get import most_recent_year
from .models import default_user
from .models import Puzzle
from .models import User
from .types import AnswerValue
from .types import PuzzlePart

if t.TYPE_CHECKING:
    from urllib3 import BaseHTTPResponse


log: logging.Logger = logging.getLogger(__name__)


def submit(
    answer: AnswerValue,
    part: PuzzlePart | None = None,
    day: int | None = None,
    year: int | None = None,
    session: str | None = None,
    reopen: bool = True,
    quiet: bool = False,
) -> BaseHTTPResponse | None:
    if session is None:
        user = default_user()
    else:
        user = User(token=session)
    if day is None:
        day = current_day()
    if year is None:
        year = most_recent_year()
    puzzle = Puzzle(year=year, day=day, user=user)
    if part is None:
        answer_b = getattr(puzzle, "answer_b", None)
        if answer_b is None:
            log.warning("submitting for part a")
            part = "a"
        else:
            log.warning(
                "submitting for part b (part a already completed with %r)",
                answer_b,
            )
            part = "b"
    response = puzzle._submit(value=answer, part=part, reopen=reopen, quiet=quiet)
    return response
