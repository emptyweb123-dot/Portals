"""Run after menu edits or page generation to invalidate cached navigation."""
from pathlib import Path
import hashlib
import re

root = Path(__file__).resolve().parents[1]
version = hashlib.sha256((root / 'menu.js').read_bytes()).hexdigest()[:12].encode()
for page in root.rglob('*.html'):
    source = page.read_bytes()
    updated = re.sub(rb'(<script src="/menu\.js)(?:\?v=[a-zA-Z0-9]+)?(")', rb'\g<1>?v=' + version + rb'\2', source)
    if source != updated:
        page.write_bytes(updated)
