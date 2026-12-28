"""Release checks against the exact generated directory. Does not publish."""

from pathlib import Path
import json, csv, hashlib, zipfile, subprocess, sys, re
from html.parser import HTMLParser


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()
        self.refs = []

    def handle_starttag(self, tag, attrs):
        props = dict(attrs)
        if "id" in props:
            assert props["id"] not in self.ids
            self.ids.add(props["id"])
        for k in ["href", "src"]:
            if k in props:
                self.refs.append(props[k])


def check(root):
    if not __debug__:
        raise RuntimeError("checks require normal Python mode")
    files = set()
    for line in (root / "SHA256SUMS").read_text().splitlines():
        digest, name = line.split()
        assert (root / name).is_relative_to(root) and ".." not in Path(name).parts
        assert hashlib.sha256((root / name).read_bytes()).hexdigest() == digest
        files.add(name)
    assert files == {
        str(p.relative_to(root)) for p in root.rglob("*") if p.is_file() and p.name != "SHA256SUMS"
    }
    html = (root / "index.html").read_text()
    ledger = json.loads((root / "ledger.js").read_text().removeprefix("const ledger=").removesuffix(";"))
    with (root / "ledger.csv").open() as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == len(ledger) == len({(x["tx"], x["index"]) for x in ledger})
    for x, y in zip(rows, ledger):
        assert json.loads(x["legs"]) == [dict({"tx": y["tx"], "utc": y["utc"]}, **z) for z in y["legs"]]
        assert all(x[k] == ("" if v is None else str(v)) for k, v in y.items() if k != "legs")
    links = Links()
    links.feed(html)
    for link in links.refs:
        if link.startswith("https:"):
            assert (
                link
                == "https://github.com/RahilBhavan/rwa-redemption-clock/tree/c7c5232ad501cd764237f9fd888c5b81aa76d62b"
            )
            continue
        if link.startswith("#case-"):
            assert any(str(x["block"]) == link[6:] for x in ledger)
        elif link.startswith("#"):
            assert link[1:] in links.ids
        else:
            assert link in files
    (pdf,) = root.glob("*.pdf")
    info = subprocess.check_output(["pdfinfo", pdf], text=True)
    text = subprocess.check_output(["pdftotext", pdf, "-"], text=True)
    print(info)
    assert re.search(r"Pages:\s+1\b", info) and "(A4)" in info and re.search(r"Tagged:\s+yes", info)
    summary = json.loads((root / "audit.json").read_text())
    m = summary["timing"]["Later"]
    for marker in [summary["revision"], str(m["weight"]) + "%", str(m["longest"] / 60), "legal settlement"]:
        assert marker in html and marker in " ".join(text.split()), marker
    assert not re.search(r"@[a-z]+@", html + text)
    with zipfile.ZipFile(root / "evidence.zip") as z:
        assert z.testzip() is None
        for name in z.namelist():
            assert not Path(name).is_absolute() and ".." not in Path(name).parts
            assert not name.endswith((".env", ".sqlite3", ".pyc"))
        for line in z.read("evidence/audit.sha256").decode().splitlines():
            expected, name = line.split()
            assert hashlib.sha256(z.read(name)).hexdigest() == expected
    print("Verified files, local links, ledger, PDF and archive", summary["revision"])


if __name__ == "__main__":
    check(Path(sys.argv[1]).resolve())
