# PreDrive AI — Hệ thống Giám sát Buồn ngủ & Điều hành Đội xe

**PreDrive AI** là nền tảng giám sát dấu hiệu buồn ngủ và mất tập trung theo thời gian thực dành cho tài xế ô tô (xe khách, xe tải, container), gồm 3 phân hệ hoạt động đồng bộ:

1. **App Tài xế (`frontend/` + `PreDrive-debug.apk`):** Chạy AI trực tiếp trên điện thoại (**On-Device AI** bằng MediaPipe FaceLandmarker WASM, không gửi video thô về máy chủ), giao diện tối giản kèm linh vật **Vẹt xanh**, chuông báo động tại cabin và hàng đợi offline tự đồng bộ bù khi có mạng lại.
2. **Máy chủ & Cơ sở dữ liệu (`backend/`):** FastAPI + SQLAlchemy 2.0 + SQLite WAL (hỗ trợ chuyển PostgreSQL qua `DATABASE_URL`) với 9 bảng quan hệ chuẩn, xác thực JWT (Argon2id), phân quyền 3 vai trò, luồng thời gian thực **SSE** và watchdog phát hiện mất kết nối.
3. **Web Điều hành (`admin-web/`):** Giao diện cho **Quản lý** và **Người trực ban** theo dõi đội xe trực tuyến, nhận chuông & **Web Notification** khi ẩn tab, bấm 1 chạm **Gọi (`tel:`) / Nhắn Zalo (`zalo.me`)**, ghi nhận *"Đã liên hệ"*, tra cứu lịch sử, thống kê và tạo tài khoản tài xế / mã ghép xe.

> **Lưu ý an toàn & quyền riêng tư:** PreDrive AI là dự án nghiên cứu hỗ trợ cảnh báo, không thay thế sự tỉnh táo và tuân thủ luật giao thông của tài xế. Hệ thống mặc định **không lưu và không truyền video khuôn mặt thô** về máy chủ.

---

## 1. Tài khoản mẫu có sẵn (sau khi khởi chạy Backend)

Khi chạy Backend lần đầu trên database trống, hệ thống tự tạo file `backend/predrive.db` kèm dữ liệu mẫu 30 ngày:

| Vai trò | Tên đăng nhập | Mật khẩu | Dùng ở đâu | Quyền hạn |
|---|---|---|---|---|
| **Quản lý (`manager`)** | `quanly` | `quanly123` | Web Admin (`:5174`) | Toàn quyền: giám sát live, Gọi/Zalo, xác nhận liên hệ, thêm tài xế, tạo mã ghép xe, sửa cài đặt |
| **Người trực (`dispatcher`)** | `trucban` | `trucban123` | Web Admin (`:5174`) | Giám sát live, Gọi/Zalo, xác nhận *"Đã liên hệ"*, xem lịch sử/thống kê *(ẩn mục Cài đặt & Tạo tài xế)* |
| **Tài xế (`driver`)** | `taixe001` .. `taixe005` | `taixe123` | App Tài xế (APK / `:5173`) | Đăng nhập, ghép xe bằng mã `GHEPXE01` .. `GHEPXE05`, bật/dừng giám sát |

---

## 2. Hướng dẫn Cài đặt & Khởi chạy hệ thống

### Yêu cầu môi trường
- **Python 3.11+**
- **Node.js 20.19+** (hoặc **22.12+**) và **npm**

### Bước 1: Khởi chạy Máy chủ Backend (`:8000`)
Mở PowerShell tại thư mục gốc của repo:

```powershell
# Tạo và cài thư viện Python (chỉ cần làm 1 lần đầu)
python -m venv venv
.\venv\Scripts\pip.exe install -r backend\requirements.txt

# Khởi chạy Backend (dùng --host 0.0.0.0 để điện thoại cùng Wi-Fi kết nối được)
$env:PYTHONPATH = "$PWD;$PWD\backend"
.\venv\Scripts\python.exe -m uvicorn backend.app.main:app --host 0.0.0.0 --port 8000 --reload
```

- Kiểm tra máy chủ hoạt động: mở `http://127.0.0.1:8000/health` hoặc tài liệu API tại `http://127.0.0.1:8000/docs`.
- Nếu Windows Firewall hỏi quyền truy cập mạng cho Python, chọn **Allow** để điện thoại trong cùng mạng Wi-Fi có thể gọi tới cổng `8000`.
- *(Nếu trước đó bạn từng chạy phiên bản cũ có sẵn `backend/predrive.db`, hãy xóa file `backend/predrive.db*` rồi bật lại Backend để tự tạo mới đúng bộ tài khoản `quanly` / `trucban` / `taixe001`..`taixe005`).*

### Bước 2: Khởi chạy Web Điều hành (`:5174`)
Mở cửa sổ PowerShell thứ 2:

```powershell
cd admin-web
npm install
npm run dev
```

