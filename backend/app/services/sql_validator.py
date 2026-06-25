import re

import sqlparse
from sqlparse.sql import Identifier, IdentifierList
from sqlparse.tokens import Keyword, DML


FORBIDDEN_KEYWORDS = {
    "insert",
    "update",
    "delete",
    "drop",
    "alter",
    "truncate",
    "create",
    "grant",
    "revoke",
    "copy",
    "execute",
    "call",
}


def validate_readonly_sql(sql: str) -> str:
    cleaned = sql.strip().rstrip(";")
    if not cleaned:
        raise ValueError("SQL query cannot be empty")

    parsed = sqlparse.parse(cleaned)
    if len(parsed) != 1:
        raise ValueError("Only a single SQL statement is allowed")

    statement = parsed[0]
    stmt_type = statement.get_type()
    if stmt_type != "SELECT" and not cleaned.lower().startswith("with"):
        raise ValueError("Only SELECT queries are allowed")

    lowered = cleaned.lower()
    for keyword in FORBIDDEN_KEYWORDS:
        if re.search(rf"\b{keyword}\b", lowered):
            raise ValueError(f"Forbidden keyword in query: {keyword.upper()}")

    if ";" in cleaned:
        raise ValueError("Multiple statements are not allowed")

    return cleaned


def extract_table_references(sql: str) -> set[str]:
    parsed = sqlparse.parse(sql)[0]
    tables: set[str] = set()
    from_seen = False

    for token in parsed.tokens:
        if token.ttype is Keyword and token.value.upper() == "FROM":
            from_seen = True
            continue
        if from_seen:
            if isinstance(token, IdentifierList):
                for identifier in token.get_identifiers():
                    tables.add(_normalize_ref(identifier.get_real_name()))
            elif isinstance(token, Identifier):
                tables.add(_normalize_ref(token.get_real_name()))
            elif token.ttype is Keyword:
                break
    return {t for t in tables if t}


def _normalize_ref(name: str | None) -> str:
    if not name:
        return ""
    return name.replace('"', "").lower()


def ensure_tables_allowed(table_refs: set[str], allowed_tables: set[str]) -> None:
    for ref in table_refs:
        if not ref:
            continue
        matched = any(
            ref == allowed.lower() or ref == allowed.split(".")[-1].lower()
            for allowed in allowed_tables
        )
        if not matched:
            raise ValueError(f"Table not permitted: {ref}")
