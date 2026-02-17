#!/bin/bash
echo "Resetting ShopVuln database..."
rm -f instance/shop.db
source venv/bin/activate
python3 seed.py
echo "Done! App is ready for a fresh CTF session."