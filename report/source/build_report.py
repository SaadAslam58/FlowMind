import sys
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Pt
from docx_kit import Report, _font, NAVY, BLUE, GREY, borders, shade

R = sys.argv[1]                       # report folder
D, J, S, E = R + "/diagrams/", R + "/jira/", R + "/screens/", R + "/evidence/"
rep = Report()
doc = rep.doc

# =====================================================================================  TITLE PAGE
for _ in range(4):
    doc.add_paragraph()
rep.para("SOFTWARE ENGINEERING", align="center", size=13, color=GREY, after=10)
p = rep.para("PROJECT DOCUMENTATION", bold=True, align="center", size=23, color=NAVY, after=0)
p = rep.para("FLOWMIND: SLIDES TO STUDY NOTES", bold=True, align="center", size=23, color=NAVY, after=4)
rep._rule(p, "bottom")
doc.add_paragraph()
rep.para("Software Requirements Specification (SRS)", bold=True, align="center", size=13, color=GREY, after=0)
rep.para("Software Design Specification (SDS)", bold=True, align="center", size=13, color=GREY, after=18)
rep.table(None, ["Project Information", "Details"], [
    ["Project Title", "FlowMind: Slides to Study Notes"],
    ["Course", "Software Engineering"],
    ["Department", "Department of Computer Science"],
    ["University", "Salim Habib University"],
    ["Instructor", "Ateeque Rahman"],
    ["Project Group / Section", "[Group name] / [Section]"],
    ["Submission Date", "[DD / MM / 2026]"],
], [6.5, 10.5])
p = rep.para("Group Members", bold=True, size=12, color=BLUE, after=4)
rep.table(None, ["S. No.", "Student Name", "Student ID", "Assigned Role / Contribution"], [
    ["1", "Saad Aslam", "[Student ID]", "Developer (FlowMind v3: UI, DSA engine, AI features), testing, deployment, report"],
    ["2", "Muhammad Areeb Khan", "[Student ID]", "Jira project lead, v1 frontend and backend, first deployment, documentation"],
], [1.5, 4.5, 3.0, 8.0])
rep.tab_n.clear()

# =====================================================================================  DECLARATION
rep.page_break()
rep.front_title("Student Declaration")
rep.para("We declare that this project report titled **FlowMind: Slides to Study Notes** is our own work, completed as part of "
         "the Software Engineering course. All external material, ideas, tools, and sources used have been appropriately "
         "acknowledged and referenced. The project evidence and results presented in this report reflect the work actually "
         "carried out by the group.", align="justify")
rep.table(None, ["Student Name", "Student ID", "Signature", "Date"], [
    ["Saad Aslam", "[ID]", "", "[Date]"], ["Muhammad Areeb Khan", "[ID]", "", "[Date]"]], [5.5, 3.5, 4.5, 3.5])
rep.tab_n.clear()
doc.add_paragraph()
rep.front_title("Acknowledgement")
rep.para("We thank our instructor, Ateeque Rahman, for the guidance given in the Software Engineering course and for allowing "
         "us to use modern tools, including AI assistants, while building and documenting this project. We also thank the "
         "classmates who tried early versions of FlowMind and told us honestly what was confusing.", align="justify")
doc.add_paragraph()
rep.front_title("Abstract")
rep.para(
    "University students receive most of their course material as lecture slides. Slides are short on explanation, and turning "
    "them into revision notes by hand takes a long time, so many students only reread the slides before an exam, which is a weak "
    "way to learn. FlowMind is a web application that takes a PowerPoint or PDF lecture, writes structured study notes from it "
    "with a large language model, and then tests the student with multiple-choice questions on those notes. Wrong answers return "
    "later in the same test, scores are stored, and a Progress page points the student to the notes they should revise next. "
    "The project was managed with a lightweight Scrum process in Jira across four sprints, and the concept changed twice "
    "after review: from a task-workflow manager, to a study planner, to the final slides-to-notes design. The system uses a "
    "Next.js frontend and a FastAPI backend, stores data in PostgreSQL, and applies six data structures and algorithms from our "
    "DSA course: a linked list, a stack, an inverted index, merge sort, a min-heap and a queue. We specified 15 functional and "
    "8 non-functional requirements, designed the system with UML diagrams, and tested it with 15 automated API tests, a DSA "
    "self-test and a manual walk-through of the deployed site; all of these passed. FlowMind is deployed on Vercel with a "
    "Supabase database and is usable on phones and laptops.", align="justify")
rep.para("**Keywords:** study notes, large language models, Scrum, Jira, FastAPI, data structures")

# =====================================================================================  TOC / LISTS
rep.page_break()
rep.front_title("Table of Contents")
rep.toc('TOC \\o "1-2" \\h \\z \\u', "Right-click here and choose Update Field to build the table of contents.")
doc.add_paragraph()
rep.front_title("List of Figures")
rep.toc('TOC \\h \\z \\t "Figure Caption,1"', "Right-click here and choose Update Field to build the list of figures.")
doc.add_paragraph()
rep.front_title("List of Tables")
rep.toc('TOC \\h \\z \\t "Table Caption,1"', "Right-click here and choose Update Field to build the list of tables.")
doc.add_paragraph()
rep.front_title("List of Abbreviations")
rep.table(None, ["Abbreviation", "Meaning"], [
    ["AI", "Artificial Intelligence"], ["API", "Application Programming Interface"], ["CORS", "Cross-Origin Resource Sharing"],
    ["CRUD", "Create, Read, Update, Delete"], ["DSA", "Data Structures and Algorithms"], ["ERD", "Entity Relationship Diagram"],
    ["FIFO / LIFO", "First In, First Out / Last In, First Out"], ["FR / NFR", "Functional / Non-Functional Requirement"],
    ["LLM", "Large Language Model"], ["MCQ", "Multiple-Choice Question"], ["ORM", "Object-Relational Mapping"],
    ["PDF / PPTX", "Portable Document Format / PowerPoint file format"], ["REST", "Representational State Transfer"],
    ["RTM", "Requirements Traceability Matrix"], ["SDS", "Software Design Specification"],
    ["SRS", "Software Requirements Specification"], ["UML", "Unified Modeling Language"]], [4, 13])
rep.tab_n.clear()

# =====================================================================================  CHAPTER 1
rep.chapter_title("Chapter 1: Introduction",
                  "This chapter introduces the project, the problem it addresses, and its aim, objectives, scope and context.")
rep.h2("1.1 Project Background")
rep.para(
    "In our courses almost every lecture ends with a slide deck being uploaded to the LMS. A typical deck has 20 to 40 slides of "
    "short bullet points; the explanation that connects them was given verbally in class. When exams come, students either "
    "rewrite the slides into notes, which is slow, or simply read the slides again. Research on learning shows that rereading "
    "gives little long-term benefit, while practice testing (answering questions about the material) is one of the most "
    "effective study techniques available to students [1], [2].", align="justify")
rep.para(
    "Large language models (LLMs) can now summarise and explain text well, and they are available to developers through APIs. "
    "This makes it possible to build a tool that turns a student's own slides into notes and questions in a few seconds. The "
    "project was also a joint assignment: it had to use data structures and algorithms from our DSA course and be managed with "
    "proper software engineering practice, including Jira, in this course.", align="justify")
rep.h2("1.2 Problem Statement")
rep.para(
    "Students who study from lecture slides have no quick way to turn them into complete, readable notes, and no easy way to "
    "test themselves on that specific material. General chatbots can help, but the student has to copy the text in, write good "
    "prompts, and keep the results somewhere; nothing is organised by course, nothing remembers which topics the student got "
    "wrong, and the answers can include facts that were never in the lecture. Flashcard apps support testing, but the student "
    "has to write every card. As a result, revision is either slow or shallow, and students do not know which topics they are "
    "weakest in until the exam.", align="justify")
rep.h2("1.3 Aim of the Project")
rep.para("To build a simple web application that turns a student's lecture slides into study notes, tests the student on "
         "those notes, and shows which notes need more revision.", align="justify")
rep.h2("1.4 Project Objectives")
rep.table("Project objectives", ["Objective ID", "Objective", "How achievement will be verified"], [
    ["OBJ-01", "Generate structured study notes (summary, sections, key terms, exam tips) from a .pptx, .pdf or pasted text in one step.",
     "A deck uploaded on the live site produces a saved note; FR-01 to FR-03 tests pass."],
    ["OBJ-02", "Provide a multiple-choice test for every note in which wrong answers return until answered correctly.",
     "Test runs end only after every question is answered correctly; TC-07, TC-16 pass."],
    ["OBJ-03", "Store scores and show progress, including a short list of notes to revise next.",
     "Progress page shows average, best, recent tests and revise-next list; TC-08, TC-09, TC-18 pass."],
    ["OBJ-04", "Apply at least five data structures and algorithms from the DSA course in real features.",
     "Each structure is used by a feature and checked by the DSA self-test (TC-19)."],
    ["OBJ-05", "Manage the work with Jira and deploy the system publicly.",
     "Jira backlog, sprints and board exist (Chapter 4); the site is live on Vercel."],
], [2.2, 8.0, 6.8])
rep.h2("1.5 Project Scope")
rep.para("FlowMind is a single-user study tool for university students. It covers the path from a lecture file to notes, "
         "tests and progress. The table below lists what is included and what was deliberately left out.", align="justify")
