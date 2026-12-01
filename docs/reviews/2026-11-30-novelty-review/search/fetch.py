"""Download raw results for the novelty review (resumable). Usage:
python -I fetch.py <raw_dir> s2|arxiv|openalex|chase
"""
import json
import os
import re
import sys
import urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "2026-11-23-scoping-review", "search"))
from http_get import get  # noqa: E402
import queries as Q  # noqa: E402

RAW, MODE = sys.argv[1], sys.argv[2]
OA_FIELDS = "id,doi,display_name,publication_year,publication_date,type,primary_location,abstract_inverted_index"
S2_FIELDS = "title,abstract,year,externalIds,venue,publicationTypes,journal"
MAX_S2_PAGES = 10  # 1,000 records per page; a query bigger than 10,000 is too broad and is reported, not fetched in full.


def cached(path, fetch, as_json=True):
    if os.path.exists(path):
        text = open(path, encoding="utf-8").read()
    else:
        data = fetch()
        text = json.dumps(data) if as_json else data
        open(path, "w", encoding="utf-8").write(text)
    return json.loads(text) if as_json else text


def s2(key, query):
    d = os.path.join(RAW, "s2", key)
    os.makedirs(d, exist_ok=True)
    n, token = 0, None
    while n < MAX_S2_PAGES:
        params = {"query": query, "fields": S2_FIELDS, "year": "2017-2026"}
        if token:
            params["token"] = token
        url = "https://api.semanticscholar.org/graph/v1/paper/search/bulk?" + urllib.parse.urlencode(params)
        page = cached(os.path.join(d, f"p{n:03d}.json"), lambda: get(url, gap=4))
        print(key, "page", n, "records", len(page.get("data", [])), "total", page.get("total"), flush=True)
        token = page.get("token")
        n += 1
        if not token:
            break


def arxiv(key, query, start_date, end_date):
    d = os.path.join(RAW, "arxiv", key)
    os.makedirs(d, exist_ok=True)
    q = f"({query}) AND submittedDate:[{start_date} TO {end_date}]"
    start, step, total = 0, 500, None
    while total is None or start < total:
        params = {"search_query": q, "start": start, "max_results": step}
        url = "https://export.arxiv.org/api/query?" + urllib.parse.urlencode(params)
        xml = cached(os.path.join(d, f"s{start:06d}.xml"), lambda: get(url, gap=4, as_json=False), as_json=False)
        total = int(re.search(r"totalResults[^>]*>(\d+)<", xml).group(1))
        print(key, "start", start, "entries", xml.count("<entry>"), "total", total, flush=True)
        start += step


def openalex(key, query):
    d = os.path.join(RAW, "openalex", key)
    os.makedirs(d, exist_ok=True)
    n, pages = 1, 1
    while n <= pages:
        params = {"filter": f"title_and_abstract.search:{query},from_publication_date:2017-01-01,"
                            "to_publication_date:2026-11-30", "per_page": 200, "page": n, "select": OA_FIELDS}
        u = "https://api.openalex.org/works?" + urllib.parse.urlencode(params)
        page = cached(os.path.join(d, f"p{n:03d}.json"), lambda: get(u))
        pages = min(25, -(-page["meta"]["count"] // 200))
        print(key, "page", n, "of", pages, "count", page["meta"]["count"], flush=True)
        n += 1


def chase():
    d = os.path.join(RAW, "chase")
    os.makedirs(d, exist_ok=True)
    url = "https://api.openalex.org/works?" + urllib.parse.urlencode(
        {"filter": "doi:" + "|".join(Q.CHASE.values()), "per_page": 50, "select": "id,doi,cited_by_count,display_name"})
    found = {w["doi"].replace("https://doi.org/", "").lower(): w
             for w in cached(os.path.join(d, "targets.json"), lambda: get(url))["results"]}
    for name, doi in Q.CHASE.items():
        w = found.get(doi)
        if not w:
            print(name, "not found in OpenAlex", doi)
            continue
        wid = w["id"].rsplit("/", 1)[-1]
        n, pages = 1, 1
        while n <= pages:
            params = {"filter": f"cites:{wid},from_publication_date:2017-01-01,to_publication_date:2026-11-30",
                      "per_page": 200, "page": n, "select": OA_FIELDS}
            u = "https://api.openalex.org/works?" + urllib.parse.urlencode(params)
            page = cached(os.path.join(d, f"{name}_p{n:03d}.json"), lambda: get(u))
            pages = min(20, -(-page["meta"]["count"] // 200))
            print(name, "page", n, "of", pages, "citing", page["meta"]["count"], flush=True)
            n += 1


if MODE == "s2":
    for k, q in Q.SEMANTIC_SCHOLAR.items():
        s2(k, q)
elif MODE == "arxiv":
    for k, (q, a, b) in Q.ARXIV.items():
        arxiv(k, q, a, b)
elif MODE == "openalex":
    for k, q in Q.OPENALEX.items():
        openalex(k, q)
elif MODE == "chase":
    chase()
print("done", MODE)
