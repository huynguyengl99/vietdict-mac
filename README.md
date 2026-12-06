# VietDict

Từ điển Anh-Việt và Việt-Anh cho app Từ điển (Dictionary) có sẵn trên Mac. Cài xong là tra được ở mọi nơi:
chạm ba ngón (hoặc Force Click) vào một từ, hay bấm ⌃⌘D. Không cần mạng.

Chạy trên Mac chip Apple (M1 trở đi), macOS 11 Big Sur trở lên.

[Tải VietDict.dmg](https://github.com/huynguyengl99/vietdict-mac/releases/latest/download/VietDict.dmg)

## Gồm những gì

| Từ điển | Số mục từ | |
|---|---|---|
| VietDict Anh-Việt | 423.787 | có ví dụ, thuật ngữ chuyên ngành, và phát âm giọng Anh cho hơn 31.000 từ |
| VietDict Việt-Anh | 453.000 | |
| VietDict Bổ sung | 8.151 | từ tiếng Anh mới như *podcast, wifi, smartphone, blockchain, chatbot, overthinking, work from home* |

Mấy chỗ tra cứu mình đã sửa cho đỡ khó chịu:

- *hóa học* hay *hoá học*, *thủy tinh* hay *thuỷ tinh*, *tòa án* hay *toà án*: gõ kiểu bỏ dấu nào cũng ra.
- Gõ không dấu cũng được: *dien thoai* ra *điện thoại*, *hoa hoc* ra *hoá học*.
- Từ đã chia vẫn tra được: *jumped* ra *jump*, *podcasts* ra *podcast*, *retweeted* ra *retweet*.
- Chính tả Anh-Anh như *organised, colour, centre, favours, analysed* giờ cũng tìm thấy.

## Cài đặt

1. Tải [VietDict.dmg](https://github.com/huynguyengl99/vietdict-mac/releases/latest/download/VietDict.dmg) rồi mở ra.
2. Nhấp đúp VietDict.pkg và làm theo hướng dẫn. Bản này cài cho mọi tài khoản trên máy. Nếu không muốn nhập
   mật khẩu quản trị, nhấp đúp Install.command, nó chỉ cài cho tài khoản của bạn.
3. Mở app Từ điển, vào Cài đặt (⌘,), tích chọn VietDict Anh-Việt, VietDict Việt-Anh và VietDict Bổ sung.
   Kéo chúng lên đầu danh sách nếu muốn kết quả tiếng Việt hiện trước.

Lần đầu mở, macOS sẽ báo không xác minh được nhà phát triển, vì bộ cài chưa ký bằng tài khoản Apple Developer
(loại trả phí). Bấm Xong, vào Cài đặt hệ thống → Quyền riêng tư & Bảo mật, bấm Vẫn mở, rồi mở lại bộ cài.
Trong bộ cài chỉ có dữ liệu từ điển, không có app hay chương trình nào chạy ngầm.

Nếu máy bạn đang có từ điển VIETTIEN cũ, nhớ bỏ tích chúng đi, không thì mỗi từ sẽ hiện hai lần.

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

| Đường dẫn | Nội dung |
|---|---|
| `data/vietdict_extra.tsv` | từ do VietDict tự biên soạn, chỗ đóng góp chính |
| `data/viettien_en_keys.txt.gz` | mọi từ khoá tiếng Anh đã có, dùng để tìm từ còn thiếu |
| `src/*.dictionary` | từ điển gốc VIETTIEN (âm thanh trong `.s/`, hình trong `.i/` và `images/`) |
| `supplement/` | Info.plist và CSS của VietDict Bổ sung |
| `scripts/` | giải mã từ điển, thêm biến thể tra cứu, sửa lỗi dữ liệu, dựng VietDict Bổ sung |
| `installer/` | bộ cài, hướng dẫn và giao diện cửa sổ DMG |

## Ghi công

Hai từ điển chính dựa trên VIETTIEN Dictionary for Mac của tác giả Nguyễn Việt Khoa (Viện Ngoại ngữ, ĐH Bách khoa
Hà Nội), phát hành theo giấy phép GNU: <http://nguyenvietkhoa.edu.vn>. VIETTIEN dừng cập nhật từ 2022, VietDict
tiếp tục duy trì và cải tiến cho máy Mac đời mới.

Phần lớn VietDict Bổ sung lấy từ Wiktionary tiếng Việt và tiếng Anh (qua [kaikki.org](https://kaikki.org) /
wiktextract), giấy phép [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Các mục trong
`data/vietdict_extra.tsv` do VietDict biên soạn với sự hỗ trợ của AI, và cộng đồng góp ý thêm.
