"""Build every report diagram as a .drawio file (draw.io XML)."""
import os, sys
from drawio import *

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
diagrams = {}


def save(key, d):
    diagrams[key] = d
    with open(os.path.join(OUT, key + ".drawio"), "w", encoding="utf-8") as f:
        f.write(d.xml())


# ---------------------------------------------------------------- 3.1 Process workflow
d = Diagram("Process workflow", 1060, 330)
s = ROUND + BLUE
a = d.box(20, 120, 140, 70, "<b>Product backlog</b><br>(Jira epics, features, tasks)", s)
b = d.box(200, 120, 140, 70, "<b>Sprint planning</b><br>pick issues, set goal and dates", s)
c = d.box(380, 120, 140, 70, "<b>Build</b><br>code on a branch, commit to GitHub", ROUND + GREEN)
e = d.box(560, 120, 140, 70, "<b>Test</b><br>DSA self-test, API checks, browser run", ROUND + YELLOW)
f = d.box(740, 120, 140, 70, "<b>Review</b><br>demo to group, merge pull request", ROUND + ORANGE)
g = d.box(920, 120, 120, 70, "<b>Deploy</b><br>Vercel builds main", ROUND + PURPLE)
for x, y in [(a, b), (b, c), (c, e), (e, f), (f, g)]:
    d.edge(x, y)
d.edge(e, c, "bug found", ARROW + ORTHO + "dashed=1;", points=[(630, 250), (450, 250)], exit=(0.5, 1), entry=(0.5, 1))
d.edge(f, a, "feedback / change request updates the backlog", ARROW + ORTHO + "dashed=1;",
       points=[(810, 40), (90, 40)], exit=(0.5, 0), entry=(0.5, 0))
d.box(380, 265, 320, 46, "Each sprint repeats this loop; issue status in Jira moves To Do → In Progress → In Review → Done", NOTE)
save("fig3_1_process", d)

# ---------------------------------------------------------------- 4.5 Gantt
import datetime as dt
start = dt.date(2026, 11, 13)
days = 30
W, LBL, TOP, ROW = 24, 330, 60, 34
d = Diagram("Gantt chart", LBL + days * W + 20, TOP + 14 * ROW + 60)
d.box(0, 0, LBL, TOP, "<b>Task</b>", BOX + "fillColor=#17365D;fontColor=#FFFFFF;strokeColor=#17365D;")
for i in range(days):
    day = start + dt.timedelta(days=i)
    wk = "fillColor=#E8EEF7;" if day.weekday() >= 5 else "fillColor=#FFFFFF;"
    if i == 0 or day.day == 1:
        d.box(LBL + i * W, 0, W * (min(days - i, 18 if day.month == 11 else 12)), 28,
              f"<b>{day.strftime('%B %Y')}</b>", BOX + "fillColor=#17365D;fontColor=#FFFFFF;strokeColor=#17365D;align=left;spacingLeft=6;")
    d.box(LBL + i * W, 28, W, 32, str(day.day), BOX + wk + "strokeColor=#BFC9D9;fontSize=10;")
tasks = [
    ("T-01", "Concept, Jira setup and backlog (v1)", "2026-11-13", "2026-11-23", BLUE),
    ("T-02", "Build v1 task-workflow app", "2026-11-24", "2026-11-30", GREEN),
    ("T-03", "First deployment (Vercel + Neon)", "2026-12-01", "2026-12-02", PURPLE),
    ("T-04", "Simplify UI, themes, DSA in UI", "2026-12-03", "2026-12-04", GREEN),
    ("T-05", "Study planner prototype (superseded)", "2026-12-05", "2026-12-07", GREY),
    ("T-06", "Requirements revision: slides to notes", "2026-12-07", "2026-12-08", BLUE),
    ("T-07", "Design and build v3 (4 tabs, DSA, AI)", "2026-12-08", "2026-12-08", GREEN),
    ("T-08", "Testing (API, DSA, browser, widths)", "2026-12-08", "2026-12-09", YELLOW),
    ("T-09", "Deploy v3 (Vercel + Supabase)", "2026-12-09", "2026-12-09", PURPLE),
    ("T-10", "SE report and Jira evidence", "2026-12-10", "2026-12-12", ORANGE),
]
for r, (tid, name, s0, s1, col) in enumerate(tasks):
    y = TOP + r * ROW
    d.box(0, y, LBL, ROW, f"<b>{tid}</b>&nbsp; {name}", BOX + "align=left;spacingLeft=8;strokeColor=#BFC9D9;" + ("fillColor=#F3F6FA;" if r % 2 else ""))
    d.box(LBL, y, days * W, ROW, "", "rounded=0;html=1;strokeColor=#E1E6EE;" + ("fillColor=#F3F6FA;" if r % 2 else "fillColor=#FFFFFF;"))
    a0 = (dt.date.fromisoformat(s0) - start).days
    a1 = (dt.date.fromisoformat(s1) - start).days
    d.box(LBL + a0 * W + 2, y + 7, (a1 - a0 + 1) * W - 4, ROW - 14, "", "rounded=1;html=1;arcSize=30;" + col)
miles = [("M1 First commit", "2026-11-24"), ("M2 v1 live", "2026-12-02"), ("M3 v3 built", "2026-12-08"),
         ("M4 v3 live", "2026-12-09"), ("M5 Report", "2026-12-12")]