- Mở trình duyệt vào **`http://localhost:5174`** (mặc định nối thẳng tới Backend thật tại `:8000` qua Vite proxy, không cần tạo file `.env`).
- *(Chỉ khi muốn chạy chế độ dữ liệu mô phỏng không cần Backend, đặt `VITE_USE_MOCK=true` trong `admin-web/.env.local`).*

### Bước 3: Mở App Tài xế (Chọn 1 trong 3 cách)
- **Cách A — Trên điện thoại Android (Khuyên dùng):** Cài file `PreDrive-debug.apk` lên điện thoại Android cùng mạng Wi-Fi với máy tính chạy Backend.
- **Cách B — Trên trình duyệt máy tính (`:5173`):**
  ```powershell
  cd frontend
  npm install
  npm run dev
  ```
  Mở **`https://localhost:5173`** (nhấn *Advanced → Proceed* để bỏ qua cảnh báo chứng chỉ HTTPS tự ký cục bộ).
- **Cách C — Giả lập tài xế không cần camera (test nhanh luồng SSE):**
  ```powershell
  .\venv\Scripts\python.exe scripts\simulate_driver.py --delay 2
  ```

---

## 3. Hướng dẫn Sử dụng App Tài xế

### 3.1. Kết nối về Văn phòng & Đăng nhập
1. Mở App trên điện thoại (hoặc `https://localhost:5173`), cấp quyền **Camera**.
2. Chạm nút trạng thái ở **góc trên bên phải** (mặc định hiện **`Dùng thử`**) để mở bảng **Kết nối văn phòng**:
   - **Chọn chế độ:**
     - **Kết nối văn phòng:** Gửi trạng thái lái xe, nhịp tim và cảnh báo buồn ngủ về Web Điều hành theo thời gian thực.
     - **Dùng thử offline:** Chạy AI cảnh báo cục bộ ngay trên điện thoại mà không cần máy chủ hay đăng nhập.
   - **Nhập Địa chỉ Máy chủ:**
     - Nếu dùng **APK trên điện thoại**: mở PowerShell trên máy tính chạy `ipconfig` để lấy `IPv4 Address` (ví dụ `192.168.1.15`), nhập `http://192.168.1.15:8000` vào ô địa chỉ rồi bấm **Kiểm tra** đến khi thấy *Máy chủ sẵn sàng*.
     - Nếu dùng **trình duyệt PC (`https://localhost:5173`)**: giữ nguyên địa chỉ mặc định `https://localhost:5173`.
   - **Đăng nhập:** Nhập tài khoản tài xế (ví dụ `taixe001` / `taixe123`) rồi bấm **Đăng nhập**.
   - **Ghép xe (tùy chọn):** Nhập mã 6 ký tự (ví dụ `GHEPXE01` hoặc mã mới do Quản lý tạo), tick xác nhận *Tôi đồng ý bật camera giám sát…* rồi bấm **Ghép xe**.
3. Đóng bảng kết nối (`X`) để quay lại màn hình camera.

### 3.2. Sử dụng trong lúc giám sát
- Đặt điện thoại cố định hướng camera về khuôn mặt, bấm nút xanh lớn **Bắt đầu giám sát**.
- Cụm 3 nút dưới đáy:
  - **Âm thanh** *(trái)*: Bật / tắt tiếng chuông báo động.
  - **Bắt đầu / Dừng giám sát** *(giữa)*: Mở hoặc kết thúc ca lái (tự động giữ màn hình luôn sáng và gửi tổng kết ca về văn phòng khi bấm Dừng).
  - **Đổi cam** *(phải)*: Chuyển giữa camera trước (lật gương) và camera sau.
- **Các trạng thái nhận diện trên App:**
  - **Tài xế tỉnh táo (chấm xanh):** Chú vẹt núp nhẹ ở mép phải, không che tầm nhìn.
  - **Có dấu hiệu mỏi mắt / Đang mất tập trung (thẻ cam):** Khi nhắm mắt liên tục ≥ 1 giây hoặc quay đầu/cúi đầu ≥ 1,8 giây — vẹt thò đầu ra nhắc nhẹ.
  - **Phát hiện ngủ gật — Nguy hiểm (báo động đỏ):** Khi nhắm mắt liên tục ≥ 2 giây — viền màn hình chớp đỏ, phát tiếng chuông *reng-reng-reng* lặp lại đồng thời gửi cảnh báo khẩn về Web Điều hành.
  - **Quá tối / Chưa thấy khuôn mặt (xám):** Hệ thống báo tạm gián đoạn giám sát, không đoán mò trạng thái tỉnh táo.
- **Khi mất sóng Wi-Fi/4G:** App vẫn phát chuông cảnh báo bình thường trên điện thoại, lưu các sự kiện vào hàng đợi cục bộ (*Chờ gửi*) và tự động đồng bộ bù lên máy chủ ngay khi có mạng trở lại (hiển thị nhãn **Gửi muộn** trong tab Lịch sử của Web Admin).

