"""Render the Jupyter notebooks in notebooks/ into a static site in docs/."""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

import nbformat
from jinja2 import Environment, FileSystemLoader
from nbconvert import HTMLExporter
from pygments.formatters import HtmlFormatter

NOTEBOOKS_DIR = Path("notebooks")
TEMPLATES_DIR = Path("templates")
DOCS_DIR = Path("docs")

METADATA_PATTERNS = {
    "title": re.compile(r"# TITLE: (.+?)[\n\r]"),
    "cover": re.compile(r"# COVER: (.+?)[\n\r]"),
    "date": re.compile(r"# DATE: (.+?)[\n\r]"),
    "tags": re.compile(r"# TAGS: (.+?)[\n\r]"),
}


@dataclass
class Post:
    name: str
    title: str
    cover: str
    date: datetime
    tags: list[str]
    path: str
    html: str


def parse_metadata(source: str, notebook_name: str) -> dict[str, str]:
    """Extract the # TITLE/# COVER/# DATE/# TAGS header comments from a cell."""
    meta = {}
    for key, pattern in METADATA_PATTERNS.items():
        match = pattern.search(source)
        if match is None:
            raise ValueError(f"{notebook_name}: missing '# {key.upper()}:' metadata comment")
        meta[key] = match.group(1).strip()
    return meta


def read_notebooks() -> list[Post]:
    exporter = HTMLExporter(template_name="basic")

    posts = []
    for path in sorted(NOTEBOOKS_DIR.glob("*.ipynb")):
        notebook = nbformat.read(path, as_version=4)
        if not notebook.cells:
            raise ValueError(f"{path.name}: notebook has no cells")
        source = notebook.cells[0]["source"]
        if isinstance(source, list):
            source = "".join(source)
        meta = parse_metadata(source, path.name)

        body, _ = exporter.from_notebook_node(notebook)
        name = path.stem.lower().replace(" ", "-")
        posts.append(
            Post(
                name=name,
                title=meta["title"],
                cover=meta["cover"],
                date=datetime.strptime(meta["date"], "%Y-%m-%d"),
                tags=[tag.strip() for tag in meta["tags"].split(",")] if meta["tags"] else [],
                path=f"/notebooks/{name}.html",
                html=body,
            )
        )
    return sorted(posts, key=lambda post: post.date, reverse=True)


def write_pygments_css() -> None:
    """Syntax-highlighting stylesheet for the notebook code cells."""
    css = HtmlFormatter(style="friendly").get_style_defs(".highlight")
    (DOCS_DIR / "assets" / "pygments.css").write_text(css, encoding="utf-8")


def main() -> None:
    posts = read_notebooks()
    tags = sorted({tag for post in posts for tag in post.tags})

    for subdir in ("", "notebooks", "tags", "assets"):
        (DOCS_DIR / subdir).mkdir(parents=True, exist_ok=True)
    write_pygments_css()

    env = Environment(loader=FileSystemLoader(TEMPLATES_DIR))
    context = {"notebooks": posts, "tags": tags}
    index_source = (TEMPLATES_DIR / "index.html").read_text(encoding="utf-8")
    notebook_source = (TEMPLATES_DIR / "notebook.html").read_text(encoding="utf-8")

    # Index page
    (DOCS_DIR / "index.html").write_text(
        env.from_string(index_source).render(**context), encoding="utf-8"
    )

    # One page per tag
    for tag in tags:
        tagged = [post for post in posts if tag in post.tags]
        (DOCS_DIR / "tags" / f"{tag}.html").write_text(
            env.from_string(index_source).render(current_tag=tag, notebooks=tagged, tags=tags),
            encoding="utf-8",
        )

    # One page per notebook
    template = env.from_string(notebook_source)
    for post in posts:
        (DOCS_DIR / "notebooks" / f"{post.name}.html").write_text(
            template.render(notebook=post, **context), encoding="utf-8"
        )


if __name__ == "__main__":
    main()