y = TOP + len(tasks) * ROW
d.box(0, y, LBL, ROW + 10, "<b>Milestones</b>", BOX + "align=left;spacingLeft=8;strokeColor=#BFC9D9;fillColor=#FFF2CC;")
d.box(LBL, y, days * W, ROW + 10, "", "rounded=0;html=1;strokeColor=#E1E6EE;fillColor=#FFFBEA;")
for i, (m, day) in enumerate(miles):
    off = (dt.date.fromisoformat(day) - start).days
    d.box(LBL + off * W + 4, y + 4, 16, 16, "", "rhombus;html=1;fillColor=#E85D2F;strokeColor=#9C3A17;")
    lx = LBL + off * W - 26
    if i == 2: lx = LBL + off * W - 64
    if i == 3: lx = LBL + off * W + 8
    if i == 4: lx = LBL + off * W - 40
    d.box(lx, y + 22, 60, 20, m, "text;html=1;align=center;fontSize=9;")
lg = y + ROW + 20
for i, (lab, col) in enumerate([("Planning / requirements", BLUE), ("Development", GREEN), ("Deployment", PURPLE),
                                 ("Testing", YELLOW), ("Documentation", ORANGE), ("Superseded work", GREY)]):
    d.box(10 + i * 175, lg, 18, 14, "", "rounded=1;html=1;" + col)
    d.box(32 + i * 175, lg - 4, 150, 22, lab, "text;html=1;align=left;fontSize=11;")
save("fig4_5_gantt", d)

# ---------------------------------------------------------------- 5.1 Architecture
d = Diagram("Architecture", 1220, 560)
d.box(10, 10, 200, 520, "Client", BOUNDARY + GREY)
st = d.box(40, 70, 30, 60, "Student", ACTOR)
br = d.box(30, 190, 160, 110, "<b>Web browser</b><br>phone, tablet or laptop<br><br>.pptx read here with JSZip", ROUND + WHITE)
d.edge(st, br, "uses", OPEN, exit=(1, 0.5), entry=(0.75, 0), points=[(145, 100)])
d.box(240, 10, 330, 520, "Presentation layer: Next.js 16 / React 19 (Vercel)", BOUNDARY + BLUE)
pages = d.box(260, 50, 290, 120, "<b>Pages (4 tabs)</b><br>Create · Notes · Test · Progress<br><br>Shell, NoteReader, AskBox, ui kit", ROUND + WHITE)
libs = d.box(260, 200, 290, 130, "<b>Client logic (src/lib)</b><br>api.ts — fetch wrapper<br>read-slides.ts — PowerPoint reader<br>queue.ts — test retry queue<br>store.ts — selection, toasts", ROUND + WHITE)
d.box(260, 360, 290, 70, "<b>Styling</b><br>Tailwind v4 tokens, light / dark theme", ROUND + WHITE)
d.edge(pages, libs)
d.edge(br, pages, "HTTPS", ARROW, exit=(1, 0.3), entry=(0, 0.7))
d.box(600, 10, 350, 520, "Application layer: FastAPI (Vercel Python function)", BOUNDARY + GREEN)
api = d.box(660, 50, 270, 90, "<b>REST API — main.py</b><br>/notes, /notes/{id}/quiz, /progress,<br>/health, /status (JSON)", ROUND + WHITE)
dsa = d.box(660, 165, 270, 80, "<b>DSA engine — algorithms.py</b><br>linked list, stack, inverted index,<br>merge sort, min-heap", ROUND + WHITE)
ai = d.box(660, 265, 270, 80, "<b>AI jobs — ai/</b><br>OpenAI Agents SDK: notes, quiz, tutor<br>guardrail + rate-limit retry", ROUND + WHITE)
docs = d.box(660, 365, 270, 60, "<b>Documents — documents.py</b><br>pypdf (read), fpdf2 (PDF export)", ROUND + WHITE)
dba = d.box(660, 445, 270, 70, "<b>Data access — database.py</b><br>SQLAlchemy ORM, URL cleaning", ROUND + WHITE)
d.edge(libs, api, "REST / JSON<br>over HTTPS", ARROW + ORTHO, exit=(1, 0.2), entry=(0, 0.12), points=[(585, 226), (585, 61)])
d.edge(api, dsa)
d.edge(api, ai, "", ARROW + ORTHO, exit=(0, 0.85), entry=(0, 0.5), points=[(645, 126), (645, 305)])
d.edge(api, docs, "", ARROW + ORTHO, exit=(0, 0.6), entry=(0, 0.5), points=[(632, 104), (632, 395)])
d.edge(api, dba, "", ARROW + ORTHO, exit=(0, 0.35), entry=(0, 0.5), points=[(619, 81), (619, 480)])
d.box(980, 10, 220, 520, "Data and external services", BOUNDARY + ORANGE)
pg = d.box(1000, 400, 180, 110, "<b>PostgreSQL</b><br>Supabase (production)<br>SQLite file (local)", CYL + WHITE)
oa = d.box(1000, 260, 180, 90, "<b>OpenAI API</b><br>model gpt-5.6-luna<br>structured output", ROUND + WHITE)
d.box(1000, 60, 180, 90, "<b>GitHub</b><br>SaadAslam58/FlowMind<br>push to main → deploy", ROUND + WHITE)
d.edge(ai, oa, "HTTPS", ARROW, exit=(1, 0.5), entry=(0, 0.5))
d.edge(dba, pg, "SQL", ARROW, exit=(1, 0.5), entry=(0, 0.73))
save("fig5_1_architecture", d)

