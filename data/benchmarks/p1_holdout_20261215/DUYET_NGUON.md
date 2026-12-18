# P1 · Phiếu đối chiếu nguồn cho 12 nhu cầu mới

Mỗi mục có hai cách viết. Câu hỏi và bằng chứng được đề xuất tự động, đang chờ người duyệt. Kiểm tra độ rõ nghĩa, đáp án và tính đầy đủ của từng bộ ID.

## fresh_01 · Python 3.10

Mình có giá trị mode lấy từ thông tin một tệp. Hàm nào kiểm tra đó có phải thư mục không và khi đúng thì trả về gì?

Minh co gia tri mode lay tu thong tin mot tep. Ham nao kiem tra do co phai thu muc khong va khi dung thi tra ve gi?

[stat.S_ISDIR](https://docs.python.org/3.10/library/stat.html#stat.S_ISDIR) — Trả về giá trị khác 0 nếu mode thuộc một thư mục.

ch_6f842b6adedb615045c0

```text
stat.S_ISDIR(mode)

Return non-zero if the mode is from a directory.
```

## fresh_02 · Python 3.10

Khi nhập mô đun từ kho ZIP, mình muốn lấy mã nguồn theo tên đầy đủ. Dùng phương thức nào và nếu có mô đun nhưng thiếu mã nguồn thì nhận được gì?

Khi nhap mo dun tu kho ZIP, minh muon lay ma nguon theo ten day du. Dung phuong thuc nao va neu co mo dun nhung thieu ma nguon thi nhan duoc gi?

[zipimport.zipimporter.get_source](https://docs.python.org/3.10/library/zipimport.html#zipimport.zipimporter.get_source) — Trả mã nguồn của mô đun hoặc None khi có mô đun nhưng không có mã nguồn.

ch_8c393cc11026a0347a2a

```text
get_source(fullname)

Return the source code for the specified module. Raise ZipImportError if the module couldn’t be found, return None if the archive does contain the module, but has no source
for it.
```

## fresh_03 · Python 3.10

Mình đã đọc dữ liệu plist vào một đối tượng bytes. Dùng hàm nào để nạp trực tiếp dữ liệu này?

Minh da doc du lieu plist vao mot doi tuong bytes. Dung ham nao de nap truc tiep du lieu nay?

[plistlib.loads](https://docs.python.org/3.10/library/plistlib.html#plistlib.loads) — Nạp plist từ một đối tượng bytes.

ch_68f94ccfe96144e273cf

```text
plistlib.loads(data, *, fmt=None, dict_type=dict)

Load a plist from a bytes object. See load() for an explanation of
the keyword arguments.

New in version 3.4.
```

## fresh_04 · Python 3.10

Mình cần tách tên người nhận và địa chỉ thư từ trường To của email. Hàm nào làm được và nếu phân tích thất bại thì trả gì?

Minh can tach ten nguoi nhan va dia chi thu tu truong To cua email. Ham nao lam duoc va neu phan tich that bai thi tra gi?

[email.utils.parseaddr](https://docs.python.org/3.10/library/email.utils.html#email.utils.parseaddr) — Tách tên và địa chỉ email, trả cặp chuỗi rỗng nếu thất bại.

ch_00b9e4ad8fdbdba3a752

```text
email.utils.parseaddr(address, *, strict=True)

Parse address – which should be the value of some address-containing field such
```

ch_d34d8d5c588af20982a3

```text
as To or Cc – into its constituent realname and email address parts.  Returns a tuple of that information, unless the parse
fails, in which case a 2-tuple of ('', '') is returned.
```

## fresh_05 · Python 3.10

Mình muốn đo thời gian chạy một đoạn lệnh qua nhiều đợt bằng một hàm tiện ích. Hàm nào cho đặt số đợt và số lần chạy mỗi đợt, mặc định từng giá trị là bao nhiêu?

Minh muon do thoi gian chay mot doan lenh qua nhieu dot bang mot ham tien ich. Ham nao cho dat so dot va so lan chay moi dot, mac dinh tung gia tri la bao nhieu?

[timeit.repeat](https://docs.python.org/3.10/library/timeit.html#timeit.repeat) — Mặc định repeat bằng 5 và number bằng 1000000.

ch_0a40e360daaf73d4c345

```text
timeit.repeat(stmt='pass', setup='pass', timer=<default timer>, repeat=5, number=1000000, globals=None)
```

ch_c73cb93d2c5aaf99e711

```text
Create a Timer instance with the given statement, setup code and timer function and run its repeat() method with the given repeat count and number executions.  The optional globals argument specifies a
namespace in which to execute the code.
```

## fresh_06 · Python 3.10

Đang đọc tệp WAV, dùng phương thức nào để biết số kênh âm thanh và giá trị nào tương ứng với âm thanh nổi?

Dang doc tep WAV, dung phuong thuc nao de biet so kenh am thanh va gia tri nao tuong ung voi am thanh noi?

[wave.Wave_read.getnchannels](https://docs.python.org/3.10/library/wave.html#wave.Wave_read.getnchannels) — Trả số kênh âm thanh, stereo là 2.

ch_b1dba60a9545b1c6d9f7

```text
Wave_read.getnchannels()

Returns number of audio channels ( 1 for mono, 2 for stereo).
```

## fresh_07 · Python 3.11

Mình đã tạo bộ sắp xếp tô pô cho đồ thị phụ thuộc. Phương thức nào trả một trình lặp duyệt các đỉnh theo thứ tự tô pô?

Minh da tao bo sap xep to po cho do thi phu thuoc. Phuong thuc nao tra mot trinh lap duyet cac dinh theo thu tu to po?

[graphlib.TopologicalSorter.static_order](https://docs.python.org/3.11/library/graphlib.html#graphlib.TopologicalSorter.static_order) — Trả trình lặp qua các đỉnh theo thứ tự tô pô.

ch_65ed12ec0ce21d4dfbf2

```text
static_order()

Returns an iterator object which will iterate over nodes in a topological
order. When using this method, prepare() and done() should not be called. This method is
equivalent to:
```

## fresh_08 · Python 3.11

Muốn phát hiện bảng mã của tệp mã nguồn Python thì dùng hàm nào và nó gọi hàm đọc dòng tối đa mấy lần?

Muon phat hien bang ma cua tep ma nguon Python thi dung ham nao va no goi ham doc dong toi da may lan?

[tokenize.detect_encoding](https://docs.python.org/3.11/library/tokenize.html#tokenize.detect_encoding) — Phát hiện mã hóa của mã nguồn Python và gọi readline tối đa hai lần.

ch_8db62c9273835d18a590

```text
tokenize.detect_encoding(readline)

The detect_encoding() function is used to detect the encoding that
should be used to decode a Python source file. It requires one argument,
readline, in the same way as the tokenize() generator.
```

ch_2b9b376b0b6db8e47d27

```text
It will call readline a maximum of twice, and return the encoding used
(as a string) and a list of any lines (not decoded from bytes) it has read
in.
```

## fresh_09 · Python 3.11

Mình có một kiểu tổng quát đã được truyền đối số kiểu. Dùng hàm nào lấy các đối số sau khi thay thế và kết quả được đóng gói theo kiểu gì?

Minh co mot kieu tong quat da duoc truyen doi so kieu. Dung ham nao lay cac doi so sau khi thay the va ket qua duoc dong goi theo kieu gi?

[typing.get_args](https://docs.python.org/3.11/library/typing.html#typing.get_args) — Lấy các đối số kiểu sau thay thế dưới dạng tuple.

ch_8f14d7a9b20e5d0174d4

```text
typing.get_args(tp)

Get type arguments with all substitutions performed: for a typing object
of the form X[Y, Z, ...] return (Y, Z, ...) .
```

## fresh_10 · Python 3.11

Để phân biệt thư mục bản dựng theo nền tảng, mình cần một chuỗi nhận diện nền tảng hiện tại. Dùng hàm nào của thư viện chuẩn?

De phan biet thu muc ban dung theo nen tang, minh can mot chuoi nhan dien nen tang hien tai. Dung ham nao cua thu vien chuan?

[sysconfig.get_platform](https://docs.python.org/3.11/library/sysconfig.html#sysconfig.get_platform) — Trả chuỗi nhận diện nền tảng hiện tại, dùng để phân biệt thư mục bản dựng.

ch_462fcc19fcd301a9623a

```text
sysconfig.get_platform()

Return a string that identifies the current platform.

This is used mainly to distinguish platform-specific build directories and
platform-specific built distributions.  Typically includes the OS name and
version and the architecture (as supplied by ‘os.uname()’), although the
```

## fresh_11 · Python 3.11

Làm sao lấy tập hợp các số hiệu tín hiệu hợp lệ trên máy đang chạy và tại sao tập này có thể nhỏ hơn khoảng số hiệu lý thuyết?

Lam sao lay tap hop cac so hieu tin hieu hop le tren may dang chay va tai sao tap nay co the nho hon khoang so hieu ly thuyet?

[signal.valid_signals](https://docs.python.org/3.11/library/signal.html#signal.valid_signals) — Trả tập số hiệu tín hiệu hợp lệ, một số tín hiệu có thể được hệ thống dành riêng.

ch_a3ae95b93ea17a956436

```text
signal.valid_signals()

Return the set of valid signal numbers on this platform.  This can be
less than range(1, NSIG) if some signals are reserved by the system
for internal use.

New in version 3.8.
```

## fresh_12 · Python 3.11

Mình muốn kiểm tra phiên bản bộ nhớ đệm của lớp cơ sở trừu tượng. Hàm nào trả về mã hiện tại và có thể so sánh hai mã để kiểm tra bằng nhau không?

Minh muon kiem tra phien ban bo nho dem cua lop co so truu tuong. Ham nao tra ve ma hien tai va co the so sanh hai ma de kiem tra bang nhau khong?

[abc.get_cache_token](https://docs.python.org/3.11/library/abc.html#abc.get_cache_token) — Trả mã bộ nhớ đệm của lớp cơ sở trừu tượng, hỗ trợ so sánh bằng nhau.

ch_15f3165c4e002a2b6596

```text
abc.get_cache_token()

Returns the current abstract base class cache token.

The token is an opaque object (that supports equality testing) identifying
the current version of the abstract base class cache for virtual subclasses.
The token changes with every call to ABCMeta.register() on any ABC.

New in version 3.4.
```
