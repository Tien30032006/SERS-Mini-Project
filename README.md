# Smart Event Reminder System (SERS)
**Mini Software Engineering Project** — Deadline: **December 12, 2026**

## Team Members
| No. | Student ID | Full Name | GitHub | Role |
| :---: | :--- | :--- | :--- | :--- |
| 1 | 2413468 | Huỳnh Tấn Tiến | `@Tien30032006` | **Leader** |
| 2 | 2412900 | Nguyễn Anh Quân | `@QuanNguyenCS` | *TBD (TV1–TV4)* |
| 3 | 2413477 | Lương Hoàng Vĩnh Tiến | `@Vinh-Tien-hcmut` | *TBD (TV1–TV4)* |
| 4 | 2412278 | Trần Trung Nghĩa | `@NghiaTran-Billy` | *TBD (TV1–TV4)* |
| 5 | 2410078 | Huỳnh Hoàng Anh | `@hoanganh1105` | *TBD (TV1–TV4)* |

## Repository Structure
```text
SERS-Mini-Project/
├── README.md                              # Project overview & collaboration workflow
├── .gitignore
├── docs/                                  # Report sections split by role to avoid conflicts
│   ├── 01-system-description.md           # Leader
│   ├── 02-requirements-engineering.md     # TV1 (3 pts)
│   ├── 03-process-model-planning.md       # Leader (2 pts)
│   ├── 04-system-modeling.md              # TV2 (4 pts)
│   ├── 05-architecture-design.md          # TV3 (3 pts)
│   ├── 06-implementation-code-quality.md  # TV4 (3 pts)
│   ├── 07-testing-qa.md                   # TV4 (3 pts)
│   └── 08-reflection-retrospective.md     # TV3 + All Members (2 pts)
├── diagrams/                              # Diagram sources and exported images (.png, .svg, .drawio, .puml)
├── src/                                   # Sample implementation (~100–150 lines) & refactored code (TV4)
├── tests/                                 # Test scripts / test evidence (TV4)
└── report/                                # Final compiled PDF report (8–10 pages)
```

## Collaboration Workflow
1. Each member works on their assigned section/branch (e.g., `feat/tv1-requirements`, `feat/tv2-uml`) or directly on their dedicated file under `docs/`.
2. Keep entity, class, and method names consistent across `TV1` (Requirements) ↔ `TV2` (UML) ↔ `TV3` (Architecture) ↔ `TV4` (Code & Testing).
3. All members peer-review `TV4`'s sample code via Pull Request comments to document **Code Inspection** in `docs/06-implementation-code-quality.md`.
4. Hold a brief **Start / Stop / Continue** retrospective meeting at the end of the project for `TV3` to compile into `docs/08-reflection-retrospective.md`.
5. `Leader` compiles all sections into `report/SERS_Final_Report.pdf` (8–10 pages) before **December 12, 2026**.
