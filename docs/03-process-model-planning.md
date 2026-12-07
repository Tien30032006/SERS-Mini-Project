# 3. Process Model & Planning
> **Owner:** Leader – Huỳnh Tấn Tiến (`2413468`) *(2 points — Expected length: 1–2 pages)*

## 3.1 Selected Process Model: Scrum
Our team selected **Scrum** to plan and manage the Smart Event Reminder System (SERS) project over our two-week timeline (**November 28 – December 12, 2026**).

### Justification
- **Alignment with Project Objectives:** The assignment emphasizes Agile methods, User Stories, and MoSCoW prioritization. Scrum connects these directly to a prioritized **Product Backlog** and time-boxed **Sprint Backlogs**.
- **Fit for Team Size and Timeline:** With 5 members and 14 days, splitting the work into **two 1-week sprints** keeps tasks small, transparent, and parallelizable without heavy upfront bureaucracy.
- **Early Consistency Checks:** Short sprint reviews and check-ins allow the team to align class names, method signatures, and event states across Requirements (TV1), UML Diagrams (TV2), Architecture (TV3), and Code/Tests (TV4) before final integration.
- **Risk Control:** By delivering Must-have items (`FR1–FR7`, `US1–US5`) first and deferring optional features (`FR9–FR10`), the team guarantees a complete, high-quality report well before the deadline.

---

## 3.2 Product Backlog & Planning Poker Estimation (0–21 Scale)
Effort was estimated by the team using **Planning Poker** on the modified Fibonacci scale (`0, 1, 2, 3, 5, 8, 13, 21`). Total planned effort is **42 Story Points**.

| ID | Backlog Item | Linked Req / US | MoSCoW | Story Points | Target Sprint | Owner |
| :---: | :--- | :--- | :---: | :---: | :---: | :--- |
| **PB1** | Define System Description, repo skeleton & Scrum plan | Scope, Process | Must | 3 | Sprint 1 | Leader |
| **PB2** | Elicit Stakeholders, FR1–FR10, NFR1–NFR5, US1–US8 & MoSCoW | FR1–FR10, US1–US8 | Must | 8 | Sprint 1 | TV1 |
| **PB3** | Create UML Diagrams (Sequence, State, Class) & align signatures | FR2, FR6–FR8 | Must | 8 | Sprint 1 | TV2 |
| **PB4** | Design 4-Layer Architecture, Component Diagram & Tech Stack | NFR1–NFR5 | Must | 5 | Sprint 1 | TV3 |
| **PB5** | Implement core sample code (`src/sers/`: Create Event & Reminder) | FR2, FR4, FR6–FR8 | Must | 8 | Sprint 2 | TV4 |
| **PB6** | Conduct Peer Code Inspection & refactor 2 code smells | NFR5 | Must | 3 | Sprint 2 | TV4 + All |
| **PB7** | Write Test Plan, Test Cases (`T1–T10`) & automated `pytest` suite | US1, US3, US5–US6 | Must | 5 | Sprint 2 | TV4 |
| **PB8** | Hold Start/Stop/Continue Retrospective & compile final PDF (8–10 pp.) | Reflection, Final | Must | 2 | Sprint 2 | TV3 + Leader |
| **Total** | | | | **42** | **2 Sprints** | **5 Members** |

---

## 3.3 Sprint Backlogs

### Sprint 1 (Nov 28 – Dec 05, 2026 — 24 Story Points)
*Sprint Goal: Finalize requirements, UML models, and layered architecture with unified naming.*
- **PB1 (3 pts):** Set up GitHub repository, assign roles (`Leader`, `TV1–TV4`), and draft Section 1 & Scrum plan.
- **PB2 (8 pts):** Complete Section 2 (Stakeholders, 10 FRs, 5 NFRs, 8 User Stories with Acceptance Criteria, MoSCoW, Traceability Matrix).
- **PB3 (8 pts):** Draw Sequence Diagram (Fig. 4.1), State Machine Diagram (Fig. 4.2), and Class Diagram (Fig. 4.3).
- **PB4 (5 pts):** Design 4-Layer Architecture (Fig. 5.1), document layer roles, data flows, and tech stack.

### Sprint 2 (Dec 06 – Dec 12, 2026 — 18 Story Points)
*Sprint Goal: Deliver clean sample code, peer code inspection, automated tests, retrospective, and final PDF.*
- **PB5 (8 pts):** Implement `src/sers/` (`models.py`, `validation.py`, `repositories.py`, `services.py`, `exceptions.py`) matching Class Diagram signatures.
- **PB6 (3 pts):** Peer-review Pull Request (`feat/tv4-code`), log 5 inspection findings, and document 2 refactorings.
- **PB7 (5 pts):** Document Test Plan and `T1–T10`, execute 40 `pytest` cases achieving 99% coverage.
- **PB8 (2 pts):** Conduct Sprint Retrospective (Start/Stop/Continue), verify diagram/doc consistency, and export final PDF report.

---

## 3.4 Simulated Burndown Chart (14-Day Project Timeline)
![Fig. 3.1 – Simulated Scrum Burndown Chart](../diagrams/burndown-chart.png)

*Figure 3.1: Simulated Scrum Burndown Chart tracking ideal vs. actual remaining Story Points (42 → 0) across Sprint 1 (Days 0–7) and Sprint 2 (Days 8–14). A minor mid-sprint lag during UML/code alignment (Days 4–6) was recovered after the Sprint 1 review.*