rep.table("Project scope", ["In Scope", "Out of Scope"], [
    ["Upload .pptx (read in the browser) or .pdf (up to 4 MB), or paste text", "Scanned PDFs and images (no OCR)"],
    ["AI-written notes saved by course", "Editing the generated notes by hand"],
    ["Search, sort and filter notes; read, download as PDF, ask the AI about a note", "Sharing notes between students"],
    ["Delete with undo", "Permanent trash or history of deleted notes"],
    ["Eight-question MCQ test per note with retry queue", "Other question types (written answers, matching)"],
    ["Progress: averages, recent tests, revise-next list, activity", "Study calendar and reminders"],
    ["Light and dark theme, phone and laptop layouts", "Native mobile apps"],
    ["Public deployment on Vercel with a Supabase database", "User accounts and login (single shared workspace)"],
], [8.5, 8.5])
rep.h2("1.6 Target Users and Stakeholders")
rep.table("Target users and stakeholders", ["Stakeholder", "Role / Interest", "Needs or Expectations"], [
    ["University students", "Primary users", "Fast, accurate notes from their own slides; tests that show weak areas; works on a phone"],
    ["Project group (developers)", "Build and maintain the system", "Clear requirements, manageable scope, a stack they can deploy for free"],
    ["Course instructor", "Evaluates the project", "Correct SE process, Jira evidence, UML design, testing, honest documentation"],
    ["DSA course", "Requirement source", "Real use of data structures and algorithms in the product"],
    ["OpenAI (service provider)", "External AI service", "Valid API key, requests within rate limits"],
], [4.2, 4.3, 8.5])
rep.h2("1.7 Project Assumptions and Constraints")
rep.bullets([
    "**Assumptions:** students have a modern browser and internet access; slides contain selectable text; the material is in English.",
    "**Technical constraints:** Vercel serverless functions limit the upload body size, so PDF uploads are capped at 4 MB and "
    "PowerPoint files are read in the browser instead; AI calls need an OpenAI key stored only on the server.",
    "**Time constraints:** the final concept was fixed on 7–8 December 2026, leaving a short window for building, testing and documentation.",
    "**Budget:** zero budget. Only free tiers were used (Vercel Hobby, Supabase Free, Jira Free trial); the OpenAI API is pay-per-use.",
    "**Dependencies:** OpenAI API availability, Vercel and Supabase uptime, GitHub for source control.",
])
rep.h2("1.8 Definitions and Terminology")
rep.table("Project terms", ["Term", "Meaning in this project"], [
    ["Note", "A saved set of study notes made from one lecture: title, summary, sections, key terms and exam tips."],
    ["Course", "A short label (e.g. SE, DSA) that groups notes."],
    ["Test / attempt", "One run of the eight-question test for a note. An attempt stores correct answers and total."],
    ["First-try score", "Only answers that were right the first time count towards the score."],
    ["Revise next", "The three notes with the lowest best score (untested notes count as weakest)."],
    ["Retry queue", "The queue of questions in a running test; wrong answers are added to the back again."],
    ["Guardrail", "A check that runs before the AI answers, rejecting empty or abusive input."],
], [4, 13])
rep.h2("1.9 Report Organization")
rep.para("Chapter 2 documents the requirements (SRS). Chapter 3 explains the development process model. Chapter 4 shows how "
         "the project was planned and tracked in Jira, with the Gantt chart. Chapter 5 presents the design (SDS) and UML "
         "diagrams. Chapter 6 covers testing, results and defects. Chapter 7 concludes and lists future work. References and "
         "appendices with extra evidence follow.", align="justify")

# =====================================================================================  CHAPTER 2
rep.chapter_title("Chapter 2: Software Requirements Specification (SRS)",
                  "This chapter documents the requirements process, from identifying stakeholders through elicitation, "
                  "analysis, specification, prioritisation and validation.")
rep.h2("2.1 Requirements Engineering Overview")
rep.para(
    "Requirements were gathered and refined by the two group members during the project, with the course instructor's "
    "assignment brief as the main external source. We did not do it in one pass. The first backlog (13 November 2026) described "
    "a task-workflow manager. After building it, we reviewed it against the original goal and found that it showed algorithms "
    "but solved no real problem for students. A second version, a study planner, was prototyped on 5–7 December and reviewed "
    "again; it was too broad for the remaining time. The final requirement set, documented here, was agreed on 8 December. Each "
    "change went through the backlog in Jira (Section 2.12).", align="justify")
rep.h2("2.2 Stakeholder Identification and Analysis")
rep.para("Stakeholders were identified by asking who uses the system, who judges it, and which outside parties it depends on.", align="justify")
rep.table("Stakeholder analysis", ["Stakeholder ID", "Stakeholder", "Responsibilities / Interests", "Influence"], [
    ["ST-01", "Students (end users)", "Upload slides, read notes, take tests, check progress. Want speed, accuracy and a clear interface.", "High"],
    ["ST-02", "Course instructor", "Sets the assignment brief and marks the project; expects SE process evidence and DSA use.", "High"],
    ["ST-03", "Project group", "Defines, builds, tests and deploys the system within the semester.", "High"],
    ["ST-04", "OpenAI API", "Provides the language model; imposes rate limits, cost and response formats.", "Medium"],
    ["ST-05", "Hosting providers (Vercel, Supabase)", "Run the app and database; impose free-tier limits (request size, time).", "Medium"],
], [2.4, 3.6, 9.0, 2.0])
rep.h2("2.3 Requirements Elicitation")
rep.para("We used document analysis, brainstorming within the group and prototype reviews. The table lists the sessions we "
         "can show evidence for.", align="justify")
rep.table("Elicitation activities", ["Method", "Participants / Source", "Date", "Key Findings / Evidence"], [
    ["Document analysis", "SE and DSA assignment briefs", "Nov 2026", "Project must use Jira, UML and testing, and must apply DSA in real features."],
    ["Brainstorming and backlog writing", "Both group members", "13 Nov 2026", "First backlog in Jira (SCRUM-1 to SCRUM-18): task workflow concept."],
    ["Self-observation of study habits", "Both group members", "Late Nov 2026", "We revise mostly from slides; making notes takes hours; we rarely test ourselves."],
    ["Prototype review", "Group, using the deployed v1 and v2", "4–7 Dec 2026", "Task manager and study planner judged too broad and not tied to a real study problem."],
    ["Prototype review of v3", "Group, local and deployed build", "8–9 Dec 2026", "Score shown as 87% and 88% in two places; agreed rounding rule (FR-13)."],
], [3.4, 3.8, 2.4, 7.4])
rep.h2("2.4 Requirements Analysis")
rep.para(
    "Raw needs were written as short user stories and grouped into four areas that later became the four tabs: Create, Notes, "
    "Test and Progress. For each story we asked whether it could be tested, whether it fit the free hosting limits, and whether "
    "it made sense to use a particular data structure. Two conflicts came up. First, students want to upload any slide deck, "
    "but Vercel rejects large request bodies; we resolved this by reading PowerPoint files in the browser and only sending "
    "text, and by limiting PDFs to 4 MB. Second, an AI tutor is useful but may invent facts; we restricted it to the content of "
    "the note and added an input guardrail. Features that did not support the core flow (calendars, accounts, sharing) were "
    "moved out of scope.", align="justify")
rep.h2("2.5 Functional Requirements")
FR = [
    ["FR-01", "The system shall accept a .pptx file of any size (text read in the browser), a .pdf up to 4 MB, or pasted text.", "H", "ST-01", "PDF over 4 MB is refused with a clear message (TC-12)."],
    ["FR-02", "The system shall generate study notes with a title, summary, 3–8 sections, 4–10 key terms and 2–5 exam tips.", "H", "ST-01", "Generated note contains every part; AI errors return a readable message (TC-11)."],
    ["FR-03", "The system shall save each note under a course name and offer a sample note that works without AI.", "H", "ST-01", "Sample note is created and listed (TC-02)."],
    ["FR-04", "The system shall list courses with the number of notes in each and filter notes by course.", "M", "ST-01", "Course chips show correct counts after add, delete and undo."],
    ["FR-05", "The system shall search the full text of all notes and rank results by relevance.", "H", "ST-01, ST-02", "Known word finds the note; unknown word finds nothing (TC-03)."],
    ["FR-06", "The system shall sort notes by newest, oldest, title or best score.", "M", "ST-01, ST-02", "All four sorts work; invalid sort rejected (TC-04)."],
    ["FR-07", "The system shall show a full note, including key terms as flip cards.", "H", "ST-01", "Note reader displays all sections (manual check)."],
    ["FR-08", "The system shall export a note as a PDF to view or download.", "M", "ST-01", "Response is a valid PDF file (TC-05)."],
    ["FR-09", "The system shall answer questions about a note using only that note's content.", "M", "ST-01", "Answer refers only to note content (manual check)."],
    ["FR-10", "The system shall let the user delete a note and undo the most recent deletions.", "M", "ST-01, ST-02", "Deleted note returns with Undo; empty undo returns 409 (TC-06)."],
    ["FR-11", "The system shall create an eight-question MCQ test for a note, save it, and make new questions on request.", "H", "ST-01", "Test has 8 questions with 4 options (TC-07)."],
    ["FR-12", "The system shall return wrongly answered questions to the end of the test until answered correctly.", "H", "ST-01, ST-02", "Wrong answer appears again as 'Second try' (TC-16)."],
    ["FR-13", "The system shall store each attempt and show scores as whole percentages rounded half up.", "H", "ST-01", "7 of 8 shows 88% everywhere; invalid scores rejected (TC-08, TC-10, TC-17)."],
    ["FR-14", "The system shall show progress: counts, average, best, recent tests, three notes to revise next and recent activity.", "H", "ST-01, ST-02", "Progress page shows all parts (TC-09, TC-18)."],
    ["FR-15", "The system shall offer a light and a dark theme.", "L", "ST-01", "Theme toggle switches and remembers the choice (manual check)."],
]
rep.table("Functional requirements", ["Req. ID", "Functional Requirement", "Priority", "Source / Stakeholder", "Acceptance Criteria"],
          FR, [1.5, 6.6, 1.4, 2.4, 5.1])
