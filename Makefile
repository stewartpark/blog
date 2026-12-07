all: gen run

gen:
	uv run python -m generator

run:
	uv run python -m http.server --directory docs/ 8080

dev:
	TMUX= tmux \
		  new-session 'while true; do make gen; sleep 1; done' \; \
		  split-window 'uv run python -m http.server --directory docs/ 8080' \; \
		  split-window 'uv run jupyter notebook'

deploy:
	rm -rf docs/*.html docs/{assets,notebooks,tags}
	uv run python -m generator
	git add -f docs/
	git commit -a -m "deploy" || echo "nothing new to commit"
	git push