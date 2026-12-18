# Phiếu duyệt nguồn cho câu hỏi mô tả tiếng Việt

Bộ này có 24 câu và 37 ý trả lời đề xuất cho Python 3.10 và 3.11. Các đoạn được chọn đã qua bước đối chiếu tự động với corpus cục bộ và kiểm tra SHA-256 của 24 trang nguồn. Các câu đang chờ người duyệt xác nhận nội dung.

Mỗi ý dưới đây có các đoạn tài liệu cần đọc cùng nhau. Khi duyệt, ghi rõ ý nào đúng, cần sửa hoặc thiếu nguồn. Với câu so sánh, kiểm tra tài liệu ở cả hai phiên bản.

SHA-256 của `questions.jsonl` là `6d528b53ed267910c05d17921d1096a7e2c02e32d5535f3422b94b5c073eaf44`.

## Chạy kiểm tra truy xuất

Lệnh dưới đây đo câu có đủ một bộ ID nguồn đã chỉ định trong ngữ cảnh, dùng embedding cục bộ.

```powershell
.\.venv\Scripts\python.exe -X utf8 -m scripts.evaluate retrieval --split test --questions data/vietnamese_holdout_20261202/questions.jsonl --allow-draft --query-expansion vi_technical_v2 --out results/runs/vi_holdout_20261202/retrieval_recheck_v2.json
```

## Kết quả truy xuất offline

| Bổ sung thuật ngữ | A đủ bộ nguồn | B đủ bộ nguồn | B có ít nhất một ID nguồn chuẩn |
| --- | ---: | ---: | ---: |
| `vi_technical_v1` | 1/24 | 1/24 | 2/24 |
| `vi_technical_v2` | 1/24 | 1/24 | 2/24 |

Cả hai cấu hình lấy đủ nguồn cho câu kiểm tra CRC trong ZIP. Chế độ B lấy thêm một trong hai đoạn cần thiết cho câu về trường rỗng khi tách chuỗi. Có 21 câu cần ít nhất hai đoạn nguồn. Lượt đo dùng embedding cục bộ và đếm độ phủ theo các ID đề xuất trong phiếu. Người duyệt có thể bổ sung bộ ID tương đương nếu tìm thấy nguồn đủ căn cứ.

## 01. Python 3.11

Để so chữ không phân biệt hoa thường, có cách nào biến chữ ß trong tiếng Đức thành ss không? Hạ chữ thường có cho kết quả giống vậy không?

