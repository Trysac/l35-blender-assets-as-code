# Trysac Low-Poly Sampler — every target delegates to tools/task.mjs (Node, no dependencies) so that the same
# commands work on machines without GNU make: `node tools/task.mjs <target>`.
.DEFAULT_GOAL := help
TASK := node tools/task.mjs
.PHONY: help setup doctor lint test build validate godot release ci e2e eval report deploy clean

help: ## List targets
	@grep -hE '^[a-zA-Z_-]+:.*?## ' $(MAKEFILE_LIST) | awk 'BEGIN{FS=":.*?## "}{printf "  %-10s %s\n", $$1, $$2}'

setup: ## Blender + Godot in .tools/, Python venv, site deps, pre-push hook
	$(TASK) setup
doctor: ## Explain what is missing
	$(TASK) doctor
lint: ## ruff + TypeScript checks
	$(TASK) lint
test: ## pytest (tk_assets, 192 variants, hashes) + vitest
	$(TASK) test
build: ## Blender: build-all (LODs, glb, fbx, previews, manifest) + sample scenes
	$(TASK) build
validate: ## glb structure, UVs, manifest, Khronos gltf-validator
	$(TASK) validate
godot: ## Import the Godot package in a real Godot 4 (headless)
	$(TASK) godot
release: ## Build, validate and write the zips per engine
	$(TASK) release
ci: ## Full local gate, appends devlog/ci.jsonl
	$(TASK) ci
e2e: ## Gallery build + Playwright (axe) + Lighthouse
	$(TASK) e2e
eval: ## Determinism: two clean builds, identical hashes and glb bytes -> evidence/
	$(TASK) eval
report: ## Regenerate docs/development-report.md
	$(TASK) report
deploy: ## Gallery to Cloudflare Pages (needs CLOUDFLARE_* and PORTFOLIO_DOMAIN)
	$(TASK) deploy
clean: ## Remove build outputs
	$(TASK) clean