rep.h2("2.6 Non-Functional Requirements")
NFR = [
    ["NFR-01", "Performance", "Non-AI API requests answer in under 500 ms on a local machine; AI note generation is cut off after 90 s.", "Timed test (TC-15); timeout setting reviewed"],
    ["NFR-02", "Security", "API keys and the database URL live only in server environment variables; only known frontend origins pass CORS; errors never print the URL.", "CORS test (TC-14); code review of database.py"],
    ["NFR-03", "Usability", "Four numbered tabs; layout works at 375, 768 and 1024 px without sideways scrolling; tests can be answered with keys 1–4 (or A–D) and Enter.", "Manual walk-through on the live site"],
    ["NFR-04", "Availability", "A /health endpoint reports whether the database is reachable; AI calls are retried after rate-limit errors.", "TC-01; code review of ai/retry.py"],
    ["NFR-05", "Reliability", "Bad input returns a 4xx code with a readable message (422, 413, 404, 409, 503); nothing is saved after a failed AI call.", "TC-10 to TC-13"],
    ["NFR-06", "Maintainability", "Every DSA structure is in one commented module with a self-test; request and response bodies are typed with Pydantic.", "DSA self-test (TC-19); inspection"],
    ["NFR-07", "Portability", "The same code runs on SQLite locally and PostgreSQL in production, chosen by DATABASE_URL.", "Local tests on SQLite; live site on Supabase"],
    ["NFR-08", "Accuracy of AI output", "The AI is told to use only the supplied material; output must match a fixed schema or the request fails.", "Inspection of ai/jobs.py; structured output"],
]
rep.table("Non-functional requirements", ["Req. ID", "Quality Attribute", "Requirement / Measure", "Verification Method"], NFR, [1.6, 2.6, 8.4, 4.4])
rep.h2("2.7 Business Rules and Data Requirements")
rep.bullets([
    "**BR-01:** A score counts only answers that were right on the first try; retried answers are shown but not counted.",
    "**BR-02:** Percentages are rounded half up (7 of 8 = 88%) in the backend and frontend alike.",
    "**BR-03:** A note's test is generated once and reused, so repeated attempts are comparable; 'New questions' replaces it.",
    "**BR-04:** The undo stack keeps the last twenty deleted notes in server memory; older ones are dropped.",
    "**BR-05:** Untested notes rank as the weakest in the revise-next list.",
    "**Data entities:** StudyNote (course, title, source name and type, notes JSON, source text, quiz JSON, created time) and "
    "QuizAttempt (note, correct, total, created time). Deleting a note deletes its attempts.",
    "**Validation:** course 1–80 characters, title up to 200, source text at least 80 characters, correct ≤ total, total 1–100.",
    "**Privacy:** no personal data or accounts are stored. Slide text is sent to OpenAI only to generate notes, tests and answers.",
])
rep.h2("2.8 Use Case Descriptions")
rep.para("The three most important use cases are described below. The use case diagram is in Section 5.4.1.", align="justify")
UC = [
    ("UC-01 – Create study notes from slides", "Student", "AI service is configured; the student has a .pptx, a .pdf (≤ 4 MB) or text.",
     "Student opens Create and chooses a file.",
     ["Student drops a file, picks or types a course, and clicks Make notes.",
      "The system extracts the text (in the browser for .pptx, on the server for .pdf).",
      "The system sends the text to the AI and receives notes in the fixed schema.",
      "The system saves the note and opens it in the Notes tab."],
     "2a. File unreadable or PDF too large: message shown, nothing sent. 3a. AI not configured (503) or AI fails (502): error message, nothing saved.",
     "A new note is stored under the course and appears in Notes and Progress."),
    ("UC-02 – Take a test", "Student", "At least one note exists.", "Student clicks Test me on this, or picks a note in the Test tab.",
     ["System loads the saved test, or asks the AI to write eight questions and saves them.",
      "System puts all questions in a queue and shows the first.",
      "Student answers; the system shows whether it was right and explains.",
      "Wrong answers are added to the back of the queue; steps 3–4 repeat until the queue is empty.",
      "System shows the score and saves the attempt."],
     "1a. AI fails while writing questions: message and retry button. 5a. Saving fails: result still shown, error toast.",
     "Attempt stored; progress and revise-next list updated."),
    ("UC-03 – Delete a note and undo", "Student", "The note exists.", "Student clicks Delete in the note reader.",
     ["System removes the note and its attempts and pushes a copy on the undo stack.",
      "System shows a toast with an Undo button.",
      "Student clicks Undo; the system pops the copy and saves it again."],
     "3a. Nothing on the stack (e.g. server restarted): 409 'Nothing to undo'.",
     "Note restored with its content and saved test, or permanently gone if not undone."),
]
for name, actor, pre, trig, flow, alt, post in UC:
    rep.table(f"Use case description – {name.split(' – ')[0]}", ["Field", "Description"], [
        ["Use Case ID / Name", name], ["Primary Actor", actor], ["Preconditions", pre], ["Trigger", trig],
        ["Main Success Flow", "\n".join(f"{i}. {s}" for i, s in enumerate(flow, 1))],
        ["Alternative / Exception Flows", alt], ["Postconditions", post]], [4.2, 12.8])
rep.h2("2.9 Requirements Prioritization")
rep.para("We used MoSCoW. 'Must' items form the core loop of create, read, test and track; without any of them the aim is not "
         "met. 'Should' items make the tool pleasant and show DSA use but are not on the critical path.", align="justify")
rep.table("MoSCoW prioritisation", ["Requirement ID", "Priority (Must/Should/Could/Won't)", "Reason"], [
    ["FR-01, FR-02, FR-03", "Must", "No notes, no product."],
    ["FR-11, FR-12, FR-13", "Must", "Practice testing is the main learning benefit."],
    ["FR-14", "Must", "Shows weak areas; required by the aim."],
    ["FR-05, FR-06", "Should", "Needed once a student has many notes; uses inverted index and merge sort."],
    ["FR-07, FR-08", "Should", "Reading and offline PDF are expected by users."],
    ["FR-10", "Should", "Prevents accidental loss; uses a stack."],
    ["FR-04, FR-09", "Could", "Helpful extras."],
    ["FR-15", "Could", "Comfort only."],
    ["NFR-02, NFR-05", "Must", "Secrets and bad input must be handled before a public deployment."],
    ["NFR-01, NFR-03, NFR-04", "Should", "Good experience on the free hosting tier."],
    ["Accounts, sharing, OCR", "Won't (this release)", "Out of time and budget; listed as future work."],
], [4.2, 3.0, 9.8])
rep.h2("2.10 Requirements Traceability Matrix (RTM)")
rep.table("Requirements traceability matrix", ["Req. ID", "Source", "Design / UML Ref.", "Jira Task / Story", "Test Case ID", "Status"], [
    ["FR-01", "ST-01", "Fig 5.5 sequence; Slide reader component", "SCRUM-23", "TC-12", "Done"],
    ["FR-02", "ST-01", "Fig 5.5; ai.jobs, StudyNotes class", "SCRUM-24", "TC-11", "Done"],
    ["FR-03", "ST-01", "ERD study_notes", "SCRUM-25", "TC-02", "Done"],
    ["FR-04", "ST-01", "Notes page; merge_sort", "SCRUM-25", "Manual", "Done"],
    ["FR-05", "ST-01, ST-02", "InvertedIndex class", "SCRUM-25", "TC-03", "Done"],
    ["FR-06", "ST-01, ST-02", "merge_sort()", "SCRUM-25", "TC-04", "Done"],
    ["FR-07", "ST-01", "NoteReader component", "SCRUM-26", "Manual", "Done"],
    ["FR-08", "ST-01", "Documents component", "SCRUM-26", "TC-05", "Done"],
    ["FR-09", "ST-01", "ai.jobs ask_tutor()", "SCRUM-26", "Manual", "Done"],
    ["FR-10", "ST-01, ST-02", "UndoStack; state machine Fig 5.7", "SCRUM-27", "TC-06", "Done"],
    ["FR-11", "ST-01", "Quiz, Question classes", "SCRUM-28", "TC-07", "Done"],
    ["FR-12", "ST-01, ST-02", "Queue<T>; activity Fig 5.6", "SCRUM-28", "TC-16", "Done"],
    ["FR-13", "ST-01", "QuizAttempt; percent()", "SCRUM-28, SCRUM-31", "TC-08, TC-10, TC-17", "Done"],
    ["FR-14", "ST-01, ST-02", "revise_next() heap; ActivityLog", "SCRUM-29", "TC-09, TC-18", "Done"],
    ["FR-15", "ST-01", "Shell, theme store", "SCRUM-21", "Manual", "Done"],
    ["NFR-01", "ST-01", "Architecture Fig 5.1", "SCRUM-30", "TC-15", "Done"],
    ["NFR-02", "ST-02, ST-03", "Deployment Fig 5.9", "SCRUM-32, SCRUM-33", "TC-14", "Done"],
    ["NFR-04, NFR-05", "ST-03", "REST API component", "SCRUM-30", "TC-01, TC-10–TC-13", "Done"],
    ["NFR-06", "ST-02", "algorithms module", "SCRUM-20", "TC-19", "Done"],
], [1.8, 2.2, 4.6, 3.2, 3.2, 2.0], size=8)
rep.h2("2.11 Requirements Validation and Review")
rep.para("Requirements were checked at each prototype review for correctness, completeness, consistency, feasibility and "
         "testability. Every functional requirement was rewritten until it had a concrete acceptance criterion.", align="justify")
