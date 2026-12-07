"""Elige el lexer de Pygments para resaltar cada bloque (lógica pura).

Decide por categoría, sección y contenido: Dockerfile, PowerShell/batch, Python, Groovy, HCL, SQL,
JavaScript (mongosh), Nginx/Apache, YAML y, desde la v1.3.0, Java (código fuente), XML (pom.xml) y
Kotlin (build.gradle.kts) en el entorno Java. Lo demás se resalta como bash.

Refactor: Nicolás Cano Leal
Fecha: 2026-12-07
"""

from __future__ import annotations

import re

_CLI_PY = re.compile(
    r"^\s*(\$ )?(python3?|py|pip3?|uv|uvx|pipx|django-admin|\./manage\.py|manage\.py|uvicorn|gunicorn|fastapi|"
    r"pytest|alembic|ruff|mypy|black|coverage|poetry|celery)\b",
    re.MULTILINE,
)


def guess_language(category: str, section: str, code: str) -> str:
    c = code.lstrip()
    if c.startswith(("FROM ", "# syntax=")) or "\nFROM " in code:
        return "docker"
    if category == "windows":
        return "powershell" if section.lower() == "powershell" else "batch"
    if category == "python":
        return "bash" if _CLI_PY.match(code) else "python"
    if category == "jenkins":
        return (
            "groovy"
            if re.search(r"^\s*(pipeline|node|stage|def |@Library|steps|post|Jenkins\.)", code, re.M)
            else "bash"
        )
    if category == "terraform":
        return (
            "bash"
            if re.match(r"^\s*(\$ )?(terraform|tofu|tflint|checkov|trivy|infracost|terraform-docs|export|TF_)", code)
            else "terraform"
        )
    if category in {"mysql", "postgres"}:
        return "sql" if _SQL.match(code) else "bash"
    if category == "mongodb":
        return "javascript" if re.match(r"^\s*(db\.|rs\.|sh\.|use |show |const |let )", code) else "bash"
    if category == "web":
        if re.match(r"^\s*(server|location|upstream|http|map|limit_req_zone)\b.*\{?", code) and "{" in code:
            return "nginx"
        if re.match(r"^\s*<(VirtualHost|Directory|IfModule|Location)", code):
            return "apacheconf"
        return "bash"
    if category == "java":
        if re.match(r"^\s*<", code):
            return "xml"
        if re.match(r"^\s*(plugins\s*\{|dependencies\s*\{|tasks\.|java\s*\{)", code):
            return "kotlin"
        if _JAVA.match(code):
            return "java"
        return "bash"
    if category == "claude" and re.match(r"^\s*(import |from |client\s*=|try:|with client)", code):
        return "python"
    if category in {"kubernetes", "ansible", "docker", "vps"} and re.match(
        r"^\s*(---|apiVersion:|- name:|- hosts:|services:|[a-z_]+:\s*$)", code
    ):
        return "yaml"
    return "bash"


_SQL = re.compile(
    r"^\s*(SELECT|INSERT|UPDATE|DELETE|CREATE|ALTER|DROP|GRANT|REVOKE|SHOW|EXPLAIN|WITH|SET|BEGIN|VACUUM|ANALYZE|"
    r"COPY|TRUNCATE|CALL|DESCRIBE|USE|FLUSH|CHANGE|START|STOP|RESET|LOAD|PURGE|KILL|REINDEX|CLUSTER|COMMENT)\b",
    re.IGNORECASE,
)


_JAVA = re.compile(
    r"^\s*(package |import (static )?[a-z]|(public |private |protected )?(final |abstract |sealed )?"
    r"(class|record|interface|enum) |@(Test|Override|SpringBootApplication)\b|System\.out\.)",
)
