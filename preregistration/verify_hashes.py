"""Recompute the SHA-256 hash of every JSON block in preregistration.md and compare it with the recorded hash.
Usage: python verify_hashes.py preregistration.md"""
import hashlib, re, sys
text = open(sys.argv[1] if len(sys.argv) > 1 else "preregistration.md", encoding="utf-8").read()
for part in re.split(r"(?m)^# ", text)[1:]:
    title = part.split("\n")[0].strip()
    recorded = re.search(r"SHA-256 of the JSON block: ([0-9a-f]{64})", part).group(1)
    block = re.search(r"```(?:json)?\n(.*?)\n```", part, flags=re.S).group(1)
    ok = hashlib.sha256(block.encode("utf-8")).hexdigest() == recorded
    print(f"{title:30s} {'OK' if ok else 'MISMATCH'}")