---

## 4. Hướng dẫn Sử dụng Web Điều hành (`admin-web`)

1. Truy cập **`http://localhost:5174`** và đăng nhập bằng `quanly / quanly123` (Quản lý) hoặc `trucban / trucban123` (Người trực).
2. **Giám sát trực tiếp (`/`):**
   - Xem danh sách toàn bộ tài xế cập nhật theo thời gian thực qua SSE (tài xế ở mức *Nguy hiểm* luôn tự động đẩy lên đầu).
   - Bật công tắc **Âm báo nguy hiểm** (và chọn *Allow* quyền thông báo trình duyệt) để vừa kêu chuông vừa hiện **thông báo nổi (Web Notification)** khi thu nhỏ cửa sổ trình duyệt.
   - Khi có cảnh báo ở cột **Cảnh báo gần đây**, bấm ngay nút **Gọi** hoặc **Nhắn Zalo** trực tiếp trên thẻ cảnh báo, sau đó bấm **Đã liên hệ** và nhập ghi chú xử lý (trạng thái đã liên hệ tự đồng bộ tức thời sang các tab trực ban khác).
3. **Lịch sử cảnh báo (`/history`):** Lọc sự kiện theo tài xế, khoảng ngày (giờ Việt Nam GMT+7), mức độ, loại sự kiện và tình trạng liên hệ; phân biệt rõ sự kiện đồng bộ bù có nhãn **Gửi muộn**.
4. **Danh sách & Hồ sơ tài xế (`/drivers`, `/drivers/:id`):**
   - Xem hồ sơ, số lần cảnh báo/giờ lái, lịch sử các ca lái và nút Gọi/Nhắn Zalo.
   - Riêng tài khoản **Quản lý (`quanly`)** có thêm 2 nút: **Thêm tài xế** (tạo tài khoản mới, mặc định mật khẩu `taixe123`) và **Tạo mã ghép xe** (sinh mã 6 ký tự có thời hạn để gửi cho tài xế nhập trên App).
5. **Thống kê (`/stats`):** Xem biểu đồ phân bố cảnh báo theo khung giờ, xu hướng 7 ngày / 4 tuần, xếp hạng tài xế và sức khỏe hệ thống (tỷ lệ quá tối, gián đoạn, mất kết nối).
6. **Cài đặt hệ thống (`/settings` — chỉ `quanly`):** Điều chỉnh ngưỡng cảnh báo lái liên tục, thời gian nghỉ đặt lại và bật/tắt chia sẻ vị trí GPS.

---

## 5. Build lại file Android `.apk` (khi sửa code `frontend/`)

Luôn chạy `clean` trước `:app:assembleDebug` để Gradle không đóng gói lại bản cũ:

```powershell
cd frontend
npm run build
npx cap sync android

cd android
.\gradlew.bat clean :app:assembleDebug --no-daemon
Copy-Item "app\build\outputs\apk\debug\app-debug.apk" "..\..\PreDrive-debug.apk" -Force
```

*(Lệnh `npm run build` trong `frontend/` tự động chạy `scripts/copy-ai-assets.mjs` để chép MediaPipe WASM và `face_landmarker.task` vào `frontend/public/`).*

---

## 6. Kiểm thử tự động

```powershell
# Backend & AI (18 bài test: AI analyzer, Legacy WS gateway, M3 Auth/RBAC/SSE/Watchdog/Offline)
$env:PYTHONPATH = "$PWD;$PWD\backend"
.\venv\Scripts\python.exe -m pytest ai/tests backend/tests -v

# Web Admin (Typecheck, Lint, Build & 6 kịch bản Playwright E2E)
cd admin-web
npm run typecheck; npm run lint; npm run build; npm test

# Driver App (Lint & Build)
cd ..\frontend
npm run lint; npm run build
```

---

## 7. Cấu trúc thư mục & Tài liệu liên quan

```text
├── ai/                   # Module AI Python (MediaPipe FaceLandmarker, EAR, Head Pose, Quality)
├── backend/              # FastAPI M3 + SQLite WAL/PostgreSQL + Alembic + JWT + SSE + Watchdog
├── admin-web/            # Web Admin Điều hành (React 19, TypeScript, Tailwind, Recharts)
├── frontend/             # App Tài xế PWA & Android Capacitor (On-Device AI, Vẹt xanh, Offline Queue)
├── scripts/              # copy-ai-assets.mjs, seed.py, simulate_driver.py
└── docs/                 # api-contract.md (v0.3), openapi.json
```

- [PROJECT_CONTEXT.md](PROJECT_CONTEXT.md) — Tổng quan kiến trúc và trạng thái hệ thống
- [docs/api-contract.md](docs/api-contract.md) — Hợp đồng API chuẩn v0.3
- [admin-web/README.md](admin-web/README.md) · [backend/README.md](backend/README.md) · [ai/README.md](ai/README.md)
