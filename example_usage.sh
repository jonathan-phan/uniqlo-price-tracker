#!/bin/bash
# Example usage of Uniqlo Price Tracker

echo "=== Uniqlo Price Tracker - Example Usage ==="
echo ""

# Example 1: Add products to track
echo "1. Adding products to track..."
python main.py add "https://www.uniqlo.com/us/en/products/E461174-000"
python main.py add "https://www.uniqlo.com/us/en/products/E462068-000"
echo ""

# Example 2: List all tracked products
echo "2. Listing all tracked products..."
python main.py list
echo ""

# Example 3: Check current prices
echo "3. Checking current prices..."
python main.py check
echo ""

# Example 4: View price history for product ID 1
echo "4. Viewing price history for product ID 1..."
python main.py history 1
echo ""

# Example 5: Start monitoring (commented out - runs indefinitely)
# echo "5. Starting continuous monitoring (every 6 hours)..."
# python main.py monitor --interval 6

echo "=== Done! ==="
echo ""
echo "To start continuous monitoring, run:"
echo "  python main.py monitor --interval 6"