rep.table("Requirements reviews", ["Review Date", "Participants", "Issue / Feedback", "Action Taken", "Final Status"], [
    ["4 Dec 2026", "Project group", "v1 task workflow shows algorithms but does not solve a student problem.", "Simplified UI; started looking for a better concept (SCRUM-20).", "Closed"],
    ["7 Dec 2026", "Project group", "Study planner (v2) has too many features for the time left.", "Narrowed scope to slides → notes → tests → progress (SCRUM-22).", "Closed"],
    ["8 Dec 2026", "Project group", "Large PowerPoint uploads would exceed the hosting request limit.", "FR-01 changed: read .pptx in the browser, PDF limit 4 MB.", "Closed"],
    ["8 Dec 2026", "Project group", "Same test shown as 87% and 88% in two places.", "BR-02 rounding rule added to FR-13 (SCRUM-31).", "Closed"],
    ["9 Dec 2026", "Project group", "Deployment needs secrets kept off the client.", "NFR-02 added; keys only in Vercel server variables.", "Closed"],
], [2.2, 2.4, 5.0, 5.4, 2.0])
rep.h2("2.12 Requirements Change Management")
rep.para(
    "Any group member could propose a change. A proposal was discussed in the group, then recorded in Jira: an accepted change "
    "became a new feature or task (or edited an existing one), and work that was dropped stayed in Jira with its final status, "
    "so the history is visible. The biggest change, the move to the slides-to-notes concept, is recorded as epic SCRUM-19, with "
    "the superseded study planner kept as SCRUM-22. Code changes went through pull requests on GitHub, which linked the "
    "requirement change to the commit that implemented it.", align="justify")
rep.h2("2.13 SRS Summary")
rep.para("The agreed baseline contains 15 functional and 8 non-functional requirements, 5 business rules and 3 detailed use "
         "cases. All 'Must' and 'Should' requirements are implemented. Open issues: there are no user accounts, so all "
         "visitors share one workspace, and the undo stack lives in server memory, so it is lost when the server restarts. "
         "Both are listed as limitations in Chapter 7.", align="justify")

# =====================================================================================  CHAPTER 3
rep.chapter_title("Chapter 3: Software Development Process Model")
rep.h2("3.1 Overview of Development Approach")
rep.para("We built FlowMind iteratively. Each iteration produced a working, deployed version that we could review, and the "
         "review decided what the next iteration would change. This suited a project whose requirements were not clear at "
         "the start and did in fact change twice.", align="justify")
rep.h2("3.2 Selected Process Model")
rep.para("We followed a lightweight form of **Scrum**, an agile framework in which work is done in short, fixed-length "
         "iterations called sprints, from an ordered product backlog, with a review at the end of each sprint [3]. We used "
         "Scrum's artefacts (product backlog, sprint backlog, increment) and events (sprint planning and sprint review). We "
         "did not hold daily stand-ups; as a two-person team we coordinated through messages and the Jira board instead.", align="justify")
rep.h2("3.3 Justification for Model Selection")
rep.bullets([
    "**Changing requirements:** we did not know the final product at the start. Scrum expects change between sprints, whereas Waterfall would have locked us into the first idea.",
    "**Small team:** two developers can plan a sprint in minutes; heavy process would cost more than it gives.",
    "**Short timeline:** each sprint ended with something deployable, so there was always a working version to submit.",
    "**Course requirement:** the course asks for Jira, which is built around Scrum boards and sprints.",
    "**Instructor as stakeholder:** sprint reviews gave natural points to check the work against the assignment brief.",
])
rep.h2("3.4 Phases / Workflow")
rep.figure(D + "fig3_1_process.png", "Development process used in each sprint")
rep.para(
    "Figure 3.1 shows one sprint. Items are taken from the product backlog during sprint planning and given dates and a goal. "
    "Each item is built on a branch and committed to GitHub, then tested: the DSA self-test, the API tests and a run through "
    "the site in a browser. A failing test sends the item back to build. Finished work is reviewed by the group and merged "
    "through a pull request; Vercel deploys the main branch automatically. Feedback from the review goes back into the "
    "backlog, which is how the concept changes of Section 2.12 entered the plan.", align="justify")
rep.h2("3.5 Roles and Responsibilities")
rep.para("We did not appoint a separate Product Owner or Scrum Master. The table shows the roles each member actually took.", align="justify")
rep.table("Roles and responsibilities", ["Role", "Assigned Member", "Responsibilities"], [
    ["Jira project lead", "Muhammad Areeb Khan", "Created the Jira project, first backlog and sprints; tracked v1 work."],
    ["Developer (v1)", "Muhammad Areeb Khan", "First Next.js and FastAPI version, first Vercel and Neon deployment, project documentation."],
    ["Developer (v2, v3)", "Saad Aslam", "UI simplification, study planner prototype, final FlowMind (four tabs, DSA engine, AI features)."],
    ["Tester and deployment", "Saad Aslam", "API and DSA tests, browser checks, Vercel and Supabase deployment of v3."],
    ["Reviewers", "Both members", "Prototype reviews, requirement changes, pull request review."],
    ["Stakeholder / assessor", "Course instructor", "Assignment brief and final evaluation."],
], [3.8, 4.0, 9.2])
rep.h2("3.6 Development Deliverables")
rep.table("Deliverables by sprint", ["Phase / Sprint", "Activities", "Deliverables / Evidence"], [
    ["Sprint 0 (13–27 Nov)", "Jira setup, first backlog, repository and tech stack", "Jira project SCRUM; repository first commit (24 Nov)"],
    ["Sprint 1 (1–6 Dec)", "Frontend, backend, database and task CRUD of v1", "v1 deployed on Vercel + Neon (1–2 Dec); SCRUM-3 to SCRUM-7"],
    ["Sprint 2 (23–27 Nov, planned)", "Graph studio, topological sort, heap scheduler, cycle detection (v1 DSA)", "SCRUM-8 to SCRUM-11 (code in v1)"],
    ["Sprint 3 (30 Nov–11 Dec)", "UI simplification, concept change, v3 build, testing, deployment, report", "SCRUM-19 epic, SCRUM-20 to SCRUM-34; live v3; this report"],
], [3.6, 6.4, 7.0])
rep.h2("3.7 Process Model Summary")
rep.para("Scrum gave us a fixed rhythm of plan, build, review, and the reviews were where the important decisions were made. "
         "Our use of it was imperfect: sprint dates in Jira overlap and statuses were not always moved on time, which we "
         "discuss in Chapter 4. Even so, the iterative approach is the reason the final product is focused on a real student "
         "problem rather than on the first idea we had.", align="justify")

# =====================================================================================  CHAPTER 4
rep.chapter_title("Chapter 4: Software Project Management using Jira")
rep.h2("4.1 Project Planning Overview")
rep.para("Work was broken down into Jira work items of three types: Epic (a large goal), Feature (a user-facing story) and "
         "Task (technical or documentation work). Each item has a priority, a story-point estimate, a start date and a due "
         "date, and belongs to a sprint. Progress was followed on the board and the project summary, and the overall schedule "
         "is shown as a Gantt chart in Section 4.7.", align="justify")
rep.h2("4.2 Jira Project Setup")
rep.para("The project is called **FlowMind — Smart Workflow System** (key SCRUM) on the site flow-mind-se.atlassian.net. It "
         "is a team-managed Scrum software project with the statuses Idea, To Do, In Progress, In Review and Done. Both group "
         "members are on the project; Muhammad Areeb Khan is the project lead.", align="justify")
rep.figure(J + "jira_summary.png", "Jira project setup for FlowMind (project summary page)", 15.5)
rep.para("Figure 4.1 shows the project summary with the navigation used throughout the project (Backlog, Board, Timeline) "
         "and the activity counts for the last seven days.", align="justify")
rep.h2("4.3 Product Backlog")
rep.para("The backlog below uses the Jira keys directly. EP-01 groups the original v1 stories (they were created without an "
         "epic in Jira); EP-02 is the Jira epic SCRUM-19 for the final product.", align="justify")
rep.table("Product backlog (selected items)", ["Epic / Story ID", "User Story / Description", "Priority", "Estimate", "Status"], [
    ["EP-01 / SCRUM-3", "Set up FlowMind frontend using Next.js", "High", "5", "Done"],
    ["EP-01 / SCRUM-5", "Set up FlowMind backend using FastAPI", "High", "5", "Done"],
    ["EP-01 / SCRUM-7", "Implement task CRUD operations", "High", "5", "Done"],
    ["EP-01 / SCRUM-9", "Implement Kahn's topological sorting", "Highest", "8", "Done"],
    ["EP-01 / SCRUM-18", "As a user, I want to create and manage tasks", "Medium", "3", "Done"],
    ["EP-02 / SCRUM-23", "As a student, I want to upload .pptx/.pdf slides or paste text so FlowMind can read them", "High", "5", "Done"],
    ["EP-02 / SCRUM-24", "As a student, I want the AI to write study notes from my slides so that I can revise faster", "Highest", "8", "Done"],
    ["EP-02 / SCRUM-25", "As a student, I want my notes saved by course, searchable and sortable", "High", "5", "Done"],
    ["EP-02 / SCRUM-26", "As a student, I want to read a note, download it as PDF and ask the AI about it", "Medium", "5", "Done"],
    ["EP-02 / SCRUM-27", "As a student, I want to delete a note and undo the delete", "Medium", "2", "Done"],
    ["EP-02 / SCRUM-28", "As a student, I want a multiple-choice test where wrong answers come back", "High", "8", "Done"],
    ["EP-02 / SCRUM-29", "As a student, I want to see my scores and which notes to revise next", "High", "5", "Done"],
    ["EP-02 / SCRUM-30", "Test the API, DSA engine and UI at phone, tablet and laptop widths", "High", "3", "Done"],
    ["EP-02 / SCRUM-32", "Deploy frontend and backend to Vercel with Supabase PostgreSQL", "High", "3", "Done"],
    ["EP-02 / SCRUM-34", "Write the SE project report (SRS, SDS, Jira, testing)", "High", "5", "In Progress"],
], [3.2, 8.4, 1.8, 1.6, 2.0])
rep.h2("4.4 Sprint Planning and Sprint Creation")
rep.para("Sprints were created on the backlog with a name, dates and a goal, and items were dragged into them. Sprint length "
         "varied between five days and two weeks because it was fitted around our other course deadlines.", align="justify")
