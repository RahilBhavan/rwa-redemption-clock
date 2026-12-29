"""Build a complete immutable release, then atomically update the selected directory."""

import csv, hashlib, io, json, os, re, shutil, subprocess, sys, tarfile, tempfile, zipfile
from pathlib import Path
from decimal import Decimal as D
from scripts import research as r, route_audit as a, controls
from scripts.kill_test import require

ROOT = a.ROOT


def table(name, cols, rows):
    title = "".join(f'<th scope="col">{v}</th>' for v in cols)
    body = "".join(
        '<tr><th scope="row">' + str(k) + "</th>" + "".join(f"<td>{x}</td>" for x in values) + "</tr>"
        for k, *values in rows
    )
    return f"<table><caption>{name}</caption><thead><tr>{title}</tr></thead><tbody>{body}</tbody></table>"


def timing(name, groups):
    return table(
        name,
        ["Group", "Matched", "Median", "Late value"],
        [
            (
                k,
                f"{g['matched']}/{g['n']}",
                f"{g['median'] / 60:.1f}" if g["matched"] else "—",
                f"{g['weight']:.1f}%" if g["matched"] else "—",
            )
            for k, g in groups.items()
        ],
    )


def content(summary, events, revision):
    m = summary["timing"]["Later"]
    i = summary["issuer"]
    control = summary["placebo"]
    cash = lambda v: f"${D(v) / 10**6:.2f}M"
    stock = summary["inventory"]
    balances = [v["usdc_raw"] / 1e6 for v in stock.values()]
    stocktext = f"On {len(balances)} UTC days with a strict USTB manager payment, the manager held between {min(balances):,.2f} and {max(balances):,.2f} USDC at the end of each day’s first observed payment block."
    return dict(
        inventory=stocktext,
        mondays=timing("Monday checkpoints · UTC", {key[5:]: v for key, v in summary["mondays"].items()}),
        examples=table(
            "Two separate receipt checks",
            ["Token", "Block", "USDC"],
            [(k, f"{v['block']:,}", v["usdc"]) for k, v in summary["comparators"].items()],
        ),
        spot=timing("Instant manager balance at regular burn block", summary["spot"]),
        n=m["n"],
        matched=m["matched"],
        late=m["late"],
        share=f"{100 * m['late'] / m['matched']:.2f}",
        weight=m["weight"],
        money=cash(m["value"]),
        total=cash(m["total"]),
        missing=f"${D(m['missing_value']):,.2f}",
        max=m["longest"] / 60,
        median=m["median"] / 60,
        revision=revision,
        rows=len(events),
        end=r.stamp(summary["coverage"][-1]["last"]["timestamp"]),
        calendar=table(
            "Strict manager matches / burns by UTC period",
            ["Period", "USTB", "OUSG"],
            [
                (
                    period["label"],
                    *[
                        (
                            (
                                str(period["counts"][fund]["strict"])
                                + "/"
                                + str(period["counts"][fund]["burns"])
                            )
                            if period["counts"][fund]["burns"]
                            else "No burns"
                        )
                        if period["counts"] is not None
                        else "Pending"
                        for fund in ("USTB", "OUSG")
                    ],
                )
                for period in summary["periods"]
            ],
        ),
        periods=timing("Value after five minutes · matched cases", summary["timing"]),
        sizes=timing("Later sample by estimated gross value", summary["size"]),
        issuers=table(
            "Burns by evidence level",
            ["Evidence", "USTB", "OUSG"],
            [(k, i["USTB"].get(k, 0), i["OUSG"].get(k, 0)) for k in sorted(set(i["USTB"]) | set(i["OUSG"]))],
        ),
        controls=f"Moving each search 50,400 blocks earlier preserved the exact amounts. {control['any_hit']} of {control['windows']} windows had an amount hit and {control['fixed']} had a unique hit on the original route. Reapplying the recurring-pair rule yielded {control['rediscovered']} matches across {control['activity']:,} transfers. This small comparison cannot establish an error rate.",
        full=summary["full"]["groups"]["same_tx"]["pct"],
        excl=summary["excluding_large"]["groups"]["same_tx"]["pct"],
    )


def render(name, values):
    return re.sub(r"@(\w+)@", lambda m: str(values[m[1]]), (ROOT / "web" / name).read_text())


ARCHIVED = ("README.md", "ROADMAP.md", "LICENSE", "requirements-figure.txt", "package.json", "package-lock.json",
            "scripts", "tests", "evidence", "assets", "docs", "web")
WITHHELD = {"docs/QUALITY.md"}  # process notes on earlier commits, not evidence


