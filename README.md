# Tools.Fengshui

Thiên Bàn là web lập lá số Tử Vi Đẩu Số tiếng Việt. Nhập ngày giờ sinh theo dương lịch hoặc âm lịch để xem thiên bàn, 12 cung, chính tinh, phụ tinh, Tuần, Triệt và đại hạn. Chọn một cung để xem các sao và chủ đề của cung. Nút **In lá số** mở hộp thoại in hoặc lưu PDF của trình duyệt.

## Chạy trên máy

Cần Python 3.10 trở lên. Ứng dụng dùng thư viện chuẩn của Python.

```powershell
python app.py
```

Mở [Thiên Bàn trên máy](http://127.0.0.1:8787). Có thể đổi cổng bằng `python app.py --port 9000`.

```powershell
python -m unittest discover -s tests -v
```

## Quy ước tính lá số

- Nhập năm 1900–2099 theo loại lịch đã chọn. Quy đổi theo múi giờ UTC+7 cố định.
- Giờ Tý từ 23:00 đến trước 01:00. Ngày an sao là ngày sinh người dùng đã nhập, kể cả phần giờ Tý sau 23:00.
- Đánh dấu tháng nhuận khi nhập ngày âm. Ứng dụng kiểm tra ngày bằng phép chuyển đổi hai chiều. Khi an sao, tháng nhuận giữ số tháng theo cách lập địa bàn của thư viện gốc.
- Máy chủ tính từ dữ liệu gửi đến `POST /api/chart`. Ứng dụng không lưu hồ sơ sinh. Họ tên chỉ dùng để hiển thị.
- Phần chi tiết cung mô tả chủ đề theo Tử Vi Đẩu Số. Kết quả dùng để tham khảo.

## Nguồn

- [doanguyen/lasotuvi](https://github.com/doanguyen/lasotuvi/tree/ace8379a3ea033674e8a9096f5b98a9e2041eace) cung cấp lõi an sao Python, được lưu cùng [giấy phép MIT](lasotuvi/LICENSE). Bản nhúng sao chép đối tượng sao trước khi gán đặc tính để tránh dùng chung trạng thái giữa các lá số và sửa bốn phép so sánh số nguyên.
- [Thuật toán tính âm lịch của Hồ Ngọc Đức](https://www.xemamlich.uhm.vn/calrules.html) là tài liệu tham khảo cho phần chuyển đổi lịch.
