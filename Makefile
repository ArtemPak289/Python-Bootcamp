PYTHON ?= python3
PYTEST ?= pytest

PROJECTS := \
	Project01-Tic-Tac-Toe-Web \
	Project02-Tic-Tac-Toe-Multiplayer \
	Project03-Tic-Tac-Toe-JWT \
	Project04-Simple-Navigator \
	Project05-Pangolin-Weather-DWH

.PHONY: test clean

test:
	@for dir in $(PROJECTS); do \
		echo "=== Testing $$dir ==="; \
		(cd $$dir && $(PYTEST) -q) || exit 1; \
	done
	@echo "=== All 5 project test suites passed! ==="

clean:
	@find . -type d \( -name "__pycache__" -o -name ".pytest_cache" -o -name "build" \) -exec rm -rf {} +
	@find . -type f \( -name "*.pyc" -o -name ".DS_Store" \) -delete
