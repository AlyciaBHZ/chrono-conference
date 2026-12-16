"""Refresh data/nodes.json from the public Lean4Human catalog (run from the film directory).

The film draws one crystal per published problem. The committed snapshot keeps a render
reproducible; run this only to re-sample the catalog, then re-render and update the README's date.
"""
import collections
import datetime
import json
import urllib.request

API = "https://lean4human.org/api/v1/problems?status=all"
STATUS = {"unproved": 0, "proved": 1, "disproved": 2}
FAMOUS = ["StrongGoldbachConjecture", "TwinPrimeConjecture", "HadamardConjecture", "EveryPerfectNumberIsEven",
          "InfinitelyManyPrimesOneMoreThanASquare", "BunyakovskyConjecture", "LemoineConjecture",
          "OppermannConjecture", "GaussCircleProblem", "DistinctOddCoveringSystem"]
FIELDS = ["status (0 open, 1 proved, 2 disproved)", "subject index", "source year (0 unknown)",
          "famous index (-1 none)", "title (empty unless dated or famous)"]


def fetch():
    """Every published problem, newest first, following the API's cursor (pages of 50)."""
    records, cursor = [], ""
    for _ in range(1000):
        url = API + "&limit=50" + (f"&before={cursor}" if cursor else "")
        with urllib.request.urlopen(url, timeout=60) as r:
            page = json.load(r)
        for p in page["problems"]:
            origin = (p.get("literature") or {}).get("origin") or {}
            records.append({"id": p["problemId"], "t": p["title"], "s": p["subjects"], "st": p["status"],
                            "y": origin.get("sourceYear")})
        cursor = page.get("nextBefore") or ""
        if not cursor:
            return records
    raise SystemExit("nodes: the catalog did not end after 1000 pages")


def convert(records):
    """The 14 most common first subjects, and one compact row per problem (see FIELDS)."""
    first = lambda p: p["s"][0] if p["s"] else "Other"
    subjects = [s for s, _ in collections.Counter(first(p) for p in records).most_common(14)]
    nodes = []
    for p in records:
        s = first(p)
        f = next((i for i, k in enumerate(FAMOUS) if p["id"].endswith("-" + k)), -1)
        nodes.append([STATUS[p["st"]], subjects.index(s) if s in subjects else len(subjects), p["y"] or 0, f,
                      p["t"] if (f >= 0 or p["y"]) else ""])
    return subjects, nodes


def main():
    subjects, nodes = convert(fetch())
    head = {"source": API, "sampled": datetime.date.today().isoformat(), "fields": FIELDS, "subjects": subjects}
    with open("data/nodes.json", "w", encoding="utf-8") as f:
        f.write("{\n" + "".join(f" {json.dumps(k)}: {json.dumps(v, ensure_ascii=False)},\n" for k, v in head.items()))
        f.write(' "nodes": [\n' + ",\n".join("  " + json.dumps(n, ensure_ascii=False, separators=(",", ":"))
                                              for n in nodes) + "\n ]\n}\n")
    print("nodes:", len(nodes), "problems,", subjects)


if __name__ == "__main__":
    main()