- Dùng str.casefold() khi so khớp bỏ qua hoa thường. Với ß, casefold() cho ss còn lower() giữ ß. [`ch_8f1b41821f39c1e64537`](https://docs.python.org/3.11/library/stdtypes.html#str.casefold) · [`ch_e9b2a7cc16ea62ae7005`](https://docs.python.org/3.11/library/stdtypes.html#str.casefold)

## 02. Python 3.10

Mình muốn bỏ đúng cụm mở đầu đã khai báo khỏi tên tệp. Nếu chỉ bảo Python bỏ các ký tự đầu nằm trong tập ký tự của cụm đó thì kết quả khác nhau thế nào?

- str.removeprefix(prefix) bỏ đúng tiền tố khi chuỗi bắt đầu bằng tiền tố đó. Trường hợp khác giữ nội dung như cũ. [`ch_0ae44a38a7f049bbef5e`](https://docs.python.org/3.10/library/stdtypes.html#str.removeprefix)
- str.lstrip(chars) bỏ các ký tự đầu thuộc tập chars và xử lý lần lượt cho tới khi gặp ký tự ngoài tập. [`ch_cb1ed5d6834948d42f6e`](https://docs.python.org/3.10/library/stdtypes.html#str.lstrip)

## 03. Python 3.11

Mình muốn hiển thị mỗi byte thành hai chữ số hệ 16 và chèn dấu phân cách sau từng nhóm. Khi số byte mỗi nhóm được truyền dưới dạng số dương hoặc âm thì đếm từ đầu nào?

- bytes.hex() trả một chuỗi, mỗi byte ứng với hai chữ số thập lục phân. [`ch_8efa7559c9d9a7947c1d`](https://docs.python.org/3.11/library/stdtypes.html#bytes.hex)
- Chọn sep làm dấu phân cách. bytes_per_sep dương tính vị trí từ phải, âm tính từ trái. [`ch_f0b71026f9359099a73c`](https://docs.python.org/3.11/library/stdtypes.html#bytes.hex)

## 04. Python 3.10

Cần mã hóa dữ liệu nhị phân sang chữ số cơ số mười sáu để gửi trực tiếp dưới dạng byte. Hàm thư viện chuẩn nào phù hợp và kết quả dài bao nhiêu so với đầu vào?

- binascii.hexlify() hoặc binascii.b2a_hex() trả đối tượng bytes dài gấp đôi đầu vào, với hai chữ số hex cho mỗi byte. [`ch_dfe55c1251db78c5794b`](https://docs.python.org/3.10/library/binascii.html#binascii.b2a_hex) · [`ch_500b1fa677d07c11e25e`](https://docs.python.org/3.10/library/binascii.html#binascii.b2a_hex) · [`ch_945a53ec53276044adeb`](https://docs.python.org/3.10/library/binascii.html#binascii.b2a_hex)

## 05. Python 3.10 và 3.11

Với hàng đợi hai đầu, xoay một bước dương sẽ chuyển phần tử ở đầu nào sang đầu kia? Số bước âm thì sao? Cho cả Python 3.10 và 3.11.

- deque.rotate(1) chuyển phần tử cuối sang đầu bên trái. Giá trị âm quay theo hướng ngược lại. Hai phiên bản mô tả cùng hành vi. [`ch_00ac229e0bd3b16ec1cf`](https://docs.python.org/3.10/library/collections.html#collections.deque.rotate) · [`ch_fc011dde1063ab396b4b`](https://docs.python.org/3.11/library/collections.html#collections.deque.rotate)

## 06. Python 3.11

Mình duyệt các bản ghi theo thứ tự và gom các bản ghi liền nhau cùng khóa. Nếu một khóa xuất hiện lại ở đoạn sau thì có nhập vào nhóm cũ không? Muốn giữ nhóm để đọc sau cần làm gì?

- itertools.groupby() tạo nhóm mới mỗi khi khóa thay đổi. Một khóa xuất hiện lại sau một khóa khác tạo nhóm riêng. [`ch_1b3ca24061a595cd53a0`](https://docs.python.org/3.11/library/itertools.html#itertools.groupby)
- Trình lặp nhóm dùng chung nguồn với trình lặp bên ngoài. Muốn đọc nhóm sau khi đã sang nhóm kế tiếp, lưu nhóm thành danh sách trước khi tiến tiếp. [`ch_4549782f61579b77da7d`](https://docs.python.org/3.11/library/itertools.html#itertools.groupby) · [`ch_e2de38bf3776f83962fa`](https://docs.python.org/3.11/library/itertools.html#itertools.groupby)

## 07. Python 3.10

Khi dùng hàm thư viện để tạo sẵn một bản gọi với vài đối số, đối số vị trí mới được chèn trước hay nối sau? Nếu tên tham số trùng với giá trị đã đặt trước thì giá trị nào được sử dụng?

- Trong functools.partial(), đối số vị trí mới được nối sau các đối số đã đặt. Đối số theo tên mới mở rộng hoặc ghi đè các tên đã đặt. [`ch_33f8a1725b6af3efdd7a`](https://docs.python.org/3.10/library/functools.html#functools.partial) · [`ch_56d3d38e97f9f75ea0bd`](https://docs.python.org/3.10/library/functools.html#functools.partial)

## 08. Python 3.11

Có thao tác nào đổi đường dẫn thành tuyệt đối và đi theo liên kết mềm không? Nếu phần cuối chưa tồn tại thì chế độ bắt buộc tồn tại và chế độ bỏ yêu cầu đó xử lý ra sao?

- pathlib.Path.resolve() tạo Path tuyệt đối và giải các liên kết tượng trưng. [`ch_2a9d094674d594d70f41`](https://docs.python.org/3.11/library/pathlib.html#pathlib.Path.resolve)
- Khi đường dẫn không tồn tại, strict=True báo FileNotFoundError. Với strict=False, hàm giải được đến đâu thì giải và nối phần còn lại. [`ch_1fbc834a72ad2711f65b`](https://docs.python.org/3.11/library/pathlib.html#pathlib.Path.resolve)

## 09. Python 3.11

Khi chép cả cây thư mục bằng thư viện chuẩn, nếu thư mục đích đã có thì mặc định xảy ra gì? Có tùy chọn nào để chép tiếp và tệp cùng đường dẫn ở đích sẽ ra sao?

- shutil.copytree() mặc định dirs_exist_ok=False và báo FileExistsError nếu thư mục đích đã có. [`ch_6272424796f165fdd3fa`](https://docs.python.org/3.11/library/shutil.html#shutil.copytree)
- Với dirs_exist_ok=True, việc sao chép tiếp tục qua thư mục đã có và tệp đích tương ứng bị ghi đè bằng tệp nguồn. [`ch_6272424796f165fdd3fa`](https://docs.python.org/3.11/library/shutil.html#shutil.copytree) · [`ch_f574a35c47aa4b3ca1e9`](https://docs.python.org/3.11/library/shutil.html#shutil.copytree)

## 10. Python 3.10 và 3.11

Khi đọc từng dòng CSV thành bản ghi theo tên cột, dòng có nhiều ô hơn tiêu đề thì các ô thừa đi đâu? Một dòng có ít ô hơn được điền thế nào? So Python 3.10 và 3.11.

- csv.DictReader gom ô thừa thành danh sách dưới khóa restkey, mặc định None. Hai phiên bản mô tả cùng hành vi. [`ch_acd7c3a211ce74cba1a1`](https://docs.python.org/3.10/library/csv.html#csv.DictReader) · [`ch_67387fb173bf555eb963`](https://docs.python.org/3.10/library/csv.html#csv.DictReader) · [`ch_708d678488202935298c`](https://docs.python.org/3.11/library/csv.html#csv.DictReader) · [`ch_28e957f42dbb875a162a`](https://docs.python.org/3.11/library/csv.html#csv.DictReader)
- Với dòng không trống có ít ô hơn tên cột, csv.DictReader điền restval cho các giá trị thiếu, mặc định None. Hai phiên bản mô tả cùng hành vi. [`ch_67387fb173bf555eb963`](https://docs.python.org/3.10/library/csv.html#csv.DictReader) · [`ch_28e957f42dbb875a162a`](https://docs.python.org/3.11/library/csv.html#csv.DictReader)

## 11. Python 3.11

Khi chuyển đối tượng thành chuỗi JSON để hiện trên màn hình, làm thế nào giữ nguyên ký tự tiếng Việt thay vì hiện mã thoát Unicode? Mặc định có giữ nguyên không?

- Dùng json.dumps(..., ensure_ascii=False). json.dumps trả chuỗi và nhận tham số với cùng ý nghĩa như json.dump. [`ch_41c9eaff634975d50462`](https://docs.python.org/3.11/library/json.html#json.dumps) · [`ch_99e280de1c696bf9663f`](https://docs.python.org/3.11/library/json.html#json.dumps)
- ensure_ascii mặc định là True, nên ký tự ngoài ASCII được thoát. Đặt False để giữ nguyên các ký tự đó. [`ch_39168802dcddbd8958e4`](https://docs.python.org/3.11/library/json.html#json.dump) · [`ch_589d560af63589b7891a`](https://docs.python.org/3.11/library/json.html#json.dump) · [`ch_1d5e137306c397f63c0f`](https://docs.python.org/3.11/library/json.html#json.dump)

## 12. Python 3.10

Có cách tạo thư mục tạm dùng trong khối with và dọn luôn mọi tệp bên trong khi thoát khối không? Tên công cụ nào của thư viện chuẩn làm việc đó?

- tempfile.TemporaryDirectory() hỗ trợ with. Khi khối kết thúc, thư mục và mọi nội dung của nó được dọn. [`ch_0c9bd92f8300c31a0279`](https://docs.python.org/3.10/library/tempfile.html#tempfile.TemporaryDirectory) · [`ch_93abd0ce798f31387def`](https://docs.python.org/3.10/library/tempfile.html#tempfile.TemporaryDirectory)

## 13. Python 3.11

Có hàm nào cộng dãy số thực với ít mất mát độ chính xác hơn bằng cách theo dõi nhiều tổng trung gian? Kỹ thuật mà tài liệu mô tả là gì?

- math.fsum() cộng các số dấu phẩy động và giảm mất mát độ chính xác bằng cách theo dõi nhiều tổng từng phần trung gian. [`ch_8719416395b03df95cff`](https://docs.python.org/3.11/library/math.html#math.fsum)

## 14. Python 3.10

Trong kiểu ánh xạ dùng để đếm số lần xuất hiện, đọc một phần tử chưa hề có có báo lỗi khóa không? Đặt giá trị của phần tử đã có về 0 thì phần tử có biến mất khỏi ánh xạ không?

- collections.Counter trả số đếm 0 cho khóa vắng, thay cho KeyError. [`ch_bfea84f3e9f402bcdce4`](https://docs.python.org/3.10/library/collections.html#collections.Counter)
- Gán số đếm bằng 0 vẫn giữ phần tử. Dùng del để xóa khóa khỏi Counter. [`ch_f9647470de2abd7800f1`](https://docs.python.org/3.10/library/collections.html#collections.Counter)

## 15. Python 3.11

Cần tìm thư mục chung dài nhất của hai đường dẫn. Cách đo phần đầu giống nhau theo từng ký tự có thể cắt dở tên một thư mục không? Hàm nào tính theo cấu trúc đường dẫn?

- os.path.commonpath() tìm đường dẫn con chung dài nhất và trả một đường dẫn hợp lệ. [`ch_60e65a05cb3e0b8d8a64`](https://docs.python.org/3.11/library/os.path.html#os.path.commonpath) · [`ch_0f08bf36df13d8f674ce`](https://docs.python.org/3.11/library/os.path.html#os.path.commonpath)
- os.path.commonprefix() xét theo từng ký tự và có thể trả chuỗi không phải đường dẫn hợp lệ. [`ch_8adf3cbc1a2e2ca5d3fb`](https://docs.python.org/3.11/library/os.path.html#os.path.commonprefix) · [`ch_0a9f0990ae191ebb55b8`](https://docs.python.org/3.11/library/os.path.html#os.path.commonprefix)

## 16. Python 3.10

Khi tính giá trị ở giữa một dãy số có số phần tử chẵn, thư viện lấy một trong hai giá trị giữa hay lấy trung bình? Nếu không có phần tử nào thì phát sinh lỗi gì?

- statistics.median() lấy trung bình hai giá trị giữa nếu số phần tử chẵn. Dữ liệu rỗng gây StatisticsError. [`ch_117ee736bbd1cfdb62cf`](https://docs.python.org/3.10/library/statistics.html#statistics.median) · [`ch_5a3c5b8107c0bcac07dd`](https://docs.python.org/3.10/library/statistics.html#statistics.median)

## 17. Python 3.10 và 3.11

Mình muốn dùng cùng một khối quản lý ngữ cảnh cho cả khi có và khi không có tài nguyên cần quản lý. Có trình quản lý rỗng nào truyền giá trị vào phần as không? Nó dùng được với async with ở Python 3.10 và 3.11 chứ?

- contextlib.nullcontext(enter_result) trả enter_result khi vào ngữ cảnh và có thể làm phần thay thế cho trình quản lý tùy chọn. [`ch_400fd4d6aa7b89c5c451`](https://docs.python.org/3.10/library/contextlib.html#contextlib.nullcontext) · [`ch_ee3376fdf90f255d028c`](https://docs.python.org/3.11/library/contextlib.html#contextlib.nullcontext)
- Cả Python 3.10 và 3.11 đều dùng contextlib.nullcontext() trong ngữ cảnh bất đồng bộ. [`ch_9c1953bae26cb3addbb5`](https://docs.python.org/3.10/library/contextlib.html#contextlib.nullcontext) · [`ch_5cf60a4fce1df6adbb68`](https://docs.python.org/3.11/library/contextlib.html#contextlib.nullcontext)

## 18. Python 3.11

Có cách tạo sẵn một hàm lấy vài phần tử theo vị trí để truyền đi nơi khác không? Khi truyền nhiều vị trí thì kết quả có giữ thứ tự đã khai báo và được đóng gói theo kiểu gì?

- operator.itemgetter() tạo callable đọc phần tử bằng __getitem__. Khi có nhiều mục, kết quả là tuple theo thứ tự mục đã truyền. [`ch_edd45b30d01f6d4d6ef1`](https://docs.python.org/3.11/library/operator.html#operator.itemgetter) · [`ch_1738f29ab0533ba4f6bb`](https://docs.python.org/3.11/library/operator.html#operator.itemgetter)

## 19. Python 3.10

Với một đống cực tiểu có phần tử, mình thêm giá trị mới nhỏ hơn cả phần tử đầu. Thao tác chèn rồi lấy nhỏ nhất và thao tác lấy nhỏ nhất cũ rồi chèn sẽ trả về phần tử nào?

- heapq.heappushpop() chèn rồi lấy nhỏ nhất, vì vậy giá trị mới nhỏ hơn mọi giá trị cũ được trả về. [`ch_be1055ee148deb25204f`](https://docs.python.org/3.10/library/heapq.html#heapq.heappushpop)
- heapq.heapreplace() lấy và trả nhỏ nhất cũ rồi chèn giá trị mới. Giá trị trả về có thể lớn hơn giá trị vừa chèn. [`ch_6e3149d234c4bf813ed4`](https://docs.python.org/3.10/library/heapq.html#heapq.heapreplace) · [`ch_876549697a327b1e05f3`](https://docs.python.org/3.10/library/heapq.html#heapq.heapreplace)

## 20. Python 3.11

Khi tách chuỗi, hai dấu phẩy liền nhau có tạo phần rỗng nằm giữa không? Nếu bỏ dấu phân cách thì nhiều khoảng trắng liên tiếp được đếm ra sao?

- str.split(',') coi hai dấu phẩy liền nhau là hai dấu phân cách và tạo trường rỗng ở giữa. [`ch_d47f2bbd20da438737e5`](https://docs.python.org/3.11/library/stdtypes.html#str.split)
- str.split() với dấu phân cách mặc định gộp một dãy khoảng trắng liền nhau thành một dấu phân cách. [`ch_b5447668da876fb29d34`](https://docs.python.org/3.11/library/stdtypes.html#str.split)

## 21. Python 3.10

Mình muốn tách địa chỉ web để lấy đúng năm thành phần và để phần tham số sau dấu chấm phẩy nằm nguyên trong đường dẫn. Dùng hàm nào và năm thành phần là gì?

- urllib.parse.urlsplit() giữ tham số trong phần path và trả bộ năm giá trị có tên gồm scheme, netloc, path, query, fragment. [`ch_35ccd7158c83d518dea2`](https://docs.python.org/3.10/library/urllib.parse.html#urllib.parse.urlsplit) · [`ch_08443d4b596c2dadca43`](https://docs.python.org/3.10/library/urllib.parse.html#urllib.parse.urlsplit) · [`ch_c5ae22ef7289b64ce6ad`](https://docs.python.org/3.10/library/urllib.parse.html#urllib.parse.urlsplit)

## 22. Python 3.11

Khi bốc ngẫu nhiên không hoàn lại, mình có hai loại thẻ với số lượng lần lượt 4 và 2. Có tham số nào để khai báo số lượng thay vì tự tạo một danh sách lặp lại không? Cùng một loại thẻ có thể xuất hiện nhiều lần trong kết quả chứ?

- random.sample() hỗ trợ tham số từ khóa counts, cho phép biểu diễn số bản sao của từng phần tử đầu vào. [`ch_a8e19f621e7c9a5b1b9f`](https://docs.python.org/3.11/library/random.html#random.sample)
- Bốc không hoàn lại từng bản xuất hiện. Cùng một giá trị có thể được bốc nhiều lần nếu đầu vào có nhiều bản xuất hiện của giá trị ấy. [`ch_4ef8cc8756a22e7ac46d`](https://docs.python.org/3.11/library/random.html#random.sample) · [`ch_c9ec7ca5ee7630e4c066`](https://docs.python.org/3.11/library/random.html#random.sample)

## 23. Python 3.10

Khi tìm vị trí đầu tiên phù hợp với mẫu bằng biểu thức chính quy, một kết quả khớp chuỗi dài 0 có được biểu diễn giống tình huống không tìm ra vị trí nào không?

- re.search() trả Match của vị trí đầu tiên phù hợp, kể cả khi phần khớp dài 0. Trường hợp không có vị trí khớp trả None. [`ch_f49698dc58a0b1773a49`](https://docs.python.org/3.10/library/re.html#re.search)

## 24. Python 3.10

Mình cần kiểm tra các tệp trong một gói ZIP đã mở. Có phương thức nào đọc từng tệp để kiểm tra CRC và phần đầu tệp không? Kết quả khi phát hiện lỗi khác gì khi mọi tệp đều qua kiểm tra?

- ZipFile.testzip() đọc các tệp để kiểm tra CRC và phần đầu tệp. Nó trả tên tệp lỗi đầu tiên hoặc None nếu không có tệp lỗi. [`ch_1b7bf74f0e771374905e`](https://docs.python.org/3.10/library/zipfile.html#zipfile.ZipFile.testzip)
