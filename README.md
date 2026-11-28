# Smart Event Reminder System (SERS)
**Mini Software Engineering Project** — Deadline: **12/12/2026**

## Thành viên nhóm
| STT | MSSV | Họ và tên | Vai trò |
| :---: | :--- | :--- | :--- |
| 1 | 2413468 | Huỳnh Tấn Tiến | **Leader** |
| 2 | 2412900 | Nguyễn Anh Quân | *Chờ chọn (TV1–TV4)* |
| 3 | 2413477 | Lương Hoàng Vĩnh Tiến | *Chờ chọn (TV1–TV4)* |
| 4 | 2412278 | Trần Trung Nghĩa | *Chờ chọn (TV1–TV4)* |
| 5 | 2410078 | Huỳnh Hoàng Anh | *Chờ chọn (TV1–TV4)* |

## Cấu trúc Repo
```text
MR/
├── README.md                              # Tổng quan dự án & hướng dẫn làm việc
├── Phan_Cong_Cong_Viec_SERS.docx          # File phân công chi tiết cho nhóm chọn TV1–TV4
├── .gitignore
├── docs/                                  # Nội dung báo cáo tách theo từng mục (tránh conflict)
│   ├── 01-system-description.md           # Leader
│   ├── 02-requirements-engineering.md     # TV1 (3 điểm)
│   ├── 03-process-model-planning.md       # Leader (2 điểm)
│   ├── 04-system-modeling.md              # TV2 (4 điểm)
│   ├── 05-architecture-design.md          # TV3 (3 điểm)
│   ├── 06-implementation-code-quality.md  # TV4 (3 điểm)
│   ├── 07-testing-qa.md                   # TV4 (3 điểm)
│   └── 08-reflection-retrospective.md     # TV3 tổng hợp + cả nhóm (2 điểm)
├── diagrams/                              # Chứa file ảnh/source sơ đồ (.png, .svg, .drawio, .puml)
├── src/                                   # Code mẫu (~100–150 dòng) & bản refactor (TV4)
├── tests/                                 # Script/minh chứng kiểm thử (TV4)
└── report/                                # File báo cáo tổng hợp cuối cùng (PDF 8–10 trang)
```

## Quy trình làm việc gợi ý
1. Mỗi thành viên tạo branch riêng (ví dụ: `feat/tv1-requirements`, `feat/tv2-uml`, ...) hoặc chỉnh trực tiếp trên file được phân công trong `docs/`.
2. Thống nhất **tên thực thể / class / hàm** giữa `TV1` (Requirements) ↔ `TV2` (UML) ↔ `TV3` (Architecture) ↔ `TV4` (Code & Test).
3. Cả nhóm review chéo code của `TV4` để hoàn thành phần **Code Inspection** trong `docs/06-implementation-code-quality.md`.
4. Họp nhanh cuối dự án theo khung **Start / Stop / Continue** để `TV3` tổng hợp vào `docs/08-reflection-retrospective.md`.
5. `Leader` tổng hợp toàn bộ vào `report/` và xuất **1 file PDF duy nhất (8–10 trang)** trước **12/12/2026**.