# ---------------------------------------------------------------- 5.2 ERD
d = Diagram("ERD", 760, 300)
n = d.box(20, 20, 300, 250, table("study_notes", [
    "<b>PK</b>&nbsp; id : INTEGER", "course : VARCHAR(80) <i>(indexed)</i>", "title : VARCHAR(200)",
    "source_name : VARCHAR(255)", "source_kind : VARCHAR(20)", "notes_json : TEXT", "source_text : TEXT",
    "quiz_json : TEXT <i>(nullable)</i>", "created_at : TIMESTAMP"]), CLASS + BLUE)
q = d.box(440, 60, 300, 150, table("quiz_attempts", [
    "<b>PK</b>&nbsp; id : INTEGER", "<b>FK</b>&nbsp; note_id : INTEGER → study_notes.id", "correct : INTEGER",
    "total : INTEGER", "created_at : TIMESTAMP"]), CLASS + GREEN)
d.edge(n, q, "has", "endArrow=ERzeroToMany;startArrow=ERmandOne;html=1;rounded=0;endFill=0;startFill=0;endSize=12;startSize=12;" + FONT,
       exit=(1, 0.45), entry=(0, 0.55))
d.box(330, 225, 420, 50, "One study note has zero or many quiz attempts. Deleting a note deletes its attempts (ON DELETE CASCADE).", NOTE)
save("fig5_2_erd", d)

# ---------------------------------------------------------------- 5.3 Use case
d = Diagram("Use case", 1000, 780)
d.box(170, 10, 640, 760, "FlowMind", BOUNDARY)
stu = d.box(50, 340, 40, 80, "Student", ACTOR)
oai = d.box(900, 320, 40, 80, "OpenAI service", ACTOR)
uc = {}
specs = [
    ("cr", "Create study notes from slides", 195, 70), ("ex", "Extract text from .pptx / .pdf", 535, 25),
    ("gen", "Generate notes with AI", 535, 105), ("br", "Browse, search and sort notes", 195, 190),
    ("rd", "Read a note", 195, 310), ("pdf", "Download note as PDF", 535, 270), ("ask", "Ask AI about a note", 535, 350),
    ("del", "Delete a note", 195, 440), ("und", "Undo delete", 535, 440),
    ("tst", "Take a test", 195, 570), ("rt", "Retry wrong answers", 535, 530), ("mkq", "Generate test questions", 535, 610),
    ("prg", "View progress and revise-next list", 195, 690),
]
for k, label, x, y in specs:
    uc[k] = d.box(x, y, 250, 56, label, USECASE + "fillColor=#FFFFFF;")
for k in ("cr", "br", "rd", "del", "tst", "prg"):
    d.edge(stu, uc[k], "", ASSOC)
for k in ("gen", "ask", "mkq"):
    d.edge(oai, uc[k], "", ASSOC)
d.edge(uc["cr"], uc["ex"], "«include»", DASHED)
d.edge(uc["cr"], uc["gen"], "«include»", DASHED)
d.edge(uc["pdf"], uc["rd"], "«extend»", DASHED)
d.edge(uc["ask"], uc["rd"], "«extend»", DASHED)
d.edge(uc["und"], uc["del"], "«extend»", DASHED)
d.edge(uc["rt"], uc["tst"], "«extend»", DASHED)
d.edge(uc["tst"], uc["mkq"], "«include»", DASHED)
save("fig5_3_usecase", d)

# ---------------------------------------------------------------- 5.4 Class
d = Diagram("Class", 1240, 700)
note = d.box(20, 20, 250, 215, cls("StudyNote", ["+id: int", "+course: str", "+title: str", "+source_name: str",
                                                  "+source_kind: str", "+notes_json: str", "+source_text: str", "+quiz_json: str?",
                                                  "+created_at: datetime"], ["(ORM entity)"], "entity"), CLASS + BLUE)
att = d.box(20, 300, 250, 120, cls("QuizAttempt", ["+id: int", "+note_id: int", "+correct: int", "+total: int", "+created_at: datetime"],
                                   ["(ORM entity)"], "entity"), CLASS + BLUE)
d.edge(note, att, "", "endArrow=none;html=1;rounded=0;" + FONT, id="a1")
d.box(150, 238, 40, 20, "1", "text;html=1;")
d.box(150, 272, 40, 20, "0..*", "text;html=1;")
log = d.box(320, 20, 250, 150, cls("ActivityLog", ["-head: ActivityNode", "-tail: ActivityNode", "-length: int"],
                                   ["+append(activity: dict)", "+to_list(): list", "+__len__(): int"], "linked list"), CLASS + GREEN)
lnode = d.box(320, 210, 250, 80, cls("ActivityNode", ["+data: dict", "+next: ActivityNode"]), CLASS + GREEN)
d.edge(log, lnode, "0..*", COMPOSE)
stk = d.box(620, 20, 250, 185, cls("UndoStack", ["+MAX_SIZE: int = 20", "-top: StackNode", "-size: int"],
                                   ["+push(value)", "+pop(): Any", "+peek(): Any", "+is_empty(): bool", "-_drop_bottom()"], "stack"), CLASS + GREEN)
