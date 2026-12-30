.PHONY: install docs publish

install: ## Install the visuals command into ~/.local/bin
	./install.sh

docs: ## Build the Docusaurus docs into website/build
	cd website && npm run build

publish: ## Build docs and publish them to the Gitea Pages branch
	./scripts/publish-pages
