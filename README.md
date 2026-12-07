# Smart Event Reminder System (SERS)
**Mini Software Engineering Project** — Deadline: **December 12, 2026**

## Team Members
| No. | Student ID | Full Name | GitHub | Role & Ownership |
| :---: | :--- | :--- | :--- | :--- |
| 1 | 2413468 | Huỳnh Tấn Tiến | `@Tien30032006` | **Leader** — System Description (Sec. 1), Process Model & Planning (Sec. 3), Final PDF Compilation |
| 2 | 2412278 | Trần Trung Nghĩa | `@NghiaTran-Billy` | **TV1** — Requirements Engineering (Sec. 2) |
| 3 | 2413477 | Lương Hoàng Vĩnh Tiến | `@Vinh-Tien-hcmut` | **TV2** — System Modeling / UML Diagrams (Sec. 4) |
| 4 | 2412900 | Nguyễn Anh Quân | `@QuanNguyenCS` | **TV3** — Architecture Design (Sec. 5) & Reflection (Sec. 8) |
| 5 | 2410078 | Huỳnh Hoàng Anh | `@hoanganh1105` | **TV4** — Implementation & Code Quality (Sec. 6) & Testing/QA (Sec. 7) |

## Repository Structure
```text
SERS-Mini-Project/
├── README.md                              # Project overview & collaboration workflow
├── .gitignore
├── pytest.ini
├── requirements.txt
├── docs/                                  # Complete English report sections (Sections 1–8)
│   ├── 01-system-description.md           # Leader
│   ├── 02-requirements-engineering.md     # TV1 (3 pts)
│   ├── 03-process-model-planning.md       # Leader (2 pts)
│   ├── 04-system-modeling.md              # TV2 (4 pts)
│   ├── 05-architecture-design.md          # TV3 (3 pts)
│   ├── 06-implementation-code-quality.md  # TV4 (3 pts)
│   ├── 07-testing-qa.md                   # TV4 (3 pts)
│   └── 08-reflection-retrospective.md     # TV3 + All Members (2 pts)
├── diagrams/                              # Exported diagrams (Burndown, Sequence, State, Class, Architecture)
├── src/sers/                              # Clean sample implementation (TV4)
├── tests/                                 # Automated pytest suite (40 tests, 99% coverage — TV4)
└── report/                                # Final compiled PDF report (8–10 pages)
```

## Running the Automated Test Suite
```bash
pip install -r requirements.txt
pytest --cov=src/sers
```
