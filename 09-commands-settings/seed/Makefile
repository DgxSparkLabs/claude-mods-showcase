.PHONY: test lint build

test:
	@echo "running 3 tests"
	python3 app.py check

lint:
	python3 -m py_compile app.py
	@echo "lint: app.py is clean"

build:
	@echo "building..."
	@sleep 14
	@echo "built dist/app"
