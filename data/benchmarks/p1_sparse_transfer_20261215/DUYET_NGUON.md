# P1 · Phiếu đối chiếu nguồn cho 12 nhu cầu mới

Mỗi mục có hai cách viết. Câu hỏi và bằng chứng được đề xuất tự động, đang chờ người duyệt. Kiểm tra độ rõ nghĩa, đáp án và tính đầy đủ của từng bộ ID.

## unseen_01 · Python 3.10

Trong vòng lặp sự kiện bất đồng bộ, hàm nào lấy tác vụ đang chạy và trả gì nếu không có tác vụ nào đang chạy?

Trong vong lap su kien bat dong bo, ham nao lay tac vu dang chay va tra gi neu khong co tac vu nao dang chay?

[asyncio.current_task](https://docs.python.org/3.10/library/asyncio-task.html#asyncio.current_task) — Trả tác vụ đang chạy hoặc None nếu không có tác vụ đang chạy.

ch_b1647a61a395c18839bc

~~~~text
asyncio.current_task(loop=None)

Return the currently running Task instance, or None if
no task is running.

If loop is None get_running_loop() is used to get
the current loop.

New in version 3.7.
~~~~

## unseen_02 · Python 3.10

Mình có một tệp cơ sở dữ liệu DBM nhưng không rõ nên dùng mô đun nào để mở. Hàm nào giúp đoán và nếu đọc được tệp nhưng không đoán được định dạng thì nhận gì?

Minh co mot tep co so du lieu DBM nhung khong ro nen dung mo dun nao de mo. Ham nao giup doan va neu doc duoc tep nhung khong doan duoc dinh dang thi nhan gi?

[dbm.whichdb](https://docs.python.org/3.10/library/dbm.html#dbm.whichdb) — Đoán mô đun DBM để mở tệp và trả chuỗi rỗng khi không đoán được định dạng.

ch_7ea59ad0792d647e5400

~~~~text
dbm.whichdb(filename)

This function attempts to guess which of the several simple database modules
available — dbm.gnu , dbm.ndbm or dbm.dumb — should
be used to open a given file.
~~~~

ch_5a75fa81168f9d7f46bc

~~~~text
Returns one of the following values: None if the file can’t be opened
because it’s unreadable or doesn’t exist; the empty string ( '' ) if the
file’s format can’t be guessed; or a string containing the required module
name, such as 'dbm.ndbm' or 'dbm.gnu' .
~~~~

## unseen_03 · Python 3.10

Khi phân tích dòng lệnh, mình muốn mặc định cho phép trộn tùy chọn với đối số thông thường theo kiểu GNU. Dùng hàm nào?

Khi phan tich dong lenh, minh muon mac dinh cho phep tron tuy chon voi doi so thong thuong theo kieu GNU. Dung ham nao?

[getopt.gnu_getopt](https://docs.python.org/3.10/library/getopt.html#getopt.gnu_getopt) — Dùng cách quét kiểu GNU mặc định cho phép xen kẽ tùy chọn với đối số khác.

ch_8b0d48ea034af1f992a2

~~~~text
getopt.gnu_getopt(args, shortopts, longopts=[])

This function works like getopt() , except that GNU style scanning mode is
used by default. This means that option and non-option arguments may be
~~~~

ch_e69cbd0e4620522be468

~~~~text
intermixed. The getopt() function stops processing options as soon as a
non-option argument is encountered.

If the first character of the option string is '+' , or if the environment
variable POSIXLY_CORRECT is set, then option processing stops as
~~~~

## unseen_04 · Python 3.10

Muốn biết tên những thuật toán băm được bảo đảm hỗ trợ trên mọi nền tảng, mình cần xem thuộc tính nào và nó có kiểu dữ liệu gì?

Muon biet ten nhung thuat toan bam duoc bao dam ho tro tren moi nen tang, minh can xem thuoc tinh nao va no co kieu du lieu gi?

[hashlib.algorithms_guaranteed](https://docs.python.org/3.10/library/hashlib.html#hashlib.algorithms_guaranteed) — Tập hợp tên thuật toán băm được bảo đảm hỗ trợ trên mọi nền tảng.

ch_825e1f6ada1f28565208

~~~~text
hashlib.algorithms_guaranteed

A set containing the names of the hash algorithms guaranteed to be supported
by this module on all platforms.  Note that ‘md5’ is in this list despite
some upstream vendors offering an odd “FIPS compliant” Python build that
excludes it.

New in version 3.2.
~~~~

## unseen_05 · Python 3.10

Mình chỉ ánh xạ một phần tệp vào bộ nhớ. Phương thức nào cho biết độ dài tệp gốc và số đó có thể lớn hơn kích thước vùng ánh xạ không?

Minh chi anh xa mot phan tep vao bo nho. Phuong thuc nao cho biet do dai tep goc va so do co the lon hon kich thuoc vung anh xa khong?

[mmap.mmap.size](https://docs.python.org/3.10/library/mmap.html#mmap.mmap.size) — Trả độ dài tệp, có thể lớn hơn vùng được ánh xạ.

ch_2795784256025e20d8f9

~~~~text
size()

Return the length of the file, which can be larger than the size of the
memory-mapped area.
~~~~

## unseen_06 · Python 3.10

Mình đã thay đổi thiết lập ghi nhật ký hệ thống Unix. Hàm nào đóng kết nối syslog và đưa mô đun về trạng thái như khi mới nhập?

Minh da thay doi thiet lap ghi nhat ky he thong Unix. Ham nao dong ket noi syslog va dua mo dun ve trang thai nhu khi moi nhap?

[syslog.closelog](https://docs.python.org/3.10/library/syslog.html#syslog.closelog) — Đặt lại giá trị của mô đun và gọi hàm đóng nhật ký của hệ thống.

ch_67c252813410a1dab704

~~~~text
syslog.closelog()

Reset the syslog module values and call the system library closelog() .

This causes the module to behave as it does when initially imported.  For
~~~~

## unseen_07 · Python 3.11

Khi làm việc với biến ngữ cảnh, mình muốn lấy một bản sao của toàn bộ ngữ cảnh hiện tại. Hàm nào làm việc đó?

Khi lam viec voi bien ngu canh, minh muon lay mot ban sao cua toan bo ngu canh hien tai. Ham nao lam viec do?

[contextvars.copy_context](https://docs.python.org/3.11/library/contextvars.html#contextvars.copy_context) — Trả một bản sao của đối tượng ngữ cảnh hiện tại.

ch_b8bfbc37730ec14b3f56

~~~~text
contextvars.copy_context()

Returns a copy of the current Context object.

The following snippet gets a copy of the current context and prints
all variables and their values that are set in it:

```python
ctx: Context = copy_context()
print(list(ctx.items()))
```
~~~~

## unseen_08 · Python 3.11

Mình nhận được cấu hình TOML dưới dạng chuỗi, không phải tệp. Dùng hàm nào để đọc và kết quả thuộc kiểu dữ liệu nào?

Minh nhan duoc cau hinh TOML duoi dang chuoi, khong phai tep. Dung ham nao de doc va ket qua thuoc kieu du lieu nao?

[tomllib.loads](https://docs.python.org/3.11/library/tomllib.html#tomllib.loads) — Đọc TOML từ str và trả dict.

ch_5c54158be990df9c6dc1

~~~~text
tomllib.loads(s, /, *, parse_float=float)

Load TOML from a str object. Return a dict . Convert TOML
types to Python using this conversion table . The parse_float argument has the same meaning as in load() .
~~~~

## unseen_09 · Python 3.11

Mình cần tạo một lớp động với siêu lớp phù hợp bằng hàm tiện ích của thư viện chuẩn. Dùng hàm nào?

Minh can tao mot lop dong voi sieu lop phu hop bang ham tien ich cua thu vien chuan. Dung ham nao?

[types.new_class](https://docs.python.org/3.11/library/types.html#types.new_class) — Tạo đối tượng lớp động bằng metaclass thích hợp.

ch_b4d9feb47f5a8b36daf2

~~~~text
types.new_class(name, bases=(), kwds=None, exec_body=None)

Creates a class object dynamically using the appropriate metaclass.
~~~~

## unseen_10 · Python 3.11

Trên một đối tượng TestCase, phương thức nào đếm số ca kiểm thử mà nó đại diện và kết quả luôn là bao nhiêu?

Tren mot doi tuong TestCase, phuong thuc nao dem so ca kiem thu ma no dai dien va ket qua luon la bao nhieu?

[unittest.TestCase.countTestCases](https://docs.python.org/3.11/library/unittest.html#unittest.TestCase.countTestCases) — Trả số ca kiểm thử được đại diện, luôn là 1 cho TestCase.

ch_b5c18971217f24c90c9c

~~~~text
countTestCases()

Return the number of tests represented by this test object.  For TestCase instances, this will always be 1 .
~~~~

## unseen_11 · Python 3.11

Hàm nào lấy tập hợp tất cả mã múi giờ IANA có trên đường dẫn tìm kiếm múi giờ và tập hợp đó có được tính lại sau mỗi lần gọi không?

Ham nao lay tap hop tat ca ma mui gio IANA co tren duong dan tim kiem mui gio va tap hop do co duoc tinh lai sau moi lan goi khong?

[zoneinfo.available_timezones](https://docs.python.org/3.11/library/zoneinfo.html#zoneinfo.available_timezones) — Trả tập khóa múi giờ IANA khả dụng và tính lại ở mỗi lần gọi.

ch_8838afc4a203ec6634b2

~~~~text
zoneinfo.available_timezones()

Get a set containing all the valid keys for IANA time zones available
anywhere on the time zone path. This is recalculated on every call to the
function.

This function only includes canonical zone names and does not include
“special” zones such as those under the posix/ and right/ directories, or the posixrules zone.
~~~~

## unseen_12 · Python 3.11

Mình có một đoạn XML trong chuỗi và muốn phân tích thành đối tượng Element của cây phần tử. Dùng hàm nào nhận trực tiếp chuỗi và cho phép truyền bộ phân tích?

Minh co mot doan XML trong chuoi va muon phan tich thanh doi tuong Element cua cay phan tu. Dung ham nao nhan truc tiep chuoi va cho phep truyen bo phan tich?

[xml.etree.ElementTree.fromstring](https://docs.python.org/3.11/library/xml.etree.elementtree.html#xml.etree.ElementTree.fromstring) — Phân tích chuỗi XML với bộ phân tích tùy chọn và trả một Element.

ch_b1ef097f8373b3c70ecf

~~~~text
xml.etree.ElementTree.fromstring(text, parser=None)

Parses an XML section from a string constant.  Same as XML() . text is a string containing XML data. parser is an optional parser instance.
If not given, the standard XMLParser parser is used.
~~~~

ch_575432b9b1bc8390b233

~~~~text
Returns an Element instance.
~~~~
