"""Puts tools/, tools/social/ and tools/michael/ on sys.path so `import config`, `vhash` and `faceid` work."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.dirname(HERE)
for p in (HERE, TOOLS, os.path.join(TOOLS, "michael")):
    if p not in sys.path:
        sys.path.insert(0, p)
