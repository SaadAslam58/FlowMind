"""FlowMind integration tests (run against a fresh SQLite test database, AI switched off).

Run from the backend folder:  venv\\Scripts\\python ..\\report\\evidence\\api_tests.py
"""
import os, sys, tempfile, time

DB = os.path.join(tempfile.mkdtemp(), "flowmind_test.db")
os.environ["DATABASE_URL"] = "sqlite:///" + DB.replace("\\", "/")
os.environ["OPENAI_MOCK_MODE"] = "true"    # AI off: tests must never call OpenAI
sys.path.insert(0, os.getcwd())

from fastapi.testclient import TestClient  # noqa: E402
import main  # noqa: E402

c = TestClient(main.app)
results = []


def case(tc, req, title, fn):
    t0 = time.perf_counter()
    try:
        actual = fn()
        status = "Pass"
    except AssertionError as e:
        actual, status = f"FAILED: {e}", "Fail"
    ms = (time.perf_counter() - t0) * 1000
    results.append((tc, req, title, actual, status, ms))
    print(f"{tc:6} {req:7} {status:4} {ms:7.1f} ms  {title} -> {actual}")


def tc01():
    r = c.get("/health"); j = r.json()
    assert r.status_code == 200, r.status_code
    return f"200, database={j.get('database')}"


note = {}


def tc02():
    r = c.post("/notes/sample"); j = r.json()
    assert r.status_code == 201, r.status_code
    assert len(j["notes"]["sections"]) >= 3
    note.update(j)
    return f"201, note id {j['id']} '{j['title']}' with {len(j['notes']['sections'])} sections"


def tc03():
    word = note["notes"]["key_terms"][0]["term"].split()[0]
    r = c.get("/notes", params={"q": word}); j = r.json()
    assert r.status_code == 200 and j and j[0]["id"] == note["id"], j
    miss = c.get("/notes", params={"q": "zzqxyunknownword"}).json()
    assert miss == [], miss
    return f"search '{word}' found note {j[0]['id']}; unknown word returned 0 notes"


def tc04():
    c.post("/notes/sample")
    for s in ("newest", "oldest", "title", "score"):
        r = c.get("/notes", params={"sort": s}); assert r.status_code == 200, (s, r.status_code)
    r = c.get("/notes", params={"sort": "random"})
    assert r.status_code == 422, r.status_code
    return "4 sort options return 200; invalid sort returns 422"


def tc05():
    r = c.get(f"/notes/{note['id']}/pdf", params={"download": True})
    assert r.status_code == 200 and r.headers["content-type"] == "application/pdf" and r.content[:4] == b"%PDF"
    return f"200 application/pdf, {len(r.content)} bytes, attachment={'attachment' in r.headers.get('content-disposition', '')}"


def tc06():
    nid = note["id"]
    assert c.delete(f"/notes/{nid}").status_code == 200
    assert c.get(f"/notes/{nid}").status_code == 404
    r = c.post("/notes/undo-delete"); j = r.json()
    assert r.status_code == 200 and j["title"] == note["title"], (r.status_code, j)
    note.update(j)
    again = c.post("/notes/undo-delete").status_code
    assert again == 409, again
    return f"deleted -> 404; undo restored '{j['title']}' (id {j['id']}); second undo -> 409"


def tc07():
    r = c.get(f"/notes/{note['id']}/quiz"); j = r.json()
    assert r.status_code == 200 and len(j["questions"]) >= 4
    q = j["questions"][0]
    assert len(q["options"]) == 4 and 0 <= q["answer"] <= 3
    return f"200, {len(j['questions'])} questions, 4 options each"


def tc08():
    r = c.post(f"/notes/{note['id']}/attempts", json={"correct": 7, "total": 8})
    assert r.status_code == 201, r.status_code
    p = c.get("/progress").json()
    n = c.get(f"/notes/{note['id']}").json()
    assert n["best_score"] == 88, n["best_score"]
    return f"201; best score shown as {n['best_score']}% (7/8); progress keys: {', '.join(sorted(p))[:80]}"


