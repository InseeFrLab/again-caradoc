.PHONY: install lint-and-format check-lint-and-format typecheck

# Install every workspace member and the git hook.
install:
	uv sync --all-packages
	uv run pre-commit install

# Rewrite files: apply the lint fixes, then format.
lint-and-format:
	uv run ruff check --fix
	uv run ruff format

# Report lint and formatting problems. Changes nothing.
check-lint-and-format:
	uv run ruff check
	uv run ruff format --check

# Report type errors. Changes nothing.
typecheck:
	uv run --all-packages ty check
