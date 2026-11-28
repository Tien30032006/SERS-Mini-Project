# 5. Architecture Design
> **Owner:** TV3 *(3 points — Expected length: 1 page)*

## 5.1 Selected Architectural Pattern
- **Architectural Pattern:** *(Select one: Layered Architecture / MVC / Client-Server)*

## 5.2 High-Level Architecture / Component Diagram
```mermaid
flowchart LR
    UI["Presentation Layer (UI)"] --> BLL["Business Logic Layer (Event & Reminder Service)"]
    BLL --> DAL["Data Access Layer (Mock / Repository)"]
    BLL --> NOTIF["Notification Service"]
```
*(Export a clean diagram image to `../diagrams/architecture-diagram.png`)*

## 5.3 Architecture Explanation
- **Role of each layer/component:**
  - ...
- **Data flow between components:**
  - ...
- **Why this architecture fits SERS:**
  - ...

## 5.4 Suggested Technology Stack *(Optional)*
- **Frontend:** ...
- **Backend:** ...
- **Database / Storage:** ...
