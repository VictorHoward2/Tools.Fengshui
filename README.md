# Tools.Fengshui

Thiên Bàn là web lập lá số Tử Vi Đẩu Số tiếng Việt. Nhập ngày giờ sinh theo dương lịch hoặc âm lịch để xem thiên bàn, 12 cung, chính tinh, phụ tinh, Tuần, Triệt và đại hạn. Ô thiên bàn hiển thị Can Chi năm, tháng, ngày, giờ, chủ Mệnh, chủ Thân và quan hệ Mệnh–Cục. Chọn **Sao lưu theo năm** để xem 9 sao lưu, Lưu Tứ Hóa, tuổi mụ và cung tiểu hạn. Nút **In lá số** mở hộp thoại in hoặc lưu PDF của trình duyệt.

Nút **Đọc luận giải** mở phần tổng quan Mệnh–Thân, Tài–Quan–Di, luận từng cung và phần theo năm xem. Nội dung được tổng hợp trên máy chủ từ các sao đã an, độ sáng của sao, tam hợp, xung chiếu, Tuần, Triệt, đại hạn và tiểu hạn. Có thể in toàn bộ phần luận giải riêng. API trả nội dung khi gửi thêm `"includeReading": true`.

Nút **Cung chiếu** tô dấu hai cung tam hợp và cung xung chiếu của cung đang chọn. Nút **Hiệu ứng** lưu tùy chọn chuyển động trong trình duyệt và mặc định theo cài đặt giảm chuyển động của hệ điều hành.

## Chạy trên máy

Cần Python 3.10 trở lên. Ứng dụng dùng thư viện chuẩn của Python.

```powershell
python app.py
```

Mở [Thiên Bàn trên máy](http://127.0.0.1:8787). Có thể đổi cổng bằng `python app.py --port 9000`.

```powershell
python -m unittest discover -s tests -v
```

## Triển khai

Bản công khai chạy tại [thienban.thichtuhoc.com](https://thienban.thichtuhoc.com/). Trên máy chủ Windows, cài Waitress trong môi trường ảo của dự án và dùng PM2 để chạy ứng dụng:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-production.txt
pm2 startOrRestart ecosystem.config.cjs --only thienban
pm2 save
```

Waitress nghe ở `127.0.0.1:8790`. Bộ định tuyến dùng chung trong `Tools.GeoData` xử lý HTTPS và chuyển tiếp yêu cầu cho tên miền Thiên Bàn.

## Quy ước tính lá số

- Nhập năm 1900–2099 theo loại lịch đã chọn. Quy đổi theo múi giờ UTC+7 cố định.
- Giờ Tý từ 23:00 đến trước 01:00. Ngày an sao là ngày sinh người dùng đã nhập, kể cả phần giờ Tý sau 23:00.
- Đánh dấu tháng nhuận khi nhập ngày âm. Ứng dụng kiểm tra ngày bằng phép chuyển đổi hai chiều. Khi an sao, tháng nhuận giữ số tháng theo cách lập địa bàn của thư viện gốc.
- Máy chủ tính từ dữ liệu gửi đến `POST /api/chart`. Ứng dụng không lưu hồ sơ sinh. Họ tên chỉ dùng để hiển thị.
- Phần chi tiết cung mô tả chủ đề theo Tử Vi Đẩu Số. Kết quả dùng để tham khảo.

## Nguồn

- [doanguyen/lasotuvi](https://github.com/doanguyen/lasotuvi/tree/ace8379a3ea033674e8a9096f5b98a9e2041eace) cung cấp lõi an sao Python, được lưu cùng [giấy phép MIT](lasotuvi/LICENSE). Bản nhúng sao chép đối tượng sao trước khi gán đặc tính để tránh dùng chung trạng thái giữa các lá số và sửa bốn phép so sánh số nguyên.
- [Thuật toán tính âm lịch của Hồ Ngọc Đức](https://www.xemamlich.uhm.vn/calrules.html) là tài liệu tham khảo cho phần chuyển đổi lịch.
- [Sao lưu theo năm, Tử Vi Đẩu Số Toàn Thư](https://tuvidausotoanthu.vn/toan-thu/hoc/sao-luu-nam) là tài liệu đối chiếu vị trí sao lưu. Thiên Bàn dùng cùng bảng Tứ Hóa Thiên Lương của thư viện gốc cho cả năm sinh lẫn năm xem.
- Phông [Inter](static/inter-OFL.txt) và [Playfair Display](static/playfair-display-OFL.txt) được lưu cùng giấy phép SIL Open Font License. Nền núi đá vôi ban đêm được tạo bằng ImageGen và xuất WebP theo kích thước màn hình.