rep.table("Sprints", ["Sprint", "Duration", "Sprint Goal", "Selected Stories / Tasks", "Outcome"], [
    ["Sprint 0", "13–27 Nov", "Set up the project and workspace", "SCRUM-1, SCRUM-2, SCRUM-4", "Closed 10 Dec; two unused placeholder items returned to the backlog"],
    ["Sprint 1", "1–6 Dec", "Build the frontend, backend, database and core task management of v1", "SCRUM-3, 5, 6, 7, 18", "Built and deployed; all items Done; closed 10 Dec"],
    ["Sprint 2", "23–27 Nov", "Graph dependencies, topological sort, heap scheduling, cycle detection", "SCRUM-8 to SCRUM-11", "Code delivered in v1; all items Done; sprint started and closed in Jira on 10 Dec"],
    ["Sprint 3", "30 Nov–11 Dec", "Stack undo, linked-list history, integration testing, demo and documentation; then the v3 epic", "SCRUM-13 to 17, SCRUM-20 to 34", "v3 delivered; still active for the demo and report"],
], [1.7, 2.3, 5.2, 3.6, 4.2], size=8)
rep.figure(J + "jira_sprint3.png", "Sprint 3 in the Jira backlog with its dates, goal and selected items", 17)
rep.para("Figure 4.2 shows Sprint 3, the only open sprint, with its dates, goal, the first of its 20 work items and their "
         "statuses, due dates, estimates and assignees. The full list of v3 items is in Figure C.2.", align="justify")
rep.h2("4.5 Task Assignment and Scrum Board")
rep.para("Each item was assigned to the member who did the work: v1 items to Muhammad Areeb Khan, v3 items to Saad Aslam. "
         "Items moved through To Do, In Progress, In Review and Done. In Review meant the code was pushed and waiting for the "
         "other member to check it.", align="justify")
rep.figure(J + "jira_board.png", "Jira Scrum board for Sprint 3", 17)
rep.para("Figure 4.3 shows the board for Sprint 3, the only sprint still open, on 10 December 2026: nothing in To Do or "
         "In Review, two items in progress (the final demo and this report) and 18 items done.", align="justify")
rep.h2("4.6 Sprint Progress Tracking and Review")
rep.para("Progress was checked on the board and in the project summary, and each sprint ended with a review of the deployed "
         "version. Blocked work was raised in our group chat; the main blocker was the production database error on 9 "
         "December, which we tracked as SCRUM-33 until it was fixed. Being honest about our records: the v1 items stayed "
         "in In Review long after their code was merged, Sprint 2 was never formally started, and the v3 items were entered "
         "into Jira on 10 December from the commit history rather than on the days the work was done (their start and due "
         "dates match the real commit dates). On 10 December we checked every open v1 item against the code, added a comment "
         "to each naming the file that implements it, and moved it to Done. The same day we closed Sprints 0, 1 and 2; Sprint 2 "
         "had never been started, so it was started and closed at once. Two empty placeholder items made when the project was "
         "created went back to the backlog.", align="justify")
rep.figure(J + "jira_status.png", "Status overview from the Jira project summary", 14)
rep.para("Figure 4.4 shows the status of all 33 work items: 27 done, 3 in progress (the v3 epic, the demo and this report) "
         "and 3 in review (the unused placeholder items). Because sprints were not closed on time, Jira's sprint burndown "
         "and velocity reports have no useful data, so the status overview is the most accurate progress report we have.", align="justify")
rep.h2("4.7 Gantt Chart and Project Schedule")
rep.figure(D + "fig4_5_gantt.png", "Project Gantt chart, 13 November to 12 December 2026", 17)
rep.para("The Gantt chart (Figure 4.5) is built from the Jira dates and the Git commit history. Planning ran first, then the "
         "v1 build and its deployment. T-05 (grey) is the study planner that was replaced. From 7 December the tasks overlap "
         "heavily because requirements, build and testing of v3 happened within three days. The milestones mark the first "
         "commit, the two deployments and the report.", align="justify")
rep.table("Schedule", ["Task ID", "Activity", "Start Date", "End Date", "Duration", "Dependency", "Owner"], [
    ["T-01", "Concept, Jira setup and backlog (v1)", "13 Nov", "23 Nov", "11 days", "None", "M. Areeb Khan"],
    ["T-02", "Build v1 task-workflow app", "24 Nov", "30 Nov", "7 days", "T-01", "M. Areeb Khan"],
    ["T-03", "First deployment (Vercel + Neon)", "1 Dec", "2 Dec", "2 days", "T-02", "M. Areeb Khan"],
    ["T-04", "Simplify UI, themes, DSA in UI", "3 Dec", "4 Dec", "2 days", "T-03", "Saad Aslam"],
    ["T-05", "Study planner prototype (superseded)", "5 Dec", "7 Dec", "3 days", "T-04", "Saad Aslam"],
    ["T-06", "Requirements revision: slides to notes", "7 Dec", "8 Dec", "2 days", "T-05", "Both"],
    ["T-07", "Design and build v3", "8 Dec", "8 Dec", "1 day", "T-06", "Saad Aslam"],
    ["T-08", "Testing (API, DSA, browser)", "8 Dec", "9 Dec", "2 days", "T-07", "Saad Aslam"],
    ["T-09", "Deploy v3 (Vercel + Supabase)", "9 Dec", "9 Dec", "1 day", "T-08", "Saad Aslam"],
    ["T-10", "SE report and Jira evidence", "10 Dec", "12 Dec", "3 days", "T-09", "Both"],
], [1.4, 5.4, 1.8, 1.8, 1.6, 1.8, 3.2], size=8)
rep.h2("4.8 Milestones and Deliverables")
rep.table("Milestones", ["Milestone", "Target Date", "Deliverable / Evidence", "Status"], [
    ["M1 First commit", "24 Nov 2026", "Repository created (commit 'first commit')", "Achieved"],
    ["M2 v1 live", "2 Dec 2026", "v1 on Vercel with Neon database", "Achieved"],
    ["M3 v3 built", "8 Dec 2026", "Commit 6d58a76 'Rebuild FlowMind as a slides-to-study-notes app'", "Achieved"],
    ["M4 v3 live", "9 Dec 2026", "Live site on Vercel + Supabase; /health reports the database connected", "Achieved"],
    ["M5 Report submitted", "12 Dec 2026", "This report, the Jira project and the draw.io files", "In progress"],
], [3.6, 2.8, 8.4, 2.2])
rep.h2("4.9 Risks and Mitigation")
rep.table("Risks", ["Risk", "Likelihood", "Impact", "Mitigation / Response", "Owner"], [
    ["AI gives wrong or invented content", "Medium", "High", "Instruct the AI to use only the slides; fixed output schema; student can check against source.", "Saad Aslam"],
    ["OpenAI rate limits or cost", "Medium", "Medium", "Retry with back-off on rate limits; tests saved once and reused; sample note works without AI.", "Saad Aslam"],
    ["Requirements change late", "High", "High", "Short sprints; always keep a deployable version. (Happened on 7–8 Dec.)", "Both"],
    ["Free-tier limits (request size, sleep, trials)", "Medium", "Medium", "Read .pptx in the browser; 4 MB PDF cap; keep data small.", "Saad Aslam"],
    ["Secret keys leaked", "Low", "High", "Keys only in Vercel server variables; .env in .gitignore; scan diffs before pushing.", "Both"],
    ["Team member unavailable", "Medium", "Medium", "Work tracked in Jira and GitHub so the other member can continue.", "Both"],
], [3.6, 1.8, 1.5, 7.6, 2.5], size=8)
rep.h2("4.10 Project Management Summary")
rep.para("Jira kept the backlog, sprints and ownership in one place, and the board made it obvious what was waiting for "
         "review. The Gantt chart shows how the schedule compressed after the concept change. The main lesson is that our "
         "Jira records lagged behind the real work at times; closing items and sprints as soon as work is merged would make "
         "Jira's own reports usable next time.", align="justify")

# =====================================================================================  CHAPTER 5
rep.chapter_title("Chapter 5: Software Design Specification (SDS)")
rep.h2("5.1 Design Overview")
rep.para(
    "The design separates a thin client from a stateless API. The browser handles the interface, reads PowerPoint files and "
    "runs the test queue; the backend handles AI calls, storage, PDF export and the server-side data structures. Three "
    "decisions shaped the design: (1) all AI output must match fixed Pydantic schemas, so the rest of the code can trust its "
    "shape; (2) each data structure lives in one module with its own self-test; and (3) configuration comes only from "
    "environment variables, so the same code runs locally on SQLite and in production on PostgreSQL.", align="justify")
rep.h2("5.2 System Architecture")
rep.figure(D + "fig5_1_architecture.png", "FlowMind system architecture")
rep.para(
    "FlowMind is a three-tier web application (Figure 5.1). The presentation layer is a Next.js 16 / React 19 app with four "
    "pages. Its client logic calls the backend through a small fetch wrapper (api.ts) using REST and JSON over HTTPS. The "
    "application layer is a FastAPI app: main.py defines the routes and calls the DSA engine, the AI jobs (OpenAI Agents SDK "
    "with structured output, an input guardrail and a rate-limit retry), the document helpers (pypdf to read PDFs, fpdf2 to "
    "write them) and the data-access layer (SQLAlchemy). The data layer is PostgreSQL on Supabase in production and a SQLite "
    "file during development. GitHub holds the code; a push to the main branch makes Vercel rebuild both projects.", align="justify")
