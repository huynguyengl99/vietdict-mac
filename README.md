# VietDict

Từ điển Anh-Việt và Việt-Anh cho app Từ điển (Dictionary) có sẵn trên Mac. Cài xong là tra được ở mọi nơi:
chạm ba ngón (hoặc Force Click) vào một từ, hay bấm ⌃⌘D. Không cần mạng.

Chạy trên Mac chip Apple (M1 trở đi), macOS 11 Big Sur trở lên.

[Tải VietDict.dmg](https://github.com/huynguyengl99/vietdict-mac/releases/latest/download/VietDict.dmg)

## Gồm những gì

| Từ điển | Số mục từ | |
|---|---|---|
| VietDict Anh-Việt | 423.787 | có ví dụ, thuật ngữ của 20 ngành, ghi âm giọng Anh cho hơn 31.000 từ |
| VietDict Việt-Anh | 453.000 | nghĩa tiếng Anh bấm vào là mở ngay mục từ đó |
| VietDict Bổ sung | 8.140 | từ tiếng Anh mới như *podcast, wifi, smartphone, blockchain, chatbot, overthinking, work from home* |

Mỗi từ tiếng Anh có hai dòng phát âm, giọng Anh (UK) và giọng Mỹ (US), mỗi dòng có nút loa và phiên âm IPA.
Từ tiếng Việt có nút **Nghe**. Có bản ghi âm thì phát bản ghi âm, không thì dùng giọng đọc có sẵn trên Mac.
Âm thanh chỉ phát trong app Từ điển; cửa sổ tra nhanh của macOS không cho phát tiếng.

Thuật ngữ được gom theo ngành (💼 Kinh tế, 🏗️ Xây dựng, 💻 Toán - Tin học, 🩺 Y học…), bấm vào tên ngành để thu gọn.

Mấy chỗ tra cứu mình đã sửa cho đỡ khó chịu:

- *hóa học* hay *hoá học*, *thủy tinh* hay *thuỷ tinh*, *tòa án* hay *toà án*: gõ kiểu bỏ dấu nào cũng ra.
- Gõ không dấu cũng được: *dien thoai* ra *điện thoại*, *hoa hoc* ra *hoá học*.
- Từ đã chia vẫn tra được: *jumped* ra *jump*, *podcasts* ra *podcast*, *retweeted* ra *retweet*.
- Chính tả Anh-Anh như *organised, colour, centre, favours, analysed* giờ cũng tìm thấy.

## Cài đặt

1. Tải [VietDict.dmg](https://github.com/huynguyengl99/vietdict-mac/releases/latest/download/VietDict.dmg) và mở ra.
2. Nhấp đúp **VietDict.pkg**, làm theo hướng dẫn.
3. Mở app **Từ điển** → **Cài đặt** (⌘,) → tích chọn ba từ điển VietDict.

Xong. Kéo VietDict lên đầu danh sách nếu muốn kết quả tiếng Việt hiện trước.

> **Không muốn nhập mật khẩu quản trị?** Ở bước 2, nhấp đúp **Install.command** thay cho VietDict.pkg.
> Cách này chỉ cài cho tài khoản của bạn.

### macOS chặn bộ cài?

Bộ cài chưa được ký bằng tài khoản Apple Developer trả phí, nên lần đầu macOS sẽ cảnh báo. Trong đó chỉ có dữ liệu
từ điển, không có app hay chương trình chạy ngầm.

1. Bấm **Xong** (đừng bấm Chuyển vào Thùng rác).
2. Vào **Cài đặt hệ thống** → **Quyền riêng tư & Bảo mật**, kéo xuống dưới, bấm **Vẫn mở**.
3. Mở lại bộ cài.

## Góp sức

Từ mới xuất hiện mỗi ngày, và chắc chắn vẫn còn nghĩa dịch chưa chuẩn. Bạn không cần biết code để giúp:

- Thấy thiếu từ hay nghĩa sai thì [mở issue](https://github.com/huynguyengl99/vietdict-mac/issues/new/choose).
- Muốn tự thêm thì sửa file [`data/vietdict_extra.tsv`](data/vietdict_extra.tsv) ngay trên GitHub rồi gửi pull request.

Chi tiết trong [CONTRIBUTING.md](CONTRIBUTING.md).

## Tự build

Bạn cần macOS, Python 3 và Dictionary Development Kit của Apple. Kit này nằm trong gói *Additional Tools for Xcode*
ở [developer.apple.com/download/all](https://developer.apple.com/download/all/); chép thư mục đó vào `tools/ddk/`.
Repo không kèm theo vì đây là phần mềm của Apple.

```sh
./update.sh        # cập nhật VietDict Bổ sung từ Wiktionary mới nhất, rồi đóng gói DMG
./build_main.sh    # build lại hai từ điển chính từ src/ (~40 phút, update.sh tự chạy nếu cần)
./brand.sh         # gắn tên/ID VietDict cho các từ điển đã build
./build.sh         # đóng gói dist/VietDict.dmg
```

Cài thử rồi chạy `swift scripts/check_installed.swift` để chắc chắn từ điển tra được và hiển thị đúng.

| Đường dẫn | Nội dung |
|---|---|
| `data/vietdict_extra.tsv` | từ do VietDict tự biên soạn, chỗ đóng góp chính |
| `data/viettien_en_keys.txt.gz` | mọi từ khoá tiếng Anh đã có, dùng để tìm từ còn thiếu |
| `src/*.dictionary` | từ điển gốc, xem [Ghi công](#ghi-công) (âm thanh trong `.s/`, hình trong `.i/` và `images/`) |
| `supplement/` | Info.plist và CSS của VietDict Bổ sung |
| `scripts/` | giải mã từ điển, thêm biến thể tra cứu, sửa lỗi dữ liệu, thêm nút phát âm và nhóm ngành, dựng VietDict Bổ sung |
| `styles/` | CSS VietDict chèn thêm vào hai từ điển chính |
| `data/en_ipa.tsv` | phiên âm IPA giọng Anh và Mỹ lấy từ Wiktionary |
| `data/us_audio.tsv` | danh sách bản ghi âm giọng Mỹ lấy từ Wikimedia Commons, kèm tác giả và giấy phép |
| `installer/` | bộ cài, hướng dẫn và giao diện cửa sổ DMG |

## Ghi công

Hai từ điển chính dựa trên VIETTIEN Dictionary for Mac của tác giả Nguyễn Việt Khoa (Viện Ngoại ngữ, ĐH Bách khoa
Hà Nội), phát hành theo giấy phép GNU: <http://nguyenvietkhoa.edu.vn>. VIETTIEN dừng cập nhật từ 2022, VietDict
tiếp tục duy trì và cải tiến cho máy Mac đời mới.

Phần lớn VietDict Bổ sung lấy từ Wiktionary tiếng Việt và tiếng Anh (qua [kaikki.org](https://kaikki.org) /
wiktextract), giấy phép [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Các mục trong
`data/vietdict_extra.tsv` do VietDict biên soạn với sự hỗ trợ của AI, và cộng đồng góp ý thêm.

## Giấy phép

Code (script, bộ cài) theo giấy phép MIT. Dữ liệu hai từ điển chính giữ giấy phép GNU gốc; VietDict Bổ sung
và `data/vietdict_extra.tsv` theo CC BY-SA 4.0. Chi tiết trong [LICENSE](LICENSE) và [NOTICE](NOTICE).