snode = d.box(620, 245, 250, 80, cls("StackNode", ["+value: Any", "+below: StackNode"]), CLASS + GREEN)
d.edge(stk, snode, "0..*", COMPOSE)
idx = d.box(920, 20, 300, 130, cls("InvertedIndex", ["-index: dict[str, dict[int, int]]"],
                                   ["+words(text): list[str]", "+add(note_id, text)", "+search(query): list[(id, score)]"], "index"), CLASS + GREEN)
alg = d.box(920, 200, 300, 125, cls("algorithms (module)", [], ["+merge_sort(items, key, reverse): list", "-_merge(left, right, key, reverse)",
                                                               "+revise_next(notes, k=3): list  (min-heap)"], "utility"), CLASS + GREEN)
sn = d.box(320, 380, 250, 130, cls("StudyNotes", ["+title: str", "+summary: str", "+sections: list[Section]",
                                                  "+key_terms: list[KeyTerm]", "+exam_tips: list[str]"], [], "AI output"), CLASS + YELLOW)
sec = d.box(320, 570, 120, 70, cls("Section", ["+heading: str", "+points: list[str]"]), CLASS + YELLOW)
kt = d.box(450, 570, 120, 70, cls("KeyTerm", ["+term: str", "+definition: str"]), CLASS + YELLOW)
d.edge(sn, sec, "3..8", COMPOSE)
d.edge(sn, kt, "4..10", COMPOSE)
qz = d.box(620, 380, 250, 70, cls("Quiz", ["+questions: list[Question]"], [], "AI output"), CLASS + YELLOW)
qu = d.box(620, 510, 250, 110, cls("Question", ["+question: str", "+options: list[str] (4)", "+answer: int", "+explanation: str"]), CLASS + YELLOW)
d.edge(qz, qu, "8", COMPOSE)
jobs = d.box(10, 480, 285, 150, cls("ai.jobs (module)", [], ["+write_notes(course, source_name, text): StudyNotes", "+make_quiz(notes): Quiz",
                                                            "+ask_tutor(notes, question, history): str", "-_run(agent, prompt)"], "control"), CLASS + ORANGE)
d.edge(jobs, sn, "creates", DASHED, exit=(1, 0.2), entry=(0, 0.75))
d.edge(jobs, qz, "creates", DASHED + ORTHO, exit=(0.5, 1), entry=(0, 0.5), points=[(157, 670), (600, 670), (600, 415)])
que = d.box(920, 380, 300, 200, cls("Queue&lt;T&gt; (frontend, TypeScript)", ["-head: QueueNode&lt;T&gt;", "-tail: QueueNode&lt;T&gt;", "-count: number"],
                                     ["+enqueue(value: T)", "+dequeue(): T | undefined", "+size: number", "+peek(): T | undefined", "+isEmpty(): boolean", "+clone(): Queue&lt;T&gt;"], "queue"), CLASS + PURPLE)
d.edge(que, qu, "holds", DASHED, exit=(0, 0.7), entry=(1, 0.5))
d.edge(idx, note, "indexes (by id)", DASHED + ORTHO, exit=(0.5, 0), entry=(0.5, 0), points=[(1070, 6), (145, 6)])
for mx, my in [(450, 172), (750, 207), (393, 512), (486, 512), (750, 452)]:
    d.box(mx, my, 20, 16, "1", "text;html=1;fontSize=12;")
save("fig5_4_class", d)

# ---------------------------------------------------------------- 5.5 Sequence
d = Diagram("Sequence", 1200, 760)
H = 740
xs = [75, 300, 560, 820, 1080]
# actor (stick figure) + dashed lifeline
d.box(55, 8, 40, 56, "Student", ACTOR)
d.line(75, 92, 75, H, "", "endArrow=none;dashed=1;html=1;")
objs = ["ui : CreatePage", "api : FastAPIApp", "ai : AIJobs", "db : Database"]
cols = [BLUE, GREEN, ORANGE, PURPLE]
for x, nm, c in zip(xs[1:], objs, cols):
    d.box(x - 75, 20, 150, H - 20, f"<u>{nm}</u>", LIFELINE + c)
def act(i, y1, y2):
    d.box(xs[i] - 6, y1, 12, y2 - y1, "", ACTIVATION)
def msg(i, j, y, label, reply=False):
    off = 6
    x1 = xs[i] + (off if j > i else -off) if i else xs[i]
    x2 = xs[j] + (-off if j > i else off) if j else xs[j]
    d.line(x1, y, x2, y, label, (REPLY if reply else MSG) + "verticalAlign=bottom;labelBackgroundColor=none;fontSize=11;")
def selfmsg(i, y, label):
    d.line(xs[i] + 6, y, xs[i] + 40, y, "", "endArrow=none;html=1;")
    d.line(xs[i] + 40, y, xs[i] + 40, y + 22, "", "endArrow=none;html=1;")
    d.line(xs[i] + 40, y + 22, xs[i] + 6, y + 22, "", MSG)
    d.box(xs[i] + 46, y - 4, 230, 30, label, "text;html=1;align=left;fontSize=11;")