rep.h2("5.3 Database Design")
rep.figure(D + "fig5_2_erd.png", "Entity relationship diagram", 14)
rep.para(
    "The data model has two tables (Figure 5.2). study_notes stores each note. The generated notes and the saved test are "
    "stored as JSON text (notes_json, quiz_json) because they are always read and written as a whole, and their inner "
    "structure is enforced by the Pydantic models rather than by columns. source_text keeps the original slide text for "
    "search and for the AI tutor. quiz_attempts stores one row per finished test, linked to its note with a foreign key and "
    "ON DELETE CASCADE. Scores are computed from correct and total rather than stored, so the rounding rule lives in one place.", align="justify")
rep.h2("5.4 UML Diagrams")
rep.para("All diagrams were drawn in draw.io using the notation from the course notes on analysis modeling: actors outside a "
         "system boundary for use cases, name : Class objects with lifelines and activation bars for sequence diagrams, "
         "start and end dots with guarded decisions for activity diagrams, and three-part class boxes with visibility and "
         "multiplicities. The flow-oriented models (data flow diagrams, Level 0 and Level 1) and CRC cards are in Appendix B. "
         "The editable .drawio files are submitted with this report.", align="justify")
rep.h3("5.4.1 Use Case Diagram")
rep.figure(D + "fig5_3_usecase.png", "Use case diagram", 14.5)
rep.para("The Student is the only human actor; the OpenAI service is a secondary actor used by the three AI use cases. "
         "'Create study notes from slides' includes text extraction and AI generation. Downloading a PDF and asking the AI "
         "extend 'Read a note', Undo extends 'Delete a note', and the retry of wrong answers extends 'Take a test', which "
         "always includes generating (or loading) its questions.", align="justify")
rep.h3("5.4.2 Class Diagram")
rep.figure(D + "fig5_4_class.png", "Class diagram")
rep.para("Blue classes are database entities, green ones are the DSA structures written by us, yellow ones are the AI output "
         "schemas and orange is the AI module, marked «control» because it coordinates the work. Each class has three parts "
         "(name, attributes, operations), with + for public and - for private members, and every link shows its multiplicity "
         "at both ends. Filled diamonds are composition: a part cannot exist without its whole. ActivityLog is a singly linked list of ActivityNode objects with a tail "
         "pointer, so appending is O(1). UndoStack is a linked stack that keeps at most 20 items. InvertedIndex maps each word to the "
         "notes that contain it and how often. merge_sort and revise_next are functions in the algorithms module; revise_next "
         "uses Python's heapq min-heap. The Queue<T> class in the frontend holds Question objects during a test.", align="justify")
rep.h3("5.4.3 Sequence Diagram")
rep.figure(D + "fig5_5_sequence.png", "Sequence diagram – create study notes from a PowerPoint file")
rep.para("Figure 5.5 follows UC-01. The Student actor starts it, and each object is written as name : Class with a dashed "
         "lifeline and an activation bar while it is working. Messages are numbered (1, 1.1, 1.2, 1.2.1) to show which call "
         "happens inside which, and dashed arrows are returns. The PowerPoint file never leaves the browser (1.1); only its "
         "text is posted to /notes/generate (1.2). The alt frame has two parts: if the AI is set up and the call succeeds, the "
         "notes are saved and returned; [else] the backend returns 503 (no key) or 502 (AI error) and nothing is saved.", align="justify")
rep.h3("5.4.4 Activity Diagram")
rep.figure(D + "fig5_6_activity.png", "Activity (swimlane) diagram – take a test", 13)
rep.para("Figure 5.6 is an activity diagram drawn with swimlanes, one column for each party in UC-02, so it shows both "
         "the order of steps and who does each one; arrows that cross a lane line are hand-offs. The decision 'Quiz saved for note?' avoids paying for a new AI call on "
         "every attempt. The loop between 'Dequeue next question' and 'Queue empty?' is the retry queue: a wrong answer is "
         "enqueued again, so the test only ends when every question has been answered correctly once.", align="justify")
rep.h3("5.4.5 State Machine Diagram")
rep.figure(D + "fig5_7_state.png", "State machine diagram – StudyNote")
rep.para("A note is Generating while the AI works; if that fails, no note exists. It becomes Saved, then Quiz ready after the "
         "first test is opened. Delete moves it to Deleted, where a copy waits on the undo stack: Undo re-inserts it, and it "
         "is gone for good when it is pushed off the stack or the server restarts.", align="justify")
rep.h3("5.4.6 Component Diagram")
rep.figure(D + "fig5_8_component.png", "Component diagram")
rep.para("The frontend components depend on the API client, which requires the REST/JSON interface provided by the REST API "
         "component. Inside the backend the REST API depends on the DSA engine, AI jobs, documents and data access "
         "components; only AI jobs and data access talk to external systems.", align="justify")
rep.h3("5.4.7 Deployment Diagram")
rep.figure(D + "fig5_9_deployment.png", "Deployment diagram")
rep.para("The browser downloads the client bundle from the Vercel 'frontend' project and calls the Vercel 'backend' project "
         "directly. The backend runs as a Python serverless function and holds all secrets as environment variables. It "
         "connects to Supabase PostgreSQL over TLS through the connection pooler, and to OpenAI over HTTPS. Pushing to main on "
         "GitHub triggers a build of both projects.", align="justify")
rep.h2("5.5 User Interface Design / Wireframes")
rep.para("The interface uses a warm paper-like palette, one accent colour and numbered tabs (1 Create, 2 Notes, 3 Test, "
         "4 Progress) so the order of use is obvious. Each DSA feature is labelled in the UI with a small tag, as the DSA course "
         "asked. The screens below are from the live site.", align="justify")
rep.figure(S + "app_create.png", "Create screen – upload slides and choose a course", 13)
rep.para("The Create screen (Figure 5.10) takes a file or pasted text, a course and an optional title. The yellow card "
         "explains the four steps for first-time users.", align="justify")
rep.figure(S + "app_notes.png", "Notes screen – search, sort and course filter", 13)
rep.para("The Notes screen (Figure 5.11) has the full-text search (inverted index), the sort menu (merge sort) and course "
         "chips with counts. Each card shows the course, best score and source file.", align="justify")
rep.figure(S + "app_reader.png", "Note reader with PDF, delete and test actions", 13)
rep.para("The note reader (Figure 5.12) shows the summary first, then numbered sections, flip-card key terms and exam tips. "
         "From here the student can download a PDF, delete (with Undo) or start a test.", align="justify")
rep.figure(S + "app_test_wrong.png", "Test screen after a wrong answer", 13)
rep.para("In a test (Figure 5.13) the student sees at once which answer was right and why, and is told the question will come "
         "back. The queue counter at the top right shows how many questions are left.", align="justify")
rep.figure(S + "app_progress.png", "Progress screen", 13)
rep.para("The Progress screen (Figure 5.14) shows totals, the revise-next list from the min-heap, recent tests and the "
         "activity log from the linked list.", align="justify")
rep.h2("5.6 Design Decisions and Constraints")
rep.table("Design decisions", ["Decision", "Alternatives considered", "Reason"], [
    ["Read .pptx in the browser with JSZip", "Upload the file to the server", "Vercel limits request size; large decks would fail. Only text is sent."],
    ["Store notes and tests as JSON text", "Separate tables for sections, terms, questions", "Always read and written whole; simpler queries; schema enforced by Pydantic."],
    ["Structured AI output (Pydantic models)", "Free text parsed with regular expressions", "Guaranteed shape; failures are detected instead of shown to users."],
    ["Save the test after the first generation", "New AI questions every time", "Lower cost and comparable attempts; 'New questions' still available."],
    ["Own linked list, stack, index and merge sort", "Python built-ins and SQL ORDER BY / LIKE", "Required by the DSA course; each is small and unit-tested."],
    ["Undo stack in server memory", "Soft-delete column in the database", "Simple and shows a real stack; the cost is that undo history is lost on restart."],
    ["FastAPI + Next.js on Vercel", "Django monolith; Flask", "Typed API with automatic validation; free hosting for both parts."],
], [4.4, 4.6, 8.0], size=8)
rep.h2("5.7 SDS Summary")
rep.para("The design meets the functional requirements through four pages backed by a small REST API, and the non-functional "
         "ones through schema-checked AI output, server-only secrets, environment-based configuration and clear error codes. "
         "Every UML diagram matches the implemented code and the requirements in Chapter 2.", align="justify")

# =====================================================================================  CHAPTER 6
rep.chapter_title("Chapter 6: Software Testing")
rep.h2("6.1 Testing Objectives")
rep.para("Testing aimed to show that every 'Must' and 'Should' requirement works, that bad input is rejected safely, that "
         "the data structures behave correctly, and that the deployed site works end to end. The main quality risks were wrong "
         "scores, lost notes, secrets reaching the browser and the app failing when the AI is unavailable.", align="justify")
