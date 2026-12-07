# Diagrams

This directory stores exported high-resolution images (PNG) for all diagrams referenced in the SERS report:

| File | Figure | Section & Owner | Description |
| :--- | :---: | :--- | :--- |
| `burndown-chart.png` | Fig. 3.1 | Sec. 3 (Leader) | Simulated 14-day Scrum Burndown Chart (42 → 0 Story Points) |
| `Sequence diagram.png` | Fig. 4.1 | Sec. 4 (TV2) | Event creation flow with optional reminder scheduling (`US1 / FR2 / FR6`) |
| `State machine diagram.png` | Fig. 4.2 | Sec. 4 (TV2) | Full `EventStatus` lifecycle (`CREATED → SCHEDULED → NOTIFIED → COMPLETED / CANCELLED`) |
| `Class diagram.png` | Fig. 4.3 | Sec. 4 (TV2) | Domain, Service, and Repository packages aligned with `src/sers/` |
| `Architecture Diagram.drawio.png` | Fig. 5.1 | Sec. 5 (TV3) | 4-Layer Architecture diagram (Presentation, Business Logic, Data Access, Infrastructure) |

## Conventions
- UML diagrams (authored in Visual Paradigm) use `camelCase` method names (`scheduleReminder`), corresponding to PEP 8 `snake_case` names (`schedule_reminder`) in `src/sers/`.
- All diagrams are embedded directly in `docs/03-process-model-planning.md`, `docs/04-system-modeling.md`, and `docs/05-architecture-design.md`.