act(1, 110, 690)
act(2, 210, 690)
act(3, 300, 350)
act(4, 380, 420)
msg(0, 1, 120, "1: makeNotes(file, course)")
selfmsg(1, 150, "1.1: readSlides(file) (JSZip, in browser)")
msg(1, 2, 220, "1.2: POST /notes/generate(course, source_name, text)")
fy = 250
d.box(30, fy, 1150, 460, "alt", "shape=umlFrame;whiteSpace=wrap;html=1;width=50;height=24;fillColor=none;" + FONT)
d.box(90, fy + 2, 320, 22, "[AI is set up and the call succeeds]", "text;html=1;align=left;fontSize=11;fontStyle=2;")
msg(2, 3, 310, "1.2.1: write_notes(course, source_name, text)")
msg(3, 2, 345, "StudyNotes", True)
msg(2, 4, 390, "1.2.2: insert(study_notes)")
msg(4, 2, 418, "note id", True)
msg(2, 1, 460, "201 Created: NoteDetail", True)
msg(1, 0, 500, "note shown in Notes tab", True)
d.line(30, 540, 1180, 540, "", "endArrow=none;dashed=1;html=1;")
d.box(90, 544, 200, 22, "[else]", "text;html=1;align=left;fontSize=11;fontStyle=2;")
msg(2, 1, 610, "503 (no AI key) / 502 (AI error)", True)
msg(1, 0, 660, "error message; nothing is saved", True)
save("fig5_5_sequence", d)

# ---------------------------------------------------------------- 5.6 Activity (take a test)
d = Diagram("Activity", 960, 1000)
lanes = [("Student", 0), ("Frontend (Test tab, Queue)", 320), ("Backend (FastAPI)", 640)]
for nm, x in lanes:
    d.box(x, 0, 320, 990, nm, LANE + "container=0;")
cx = lambda lane: lanes[lane][1] + 160
s0 = d.box(cx(0) - 15, 45, 30, 30, "", START)
pick = d.box(cx(0) - 90, 100, 180, 44, "Pick a note in Test tab", ROUND + WHITE)
req = d.box(cx(1) - 90, 100, 180, 44, "GET /notes/{id}/quiz", ROUND + WHITE)
has = d.box(cx(2) - 70, 90, 140, 64, "Quiz saved for note?", DECISION + YELLOW)
mk = d.box(cx(2) - 90, 190, 180, 50, "Generate 8 questions with AI and save quiz_json", ROUND + WHITE)
ret = d.box(cx(2) - 90, 270, 180, 44, "Return questions", ROUND + WHITE)
enq = d.box(cx(1) - 90, 270, 180, 44, "Enqueue all questions", ROUND + WHITE)
deq = d.box(cx(1) - 90, 350, 180, 44, "Dequeue next question", ROUND + WHITE)
ans = d.box(cx(0) - 90, 350, 180, 44, "Choose an answer", ROUND + WHITE)
ok = d.box(cx(1) - 70, 430, 140, 64, "Correct?", DECISION + YELLOW)
again = d.box(cx(1) - 90 + 0, 530, 180, 54, "Show explanation; enqueue the question again", ROUND + RED)
cnt = d.box(cx(0) - 90, 525, 180, 44, "Counted as correct only if first try", ROUND + GREEN)
emp = d.box(cx(1) - 70, 620, 140, 64, "Queue empty?", DECISION + YELLOW)
res = d.box(cx(1) - 90, 730, 180, 44, "Show score and results", ROUND + WHITE)
save_ = d.box(cx(2) - 90, 730, 180, 50, "POST /notes/{id}/attempts — save correct / total", ROUND + WHITE)
prog = d.box(cx(2) - 90, 820, 180, 44, "Progress and revise-next list update", ROUND + WHITE)
e0 = d.box(cx(2) - 15, 910, 30, 30, "", END)
d.edge(s0, pick); d.edge(pick, req); d.edge(req, has)
d.edge(has, mk, "[no]"); d.edge(mk, ret); d.edge(has, ret, "[yes]", ARROW + ORTHO, exit=(1, 0.5), entry=(1, 0.5), points=[(925, 122), (925, 292)])
d.edge(ret, enq); d.edge(enq, deq); d.edge(deq, ans); d.edge(ans, ok, "", ARROW + ORTHO, exit=(0.5, 1), entry=(0.5, 0), points=[(160, 412), (480, 412)])
d.edge(ok, again, "[no]"); d.edge(ok, cnt, "[yes]", ARROW + ORTHO, exit=(0, 0.5), entry=(0.5, 0), points=[(160, 462)])
d.edge(again, emp)
d.edge(cnt, emp, "", ARROW + ORTHO, exit=(0.5, 1), entry=(0, 0.5), points=[(160, 652)])
d.edge(emp, deq, "[no]", ARROW + ORTHO, exit=(1, 0.5), entry=(1, 0.5), points=[(600, 652), (600, 372)])
d.edge(emp, res, "[yes]"); d.edge(res, save_); d.edge(save_, prog); d.edge(prog, e0)
save("fig5_6_activity", d)

