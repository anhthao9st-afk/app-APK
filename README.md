# Xếp Màu – đóng gói APK bằng GitHub Actions

Dự án này biến game HTML (`www/index.html`) thành file **APK cài được trên Android**. GitHub tự build, thầy/cô không cần cài Android Studio.

## Cấu trúc thư mục

```
xep-mau/
├── .github/workflows/build-apk.yml   ← kịch bản build APK trên GitHub
├── www/index.html                    ← GAME (file xep_mau_vuong_v3.html đổi tên)
├── assets/                           ← icon & màn hình khởi động
│   ├── icon-only.png                 (ICON_GAME.png, 1024x1024)
│   ├── icon-foreground.png           (lớp trước của icon tròn/bo góc)
│   ├── splash.png / splash-dark.png  (màn hình chờ khi mở app)
├── tools/patch_android.py            ← chỉnh Android: màn hình dọc, ẩn thanh hệ thống, nút Back…
├── capacitor.config.json             ← tên app, mã gói (appId)
├── package.json / package-lock.json
└── .gitignore
```
Thư mục `android/` **không cần** có sẵn: GitHub tự tạo khi build.

## Bước 1. Đưa lên GitHub
1. Vào github.com → **New repository** → đặt tên (ví dụ `xep-mau`) → **Create repository**.
2. Bấm **uploading an existing file** (hoặc *Add file → Upload files*).
3. Giải nén file zip, rồi kéo thả **toàn bộ nội dung bên trong** (nhớ cả thư mục `.github`) vào trang. Nếu Windows không hiện thư mục `.github`, bật *View → Show → Hidden items*.
4. Bấm **Commit changes**.

Hoặc dùng lệnh:
```
git init && git add . && git commit -m "Xep Mau"
git branch -M main
git remote add origin https://github.com/TEN-CUA-BAN/xep-mau.git
git push -u origin main
```

## Bước 2. Build APK
- Mỗi lần đẩy code lên nhánh `main`, GitHub tự build. Hoặc vào tab **Actions → Build APK → Run workflow**.
- Chờ khoảng 5–8 phút (dấu ✔ xanh là xong).
- Mở lần chạy đó, kéo xuống mục **Artifacts**, tải `xep-mau-apk`, giải nén ra `xep-mau-debug.apk`.

## Bước 3. Cài lên điện thoại
Chép `xep-mau-debug.apk` sang điện thoại, mở file, cho phép **cài ứng dụng từ nguồn không xác định** khi được hỏi. Bản debug dùng để cài và chơi thử, chia sẻ cho học sinh.

## Cập nhật game, icon
- **Sửa game:** thay file `www/index.html` rồi commit. GitHub tự build lại.
- **Đổi icon:** thay các file trong `assets/` (giữ nguyên tên). `icon-only.png` và `splash.png` cần 1024x1024 và 2732x2732.
- **Đổi tên app:** sửa `appName` trong `capacitor.config.json`.
- **Mã gói `appId`** (`com.nguyenanhthao.xepmau`): chọn một lần rồi **không đổi** nếu định đưa lên Google Play.
- Mỗi lần build, số phiên bản tự tăng nên cài đè lên bản cũ được.

## Bản phát hành ký chính thức (cho Google Play)
Làm một lần:
1. Tạo keystore (giữ file này và mật khẩu cẩn thận, mất là không cập nhật được app):
   ```
   keytool -genkeypair -v -keystore xep-mau.jks -alias xepmau -keyalg RSA -keysize 2048 -validity 10000
   ```
2. Đổi keystore sang chuỗi base64:
   - Windows PowerShell: `[Convert]::ToBase64String([IO.File]::ReadAllBytes("xep-mau.jks"))`
   - Linux/Mac: `base64 -w0 xep-mau.jks`
3. Trên GitHub: **Settings → Secrets and variables → Actions → New repository secret**, tạo 4 secret:
   `KEYSTORE_BASE64` (chuỗi base64), `KEYSTORE_PASSWORD`, `KEY_ALIAS` (xepmau), `KEY_PASSWORD`.
4. Chạy lại workflow. Ngoài bản debug sẽ có thêm `xep-mau-release.apk` và `xep-mau-release.aab` (file `.aab` dùng để tải lên Google Play).

## Phát hành có đánh số
Tạo tag dạng `v1.0.0` (ví dụ `git tag v1.0.0 && git push origin v1.0.0`), file APK sẽ tự đính kèm vào mục **Releases** của repo.

## Game trên điện thoại hoạt động thế nào
- Khóa màn hình dọc, ẩn thanh trạng thái/nút điều hướng (vuốt mép màn hình để hiện lại), giữ màn hình sáng khi chơi.
- Nút **Back**: đang chơi thì tạm dừng, đang tạm dừng hoặc ở màn kết thúc thì về menu, ở menu thì thoát app.
- Bảng xếp hạng và âm lượng lưu ngay trên điện thoại (xóa dữ liệu app là mất).

## Nếu build lỗi
Mở lần chạy bị ✖ đỏ → bấm vào bước màu đỏ → chép đoạn báo lỗi cuối cùng để được hỗ trợ.