def tc09():
    for _ in range(3):
        c.post(f"/notes/{note['id']}/attempts", json={"correct": 2, "total": 8})
    p = c.get("/progress").json()
    rn = p.get("revise_next") or p.get("reviseNext")
    assert rn is not None and len(rn) <= 3, p.keys()
    act = p.get("activity", [])
    return f"revise_next has {len(rn)} note(s), first = '{rn[0]['title'] if rn else '-'}'; activity items = {len(act)}"


def tc10():
    r = c.post(f"/notes/{note['id']}/attempts", json={"correct": 9, "total": 8})
    r2 = c.post(f"/notes/{note['id']}/attempts", json={"correct": 1, "total": 0})
    assert r.status_code == 422 and r2.status_code == 422, (r.status_code, r2.status_code)
    return "correct > total -> 422; total = 0 -> 422"


def tc11():
    r = c.post("/notes/generate", json={"course": "SE", "source_name": "Lecture 1.pptx", "source_kind": "pptx",
                                         "text": "Software engineering is the disciplined design of software. " * 20})
    assert r.status_code == 503, r.status_code
    return f"503 with message: {r.json()['detail'][:70]}"


def tc12():
    big = b"%PDF-1.4\n" + b"0" * (4 * 1024 * 1024 + 10)
    r = c.post("/notes/extract-pdf", files={"file": ("big.pdf", big, "application/pdf")})
    r2 = c.post("/notes/extract-pdf", files={"file": ("notes.txt", b"hello", "text/plain")})
    assert r.status_code == 413 and r2.status_code == 422, (r.status_code, r2.status_code)
    return "4 MB+ file -> 413; non-PDF -> 422"


def tc13():
    assert c.get("/notes/99999").status_code == 404
    return "unknown note id -> 404 'Note not found'"


def tc14():
    ok = c.options("/notes", headers={"Origin": "https://flowmind-app.vercel.app",
                                       "Access-Control-Request-Method": "GET"})
    bad = c.options("/notes", headers={"Origin": "https://evil.example.com", "Access-Control-Request-Method": "GET"})
    a = ok.headers.get("access-control-allow-origin"); b = bad.headers.get("access-control-allow-origin")
    assert a and not b, (a, b)
    return "flowmind-*.vercel.app origin allowed; unknown origin gets no CORS header"


def tc15():
    times = []
    for _ in range(20):
        t0 = time.perf_counter(); c.get("/notes"); times.append((time.perf_counter() - t0) * 1000)
    times.sort()
    assert times[-1] < 500, times[-1]
    return f"20 requests: median {times[10]:.1f} ms, max {times[-1]:.1f} ms (local)"


for args in [("TC-01", "NFR-04", "Health check", tc01), ("TC-02", "FR-03", "Create sample note", tc02),
             ("TC-03", "FR-05", "Search notes (inverted index)", tc03), ("TC-04", "FR-06", "Sort notes (merge sort)", tc04),
             ("TC-05", "FR-08", "Download note as PDF", tc05), ("TC-06", "FR-10", "Delete and undo (stack)", tc06),
             ("TC-07", "FR-11", "Get test questions", tc07), ("TC-08", "FR-13", "Save attempt, 7/8 shows 88%", tc08),
             ("TC-09", "FR-14", "Revise-next list (min-heap)", tc09), ("TC-10", "FR-13", "Reject invalid scores", tc10),
             ("TC-11", "NFR-05", "Generate without AI key", tc11), ("TC-12", "FR-01", "PDF upload limits", tc12),
             ("TC-13", "NFR-05", "Unknown note", tc13), ("TC-14", "NFR-02", "CORS allow-list", tc14),
             ("TC-15", "NFR-01", "Response time (local)", tc15)]:
    case(*args)

passed = sum(r[4] == "Pass" for r in results)
print(f"\nTOTAL {len(results)}  PASSED {passed}  FAILED {len(results) - passed}")