# ---------------------------------------------------------------- 5.7 State machine (StudyNote)
d = Diagram("State machine", 1080, 520)
i0 = d.box(20, 225, 30, 30, "", START)
gen = d.box(150, 210, 150, 60, "<b>Generating</b><br>AI is writing notes", ROUND + YELLOW)
sav = d.box(380, 210, 150, 60, "<b>Saved</b><br>notes, no quiz yet", ROUND + BLUE)
qr = d.box(660, 210, 160, 60, "<b>Quiz ready</b><br>quiz_json stored", ROUND + GREEN)
dl = d.box(520, 400, 170, 64, "<b>Deleted</b><br>row removed, copy kept<br>on the undo stack", ROUND + RED)
fin = d.box(1000, 417, 30, 30, "", END)
fail = d.box(210, 60, 30, 30, "", END)
d.edge(i0, gen, "Make notes")
d.edge(gen, sav, "AI returns notes /<br>INSERT row")
d.edge(gen, fail, "AI error /<br>nothing saved")
d.edge(sav, qr, "first test opened /<br>AI makes 8 questions")
d.edge(qr, qr, "test finished / save attempt<br>New questions / replace quiz", ARROW + ORTHO, exit=(0.75, 0), entry=(0.25, 0), points=[(780, 140), (700, 140)])
d.edge(sav, dl, "delete", ARROW, exit=(0.5, 1), entry=(0.2, 0))
d.edge(qr, dl, "delete", ARROW, exit=(0.5, 1), entry=(0.8, 0))
d.edge(dl, sav, "undo / re-INSERT", ARROW + ORTHO, exit=(0, 0.5), entry=(0, 1), points=[(400, 432)])
d.edge(dl, fin, "pushed off stack (limit)<br>or server restarts", ARROW)
save("fig5_7_state", d)

# ---------------------------------------------------------------- 5.8 Component
d = Diagram("Component", 1120, 520)
d.box(10, 10, 470, 500, "«subsystem» Frontend (Next.js)", BOUNDARY + BLUE)
ui = d.box(40, 60, 190, 60, "Pages: Create, Notes, Test, Progress", COMPONENT + WHITE)
nr = d.box(260, 60, 190, 60, "NoteReader / AskBox", COMPONENT + WHITE)
rs = d.box(40, 200, 190, 60, "Slide reader (JSZip)", COMPONENT + WHITE)
apic = d.box(260, 200, 190, 60, "API client (api.ts)", COMPONENT + WHITE)
qq = d.box(40, 320, 190, 60, "Test queue (queue.ts)", COMPONENT + WHITE)
sto = d.box(40, 430, 190, 60, "Store (selection, toasts)", COMPONENT + WHITE)
d.edge(ui, rs, "«use»", DASHED)
d.edge(ui, qq, "«use»", DASHED + ORTHO, exit=(0, 0.9), entry=(0, 0.5), points=[(25, 114), (25, 350)])
d.edge(ui, sto, "", DASHED + ORTHO, exit=(0, 0.6), entry=(0, 0.5), points=[(15, 96), (15, 460)])
d.edge(ui, apic, "«use»", DASHED + ORTHO, exit=(1, 0.9), entry=(0, 0.25), points=[(245, 114), (245, 215)])
d.edge(nr, apic, "«use»", DASHED)
d.box(540, 10, 390, 500, "«subsystem» Backend (FastAPI)", BOUNDARY + GREEN)
rest = d.box(620, 50, 220, 60, "REST API (main.py)", COMPONENT + WHITE)
dsa = d.box(560, 170, 150, 60, "DSA engine", COMPONENT + WHITE)
aij = d.box(760, 170, 150, 60, "AI jobs", COMPONENT + WHITE)
dc = d.box(560, 290, 150, 60, "Documents", COMPONENT + WHITE)
da = d.box(760, 290, 150, 60, "Data access", COMPONENT + WHITE)
iface = d.box(498, 218, 24, 24, "", "ellipse;html=1;fillColor=#FFFFFF;")
d.box(470, 245, 90, 20, "REST / JSON", "text;html=1;fontSize=10;")
d.edge(apic, iface, "", DASHED)
d.edge(iface, rest, "", ASSOC, entry=(0, 0.5))
d.edge(rest, dsa, "", DASHED, exit=(0.2, 1), entry=(0.5, 0))
d.edge(rest, aij, "", DASHED, exit=(0.85, 1), entry=(0.5, 0))
d.edge(rest, dc, "", DASHED + ORTHO, exit=(0, 0.75), entry=(0, 0.5), points=[(550, 95), (550, 320)])
d.edge(rest, da, "", DASHED + ORTHO, exit=(0.52, 1), entry=(0, 0.5), points=[(734, 320)])
oa = d.box(960, 170, 150, 60, "OpenAI API", COMPONENT + ORANGE)
pg = d.box(960, 285, 150, 70, "PostgreSQL / SQLite", CYL + ORANGE)
d.edge(aij, oa, "HTTPS", DASHED)
d.edge(da, pg, "SQL", DASHED)
d.box(560, 400, 350, 80, "Dashed arrows are «use» dependencies. The frontend requires the REST / JSON interface that the backend REST API provides.", NOTE)
save("fig5_8_component", d)

