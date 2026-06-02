#!/usr/bin/env python3
"""Build src/data/kernel-history.json from a real Linux kernel git clone.

Source repo (blobless bare clone):
    git clone --filter=blob:none --bare https://github.com/torvalds/linux.git

What is REAL (from git):
    - monthly commit / merge counts
    - monthly active contributors (unique mailmap-resolved author emails)
    - cumulative commits / cumulative unique contributors (chronological)
    - release tags + dates

What is NOT here (kept symbolic elsewhere):
    - 1991-2005 history (predates git import on 2005-04-16) -> "roots"
    - device-reach numbers -> src/data/reach.json (external sources)

Usage:
    python3 scripts/build_kernel_data.py [path-to-linux.git]
"""
import subprocess, json, sys, os, re, collections, datetime

REPO = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser("~/kernel-clone/linux.git")
OUT = os.path.join(os.path.dirname(__file__), "..", "src", "data", "kernel-history.json")
START, END = "2005-04", "2026-05"   # git era window (filters bogus author clocks)


def month_range(s, e):
    y, mo = int(s[:4]), int(s[5:7]); ey, em = int(e[:4]), int(e[5:7])
    out = []
    while (y, mo) <= (ey, em):
        out.append(f"{y:04d}-{mo:02d}")
        mo += 1
        if mo > 12: mo = 1; y += 1
    return out


def main():
    print(f"reading {REPO} ...")
    proc = subprocess.Popen(
        ["git", "-C", REPO, "log", "--use-mailmap", "--pretty=format:%aI\t%P\t%aE"],
        stdout=subprocess.PIPE, text=True)

    monthly = collections.defaultdict(lambda: {"commits": 0, "merges": 0})
    active = collections.defaultdict(set)     # month -> set(email)
    first_seen = {}                            # email -> first month
    for line in proc.stdout:
        parts = line.rstrip("\n").split("\t")
        if len(parts) < 3:
            continue
        date, parents, email = parts[0], parts[1], parts[2]
        m = date[:7]
        if not email or m < START or m > END:
            continue
        rec = monthly[m]
        rec["commits"] += 1
        if " " in parents:           # 2+ parents => merge
            rec["merges"] += 1
        active[m].add(email)
        if email not in first_seen or m < first_seen[email]:
            first_seen[email] = m
    proc.wait()

    months = month_range(START, END)
    first_count = collections.Counter(first_seen.values())

    cumC = cumP = 0
    out_months = []
    for i, m in enumerate(months):
        cumC += monthly[m]["commits"]
        cumP += first_count.get(m, 0)
        out_months.append({
            "m": m, "i": i,
            "commits": monthly[m]["commits"],
            "merges": monthly[m]["merges"],
            "active": len(active[m]),
            "cumCommits": cumC,
            "cumContrib": cumP,
        })

    # ---- releases from tags ----
    raw = subprocess.run(
        ["git", "-C", REPO, "for-each-ref", "--sort=creatordate",
         "--format=%(refname:short)\t%(creatordate:short)", "refs/tags"],
        capture_output=True, text=True).stdout
    rel_re = re.compile(r"^v(\d+)\.(\d+)(\.\d+)?$")     # vX.Y or v2.6.Z, no -rc
    month_idx = {m: i for i, m in enumerate(months)}
    releases = []
    seen_ver = set()
    for line in raw.splitlines():
        if "\t" not in line:
            continue
        ver, d = line.split("\t", 1)
        mt = rel_re.match(ver)
        if not mt or ver in seen_ver:
            continue
        mm = d[:7]
        if mm not in month_idx:
            continue
        seen_ver.add(ver)
        major = bool(re.match(r"^v\d+\.0$", ver)) or ver.startswith("v2.6.12")
        releases.append({"version": ver, "date": d, "m": mm, "i": month_idx[mm], "major": major})
    releases.sort(key=lambda r: r["i"])

    totals = {
        "commits": cumC,
        "merges": sum(monthly[m]["merges"] for m in months),
        "contributors": cumP,
    }

    doc = {
        "meta": {
            "title": "Linux Kernel Life Tree — real git aggregation",
            "repo": "torvalds/linux (blobless bare clone)",
            "generated": datetime.date.today().isoformat(),
            "window": f"{START}..{END}",
            "real": "monthly commits/merges/active contributors, cumulative commits/contributors, release tags — all derived from real git history (mailmap-resolved).",
            "symbolic": "1991-2005 predates the git import (2005-04-16) and is rendered as symbolic 'roots'. Branch shapes and particle counts are SCALED/SAMPLED from the real monthly merge/commit numbers, not literal git DAG topology.",
            "device_reach": "See src/data/reach.json for device-reach figures (Android active devices, TOP500) which come from external published sources, not git.",
        },
        "span": {"startMonth": START, "endMonth": END, "months": len(months)},
        "totals": totals,
        "months": out_months,
        "releases": releases,
    }

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(doc, f, ensure_ascii=False, separators=(",", ":"))
    print(f"wrote {os.path.normpath(OUT)}")
    print(f"  months={len(out_months)}  commits={totals['commits']:,}  "
          f"merges={totals['merges']:,}  contributors={totals['contributors']:,}")
    print(f"  releases={len(releases)} (major: {[r['version'] for r in releases if r['major']]})")


if __name__ == "__main__":
    main()
