# Stewart's Blog

https://stewartjpark.com/

A small static-site generator: the Jupyter notebooks in `notebooks/` are
converted to HTML (nbconvert + Jinja2) and rendered into `docs/` for GitHub Pages.

## Development

Requires [uv](https://docs.astral.sh/uv/) and Python ≥ 3.12 (managed by mise).

```sh
uv sync          # create .venv and install dependencies (uv.lock pins versions)
make gen         # regenerate the site into docs/
make run         # serve docs/ at http://localhost:8080
make dev         # tmux: watch-and-regenerate + server + jupyter notebook
make deploy      # regenerate and push docs/ (GitHub Pages)
```

Each notebook carries its metadata as header comments in the first cell:

```python
# TITLE: Post title
# COVER: https://example.com/cover.jpg
# DATE: 2020-06-14
# TAGS: algorithms,tag two
```