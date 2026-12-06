# Góp sức cho VietDict

Cảm ơn bạn đã ghé qua. VietDict cần nhất hai thứ: từ mới, và nghĩa dịch tốt hơn. Cả hai đều làm được ngay trên
trình duyệt, không cần biết code hay có máy Mac.

## Báo lỗi hoặc đề xuất từ

[Mở issue mới](https://github.com/huynguyengl99/vietdict-mac/issues/new/choose) và chọn mẫu phù hợp: thêm từ mới,
sửa nghĩa, hoặc báo lỗi khi cài đặt hay tra cứu.

## Tự thêm hoặc sửa từ

Mọi từ VietDict tự biên soạn nằm trong [`data/vietdict_extra.tsv`](data/vietdict_extra.tsv), mỗi dòng một từ.

Mở file trên GitHub, bấm nút Edit (hình cây bút), rồi thêm hoặc sửa dòng. Mỗi dòng có 4 cột, ngăn cách bằng phím Tab:

| Cột | Ý nghĩa | Ví dụ |
|---|---|---|
| `word` | từ chính | `podcast` |
| `alternates` | cách viết khác, ngăn bằng `\|`, có thể để trống | `pod-cast` |
| `pos` | từ loại | `danh từ` |
| `definitions` | các nghĩa, ngăn bằng `\|` | `chương trình âm thanh trên mạng\|(động từ) làm podcast` |

Từ loại chọn một trong: `danh từ`, `động từ`, `tính từ`, `phó từ`, `cụm từ`, `viết tắt`, `thán từ`, `giới từ`,
`liên từ`, `đại từ`. Không cần thêm cách viết chỉ khác chữ hoa/thường, vì tra cứu không phân biệt.

Sửa xong, bấm Commit changes…, chọn Propose changes, rồi Create pull request. GitHub sẽ tự kiểm tra định dạng
và báo lỗi cụ thể nếu có.

Muốn kiểm tra trên máy trước thì chạy:

```sh
python3 scripts/check_extra.py
```

### Vài lưu ý khi viết nghĩa

Viết ngắn, tự nhiên, theo cách người Việt hay nói. Có thể thêm ví dụ trong ngoặc, và ghi sắc thái khi cần:
*(thân mật)*, *(tiếng lóng)*, *(Anh-Anh)*, *(nghĩa bóng)*.

Hãy tự viết, đừng chép từ từ điển có bản quyền như Lạc Việt, Oxford, Cambridge hay Laban. Tên riêng, tên thương
hiệu và từ VIETTIEN đã có thì không cần thêm; công cụ kiểm tra sẽ nhắc nếu từ đã có sẵn.

## Đóng góp code

Script nằm trong `scripts/`, cách build xem ở [README](README.md#tự-build). Build từ điển cần macOS và Dictionary
Development Kit của Apple; chỉ sửa dữ liệu thì không cần.

Commit message theo [Conventional Commits](https://www.conventionalcommits.org/), ví dụ `feat: …`, `fix: …`,
`docs: …`, `chore: …`.

## Giấy phép

Phần bạn đóng góp sẽ được phát hành theo giấy phép của dự án:
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) cho dữ liệu từ điển.
