"""Puts tools/ and tools/michael/ on sys.path so `import config` and `import faceid` work from anywhere."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
for p in (HERE, os.path.dirname(HERE)):
    if p not in sys.path:
        sys.path.insert(0, p)
