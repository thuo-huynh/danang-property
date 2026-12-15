# Nhà đất Đà Nẵng

Dashboard tổng hợp tin rao **bán nhà đất ở Đà Nẵng** từ nhiều trang rao vặt, tự cập nhật mỗi sáng lúc 06:00 (giờ Việt Nam).

**Xem trang:** https://thuo-huynh.github.io/danang-property/

Mục tiêu: mở một trang là thấy được toàn bộ tin đang rao, lọc nhanh theo khu vực, giá, diện tích, pháp lý, so sánh giá/m² giữa các quận, và biết tin nào mới đăng hoặc vừa giảm giá.

![Màn hình danh sách tin rao](docs/screenshots/danh-sach.png)

---

## Mục lục

- [Giao diện và cách dùng](#giao-diện-và-cách-dùng)
  - [1. Thanh trên cùng](#1-thanh-trên-cùng)
  - [2. Bộ lọc](#2-bộ-lọc)
  - [3. Bảng tin rao](#3-bảng-tin-rao)
  - [4. Liên hệ và kiểm tra một tin](#4-liên-hệ-và-kiểm-tra-một-tin)
  - [5. Thống kê](#5-thống-kê)
  - [6. Lưu ý khi mua](#6-lưu-ý-khi-mua)
  - [Trên điện thoại](#trên-điện-thoại)
  - [Mẹo dùng](#mẹo-dùng)
- [Dữ liệu có gì, không có gì](#dữ-liệu-có-gì-không-có-gì)
- [Nguồn dữ liệu](#nguồn-dữ-liệu)
- [Cách hệ thống chạy](#cách-hệ-thống-chạy)
- [Chạy trên máy của bạn](#chạy-trên-máy-của-bạn)
- [Bảo trì](#bảo-trì)

---

## Giao diện và cách dùng

### 1. Thanh trên cùng

- **Cập nhật …**: thời điểm lấy dữ liệu gần nhất.
- **Tin đang rao**: tổng số tin còn trên trang gốc.
- **Tin mới hôm nay**: tin lần đầu xuất hiện trong lần cập nhật sáng nay.
- **Nguồn hoạt động**: số trang rao lấy dữ liệu thành công. Nếu một nguồn lỗi, một dải màu vàng sẽ hiện ra cho biết nguồn nào lỗi; tin của nguồn đó được giữ nguyên từ lần lấy thành công gần nhất chứ không bị xóa.

Ngay dưới là ba tab: **Tin rao**, **Thống kê**, **Lưu ý khi mua**.

### 2. Bộ lọc

Cột bên trái. Mọi bộ lọc áp dụng ngay, không cần bấm nút. Con số nhỏ cạnh mỗi lựa chọn là số tin đang rao thuộc lựa chọn đó.

| Bộ lọc | Cách dùng |
|---|---|
| **Tìm kiếm** | Gõ tên đường, phường hoặc từ khóa trong tiêu đề. Gõ không dấu cũng được (`nguyen van linh` tìm ra "Nguyễn Văn Linh"). |
| **Loại nhà đất** | Nhà, Căn hộ, Đất, Biệt thự, Shophouse. Chọn nhiều cùng lúc được. |
| **Khu vực** | Theo tên quận/huyện cũ (Hải Châu, Sơn Trà, Ngũ Hành Sơn, …), vì người rao vẫn dùng tên cũ sau khi sáp nhập 2025. |
| **Giá (tỷ đồng)** | Nhập khoảng giá, ví dụ `2` đến `4.5`. Tin "Thỏa thuận" bị loại khi đã đặt khoảng giá. Tick **Ẩn tin "Thỏa thuận"** để luôn bỏ các tin không ghi giá. |
| **Diện tích (m²)** | Khoảng diện tích đất (hoặc diện tích căn hộ). |
| **Pháp lý** | Sổ hồng/đỏ, HĐ mua bán, Giấy tay/vi bằng, Đang chờ sổ, Không ghi. Đây là **người bán tự khai**, chưa ai kiểm chứng. |
| **Mới đăng** | Chỉ hiện tin xuất hiện trong 1/3/7/30 ngày qua. |
| **Chỉ tin đã giảm giá** | Tin mà giá chào hiện tại thấp hơn lúc trang này thấy lần đầu. |
| **Nguồn** | Lọc theo trang gốc (Mogi, Homedy). |
| **Tin của bạn** | Xem riêng tin đã lưu ★ hoặc đã xem. **Hiện tin đã ẩn** / **Hiện tin đã gỡ** để xem lại tin bạn đã ẩn hoặc tin người bán đã gỡ (giữ 60 ngày). |

**Xóa lọc** (góc trên) đưa mọi bộ lọc về mặc định. Trên điện thoại, bộ lọc được thu gọn: bấm **Hiện bộ lọc** để mở.

Ví dụ: lọc **Đất**, **Sổ hồng/đỏ**, giá **đến 5 tỷ**, sắp xếp **Giá/m² thấp nhất**:

![Lọc đất có sổ dưới 5 tỷ](docs/screenshots/loc-dat-so-hong.png)

### 3. Bảng tin rao

Mỗi dòng là một bất động sản:

- **Nhãn loại** (Nhà / Đất / Căn hộ …) và **tiêu đề**. Bấm tiêu đề để mở tin gốc ở tab mới. Tin được đánh dấu "đã xem" tự động.
- Nhãn **MỚI**: tin xuất hiện trong lần cập nhật hôm nay (không hiện ở ngày chạy đầu tiên, vì khi đó mọi tin đều mới). **ĐÃ GỠ**: tin không còn trên trang gốc.
- Dòng xám bên dưới: **tên đường, phường, quận**. Số nhà không được hiển thị.
- **Giá**: giá chào bán, bên dưới là **giá/m²**. Nếu giá đã giảm, có dòng xanh **↓ x%**.
- **Diện tích**, **Pháp lý** (xanh = có sổ, vàng = HĐMB/chờ sổ, đỏ = giấy tay, xám = không ghi), **Đăng** (ngày đăng trên trang gốc).
- Nút **☆** lưu tin, nút **✕** ẩn tin khỏi danh sách. Bấm lại để bỏ.

**Sắp xếp** (góc trên bên phải): Mới nhất, Giá thấp → cao, Giá cao → thấp, Giá/m² thấp nhất, Diện tích lớn nhất, Giảm giá nhiều nhất.

Bảng hiện 50 tin, bấm **Xem thêm** ở cuối để hiện tiếp.

### 4. Liên hệ và kiểm tra một tin

Bấm **Liên hệ & kiểm tra** dưới một tin để mở khung này:

![Khung liên hệ và kiểm tra](docs/screenshots/lien-he-kiem-tra.png)

- **Liên hệ người bán**: link tới tin gốc (có thể nhiều trang nếu cùng một bất động sản được rao ở nhiều nơi). Số điện thoại xem trên trang gốc.
- **Quy hoạch**: link tới [cổng GIS quy hoạch Đà Nẵng](https://gisportal.danang.gov.vn/sxd/) của Sở Xây dựng, và link mở vị trí trên Google Maps để đối chiếu.
- **Tranh chấp**: nhắc bạn kiểm tra tại Văn phòng đăng ký đất đai.
- **Lịch sử giá**: nếu giá thay đổi, hiện từng mốc ngày và giá.

### 5. Thống kê

![Tab thống kê](docs/screenshots/thong-ke.png)

Thống kê tính trên **các tin khớp bộ lọc hiện tại**, nên bạn có thể ví dụ lọc "Đất, 80–120 m²" rồi xem giá/m² từng quận.

- **Giá/m² trung vị theo khu vực**: chỉ tính nhà và đất, khu vực có từ 5 tin trở lên. "Giá giữa" là giá trung vị của các tin trong quận đó.
- **Theo loại**: số tin đang rao theo loại nhà đất.
- **Số tin đang rao theo ngày**: biểu đồ 60 ngày gần nhất, cho thấy thị trường đang nhiều hay ít hàng.

### 6. Lưu ý khi mua

Tab này tóm tắt những gì trang có và không có, và các bước nên làm trước khi đặt cọc: xem sổ gốc, tra quy hoạch theo số thửa, xin thông tin đất đai, hỏi UBND phường, công chứng hợp đồng.

### Trên điện thoại

<img src="docs/screenshots/dien-thoai.png" alt="Giao diện trên điện thoại" width="320">

### Mẹo dùng

- **Lưu bộ lọc bằng link.** Bộ lọc được ghi vào địa chỉ trang, ví dụ `…/danang-property/?types=dat&districts=Sơn Trà&priceMax=5`. Lưu bookmark hoặc gửi link cho người khác là họ thấy đúng danh sách đó.
- **Tin đã lưu chỉ nằm trên trình duyệt của bạn** (localStorage), không gửi đi đâu. Đổi máy thì dùng **Xuất dữ liệu đã lưu** rồi **Nhập** ở máy kia.
- Mỗi sáng mở tab Tin rao với bộ lọc **Mới đăng: Hôm nay** để xem hàng mới, hoặc sắp xếp **Giảm giá nhiều nhất** để tìm người bán đang cần tiền.

---

## Dữ liệu có gì, không có gì

| Có | Không có |
|---|---|
| Tiêu đề (đã xóa số điện thoại), loại, giá chào, diện tích, giá/m² | **Số điện thoại, tên người bán**: dữ liệu cá nhân theo [Nghị định 13/2023/NĐ-CP](https://thuvienphapluat.vn/van-ban/cong-nghe-thong-tin/Nghi-dinh-13-2023-ND-CP-bao-ve-du-lieu-ca-nhan-465185.aspx). Liên hệ qua tin gốc. |
| Đường, phường, quận (không có số nhà) | **Đất có tranh chấp hay không**: không có nguồn công khai. |
| Pháp lý người bán ghi (sổ hồng, chờ sổ, giấy tay…) | **Kết luận quy hoạch**: chỉ có link tới cổng quy hoạch chính thức. |
| Số phòng ngủ, mặt tiền, hướng, tọa độ gần đúng (nếu trang gốc có) | Ảnh và mô tả đầy đủ: thuộc bản quyền trang gốc, xem ở tin gốc. |
| Ngày đăng, ngày trang này thấy lần đầu, lịch sử giá | |

Giá hoặc diện tích vô lý (ví dụ 999.999.000 m², giá dưới 50 triệu) được coi là không ghi.

Cùng một bất động sản rao trên nhiều trang (cùng loại, quận, phường, diện tích, giá) được gộp làm một dòng, với link tới tất cả các trang.

## Nguồn dữ liệu

| Nguồn | Trạng thái | Ghi chú |
|---|---|---|
| [Mogi](https://mogi.vn/da-nang/mua-nha-dat) | Đang dùng | robots.txt cho phép. Khoảng 480 tin Đà Nẵng. |
| [Homedy](https://homedy.com/ban-nha-dat-da-nang) | Đang dùng | robots.txt cho phép. Khoảng 6.000 tin Đà Nẵng (7 quận/huyện cũ). |
| Nhà Tốt (Chợ Tốt) | Không dùng | Chặn truy cập tự động (HTTP 403). Không vượt chặn. |
| Batdongsan.com.vn | Không dùng | Điều khoản cấm sao chép, phân phối nội dung. |
| Muaban, Alonhadat | Chưa làm | Có thể thêm sau. |

Homedy chỉ cho xem 200 trang mỗi danh sách, nên crawler đi lần lượt từng quận/huyện. Trang chi tiết (pháp lý, hướng, tọa độ) chỉ đọc cho tin mới, tối đa 400 tin mỗi nguồn mỗi ngày, nên trong khoảng 10 ngày đầu nhiều tin vẫn ghi pháp lý "Không ghi" cho tới khi được đọc hết.

Crawler tự giới thiệu là bot (`danang-property-bot`), tôn trọng robots.txt, chờ 2 giây giữa mỗi lần tải trang, và không vượt qua bất kỳ cơ chế chặn bot nào.

## Cách hệ thống chạy

```
GitHub Actions (06:00 hằng ngày)
  └─ crawler/ (Python) đọc trang danh sách + trang chi tiết tin mới
       └─ gộp với dữ liệu hôm qua → data/listings.json, data/meta.json
            └─ commit "chore: daily data update"
                 └─ build web/ (React + Vite) → GitHub Pages
```

- `crawler/sources/sites.py`: bộ đọc cho từng trang (Mogi, Homedy).
- `crawler/normalize.py`: đọc "3,5 tỷ", "2 tỷ 350 triệu", "45 triệu/m²", "5x20m", nhận dạng pháp lý, loại, quận; **xóa số điện thoại**.
- `crawler/merge.py`: giữ ngày thấy lần đầu, lịch sử giá, đánh dấu tin đã gỡ, gộp tin trùng giữa các trang.
- `crawler/run.py`: chạy tất cả nguồn. Nguồn nào lỗi (hoặc trả về ít hơn 30% số tin hôm qua) thì giữ dữ liệu cũ của nguồn đó.
- `web/`: giao diện, đọc `data/*.json`. Không có server, không có database.

Workflows trong `.github/workflows/`:

| File | Làm gì |
|---|---|
| `daily.yml` | 06:00 mỗi ngày: crawl, commit dữ liệu, mở issue nếu một nguồn lỗi 3 ngày liên tiếp, rồi deploy. Chạy tay: Actions → Daily data update → Run workflow (có thể chọn chỉ một nguồn). |
| `deploy.yml` | Build và đưa trang lên GitHub Pages khi sửa `web/`. |
| `ci.yml` | Chạy test Python và kiểm tra TypeScript cho mỗi push/PR. |

## Chạy trên máy của bạn

Cần [uv](https://docs.astral.sh/uv/) và Node 22.

```bash
# Crawler
uv sync
uv run pytest                                  # test
uv run python -m crawler.run --only mogi       # crawl thử một nguồn, ghi vào data/

# Giao diện
cd web
npm ci
npm run dev                                    # mở http://localhost:5173
```

Biến môi trường cho crawler: `CRAWL_DELAY` (giây giữa các request, mặc định 2), `MAX_PAGES` (số trang danh sách tối đa), `MAX_DETAILS` (số trang chi tiết mỗi nguồn mỗi lần chạy, mặc định 400).

## Bảo trì

- **Một nguồn lỗi**: trang báo dải vàng, sau 3 ngày lỗi liên tiếp sẽ có issue `Source failing: <nguồn>` kèm lỗi. Thường do trang gốc đổi giao diện: tải lại HTML mẫu (artifact `page-samples` của lần chạy), sửa bộ đọc trong `crawler/sources/sites.py` và cập nhật file mẫu trong `crawler/tests/fixtures/`.
- **Thêm nguồn**: viết hàm `crawl_<nguồn>(known)` trả về `list[RawListing]`, thêm vào `ADAPTERS` trong `crawler/sources/__init__.py` và tên nguồn vào `SourceId` (`crawler/models.py`, `web/src/types.ts`). Kiểm tra robots.txt và điều khoản của trang trước.
- **Không bao giờ lưu số điện thoại, tên hay e-mail người bán.** Test `test_no_phone_numbers_in_output` kiểm tra điều này.

---

Trang dùng cho mục đích tham khảo cá nhân. Thông tin do người bán đăng, không phải tư vấn pháp lý hay đầu tư.
