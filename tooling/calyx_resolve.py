"""Resolve ADR status lines. Decision prose is not policy."""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date, datetime
from typing import Iterable, Optional

LEGAL_STATUS = ("proposed", "ratified", "superseded", "abandoned")
_STATUS = re.compile(r"^\s*-\s+\*\*Status:\*\*\s*([A-Za-z]+)", re.MULTILINE)
_DATE = re.compile(r"^\s*-\s+\*\*Date:\*\*\s*(\d{4}-\d{2}-\d{2})", re.MULTILINE)
_ADR_NUM = re.compile(r"ADR-(\d+)", re.IGNORECASE)


@dataclass(frozen=True)
class AdrRecord:
    number: str
    path: str
    status_token: Optional[str]
    status_legal: bool
    role: str
    supersedes: tuple[str, ...]
    superseded_by: tuple[str, ...]
    header_date: Optional[str]
    open_action_age_days: Optional[int]


def _numbers(line: str) -> tuple[str, ...]:
    found = []
    for raw in _ADR_NUM.findall(line):
        num = f"ADR-{int(raw):04d}"
        if num not in found:
            found.append(num)
    return tuple(found)


def _field_line(text: str, label: str) -> str:
    for line in text.splitlines():
        if re.match(rf"^\s*-\s+\*\*{re.escape(label)}:\*\*", line):
            return line
    return ""


def parse_adr(path: str, text: str, as_of: date) -> AdrRecord:
    status_match = _STATUS.search(text)
    token = status_match.group(1).lower() if status_match else None
    legal = token in LEGAL_STATUS
    date_match = _DATE.search(text)
    header_date = date_match.group(1) if date_match else None
    supersedes = _numbers(_field_line(text, "Supersedes"))
    superseded_by = _numbers(_field_line(text, "Superseded by"))
    number = _numbers(path)[:1] or _numbers(text.splitlines()[0] if text else "")[:1]
    adr_number = number[0] if number else path

    if not legal:
        role = "illegal"
    elif token in {"superseded", "abandoned"}:
        role = "historical"
    elif token == "proposed":
        role = "proposed"
    else:
        role = "current"

    age = None
    if role == "proposed" and header_date:
        age = (as_of - date.fromisoformat(header_date)).days
    return AdrRecord(
        number=adr_number,
        path=path,
        status_token=token,
        status_legal=legal,
        role=role,
        supersedes=supersedes,
        superseded_by=superseded_by,
        header_date=header_date,
        open_action_age_days=age,
    )


def resolve_adrs(items: Iterable[tuple[str, str]], as_of: date | datetime) -> list[AdrRecord]:
    day = as_of.date() if isinstance(as_of, datetime) else as_of
    records = [parse_adr(path, text, day) for path, text in items if "ADR-TEMPLATE" not in path]
    records.sort(key=lambda item: item.number)
    return records


def current_policy(records: Iterable[AdrRecord]) -> list[str]:
    return [item.number for item in records if item.role == "current"]