rep.h2("6.2 Testing Strategy and Levels")
rep.table("Testing levels", ["Testing Level / Type", "Purpose", "Performed? / Evidence"], [
    ["Unit testing", "Check each data structure and algorithm in isolation", "Yes – DSA self-test in algorithms.py (Figure E.2)"],
    ["Integration testing", "Check API routes with the real database layer and DSA engine", "Yes – 15 automated tests with FastAPI TestClient (Figure 6.1)"],
    ["System testing", "Use the deployed site end to end in a browser", "Yes – sample note, full test with a wrong answer, progress (Figures 5.10–5.14)"],
    ["Acceptance testing", "Check acceptance criteria of FR-01 to FR-15", "Partly – by the group against Table 2.3; no external users yet"],
    ["Security testing", "CORS allow-list, secrets not exposed", "Partly – TC-14 and code review; no penetration test"],
    ["Performance testing", "Response time of non-AI routes", "Partly – TC-15 on a local machine only"],
], [3.8, 6.4, 6.8])
rep.h2("6.3 Test Environment")
rep.bullets([
    "**Hardware / OS:** Windows 11 Pro laptop.",
    "**Backend:** Python 3 with FastAPI, SQLAlchemy, Pydantic; tests use FastAPI TestClient and a fresh SQLite database file, "
    "with AI switched off (OPENAI_MOCK_MODE=true) so no test calls OpenAI.",
    "**Frontend / system:** Google Chrome on the live site (Vercel frontend and backend, Supabase PostgreSQL).",
    "**Tools:** Git and GitHub, Jira, draw.io.",
])
rep.h2("6.4 Test Plan")
rep.bullets([
    "**Scope:** all REST routes, the DSA module and the four pages. AI quality is checked by reading results, not automatically.",
    "**Approach:** automated integration tests for the API, a self-test for DSA, and a scripted manual run in the browser.",
    "**Responsibilities:** Saad Aslam wrote and ran the tests; results were reviewed by the group.",
    "**Entry criteria:** code builds, backend starts, database reachable.",
    "**Exit criteria:** all test cases pass, or each failure has a bug report and a fix.",
    "**Schedule:** 8–9 December during development; final run on 10 December 2026.",
])
rep.h2("6.5 Test Cases")
TC = [
    ["TC-01", "NFR-04", "Fresh test database", "GET /health", "200, database connected", "200, database=connected", "Pass"],
    ["TC-02", "FR-03", "Empty database", "POST /notes/sample", "201, note with ≥ 3 sections", "201, 'Stacks and Queues', 4 sections", "Pass"],
    ["TC-03", "FR-05", "Sample note exists", "GET /notes?q=LIFO; then an unknown word", "Note found; then empty list", "Found note 1; unknown word → 0 notes", "Pass"],
    ["TC-04", "FR-06", "Two notes", "GET /notes with each sort; then sort=random", "200 for 4 sorts; 422 for invalid", "As expected", "Pass"],
    ["TC-05", "FR-08", "Note exists", "GET /notes/{id}/pdf?download=true", "PDF file as attachment", "200 application/pdf, 3,337 bytes", "Pass"],
    ["TC-06", "FR-10", "Note exists", "DELETE note; GET it; POST undo twice", "404 after delete; restored; second undo 409", "As expected", "Pass"],
    ["TC-07", "FR-11", "Sample note", "GET /notes/{id}/quiz", "8 questions, 4 options each", "8 questions, 4 options each", "Pass"],
    ["TC-08", "FR-13", "Note exists", "POST attempt 7/8; read note", "Best score 88%", "88%", "Pass"],
    ["TC-09", "FR-14", "Attempts saved", "GET /progress", "≤ 3 revise-next notes; activity list", "2 notes; 8 activity items", "Pass"],
    ["TC-10", "FR-13", "Note exists", "POST attempt 9/8 and 1/0", "422 for both", "422 for both", "Pass"],
    ["TC-11", "FR-02, NFR-05", "AI switched off", "POST /notes/generate with valid body", "503 with set-up message", "503 'The AI isn't set up yet…'", "Pass"],
    ["TC-12", "FR-01", "—", "Upload 4 MB+ PDF; upload .txt", "413; 422", "413; 422", "Pass"],
    ["TC-13", "NFR-05", "—", "GET /notes/99999", "404 Note not found", "404", "Pass"],
    ["TC-14", "NFR-02", "—", "OPTIONS from flowmind-app.vercel.app and evil.example.com", "First allowed, second no CORS header", "As expected", "Pass"],
    ["TC-15", "NFR-01", "Notes exist", "20 × GET /notes, timed", "Each < 500 ms", "Median 31 ms, max 37 ms", "Pass"],
    ["TC-16", "FR-12", "Live site, sample note", "Start test; answer Q1 wrong; finish others", "Q1 returns as 'Second try'", "Q1 returned; queue counter 1 left", "Pass"],
    ["TC-17", "FR-13", "Live site", "Finish test with 7 of 8 right first time", "88% on results and Progress", "88% on both", "Pass"],
    ["TC-18", "FR-14", "Live site after TC-17", "Open Progress", "Totals, revise next, recent test, activity", "All shown", "Pass"],
    ["TC-19", "NFR-06", "—", "python algorithms.py", "All self-tests pass", "'ALL DSA SELF-TESTS PASSED!'", "Pass"],
]
rep.table("Test cases", ["Test Case ID", "Related Req. ID", "Preconditions / Test Data", "Steps", "Expected Result", "Actual Result", "Status"],
          TC, [1.5, 1.7, 2.4, 3.4, 3.0, 3.4, 1.2], size=7.5)
rep.h2("6.6 Test Execution and Results")
rep.table("Test execution summary", ["Metric", "Count"], [
    ["Total test cases", "19"], ["Passed", "19"], ["Failed", "0"], ["Blocked / Not Run", "0"]], [8, 4])
rep.figure(E + "api_test_run.png", "Output of the automated API test run on 10 December 2026", 17)
rep.para("Figure 6.1 is the console output of the final run of the integration tests (TC-01 to TC-15). The first run that "
         "day had two failures caused by mistakes in our test script, not in FlowMind: the generate request was missing "
         "the source_kind field, and the CORS test used an origin that is only allowed through an environment variable on "
         "Vercel. Both tests were corrected and rerun. TC-16 to TC-18 were done by hand on the live site (Figures 5.13 and "
         "5.14), and TC-19 is shown in Figure E.2.", align="justify")
rep.h2("6.7 Defect / Bug Reports")
rep.table("Defects", ["Bug ID", "Description", "Severity", "Steps to Reproduce", "Status / Resolution"], [
    ["BUG-01", "Same test shown as 87% on one screen and 88% on another", "Medium", "Score 7 of 8, compare results page and note card", "Fixed (SCRUM-31): one percent() helper, float division in SQL"],
    ["BUG-02", "Deployed backend could not parse DATABASE_URL", "High", "Paste the connection string with quotes or a password containing special characters", "Fixed (SCRUM-33, commit c3c51e5): URL cleaned and password encoded; safe hint on /health"],
    ["BUG-03", "Course counts stayed old after delete or undo", "Low", "Delete a note, look at the course chips", "Fixed: courses reloaded with the notes on every change"],
    ["BUG-04", "Live frontend called 127.0.0.1 instead of the backend", "High", "Open the live site with NEXT_PUBLIC_API_URL unset", "Fixed: variable set in Vercel and frontend redeployed"],
    ["BUG-05", "v1 build failed on a React Flow TypeScript error", "High", "Run next build on v1", "Fixed by M. Areeb Khan (commit fdd38f7, 1 Dec)"],
    ["BUG-06", "v1 API blocked by CORS in production", "High", "Open the v1 site on Vercel", "Fixed by M. Areeb Khan (commit 0033bde, 2 Dec)"],
], [1.5, 4.4, 1.6, 4.4, 5.1], size=8)
rep.h2("6.8 Requirement-to-Test Coverage")
rep.para("Every 'Must' requirement (FR-01–03, FR-11–14, NFR-02, NFR-05) has at least one passing test case (see the RTM in "
         "Table 2.9). FR-04, FR-07, FR-09 and FR-15 were checked by hand only, because they are about display, and FR-09 "
         "depends on live AI output. NFR-03 (layout at three widths) was checked by hand during development. NFR-08 was "
         "reviewed in code but cannot be proven by a test, since AI output varies.", align="justify")
rep.h2("6.9 Testing Limitations")
rep.bullets([
    "Automated tests run with the AI switched off, so the quality of generated notes and questions is only judged by reading them.",
    "No external students tested the app; acceptance was judged by the group.",
    "Performance was measured locally; the live site adds network and serverless start-up time.",
    "There are no automated frontend tests; the browser checks were manual.",
    "Security testing was limited to CORS and code review.",
])
rep.h2("6.10 Testing Summary")
rep.para("All 19 test cases passed in the final run, and the six defects found during development are fixed. The tests "
         "show that FlowMind meets its acceptance criteria for the core flow. The weakest areas of evidence are AI output "
         "quality and real-user acceptance, which we would address first in a next version.", align="justify")

# =====================================================================================  CHAPTER 7
rep.chapter_title("Chapter 7: Conclusion and Future Work")
rep.h2("7.1 Project Summary")
rep.para("FlowMind turns lecture slides into study notes and practice tests and keeps track of how the student is doing. "
         "We reached this product through three iterations managed with Scrum in Jira, and the final version applies six "
         "data structures and algorithms in real features. The deliverables are the deployed web application, its source "
         "code on GitHub, the Jira project, the draw.io design models and this report.", align="justify")
rep.h2("7.2 Achievement of Objectives")
rep.table("Achievement of objectives", ["Objective ID", "Objective", "Achievement (Yes/Partial/No)", "Evidence / Explanation"], [
    ["OBJ-01", "Notes from .pptx, .pdf or text in one step", "Yes", "FR-01–03 implemented; TC-02, TC-11, TC-12; live site."],
    ["OBJ-02", "MCQ test with retry of wrong answers", "Yes", "TC-07, TC-16; Figure 5.13."],
    ["OBJ-03", "Scores, progress and revise-next list", "Yes", "TC-08, TC-09, TC-17, TC-18; Figure 5.14."],
    ["OBJ-04", "At least five DSA structures in real features", "Yes", "Six used: linked list, stack, inverted index, merge sort, min-heap, queue; TC-19."],
    ["OBJ-05", "Managed in Jira and deployed publicly", "Partial", "Jira used throughout and site live, but Jira statuses and sprints were not always updated on time (Section 4.6)."],
], [1.8, 5.2, 2.6, 7.4])
rep.h2("7.3 Project Limitations")
rep.bullets([
    "No user accounts: everyone who opens the site shares the same notes.",
    "The undo stack and activity log are kept in server memory and are lost when the serverless function restarts.",
    "Scanned PDFs and images cannot be read, because there is no OCR.",
    "Notes can only be as good as the AI output; there is no way to edit a generated note.",
    "Testing with real students outside the group has not been done.",
])
rep.h2("7.4 Future Enhancements")
rep.bullets([
    "Sign-in (for example Supabase Auth) with row-level security, so each student has private notes.",
    "Spaced repetition: schedule each note's next test from past scores instead of a simple revise-next list.",
    "Edit and highlight notes, and let students flag a wrong AI statement.",
    "OCR for scanned slides and support for Word documents.",
    "Store undo history and activity in the database so they survive restarts.",
    "A short user study with classmates to measure whether test scores improve.",
])
rep.h2("7.5 Final Conclusion")
rep.para("FlowMind shows that a small team can build a focused, useful study tool by combining an LLM with simple, well-tested "
         "data structures and an iterative process. The two concept changes cost us time, but they are the reason the final "
         "product addresses a problem we and our classmates actually have.", align="justify")

