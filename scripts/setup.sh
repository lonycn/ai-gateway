#!/bin/bash
# Setup script for AI Gateway project

set -e

echo "🚀 Setting up AI Gateway project..."

# Check Python version
echo "Checking Python version..."
python_version=$(python --version 2>&1 | awk '{print $2}')
required_version="3.10"

if ! python -c "import sys; exit(0 if sys.version_info >= (3, 10) else 1)"; then
    echo "❌ Error: Python 3.10+ is required. Current version: $python_version"
    exit 1
fi
echo "✅ Python version: $python_version"

# Check if Poetry is installed
if ! command -v poetry &> /dev/null; then
    echo "Poetry not found. Installing Poetry..."
    curl -sSL https://install.python-poetry.org | python3 -
    export PATH="$HOME/.local/bin:$PATH"
else
    echo "✅ Poetry is already installed"
fi

# Install dependencies
echo "Installing project dependencies..."
poetry install

# Create .env file if not exists
if [ ! -f .env ]; then
    echo "Creating .env file from template..."
    cp .env.example .env
    echo "⚠️  Please edit .env file and add your API keys"
else
    echo "✅ .env file already exists"
fi

# Create necessary directories
echo "Creating necessary directories..."
mkdir -p logs
mkdir -p tests/fixtures

# Run tests to verify setup
echo "Running tests to verify setup..."
poetry run pytest tests/test_main.py -v

echo ""
echo "✅ Setup completed successfully!"
echo ""
echo "Next steps:"
echo "  1. Edit .env file and add your API keys"
echo "  2. Run 'make dev' or 'poetry run uvicorn app.main:app --reload' to start the server"
echo "  3. Visit http://localhost:8808/docs to see the API documentation"
echo ""