def archive_files():
    """(name, bytes) from HEAD, so staged, edited and untracked files cannot reach the public ZIP."""
    tar = subprocess.check_output(["git", "archive", "--format=tar", "HEAD", "--", *ARCHIVED], cwd=ROOT)
    with tarfile.open(fileobj=io.BytesIO(tar)) as t:
        return [(m.name, t.extractfile(m).read()) for m in t if m.isfile() and m.name not in WITHHELD]


def build(folder):
    site = folder / "site"
    site.mkdir()
    events, summary = r.analyze()
    summary["placebo"] = controls.stats(a.s.read_pin(), json.loads((r.E / "controls.json").read_text()))
    from scripts import liquidity

    stock = json.loads((r.E / "inventory.json").read_text())
    anchors = liquidity.anchors()
    liquidity.validate(stock, anchors, "inventory")
    summary["inventory"] = stock
    balances = json.loads((r.E / "standalone-stock.json").read_text())
    expected = liquidity.standalone()
    liquidity.validate(balances, expected, "standalone balance")
    later = [row for row in events if row["period"] != "Original" and row["usd"]]
    for row in later:
        row["manager_balance"] = str(D(balances[str(row["block"])]["usdc_raw"]).scaleb(-6))
    summary["spot"] = {
        label: r.metric([row for row in later if (D(row["manager_balance"]) >= D(row["usd"])) == covers])
        for label, covers in [("Below gross", False), ("At least gross", True)]
    }
    with (site / "inventory.csv").open("w") as f:
        print("day_utc,block,block_hash,usdc", file=f)
        for day, v in stock.items():
            print(day, v["number"], v["hash"], D(v["usdc_raw"]).scaleb(-6), sep=",", file=f)
    summary["thresholds"] = {
        str(n): r.metric([x for x in events if x["usd"] and x["period"] != "Original"], n * 60)
        for n in range(61)
    }
    revision = hashlib.sha256(a.s.canonical([events, summary])).hexdigest()[:12]
    summary["revision"] = revision
    vals = content(summary, events, revision)
    (site / "audit.json").write_text(json.dumps(summary, indent=2))
    # The browser inherits repeated transaction IDs and timestamps from the parent row.
    compact = [
        {
            **row,
            "legs": [
                {k: v for k, v in z.items() if k not in ("tx", "utc") or v != row[k]} for z in row["legs"]
            ],
        }
        for row in events
    ]
    (site / "ledger.js").write_text("const ledger=" + json.dumps(compact, separators=(",", ":")) + ";")
    with (site / "ledger.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(dict.fromkeys(key for row in events for key in row)))
        writer.writeheader()
        for row in events:
            writer.writerow({**row, "legs": json.dumps(row["legs"])})
    shutil.copytree(ROOT / "web/fonts", site / "fonts")
    for f in ["style.css", "app.js", "clock.svg"]:
        shutil.copy(ROOT / "web" / f, site / f)
    original, _ = a.audit()
    with (site / "census.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=original[0], lineterminator="\n")
        w.writeheader()
        w.writerows(original)
    require((site / "census.csv").read_bytes() == (r.E / "census.csv").read_bytes(), "census drift")
    (site / "index.html").write_text(render("index.html", vals))
    (folder / "memo.html").write_text(render("memo.html", vals))
    pdf = site / "ustb-memo.pdf"
    subprocess.run(["node", ROOT / "web/pdf.cjs", folder / "memo.html", pdf], check=True)
    info = subprocess.check_output(["pdfinfo", pdf], text=True)
    require(
        re.search(r"Pages:\s+1\b", info) and "(A4)" in info and re.search(r"Tagged:\s+yes", info),
        "expected tagged A4 page",
    )
    with zipfile.ZipFile(site / "evidence.zip", "w", zipfile.ZIP_DEFLATED) as z:
        for name, data in archive_files():
            z.writestr(name, data)
    with (site / "SHA256SUMS").open("w") as f:
        for p in sorted(site.rglob("*")):
            if p.is_file() and p.name != "SHA256SUMS":
                print(hashlib.sha256(p.read_bytes()).hexdigest(), p.relative_to(site), sep="  ", file=f)
    subprocess.run([sys.executable, ROOT / "web/verify.py", site], check=True)
    if "--browser" in sys.argv:
        (folder / "review").mkdir()
        subprocess.run([sys.executable, ROOT / "web/qa.py"], cwd=folder, check=True)
    return revision


def publish(out, generate=build):
    out.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory(dir=out) as tmp:
        stage = Path(tmp)
        name = generate(stage)
        release = out / (name + "-" + stage.name)
        stage.rename(release)
        link = out / ("." + release.name)
        link.symlink_to(release.name, target_is_directory=True)
        os.replace(link, out / "current")
        print(release)


if __name__ == "__main__":
    publish(Path(sys.argv[1]).resolve())