# =====================================================================================  REFERENCES
rep.chapter_title("References", numbered=False)
refs = [
    "[1] J. Dunlosky, K. A. Rawson, E. J. Marsh, M. J. Nathan and D. T. Willingham, “Improving students’ learning with effective learning techniques,” Psychological Science in the Public Interest, vol. 14, no. 1, pp. 4–58, 2013. doi: 10.1177/1529100612453266.",
    "[2] H. L. Roediger and J. D. Karpicke, “Test-enhanced learning: Taking memory tests improves long-term retention,” Psychological Science, vol. 17, no. 3, pp. 249–255, 2006. doi: 10.1111/j.1467-9280.2006.01693.x.",
    "[3] K. Schwaber and J. Sutherland, “The Scrum Guide,” Scrum.org, Nov. 2020. [Online]. Available: https://scrumguides.org/scrum-guide.html",
    "[4] I. Sommerville, Software Engineering, 10th ed. Boston, MA, USA: Pearson, 2016.",
    "[5] ISO/IEC/IEEE 29148:2018, Systems and software engineering — Life cycle processes — Requirements engineering. Geneva: ISO, 2018.",
    "[6] T. H. Cormen, C. E. Leiserson, R. L. Rivest and C. Stein, Introduction to Algorithms, 4th ed. Cambridge, MA, USA: MIT Press, 2022.",
    "[7] Object Management Group, “Unified Modeling Language, Version 2.5.1,” Dec. 2017. [Online]. Available: https://www.omg.org/spec/UML/2.5.1",
    "[8] FastAPI documentation. [Online]. Available: https://fastapi.tiangolo.com/",
    "[9] Next.js documentation, Vercel. [Online]. Available: https://nextjs.org/docs",
    "[10] OpenAI Agents SDK documentation. [Online]. Available: https://openai.github.io/openai-agents-python/",
    "[11] Atlassian, “Jira Software documentation.” [Online]. Available: https://support.atlassian.com/jira-software-cloud/",
    "[12] SQLAlchemy 2.0 documentation. [Online]. Available: https://docs.sqlalchemy.org/",
    "[13] Supabase documentation. [Online]. Available: https://supabase.com/docs",
]
for r in refs:
    p = rep.para(r, size=9.5, after=4)
    p.paragraph_format.left_indent = Cm(0.9); p.paragraph_format.first_line_indent = Cm(-0.9)

# =====================================================================================  APPENDICES
rep.chapter_title("Appendices", numbered=False)
rep.chapter = "A"
rep.h2("Appendix A: Supporting Requirements Evidence")
rep.para("The requirements evolved through three working versions. The Git history below is the evidence of each iteration "
         "and of the review decisions described in Section 2.11.", align="justify")
rep.table("Commit history used as requirements evidence", ["Date", "Author", "Commit"], [
    ["24 Nov 2026", "Muhammad Areeb Khan", "first commit"],
    ["1 Dec 2026", "Muhammad Areeb Khan", "Prepare FlowMind for deployment; fix React Flow build error; connect backend to Neon PostgreSQL"],
    ["2 Dec 2026", "Muhammad Areeb Khan", "Fix CORS for production; add project documentation"],
    ["4 Dec 2026", "Saad Aslam", "Simplify UI flow, show DSA features in the UI; add colour themes"],
    ["7 Dec 2026", "Saad Aslam", "Study planner with AI study coach; student workspace (superseded)"],
    ["8 Dec 2026", "Saad Aslam", "Rebuild FlowMind as a slides-to-study-notes app (6d58a76)"],
    ["9 Dec 2026", "Saad Aslam", "Read DATABASE_URL more forgivingly and explain database errors (c3c51e5)"],
], [2.6, 4.0, 10.4])
rep.chapter = "B"
rep.h2("Appendix B: Additional UML / Design Material")
rep.table("REST API endpoints", ["Method", "Path", "Purpose"], [
    ["GET", "/health, /status", "Database and AI status"], ["POST", "/notes/extract-pdf", "Read text from a PDF (≤ 4 MB)"],
    ["POST", "/notes/generate", "AI study notes from text"], ["POST", "/notes/sample", "Create the sample note"],
    ["GET", "/courses", "Courses with note counts (merge sort)"], ["GET", "/notes?course=&q=&sort=", "List, search (inverted index) and sort (merge sort)"],
    ["GET", "/notes/{id}", "One note"], ["GET", "/notes/{id}/pdf?download=", "Note as PDF"],
    ["DELETE", "/notes/{id}", "Delete (push to undo stack)"], ["POST", "/notes/undo-delete", "Undo (pop from stack)"],
    ["POST", "/notes/{id}/ask", "AI tutor answer"], ["GET", "/notes/{id}/quiz?fresh=", "Saved or new test"],
    ["POST", "/notes/{id}/attempts", "Save a finished test"], ["GET", "/progress", "Totals, revise next (min-heap), activity (linked list)"],
], [2.0, 5.6, 9.4])
rep.h3("Data Flow Diagram – Level 0 (Context)")
rep.appendix_figure(D + "figB_dfd0.png", "Data flow diagram, Level 0 (context diagram)", "B", 16.5)
rep.para("Level 0 shows FlowMind as a single process with the two external entities that exchange data with it: the "
         "Student and the OpenAI API. Every arrow is labelled with the data it carries. As the notation requires, no data "
         "stores appear at this level.", align="justify")
rep.h3("Data Flow Diagram – Level 1")
rep.appendix_figure(D + "figB_dfd1.png", "Data flow diagram, Level 1", "B", 17)
rep.para("Level 1 opens the system into five processes: 1.0 read slide text, 2.0 generate notes, 3.0 find, read and ask "
         "about notes, 4.0 run a test and 5.0 track progress. The two data stores are the database tables study_notes (D1) "
         "and quiz_attempts (D2). The diagram is balanced with Level 0: the same external entities appear, and every data "
         "flow into or out of the system at Level 0 appears here as well.", align="justify")
rep.h3("CRC Cards")
rep.appendix_figure(D + "figB_crc.png", "CRC cards for the main classes", "B", 16.5)
rep.para("Each CRC card names one class, lists what it is responsible for on the left and the classes that help it on "
         "the right. They summarise the same classes as the class diagram (Figure 5.4) from the point of view of their jobs.", align="justify")
rep.para("The draw.io source of every diagram (fig3_1_process.drawio to fig5_9_deployment.drawio, and figB_dfd0.drawio, "
         "figB_dfd1.drawio and figB_crc.drawio) is included in the submission folder 'diagrams'.", align="justify")
rep.h2("Appendix C: Jira Evidence")
rep.appendix_figure(J + "jira_sprint1.png", "Sprint 1 in the backlog with goal, dates, estimates and assignees (captured before the 10 Dec status update)", "C", 14.5)
rep.appendix_figure(J + "jira_issues.png", "Work items under epic SCRUM-19, all assigned to Saad Aslam and marked Done", "C", 17)
rep.appendix_figure(J + "jira_sprint2.png", "Sprint 2 (v1 DSA features) in the backlog (captured before the 10 Dec status update)", "C", 14.5)
rep.appendix_figure(J + "jira_issue.png", "Work item SCRUM-28 with description, status, priority and parent epic", "C", 15)
rep.appendix_figure(J + "jira_timeline.png", "Timeline view showing epic SCRUM-19 and its child items", "C", 15)
rep.h2("Appendix D: Gantt Chart (Full Size)")
rep.para("The Gantt chart in Figure 4.5 is reproduced here at full page width; the editable file is fig4_5_gantt.drawio.", align="justify")
rep.appendix_figure(D + "fig4_5_gantt.png", "Gantt chart, full size", "D", 17.4)
rep.h2("Appendix E: Test Evidence")
rep.appendix_figure(S + "app_results.png", "Result screen on the live site after TC-17: 7 of 8 right first time, 88%", "E", 13)
rep.appendix_figure(E + "dsa_selftest.png", "Output of the DSA self-test (TC-19)", "E", 16)
rep.para("The test script is report/evidence/api_tests.py in the repository and can be rerun from the backend folder.", align="justify")
rep.chapter = "F"
rep.h2("Appendix F: Contribution Statement")
rep.table("Contribution statement", ["Member Name / ID", "Requirements", "Design", "Jira / Planning", "Testing", "Documentation"], [
    ["Saad Aslam / [ID]", "v2 and v3 requirements; review changes", "v3 architecture, UI, DSA engine, AI design, UML diagrams", "v3 epic and work items; Sprint 3", "API, DSA and browser tests; bug fixes", "README; this report"],
    ["Muhammad Areeb Khan / [ID]", "v1 backlog and user stories", "v1 frontend, backend and graph features", "Jira project setup, Sprints 0–2", "v1 build and deployment fixes", "v1 project documentation"],
], [3.2, 2.8, 3.6, 2.6, 2.6, 2.2], size=8)

rep.save(R + "/FlowMind_SE_Project_Report.docx")
print("saved")
