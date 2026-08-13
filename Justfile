# Dev tasks for production-agent-template.
# Install just: https://github.com/casey/just

# Install the package with dev extras.
install:
    python -m pip install -e ".[dev]"

# Run the linter.
lint:
    ruff check .

# Auto-format the code.
fmt:
    ruff format .

# Check formatting without writing.
fmt-check:
    ruff format --check .

# Run the test suite.
test:
    pytest -q

# Build source and wheel distributions.
build:
    python -m build

# Run the app locally with autoreload.
run:
    uvicorn agent_template.main:app --reload