# ---------------------------------------------------------------- 5.9 Deployment
d = Diagram("Deployment", 1160, 530)
dev = d.box(10, 170, 220, 190, "«device»<br>Student phone / laptop", NODE + GREY)
d.box(30, 230, 180, 50, "«execution env.»<br>Web browser", ARTIFACT + WHITE)
d.box(30, 290, 180, 50, "«artifact»<br>Next.js client bundle", ARTIFACT + WHITE)
fe = d.box(300, 30, 300, 180, "«cloud node» Vercel — project “frontend”", NODE + BLUE)
d.box(320, 90, 260, 46, "«artifact» .next build (static + server pages)", ARTIFACT + WHITE)
d.box(320, 146, 260, 46, "«env» NEXT_PUBLIC_API_URL", ARTIFACT + WHITE)
be = d.box(300, 270, 300, 220, "«cloud node» Vercel — project “backend”", NODE + GREEN)
d.box(320, 330, 260, 50, "«artifact» FastAPI app (Python serverless function)", ARTIFACT + WHITE)
d.box(320, 395, 260, 70, "«env» OPENAI_API_KEY, OPENAI_MODEL,<br>DATABASE_URL, FRONTEND_URL", ARTIFACT + WHITE)
ai = d.box(690, 40, 230, 130, "«cloud node» OpenAI", NODE + YELLOW)
d.box(710, 100, 190, 44, "«service» Responses API", ARTIFACT + WHITE)
db = d.box(690, 300, 230, 170, "«cloud node» Supabase", NODE + ORANGE)
d.box(710, 360, 190, 80, "«database»<br>PostgreSQL<br>study_notes, quiz_attempts", CYL + WHITE)
gh = d.box(960, 170, 190, 150, "«cloud node» GitHub", NODE + PURPLE)
d.box(975, 230, 160, 50, "«artifact» repo FlowMind (main)", ARTIFACT + WHITE)
d.edge(dev, fe, "HTTPS (pages)", ARROW, exit=(1, 0.25), entry=(0, 0.6))
d.edge(dev, be, "HTTPS (REST / JSON)", ARROW, exit=(1, 0.75), entry=(0, 0.4))
d.edge(be, db, "TLS, pooler port", ARROW, exit=(1, 0.55), entry=(0, 0.45))
d.edge(be, ai, "HTTPS", ARROW, exit=(1, 0.15), entry=(0, 0.75))
d.edge(gh, fe, "push to main → build", DASHED + ORTHO, exit=(0.5, 0), entry=(0.5, 0), points=[(1055, 10), (450, 10)])
d.edge(gh, be, "push to main → build", DASHED + ORTHO, exit=(0.5, 1), entry=(0.5, 1), points=[(1055, 515), (450, 515)])
save("fig5_9_deployment", d)

# ---------------------------------------------------------------- B: DFD Level 0
PROC = "ellipse;whiteSpace=wrap;html=1;aspect=fixed;" + FONT
EXT = BOX + GREY
STORE = "shape=partialRectangle;whiteSpace=wrap;html=1;right=0;align=left;spacingLeft=8;fillColor=#FFFFFF;" + FONT
FLOW = ARROW + "fontSize=11;"
d = Diagram("DFD Level 0", 980, 420)
stu = d.box(20, 140, 150, 130, "Student", EXT)
sysp = d.box(400, 115, 180, 180, "<b>0</b><br>FlowMind<br>system", PROC + BLUE)
oai = d.box(810, 140, 150, 130, "OpenAI API", EXT)
d.edge(stu, sysp, "slides / text, course,<br>search words, answers,<br>questions about a note", FLOW, exit=(1, 0.15), entry=(0.08, 0.25))
d.edge(sysp, stu, "study notes, note PDF,<br>test questions and feedback,<br>scores and progress", FLOW, exit=(0.08, 0.75), entry=(1, 0.85))
d.edge(sysp, oai, "slide text, notes,<br>student question", FLOW, exit=(0.92, 0.25), entry=(0, 0.15))
d.edge(oai, sysp, "generated notes,<br>quiz questions, answer", FLOW, exit=(0, 0.85), entry=(0.92, 0.75))
save("figB_dfd0", d)

