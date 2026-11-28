# 7. Software Testing & Quality Assurance
> **Owner:** TV4 *(3 points — Expected length: 1 page)*

## 7.1 Testing Scope
- **Selected Functions / User Stories:** ...

## 7.2 Short Test Plan
- **Objective:** ...
- **Test Level:** Unit / Integration / System
- **Test Method:** Black-box / White-box

## 7.3 Test Cases (At least 3 Test Cases)
| Test ID | Description | Input | Expected Output | Test Type |
| :--- | :--- | :--- | :--- | :--- |
| **T1** | Create event with valid data | Title="Meeting", Date="2026-12-10" | Event saved successfully | Black-box |
| **T2** | Add event with missing title | Empty title | Error message displayed | Black-box |
| **T3** | Reminder delivery | Event=10:00, Now=09:59 | Notification triggered | System |

## 7.4 Test Evidence / Automation *(Optional)*
- Describe how automated testing can be implemented (e.g., `pytest` / `jest`) or attach test execution output from `../tests/`.
