"""Backwards-compatible entry point for layout checks.

Run with: uv run python checks/check_redesign.py
The Group page has a compact chat and a separate AI recommendations panel. This script reuses the latest HTML/source regression checks.
"""
from check_chat_layout import main

if __name__ == '__main__':
    main()