# ---------------------------------------------------------------- B: DFD Level 1
d = Diagram("DFD Level 1", 1220, 790)
LBL = "text;html=1;fontSize=11;align=center;labelBackgroundColor=#FFFFFF;"
stu = d.box(10, 340, 130, 70, "Student", EXT)
oai = d.box(1020, 170, 140, 70, "OpenAI API", EXT)
p1 = d.box(220, 20, 130, 130, "<b>1.0</b><br>Read slide<br>text", PROC + BLUE)
p2 = d.box(620, 20, 130, 130, "<b>2.0</b><br>Generate<br>notes", PROC + BLUE)
p3 = d.box(230, 590, 130, 130, "<b>3.0</b><br>Find, read and<br>ask about notes", PROC + BLUE)
p4 = d.box(780, 320, 130, 130, "<b>4.0</b><br>Run test", PROC + BLUE)
p5 = d.box(580, 600, 130, 130, "<b>5.0</b><br>Track<br>progress", PROC + BLUE)
d1 = d.box(380, 365, 220, 40, "<b>D1</b>&nbsp;&nbsp; study_notes", STORE)
d2 = d.box(880, 640, 220, 40, "<b>D2</b>&nbsp;&nbsp; quiz_attempts", STORE)
d.edge(stu, p1, ".pptx / .pdf / text, course", FLOW, exit=(0.5, 0), entry=(0, 0.5), points=[(75, 85)])
d.edge(p1, p2, "plain slide text", FLOW)
d.edge(p2, oai, "slide text + prompt", FLOW, exit=(1, 0.45), entry=(0.3, 0), points=[(1062, 78)])
d.edge(oai, p2, "notes (JSON)", FLOW, exit=(0, 0.3), entry=(0.85, 0.85))
d.edge(p2, d1, "new note", FLOW, exit=(0.2, 0.9), entry=(0.75, 0))
d.edge(stu, p4, "answers", FLOW, exit=(1, 0.15), entry=(0.06, 0.25), points=[(200, 350), (200, 300), (760, 300), (760, 352)])
d.edge(d1, p4, "saved quiz, notes", FLOW, exit=(1, 0.5), entry=(0, 0.5))
d.edge(p4, oai, "notes (first test)", FLOW, exit=(0.85, 0.15), entry=(0.2, 1))
d.edge(oai, p4, "8 questions", FLOW, exit=(0.7, 1), entry=(1, 0.5), points=[(1118, 385)])
d.edge(p4, stu, "", FLOW, exit=(0.5, 1), entry=(1, 0.7), points=[(845, 470), (175, 470), (175, 389)])
d.box(640, 452, 190, 18, "questions, feedback, score", LBL)
d.edge(p4, d2, "attempt (correct, total)", FLOW, exit=(0.75, 0.95), entry=(0.3, 0))
d.edge(stu, p3, "search words, sort,<br>delete / undo,<br>question about a note", FLOW, exit=(0.4, 1), entry=(0, 0.5), points=[(62, 655)])
d.edge(d1, p3, "notes", FLOW, exit=(0.25, 1), entry=(0.97, 0.35))
d.edge(p3, stu, "", FLOW, exit=(0.1, 0.25), entry=(1, 0.95))
d.box(80, 522, 130, 32, "note list, note,<br>PDF, AI answer", LBL)
d.edge(d1, p5, "notes", FLOW, exit=(0.75, 1), entry=(0.3, 0.03))
d.edge(d2, p5, "attempts", FLOW, exit=(0, 0.5), entry=(1, 0.5))
d.edge(p5, stu, "totals, revise next, recent activity", FLOW, exit=(0.5, 1), entry=(0.1, 1), points=[(645, 770), (23, 770)])
d.edge(p3, oai, "", FLOW, exit=(0.35, 0.02), entry=(1, 0.35), points=[(275, 555), (1200, 555), (1200, 194)])
d.edge(oai, p3, "", FLOW, exit=(1, 0.75), entry=(0.6, 0), points=[(1185, 222), (1185, 572), (308, 572)])
d.box(400, 547, 170, 16, "note + student question", LBL)
d.box(420, 564, 90, 16, "AI answer", LBL)
save("figB_dfd1", d)

# ---------------------------------------------------------------- B: CRC cards
def crc(name, desc, rows):
    body = "".join(f"<tr><td style='border-top:1px solid #999;padding:3px 6px;vertical-align:top'>{r}</td>"
                   f"<td style='border-top:1px solid #999;border-left:1px solid #999;padding:3px 6px;vertical-align:top'>{c}</td></tr>" for r, c in rows)
    return (f"<table style='width:100%;border-collapse:collapse;font-size:11px'>"
            f"<tr><td colspan='2' style='padding:4px 6px'><b>Class: {name}</b></td></tr>"
            f"<tr><td colspan='2' style='border-top:1px solid #999;padding:3px 6px'><i>{desc}</i></td></tr>"
            f"<tr><td style='border-top:1px solid #999;padding:3px 6px;width:62%'><b>Responsibility</b></td>"
            f"<td style='border-top:1px solid #999;border-left:1px solid #999;padding:3px 6px'><b>Collaborator</b></td></tr>{body}</table>")
CARD = "rounded=0;whiteSpace=wrap;html=1;align=left;verticalAlign=top;overflow=fill;fillColor=#FFFDF5;strokeColor=#666666;" + FONT
d = Diagram("CRC cards", 1000, 420)
d.box(10, 10, 470, 190, crc("StudyNote", "One saved set of notes made from one lecture.", [
    ("Store course, title, source file and type", ""), ("Keep the notes (summary, sections, terms, tips)", "StudyNotes"),
    ("Keep the original slide text for search and the tutor", "InvertedIndex"), ("Keep the saved test", "Quiz"),
    ("Own the attempts made on it (deleted with it)", "QuizAttempt")]), CARD)
d.box(510, 10, 470, 190, crc("QuizAttempt", "One finished test of one note.", [
    ("Record correct answers and total", ""), ("Belong to exactly one note", "StudyNote"),
    ("Give the score as a whole percent, rounded half up", ""), ("Feed the progress page and revise-next list", "algorithms (revise_next)")]), CARD)
d.box(10, 220, 470, 170, crc("UndoStack", "Last-in, first-out store of deleted notes (server memory).", [
    ("Push a full copy of a note when it is deleted", "StudyNote"), ("Pop the newest copy when the student clicks Undo", "StudyNote"),
    ("Drop the oldest copy above 20 items", "StackNode"), ("Report when there is nothing to undo (409)", "")]), CARD)
d.box(510, 220, 470, 170, crc("Queue&lt;T&gt; (Test tab)", "First-in, first-out list of questions in a running test.", [
    ("Hold the eight questions in order", "Question"), ("Give the next question to answer", ""),
    ("Take a wrongly answered question back at the end", "Question"), ("Report how many questions are left", "")]), CARD)
save("figB_crc", d)

import json
json.dump({k: v.model_xml() for k, v in diagrams.items()}, open(os.path.join(OUT, "_models.json"), "w"))
print("wrote", len(diagrams))
