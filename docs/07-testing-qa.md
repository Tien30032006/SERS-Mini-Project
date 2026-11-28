# 7. Software Testing & Quality Assurance
> **Phụ trách:** TV4 *(3 điểm — Độ dài dự kiến: 1 trang)*

## 7.1 Phạm vi kiểm thử
- **Các chức năng / User Stories được chọn:** ...

## 7.2 Test Plan ngắn gọn
- **Objective (Mục tiêu):** ...
- **Test Level:** Unit / Integration / System
- **Test Method:** Black-box / White-box

## 7.3 Test Cases (Tối thiểu 3 Test Cases theo mẫu)
| Test ID | Description | Input | Expected Output | Test Type |
| :--- | :--- | :--- | :--- | :--- |
| **T1** | Create event with valid data | Title="Meeting", Date="2026-12-10" | Event saved successfully | Black-box |
| **T2** | Add event with missing title | Empty title | Error message displayed | Black-box |
| **T3** | Reminder delivery | Event=10:00, Now=09:59 | Notification triggered | System |

## 7.4 Test Evidence / Automation *(Tùy chọn)*
- Mô tả cách tự động hóa kiểm thử (ví dụ: dùng `pytest` / `jest`) hoặc đính kèm kết quả chạy test trong `../tests/`.
