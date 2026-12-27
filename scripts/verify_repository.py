"""Check local Markdown links, original archive hashes and preview file."""
from pathlib import Path
import hashlib
import json
import re

ROOT = Path(__file__).resolve().parents[1]


def main():
    manifest=json.loads((ROOT/"legacy/original-files.json").read_text())
    for entry in manifest:
        data=(ROOT/entry["path"]).read_bytes()
        assert hashlib.sha1(f"blob {len(data)}\0".encode()+data).hexdigest()==entry["sha"]
    for path in [ROOT/"README.md", *ROOT.glob("docs/*.md"),ROOT/"legacy/README.md"]:
        for link in re.findall(r"\]\(([^)]+)\)",path.read_text()):
            if link.startswith(("http://","https://","#","mailto:")):
                continue
            assert (path.parent/link.split("#")[0]).exists(),(path,link)
    assert (ROOT/"assets/tail-regions.png").read_bytes().startswith(b"\x89PNG\r\n\x1a\n")
    print(f"Verified {len(manifest)} original notebooks, Markdown links and tail diagram.")


if __name__=="__main__":
    main()
