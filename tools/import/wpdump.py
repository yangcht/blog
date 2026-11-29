"""Read rows from a MySQL/MariaDB dump without a database server."""
from __future__ import annotations

import re
from typing import Iterator

_ESCAPES = {"0": "\x00", "b": "\b", "n": "\n", "r": "\r", "t": "\t", "Z": "\x1a"}
_TOKEN = re.compile(
    r"""\s*(?:
        '(?P<str>(?:[^'\\]|\\.)*)'      # quoted string
      | (?P<null>NULL)
      | (?P<num>-?[0-9][0-9.eE+-]*)
      | (?P<hex>0x[0-9A-Fa-f]*)
      | (?P<punct>[(),;])
    )""",
    re.S | re.X,
)
_ESCAPE_RE = re.compile(r"\\(.)", re.S)


def _unescape(s: str) -> str:
    return _ESCAPE_RE.sub(lambda m: _ESCAPES.get(m.group(1), m.group(1)), s)


def columns(sql: str, table: str) -> list[str]:
    m = re.search(rf"CREATE TABLE `{re.escape(table)}`\s*\(", sql)
    if not m:
        raise KeyError(table)
    depth, i, start, parts = 1, m.end(), m.end(), []
    while depth:
        c = sql[i]
        if c == "(":
            depth += 1
        elif c == ")":
            depth -= 1
            if depth == 0:
                parts.append(sql[start:i])
        elif c == "," and depth == 1:
            parts.append(sql[start:i])
            start = i + 1
        i += 1
    return [p.strip().split("`")[1] for p in parts if p.strip().startswith("`")]


def rows(sql: str, table: str) -> Iterator[dict[str, str | None]]:
    default_cols = None
    head = re.compile(rf"INSERT INTO `{re.escape(table)}`\s*(\([^)]*\))?\s*VALUES\s*")
    for m in head.finditer(sql):
        if m.group(1):
            cols = re.findall(r"`([^`]+)`", m.group(1))
        else:
            default_cols = default_cols or columns(sql, table)
            cols = default_cols
        pos, row = m.end(), None
        while True:
            t = _TOKEN.match(sql, pos)
            if not t:
                raise ValueError(f"unparseable dump near offset {pos}: {sql[pos:pos + 60]!r}")
            pos = t.end()
            if t.group("punct") == "(":
                row = []
            elif t.group("punct") == ")":
                yield dict(zip(cols, row))
                row = None
            elif t.group("punct") == ";":
                break
            elif t.group("punct") == ",":
                continue
            elif t.group("null"):
                row.append(None)
            elif t.group("str") is not None:
                row.append(_unescape(t.group("str")))
            else:
                row.append(t.group("num") or t.group("hex"))
