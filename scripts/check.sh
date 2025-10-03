#!/bin/bash
# Code quality check script

set -e

echo "🔍 Running code quality checks..."

# Format check
echo "Checking code formatting..."
poetry run black --check app/ tests/ || {
    echo "❌ Code formatting check failed. Run 'make format' to fix."
    exit 1
}
echo "✅ Code formatting check passed"

# Import sorting check
echo "Checking import ordering..."
poetry run isort --check app/ tests/ || {
    echo "❌ Import sorting check failed. Run 'make format' to fix."
    exit 1
}
echo "✅ Import sorting check passed"

# Linting
echo "Running linter..."
poetry run ruff check app/ tests/ || {
    echo "❌ Linting failed. Fix the issues or run with --fix"
    exit 1
}
echo "✅ Linting passed"

# Type checking
echo "Running type checker..."
poetry run mypy app/ || {
    echo "⚠️  Type checking found issues (non-blocking)"
}

# Run tests
echo "Running tests..."
poetry run pytest tests/ -v --tb=short || {
    echo "❌ Tests failed"
    exit 1
}
echo "✅ All tests passed"

echo ""
echo "✅ All quality checks passed!"
