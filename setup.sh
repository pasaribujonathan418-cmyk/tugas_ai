#!/bin/bash

# StuntGuard AI - Installation and Setup Script

echo "=========================================="
echo "StuntGuard AI - Setup Script"
echo "=========================================="
echo ""

PROJECT_DIR="C:\Users\LENOVO\documents\tugas_ai"

echo "[1/4] Checking Python installation..."
python --version
if [ $? -ne 0 ]; then
    echo "ERROR: Python not found. Please install Python 3.11+"
    exit 1
fi
echo "✓ Python found"
echo ""

echo "[2/4] Installing dependencies..."
cd "$PROJECT_DIR"
pip install -r requirements.txt
if [ $? -ne 0 ]; then
    echo "ERROR: Failed to install dependencies"
    exit 1
fi
echo "✓ Dependencies installed"
echo ""

echo "[3/4] Training the model..."
python model.py
if [ $? -ne 0 ]; then
    echo "ERROR: Model training failed"
    exit 1
fi
echo "✓ Model trained and saved"
echo ""

echo "[4/4] Setup complete!"
echo ""
echo "=========================================="
echo "Next steps:"
echo "=========================================="
echo ""
echo "1. Start the server:"
echo "   cd $PROJECT_DIR"
echo "   uvicorn main:app --reload"
echo ""
echo "2. Open in browser:"
echo "   http://localhost:8000/static/index.html"
echo ""
echo "3. Test with sample data:"
echo "   - Click upload zone"
echo "   - Select sample_input.csv"
echo "   - Click 'Process Data'"
echo ""
echo "=========================================="
