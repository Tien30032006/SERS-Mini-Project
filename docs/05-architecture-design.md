# 5. Architecture Design
> **Phụ trách:** TV3 *(3 điểm — Độ dài dự kiến: 1 trang)*

## 5.1 Mẫu kiến trúc được chọn
- **Architectural Pattern:** *(Chọn 1: Layered Architecture / MVC / Client-Server)*

## 5.2 High-Level Architecture / Component Diagram
```mermaid
flowchart LR
    UI["Presentation Layer (UI)"] --> BLL["Business Logic Layer (Event & Reminder Service)"]
    BLL --> DAL["Data Access Layer (Mock / Repository)"]
    BLL --> NOTIF["Notification Service"]
```
*(Khuyến khích xuất ảnh sơ đồ rõ nét vào `../diagrams/`)*

## 5.3 Giải thích kiến trúc
- **Vai trò từng tầng / thành phần:**
  - ...
- **Luồng dữ liệu (Data Flow):**
  - ...
- **Lý do kiến trúc này phù hợp với SERS:**
  - ...

## 5.4 Đề xuất Technology Stack *(Tùy chọn)*
- Frontend: ...
- Backend: ...
- Database / Storage: ...
