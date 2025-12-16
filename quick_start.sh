#!/bin/bash
# Quick Start Script for Energy Trading Platform

echo "🚀 STARTING ENERGY TRADING PLATFORM..."
echo "======================================"

# Navigate to project directory
cd "/Users/kishan/Kishan Data/energy-trading-platform"

# Setup Ganache connection
echo "🔧 Setting up Ganache..."
python setup_ganache.py

echo ""
echo "🌐 Starting Django server..."
echo "💡 Visit: http://127.0.0.1:8000"
echo "🔗 Blockchain Explorer: http://127.0.0.1:8000/blockchain-explorer/"
echo ""
echo "📋 Don't forget to link Truffle project in Ganache GUI!"
echo ""

# Start Django server
source venv/bin/activate && python manage.py runserver




