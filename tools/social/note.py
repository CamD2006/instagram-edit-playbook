"""note.py : read JSON lines on stdin {"id": base, ...fields} and merge into $SOCIAL_DIR/notes.json (by-eye notes:
desc, tags, kind, era, michael_note, fishback_focus, marks, moments, dup_of, already_have)."""
import sys, json, os
import _paths  # noqa: F401
import config
P = os.path.join(config.SOCIAL_DIR, "notes.json")
d = json.load(open(P)) if os.path.exists(P) else {}
n = 0
for line in sys.stdin:
    line = line.strip()
    if not line: continue
    o = json.loads(line); k = o.pop("id"); d.setdefault(k, {}).update(o); n += 1
json.dump(d, open(P, "w"), indent=1)
print(n, "notes merged;", len(d), "total")
