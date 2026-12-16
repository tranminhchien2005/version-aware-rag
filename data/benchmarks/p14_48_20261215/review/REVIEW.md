# Phiếu duyệt đáp án chuẩn

Bộ câu hỏi gồm **48** câu.

Mã đối chiếu bộ câu hỏi và nguồn `55c09a5db0ee2855fd23d3013066e1283c06c952bd9aef6a648ce12d0375659d`.

Đối chiếu từng ý, hành động mong đợi và phạm vi phiên bản với các đoạn nguồn bên dưới.
Điền `decision` là `approve`, `revise` hoặc `reject` trong `question_reviews.jsonl`. Ghi tên và ngày duyệt thực tế trong `reviewer` và `reviewed_at`. Nếu cần sửa, ghi nội dung trong `notes`, cập nhật bản đề riêng và tạo phiếu mới.

## 1. p1_01

Python 3.10 — Mình có một mã token. Trong mô đun token, hàm nào kiểm tra mã này có phải ký hiệu kết thúc (terminal) và trả gì nếu đúng?

Phiên bản yêu cầu **3.10**. Hành động mong đợi `answer`.

- token.ISTERMINAL(x) trả True nếu x là mã token terminal. — `ch_ff56544382d21529a2c3`

Bộ bằng chứng 1 gồm `ch_ff56544382d21529a2c3`.

### ch_ff56544382d21529a2c3 · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/token.html#token.ISTERMINAL>)

    token.ISTERMINAL(x)
    token.ISTERMINAL(x)

    Return True for terminal token values.

## 2. p1_02

Python 3.11 — Muốn lấy bảng ký hiệu cấp cao nhất của một đoạn mã nguồn bằng mô đun symtable thì gọi hàm nào, với những đối số nào?

Phiên bản yêu cầu **3.11**. Hành động mong đợi `answer`.

- symtable.symtable(code, filename, compile_type) trả về SymbolTable cấp cao nhất của mã nguồn. — `ch_b6489e4b5d241e4b860c`

Bộ bằng chứng 1 gồm `ch_b6489e4b5d241e4b860c`.

### ch_b6489e4b5d241e4b860c · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/symtable.html#symtable.symtable>)

    symtable.symtable(code, filename, compile_type)
    symtable.symtable(code, filename, compile_type)

    Return the toplevel SymbolTable for the Python source code . filename is the name of the file containing the code. compile_type is
    like the mode argument to compile() .

## 3. p1_03

Python 3.10 — Trên Unix, mình biết tên đăng nhập và muốn lấy bản ghi người dùng trong cơ sở dữ liệu mật khẩu. Mô đun pwd có hàm nào nhận tên đó?

Phiên bản yêu cầu **3.10**. Hành động mong đợi `answer`.

- pwd.getpwnam(name) trả bản ghi ứng với tên người dùng đã cho. — `ch_d8db2169f005c7695bd0`

Bộ bằng chứng 1 gồm `ch_d8db2169f005c7695bd0`.

### ch_d8db2169f005c7695bd0 · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/pwd.html#pwd.getpwnam>)

    pwd.getpwnam(name)
    pwd.getpwnam(name)

    Return the password database entry for the given user name.

## 4. p1_04

Python 3.11 — Trong grp, hàm nào tra nhóm theo GID dạng số? Nếu không có bản ghi thì phát sinh ngoại lệ gì?

Phiên bản yêu cầu **3.11**. Hành động mong đợi `answer`.

- grp.getgrgid(id) tra nhóm theo GID và ném KeyError nếu không tìm thấy. — `ch_ecead8bdcb77ddeb718e`

Bộ bằng chứng 1 gồm `ch_ecead8bdcb77ddeb718e`.

### ch_ecead8bdcb77ddeb718e · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/grp.html#grp.getgrgid>)

    grp.getgrgid(id)
    Changed in version 3.10: TypeError is raised for non-integer arguments like floats or strings.
    grp.getgrgid(id)

    Return the group database entry for the given numeric group ID. KeyError is raised if the entry asked for cannot be found.

    Changed in version 3.10: TypeError is raised for non-integer arguments like floats or strings.

## 5. p1_05

Python 3.10 — Mình muốn đếm số mục hiện có trong lịch sử nhập lệnh của readline. Gọi hàm nào để lấy con số hiện tại?

Phiên bản yêu cầu **3.10**. Hành động mong đợi `answer`.

- readline.get_current_history_length() trả số mục hiện có trong lịch sử. — `ch_b58e306d23eac030dba5`

Bộ bằng chứng 1 gồm `ch_b58e306d23eac030dba5`.

### ch_b58e306d23eac030dba5 · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/readline.html#readline.get_current_history_length>)

    readline.get_current_history_length()
    readline.get_current_history_length()

    Return the number of items currently in the history.  (This is different from get_history_length() , which returns the maximum number of lines that will
    be written to a history file.)

## 6. p1_06

Python 3.11 — Trong resource, hàm nào cho biết một trang bộ nhớ hệ thống có bao nhiêu byte? Con số đó có nhất thiết trùng kích thước trang phần cứng không?

Phiên bản yêu cầu **3.11**. Hành động mong đợi `answer`.

- resource.getpagesize() trả số byte của một trang hệ thống, có thể khác kích thước trang phần cứng. — `ch_f1fcf4224506d5599fb3`

Bộ bằng chứng 1 gồm `ch_f1fcf4224506d5599fb3`.

### ch_f1fcf4224506d5599fb3 · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/resource.html#resource.getpagesize>)

    resource.getpagesize()
    resource.getpagesize()

    Returns the number of bytes in a system page. (This need not be the same as the
    hardware page size.)

## 7. p1_07

Python 3.10 — Mình có dữ liệu quoted-printable dạng bytes trong bộ nhớ. Dùng hàm nào của quopri để giải mã trực tiếp và kết quả thuộc kiểu gì?

Phiên bản yêu cầu **3.10**. Hành động mong đợi `answer`.

- quopri.decodestring(s) nhận bytes và trả bytes đã giải mã. — `ch_1ea571de81c641698bde`

Bộ bằng chứng 1 gồm `ch_1ea571de81c641698bde`.

### ch_1ea571de81c641698bde · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/quopri.html#quopri.decodestring>)

    quopri.decodestring(s, header=False)
    quopri.decodestring(s, header=False)

    Like decode() , except that it accepts a source bytes and
    returns the corresponding decoded bytes .

## 8. p1_08

Python 3.11 — Với mô đun tty, mình cần chuyển một mô tả tệp sang chế độ raw. Hàm nào làm việc đó và mặc định dùng giá trị when nào?

Phiên bản yêu cầu **3.11**. Hành động mong đợi `answer`.

- tty.setraw(fd) chuyển sang raw, mặc định when là termios.TCSAFLUSH. — `ch_fd7799134972d70b8555`

Bộ bằng chứng 1 gồm `ch_fd7799134972d70b8555`.

### ch_fd7799134972d70b8555 · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/tty.html#tty.setraw>)

    tty.setraw(fd, when=termios.TCSAFLUSH)
    tty.setraw(fd, when=termios.TCSAFLUSH)

    Change the mode of the file descriptor fd to raw. If when is omitted, it
    defaults to termios.TCSAFLUSH , and is passed to termios.tcsetattr() .

## 9. p1_09

Python 3.10 — Mình muốn thử biên dịch một lệnh tương tác bằng codeop. Hàm nào mặc định dùng symbol là 'single' và trả gì khi mã hợp lệ, hoàn chỉnh?

Phiên bản yêu cầu **3.10**. Hành động mong đợi `answer`.

- codeop.compile_command mặc định dùng symbol='single' và trả đối tượng mã khi mã hợp lệ, hoàn chỉnh. — `ch_f33e0ba3e8668bb161d3`

Bộ bằng chứng 1 gồm `ch_f33e0ba3e8668bb161d3`.

### ch_f33e0ba3e8668bb161d3 · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/codeop.html#codeop.compile_command>)

    codeop.compile_command(source, filename='<input>', symbol='single')
    codeop.compile_command(source, filename='<input>', symbol='single')

    Tries to compile source , which should be a string of Python code and return a
    code object if source is valid Python code.  In that case, the filename


## 10. p1_10

Python 3.11 — Mình đang dùng một đối tượng POP3 của poplib. Phương thức nào cho biết tình trạng hộp thư và hai số trong kết quả có thứ tự thế nào?

Phiên bản yêu cầu **3.11**. Hành động mong đợi `answer`.

- POP3.stat() trả tuple gồm số thư rồi đến kích thước hộp thư. — `ch_d894e2dfd869e0952e1d`

Bộ bằng chứng 1 gồm `ch_d894e2dfd869e0952e1d`.

### ch_d894e2dfd869e0952e1d · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/poplib.html#poplib.POP3.stat>)

    POP3.stat()
    POP3.stat()

    Get mailbox status.  The result is a tuple of 2 integers: (message count, mailbox size) .

## 11. p1_11

Python 3.10 — Với một selector của mô đun selectors, mình muốn xem ánh xạ từ đối tượng tệp đã đăng ký sang khóa selector. Gọi phương thức nào?

Phiên bản yêu cầu **3.10**. Hành động mong đợi `answer`.

- selectors.BaseSelector.get_map() trả ánh xạ từ đối tượng tệp sang khóa selector. — `ch_34f32a65506630773bee`

Bộ bằng chứng 1 gồm `ch_34f32a65506630773bee`.

### ch_34f32a65506630773bee · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/selectors.html#selectors.BaseSelector.get_map>)

    abstractmethod get_map()
    abstractmethod get_map()

    Return a mapping of file objects to selector keys.

    This returns a Mapping instance mapping
    registered file objects to their associated SelectorKey instance.

## 12. p1_12

Python 3.11 — Trong turtle, muốn đo khoảng cách từ rùa hiện tại đến một con rùa khác thì dùng hàm nào và đơn vị tính là gì?

Phiên bản yêu cầu **3.11**. Hành động mong đợi `answer`.

- turtle.distance nhận một con rùa khác và trả khoảng cách theo đơn vị bước rùa. — `ch_a69ee595acc18a8544b9`

Bộ bằng chứng 1 gồm `ch_a69ee595acc18a8544b9`.

### ch_a69ee595acc18a8544b9 · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/turtle.html#turtle.distance>)

    turtle.distance(x, y=None)
    turtle.distance(x, y=None)

    Parameters:

    x – a number or a pair/vector of numbers or a turtle instance

    y – a number if x is a number, else None

    Return the distance from the turtle to (x,y), the given vector, or the given
    other turtle, in turtle step units.



## 13. p1_13

Python 3.10 — Trên Windows, mình cần xóa một giá trị có tên trong khóa Registry đang mở. Hàm nào của winreg làm việc này và thứ tự hai đối số ra sao?

Phiên bản yêu cầu **3.10**. Hành động mong đợi `answer`.

- winreg.DeleteValue(key, value) nhận khóa trước, tên giá trị sau. — `ch_195e9d6e489eda08ab19`

Bộ bằng chứng 1 gồm `ch_195e9d6e489eda08ab19`.

### ch_195e9d6e489eda08ab19 · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/winreg.html#winreg.DeleteValue>)

    winreg.DeleteValue(key, value)
    winreg.DeleteValue(key, value)

    Removes a named value from a registry key.

    key is an already open key, or one of the predefined HKEY_* constants .

    value is a string that identifies the value to remove.

    Raises an auditing event winreg.DeleteValue with arguments key , value .

## 14. p1_14

Python 3.11 — Trên Windows, hàm nào trong winsound cho loa máy tính phát âm với tần số và thời lượng tùy chọn? Hai đại lượng dùng đơn vị nào?

Phiên bản yêu cầu **3.11**. Hành động mong đợi `answer`.

- winsound.Beep(frequency, duration) nhận tần số tính bằng hertz và thời lượng tính bằng mili giây. — `ch_160ea996fd5fab06cb07`

Bộ bằng chứng 1 gồm `ch_160ea996fd5fab06cb07`.

### ch_160ea996fd5fab06cb07 · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/winsound.html#winsound.Beep>)

    winsound.Beep(frequency, duration)
    winsound.Beep(frequency, duration)

    Beep the PC’s speaker. The frequency parameter specifies frequency, in hertz,
    of the sound, and must be in the range 37 through 32,767. The duration parameter specifies the number of milliseconds the sound should last.  If the


## 15. p1_15

Python 3.10 — Trong marshal, hàm nào chuyển dữ liệu dạng bytes trong bộ nhớ thành một giá trị? Nếu còn byte thừa sau giá trị hợp lệ thì sao?

Phiên bản yêu cầu **3.10**. Hành động mong đợi `answer`.

- marshal.loads(bytes) đọc giá trị và bỏ qua các byte thừa. — `ch_f90ae89997ed8f0d8d21`

Bộ bằng chứng 1 gồm `ch_f90ae89997ed8f0d8d21`.

### ch_f90ae89997ed8f0d8d21 · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/marshal.html#marshal.loads>)

    marshal.loads(bytes)
    marshal.loads(bytes)

    Convert the bytes-like object to a value.  If no valid value is found, raise EOFError , ValueError or TypeError .  Extra bytes in the
    input are ignored.

    Raises an auditing event marshal.loads with argument bytes .



## 16. p1_16

Python 3.11 — Trên Unix, hàm nào của pty mở một cặp thiết bị đầu cuối giả và trả hai mô tả tệp theo thứ tự nào?

Phiên bản yêu cầu **3.11**. Hành động mong đợi `answer`.

- pty.openpty() trả cặp mô tả tệp theo thứ tự (master, slave). — `ch_b439510094265c13259a`

Bộ bằng chứng 1 gồm `ch_b439510094265c13259a`.

### ch_b439510094265c13259a · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/pty.html#pty.openpty>)

    pty.openpty()
    pty.openpty()

    Open a new pseudo-terminal pair, using os.openpty() if possible, or
    emulation code for generic Unix systems. Return a pair of file descriptors (master, slave) , for the master and the slave end, respectively.

## 17. p1_17

Python 3.10 — Khi nào sched.scheduler.empty() trả True?

Phiên bản yêu cầu **3.10**. Hành động mong đợi `answer`.

- Hàm trả True khi hàng đợi sự kiện rỗng. — `ch_a1c05a3d230a7ff584d6`

Bộ bằng chứng 1 gồm `ch_a1c05a3d230a7ff584d6`.

### ch_a1c05a3d230a7ff584d6 · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/sched.html#sched.scheduler.empty>)

    scheduler.empty()
    scheduler.empty()

    Return True if the event queue is empty.

## 18. p1_18

Python 3.11 — Trong chữ ký py_compile.compile, doraise và quiet mặc định bằng bao nhiêu?

Phiên bản yêu cầu **3.11**. Hành động mong đợi `answer`.

- doraise mặc định là False và quiet mặc định là 0. — `ch_5d8c2fd8495bc27abf3c` · `ch_5a27a8e4adc23e13618d` · `ch_06af6d9360eaf021c736` · `ch_b0c104bcda7d26b879cc` · `ch_90ce2582d713103ddd53` · `ch_86cc4154c7da212ab64d` · `ch_832feb149085d4eac117` · `ch_f0390f167961b3d66fba` · `ch_436c74a6e20c3da4c6ab` · `ch_cf0f98d10fb74a45d1b7` · `ch_4f59c51e77871fb76ec1` · `ch_fbc8ea3f726474aa5f83` · `ch_6275c08068eb62713158` · `ch_7ae9ff41fe54b20c7b1b` · `ch_9162621a50a56019a58e` · `ch_519827f1d1e5e4be8ea1` · `ch_3baaf44e3b7b74e5ec9f` · `ch_7bdc5cd36e28e5c310ea` · `ch_745732f853b17cce2c2b` · `ch_a0242802055a91251fb8` · `ch_853f0ae33feb35cb9385` · `ch_4ea6df8f6300fcaa8aea` · `ch_806e926a3634ec9068ad` · `ch_27a8093ac60065f4189e` · `ch_0845fd25bb8b1df88ec2` · `ch_703dd760ca9f187bf840` · `ch_a8e163e8f3e8144b699b` · `note_7c46e7660665bbb51804` · `note_3810cdfb096b2cc8ecea` · `note_ed7fb50fbdce9dae7a61` · `note_177a18edd4ce763c515e` · `note_8cc97bcabcb4ee5159dc` · `note_f84b116a9f382237662f` · `note_4dfe9822894a1943dae9`

Bộ bằng chứng 1 gồm `ch_5d8c2fd8495bc27abf3c`.

Bộ bằng chứng 2 gồm `ch_5a27a8e4adc23e13618d`.

Bộ bằng chứng 3 gồm `ch_06af6d9360eaf021c736`.

Bộ bằng chứng 4 gồm `ch_b0c104bcda7d26b879cc`.

Bộ bằng chứng 5 gồm `ch_90ce2582d713103ddd53`.

Bộ bằng chứng 6 gồm `ch_86cc4154c7da212ab64d`.

Bộ bằng chứng 7 gồm `ch_832feb149085d4eac117`.

Bộ bằng chứng 8 gồm `ch_f0390f167961b3d66fba`.

Bộ bằng chứng 9 gồm `ch_436c74a6e20c3da4c6ab`.

Bộ bằng chứng 10 gồm `ch_cf0f98d10fb74a45d1b7`.

Bộ bằng chứng 11 gồm `ch_4f59c51e77871fb76ec1`.

Bộ bằng chứng 12 gồm `ch_fbc8ea3f726474aa5f83`.

Bộ bằng chứng 13 gồm `ch_6275c08068eb62713158`.

Bộ bằng chứng 14 gồm `ch_7ae9ff41fe54b20c7b1b`.

Bộ bằng chứng 15 gồm `ch_9162621a50a56019a58e`.

Bộ bằng chứng 16 gồm `ch_519827f1d1e5e4be8ea1`.

Bộ bằng chứng 17 gồm `ch_3baaf44e3b7b74e5ec9f`.

Bộ bằng chứng 18 gồm `ch_7bdc5cd36e28e5c310ea`.

Bộ bằng chứng 19 gồm `ch_745732f853b17cce2c2b`.

Bộ bằng chứng 20 gồm `ch_a0242802055a91251fb8`.

Bộ bằng chứng 21 gồm `ch_853f0ae33feb35cb9385`.

Bộ bằng chứng 22 gồm `ch_4ea6df8f6300fcaa8aea`.

Bộ bằng chứng 23 gồm `ch_806e926a3634ec9068ad`.

Bộ bằng chứng 24 gồm `ch_27a8093ac60065f4189e`.

Bộ bằng chứng 25 gồm `ch_0845fd25bb8b1df88ec2`.

Bộ bằng chứng 26 gồm `ch_703dd760ca9f187bf840`.

Bộ bằng chứng 27 gồm `ch_a8e163e8f3e8144b699b`.

Bộ bằng chứng 28 gồm `note_7c46e7660665bbb51804`.

Bộ bằng chứng 29 gồm `note_3810cdfb096b2cc8ecea`.

Bộ bằng chứng 30 gồm `note_ed7fb50fbdce9dae7a61`.

Bộ bằng chứng 31 gồm `note_177a18edd4ce763c515e`.

Bộ bằng chứng 32 gồm `note_8cc97bcabcb4ee5159dc`.

Bộ bằng chứng 33 gồm `note_f84b116a9f382237662f`.

Bộ bằng chứng 34 gồm `note_4dfe9822894a1943dae9`.

### ch_5d8c2fd8495bc27abf3c · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/py_compile.html#py_compile.compile>)

    py_compile.compile(file, cfile=None, dfile=None, doraise=False, optimize=-1, invalidation_mode=PycInvalidationMode.TIMESTAMP, quiet=0)
    py_compile.compile(file, cfile=None, dfile=None, doraise=False, optimize=-1, 

### ch_5a27a8e4adc23e13618d · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/py_compile.html#py_compile.compile>)

    py_compile.compile(file, cfile=None, dfile=None, doraise=False, optimize=-1, invalidation_mode=PycInvalidationMode.TIMESTAMP, quiet=0)
    invalidation_mode=PycInvalidationMode.TIMESTAMP, quiet=0)

    Compile a source file to byte-code and write out the byte-code cache 

### ch_06af6d9360eaf021c736 · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/py_compile.html#py_compile.compile>)

    py_compile.compile(file, cfile=None, dfile=None, doraise=False, optimize=-1, invalidation_mode=PycInvalidationMode.TIMESTAMP, quiet=0)
    file.
    The source code is loaded from the file named file .  The byte-code is


### ch_b0c104bcda7d26b879cc · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/py_compile.html#py_compile.compile>)

    py_compile.compile(file, cfile=None, dfile=None, doraise=False, optimize=-1, invalidation_mode=PycInvalidationMode.TIMESTAMP, quiet=0)
    written to cfile , which defaults to the PEP 3147 / PEP 488 path, ending
    in .pyc .


### ch_90ce2582d713103ddd53 · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/py_compile.html#py_compile.compile>)

    py_compile.compile(file, cfile=None, dfile=None, doraise=False, optimize=-1, invalidation_mode=PycInvalidationMode.TIMESTAMP, quiet=0)
    For example, if file is /foo/bar/baz.py cfile will default to /foo/bar/__pycache__/baz.cpython-32.pyc for 

### ch_86cc4154c7da212ab64d · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/py_compile.html#py_compile.compile>)

    py_compile.compile(file, cfile=None, dfile=None, doraise=False, optimize=-1, invalidation_mode=PycInvalidationMode.TIMESTAMP, quiet=0)
    Python 3.2.  If dfile is
    specified, it is used instead of file as the name of the source file from
    which source lines are obtained for display in exception tracebacks.


### ch_832feb149085d4eac117 · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/py_compile.html#py_compile.compile>)

    py_compile.compile(file, cfile=None, dfile=None, doraise=False, optimize=-1, invalidation_mode=PycInvalidationMode.TIMESTAMP, quiet=0)
    If doraise is true, a PyCompileError is raised
    when an error is encountered while compiling file . If doraise is false


### ch_f0390f167961b3d66fba · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/py_compile.html#py_compile.compile>)

    py_compile.compile(file, cfile=None, dfile=None, doraise=False, optimize=-1, invalidation_mode=PycInvalidationMode.TIMESTAMP, quiet=0)
    (the default), an error string is written to sys.stderr , but no exception


### ch_436c74a6e20c3da4c6ab · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/py_compile.html#py_compile.compile>)

    py_compile.compile(file, cfile=None, dfile=None, doraise=False, optimize=-1, invalidation_mode=PycInvalidationMode.TIMESTAMP, quiet=0)
    is raised.  This function returns the path to byte-compiled file, i.e.
    whatever cfile value was used.



### ch_cf0f98d10fb74a45d1b7 · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/py_compile.html#py_compile.compile>)

    py_compile.compile(file, cfile=None, dfile=None, doraise=False, optimize=-1, invalidation_mode=PycInvalidationMode.TIMESTAMP, quiet=0)
    The doraise and quiet arguments determine how errors are handled while
    compiling file. If quiet is 0 or 1, and doraise is false, the default


### ch_4f59c51e77871fb76ec1 · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/py_compile.html#py_compile.compile>)

    py_compile.compile(file, cfile=None, dfile=None, doraise=False, optimize=-1, invalidation_mode=PycInvalidationMode.TIMESTAMP, quiet=0)
    behaviour is enabled: an error string is written to sys.stderr , and the
    function returns None instead of a path. If doraise is true,


### ch_fbc8ea3f726474aa5f83 · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/py_compile.html#py_compile.compile>)

    py_compile.compile(file, cfile=None, dfile=None, doraise=False, optimize=-1, invalidation_mode=PycInvalidationMode.TIMESTAMP, quiet=0)
    a PyCompileError is raised instead. However if quiet is 2,
    no message is written, and doraise has no effect.



### ch_6275c08068eb62713158 · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/py_compile.html#py_compile.compile>)

    py_compile.compile(file, cfile=None, dfile=None, doraise=False, optimize=-1, invalidation_mode=PycInvalidationMode.TIMESTAMP, quiet=0)
    If the path that cfile becomes (either explicitly specified or computed)
    is a symlink or non-regular file, FileExistsError will be raised.


### ch_7ae9ff41fe54b20c7b1b · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/py_compile.html#py_compile.compile>)

    py_compile.compile(file, cfile=None, dfile=None, doraise=False, optimize=-1, invalidation_mode=PycInvalidationMode.TIMESTAMP, quiet=0)
    This is to act as a warning that import will turn those paths into regular
    files if it is allowed to write byte-compiled files to those paths. This is


### ch_9162621a50a56019a58e · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/py_compile.html#py_compile.compile>)

    py_compile.compile(file, cfile=None, dfile=None, doraise=False, optimize=-1, invalidation_mode=PycInvalidationMode.TIMESTAMP, quiet=0)
    a side-effect of import using file renaming to place the final byte-compiled
    file into place to prevent concurrent file writing issues.



### ch_519827f1d1e5e4be8ea1 · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/py_compile.html#py_compile.compile>)

    py_compile.compile(file, cfile=None, dfile=None, doraise=False, optimize=-1, invalidation_mode=PycInvalidationMode.TIMESTAMP, quiet=0)
    optimize controls the optimization level and is passed to the built-in compile() function.  The default of -1 selects the optimization
    level of the current interpreter.



### ch_3baaf44e3b7b74e5ec9f · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/py_compile.html#py_compile.compile>)

    py_compile.compile(file, cfile=None, dfile=None, doraise=False, optimize=-1, invalidation_mode=PycInvalidationMode.TIMESTAMP, quiet=0)
    invalidation_mode should be a member of the PycInvalidationMode enum and controls how the generated bytecode cache is invalidated at


### ch_7bdc5cd36e28e5c310ea · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/py_compile.html#py_compile.compile>)

    py_compile.compile(file, cfile=None, dfile=None, doraise=False, optimize=-1, invalidation_mode=PycInvalidationMode.TIMESTAMP, quiet=0)
    runtime.  The default is PycInvalidationMode.CHECKED_HASH if
    the SOURCE_DATE_EPOCH environment variable is set, otherwise


### ch_745732f853b17cce2c2b · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/py_compile.html#py_compile.compile>)

    py_compile.compile(file, cfile=None, dfile=None, doraise=False, optimize=-1, invalidation_mode=PycInvalidationMode.TIMESTAMP, quiet=0)
    the default is PycInvalidationMode.TIMESTAMP .

    Changed in version 3.2: Changed default value of cfile to be PEP 3147 -compliant.  Previous


### ch_a0242802055a91251fb8 · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/py_compile.html#py_compile.compile>)

    py_compile.compile(file, cfile=None, dfile=None, doraise=False, optimize=-1, invalidation_mode=PycInvalidationMode.TIMESTAMP, quiet=0)
    default was file + 'c' ( 'o' if optimization was enabled).
    Also added the optimize parameter.



### ch_853f0ae33feb35cb9385 · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/py_compile.html#py_compile.compile>)

    py_compile.compile(file, cfile=None, dfile=None, doraise=False, optimize=-1, invalidation_mode=PycInvalidationMode.TIMESTAMP, quiet=0)
    Changed in version 3.4: Changed code to use importlib for the byte-code cache file writing.


### ch_4ea6df8f6300fcaa8aea · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/py_compile.html#py_compile.compile>)

    py_compile.compile(file, cfile=None, dfile=None, doraise=False, optimize=-1, invalidation_mode=PycInvalidationMode.TIMESTAMP, quiet=0)
    This means file creation/writing semantics now match what importlib does, e.g. permissions, write-and-move semantics, etc. Also added the


### ch_806e926a3634ec9068ad · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/py_compile.html#py_compile.compile>)

    py_compile.compile(file, cfile=None, dfile=None, doraise=False, optimize=-1, invalidation_mode=PycInvalidationMode.TIMESTAMP, quiet=0)
    caveat that FileExistsError is raised if cfile is a symlink or
    non-regular file.



### ch_27a8093ac60065f4189e · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/py_compile.html#py_compile.compile>)

    py_compile.compile(file, cfile=None, dfile=None, doraise=False, optimize=-1, invalidation_mode=PycInvalidationMode.TIMESTAMP, quiet=0)
    Changed in version 3.7: The invalidation_mode parameter was added as specified in PEP 552 .


### ch_0845fd25bb8b1df88ec2 · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/py_compile.html#py_compile.compile>)

    py_compile.compile(file, cfile=None, dfile=None, doraise=False, optimize=-1, invalidation_mode=PycInvalidationMode.TIMESTAMP, quiet=0)
    If the SOURCE_DATE_EPOCH environment variable is set, invalidation_mode will be forced to PycInvalidationMode.CHECKED_HASH .



### ch_703dd760ca9f187bf840 · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/py_compile.html#py_compile.compile>)

    py_compile.compile(file, cfile=None, dfile=None, doraise=False, optimize=-1, invalidation_mode=PycInvalidationMode.TIMESTAMP, quiet=0)
    Changed in version 3.7.2: The SOURCE_DATE_EPOCH environment variable no longer
    overrides the value of the invalidation_mode argument, and determines


### ch_a8e163e8f3e8144b699b · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/py_compile.html#py_compile.compile>)

    py_compile.compile(file, cfile=None, dfile=None, doraise=False, optimize=-1, invalidation_mode=PycInvalidationMode.TIMESTAMP, quiet=0)
    its default value instead.

    Changed in version 3.8: The quiet parameter was added.

### note_7c46e7660665bbb51804 · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/py_compile.html#py_compile.compile>)

    py_compile.compile(file, cfile=None, dfile=None, doraise=False, optimize=-1, invalidation_mode=PycInvalidationMode.TIMESTAMP, quiet=0)
    Changed in version 3.2: Changed default value of cfile to be PEP 3147 -compliant.  Previous
    default was file + 'c' ( 'o' if optimization was enabled).
    Also added the optimize parameter.

### note_3810cdfb096b2cc8ecea · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/py_compile.html#py_compile.compile>)

    py_compile.compile(file, cfile=None, dfile=None, doraise=False, optimize=-1, invalidation_mode=PycInvalidationMode.TIMESTAMP, quiet=0)
    Changed in version 3.4: Changed code to use importlib for the byte-code cache file writing.


### note_ed7fb50fbdce9dae7a61 · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/py_compile.html#py_compile.compile>)

    py_compile.compile(file, cfile=None, dfile=None, doraise=False, optimize=-1, invalidation_mode=PycInvalidationMode.TIMESTAMP, quiet=0)
    This means file creation/writing semantics now match what importlib does, e.g. permissions, write-and-move semantics, etc. Also added the


### note_177a18edd4ce763c515e · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/py_compile.html#py_compile.compile>)

    py_compile.compile(file, cfile=None, dfile=None, doraise=False, optimize=-1, invalidation_mode=PycInvalidationMode.TIMESTAMP, quiet=0)
    caveat that FileExistsError is raised if cfile is a symlink or
    non-regular file.

### note_8cc97bcabcb4ee5159dc · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/py_compile.html#py_compile.compile>)

    py_compile.compile(file, cfile=None, dfile=None, doraise=False, optimize=-1, invalidation_mode=PycInvalidationMode.TIMESTAMP, quiet=0)
    Changed in version 3.7: The invalidation_mode parameter was added as specified in PEP 552 .
    If the SOURCE_DATE_EPOCH environment variable is set, invalidation_mode will be forced to PycInvalidationMode.CHECKED_HASH .

### note_f84b116a9f382237662f · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/py_compile.html#py_compile.compile>)

    py_compile.compile(file, cfile=None, dfile=None, doraise=False, optimize=-1, invalidation_mode=PycInvalidationMode.TIMESTAMP, quiet=0)
    Changed in version 3.7.2: The SOURCE_DATE_EPOCH environment variable no longer
    overrides the value of the invalidation_mode argument, and determines
    its default value instead.

### note_4dfe9822894a1943dae9 · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/py_compile.html#py_compile.compile>)

    py_compile.compile(file, cfile=None, dfile=None, doraise=False, optimize=-1, invalidation_mode=PycInvalidationMode.TIMESTAMP, quiet=0)
    Changed in version 3.8: The quiet parameter was added.

## 19. p1_19

Python 3.10 — Trong chữ ký argparse.ArgumentParser.parse_known_args, nếu bỏ qua args và namespace thì mỗi tham số có giá trị mặc định nào?

Phiên bản yêu cầu **3.10**. Hành động mong đợi `answer`.

- Cả args và namespace đều mặc định là None. — `ch_ab9b4ae83ad805f087e3`

Bộ bằng chứng 1 gồm `ch_ab9b4ae83ad805f087e3`.

### ch_ab9b4ae83ad805f087e3 · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/argparse.html#argparse.ArgumentParser.parse_known_args>)

    ArgumentParser.parse_known_args(args=None, namespace=None)
    ArgumentParser.parse_known_args(args=None, namespace=None)

## 20. p1_20

Python 3.11 — faulthandler.is_enabled() kiểm tra điều gì?

Phiên bản yêu cầu **3.11**. Hành động mong đợi `answer`.

- Hàm kiểm tra bộ xử lý lỗi của faulthandler có đang bật hay không. — `ch_82f538c8aa9739d8fffd`

Bộ bằng chứng 1 gồm `ch_82f538c8aa9739d8fffd`.

### ch_82f538c8aa9739d8fffd · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/faulthandler.html#faulthandler.is_enabled>)

    faulthandler.is_enabled()
    faulthandler.is_enabled()

    Check if the fault handler is enabled.

## 21. p1_21

Python 3.10 — Khi mở shelf với writeback=True, shelve.Shelf.sync() làm gì với các mục đang lưu trong bộ nhớ đệm? Sau đó bộ đệm còn giữ chúng không?

Phiên bản yêu cầu **3.10**. Hành động mong đợi `answer`.

- Phương thức ghi lại toàn bộ mục trong bộ đệm rồi làm trống bộ đệm. — `ch_e7e07d927dd3f3185739`

Bộ bằng chứng 1 gồm `ch_e7e07d927dd3f3185739`.

### ch_e7e07d927dd3f3185739 · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/shelve.html#shelve.Shelf.sync>)

    Shelf.sync()
    Shelf.sync()

    Write back all entries in the cache if the shelf was opened with writeback set to True .  Also empty the cache and synchronize the persistent
    dictionary on disk, if feasible.  This is called automatically when the shelf
    is closed with close() .

## 22. p1_22

Python 3.11 — hmac.HMAC.hexdigest() trả dạng dữ liệu nào và độ dài bằng bao nhiêu lần kết quả digest()?

Phiên bản yêu cầu **3.11**. Hành động mong đợi `answer`.

- Kết quả là chuỗi chữ số thập lục phân có độ dài gấp đôi kết quả digest(). — `ch_eacd55f0b9061abff75c`

Bộ bằng chứng 1 gồm `ch_eacd55f0b9061abff75c`.

### ch_eacd55f0b9061abff75c · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/hmac.html#hmac.HMAC.hexdigest>)

    HMAC.hexdigest()
    HMAC.hexdigest()

    Like digest() except the digest is returned as a string twice the
    length containing only hexadecimal digits.  This may be used to exchange the
    value safely in email or other non-binary environments.

    Warning



## 23. p1_23

Python 3.10 — Tham số header của pdb.set_trace có thể truyền theo vị trí không và mặc định là gì?

Phiên bản yêu cầu **3.10**. Hành động mong đợi `answer`.

- header chỉ truyền theo tên và mặc định là None. — `ch_819600adb04345c7e51f` · `ch_beda47ff398a844f1a6c` · `note_55acb3b9bc5930ef0dd1`

Bộ bằng chứng 1 gồm `ch_819600adb04345c7e51f`.

Bộ bằng chứng 2 gồm `ch_beda47ff398a844f1a6c`.

Bộ bằng chứng 3 gồm `note_55acb3b9bc5930ef0dd1`.

### ch_819600adb04345c7e51f · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/pdb.html#pdb.set_trace>)

    pdb.set_trace(*, header=None)
    Changed in version 3.7: The keyword-only argument header .
    pdb.set_trace(*, header=None)

    Enter the debugger at the calling stack frame.  This is useful to hard-code
    a breakpoint at a given point in a program, even if the code is not


### ch_beda47ff398a844f1a6c · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/pdb.html#pdb.set_trace>)

    pdb.set_trace(*, header=None)
    Changed in version 3.7: The keyword-only argument header .
    otherwise being debugged (e.g. when an assertion fails).  If given, header is printed to the console just before debugging begins.

    Changed in version 3.7: The keyword-only argument header .

### note_55acb3b9bc5930ef0dd1 · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/pdb.html#pdb.set_trace>)

    pdb.set_trace(*, header=None)
    Changed in version 3.7: The keyword-only argument header .

## 24. p1_24

Python 3.11 — Khi gọi code.InteractiveConsole.push(line), tài liệu hướng dẫn thế nào về dấu xuống dòng ở cuối và ở giữa line?

Phiên bản yêu cầu **3.11**. Hành động mong đợi `answer`.

- Không nên có dấu xuống dòng ở cuối line, nhưng có thể có dấu xuống dòng bên trong. — `ch_454ffd80d4f197a607e2`

Bộ bằng chứng 1 gồm `ch_454ffd80d4f197a607e2`.

### ch_454ffd80d4f197a607e2 · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/code.html#code.InteractiveConsole.push>)

    InteractiveConsole.push(line)
    InteractiveConsole.push(line)

    Push a line of source text to the interpreter. The line should not have a
    trailing newline; it may have internal newlines.  The line is appended to a
    buffer and the interpreter’s runsource() method is called with the
    concatenated contents of the buffer as source.  If this indicates that the


## 25. p1_25

Python 3.10 và 3.11 — Trong chữ ký compileall.compile_dir, force và quiet mặc định là gì ở từng bản?

Phiên bản yêu cầu **3.10, 3.11**. Hành động mong đợi `answer`.

- 3.10 — force=False và quiet=0. — `ch_f278a73fafb42d54335d` · `note_b714630334a1807c8af2` · `note_094fddd38da574d11e03` · `note_b8533ab7850a5ab3f626` · `note_a12b559d2a814053594f` · `note_f38e785cf7fea6d62550` · `note_172961f197386d8fdbef` · `note_f1ef708ef1e6bca646cf`
- 3.11 — force=False và quiet=0. — `ch_33d23518f2b0052df8ca` · `note_0b43b9c4d9e33645d3d9` · `note_a01d732cbf6aa4709e7b` · `note_949a548dee27f5d56821` · `note_2923f145d5b8e93438e7` · `note_b14ccd1dcb7bf087082b` · `note_fae3c0e4b7bc3d39c9cb` · `note_056c5a9892248c374c90`

Bộ bằng chứng 1 gồm `ch_f278a73fafb42d54335d`, `ch_33d23518f2b0052df8ca`.

Bộ bằng chứng 2 gồm `ch_f278a73fafb42d54335d`, `note_0b43b9c4d9e33645d3d9`.

Bộ bằng chứng 3 gồm `ch_f278a73fafb42d54335d`, `note_a01d732cbf6aa4709e7b`.

Bộ bằng chứng 4 gồm `ch_f278a73fafb42d54335d`, `note_949a548dee27f5d56821`.

Bộ bằng chứng 5 gồm `ch_f278a73fafb42d54335d`, `note_2923f145d5b8e93438e7`.

Bộ bằng chứng 6 gồm `ch_f278a73fafb42d54335d`, `note_b14ccd1dcb7bf087082b`.

Bộ bằng chứng 7 gồm `ch_f278a73fafb42d54335d`, `note_fae3c0e4b7bc3d39c9cb`.

Bộ bằng chứng 8 gồm `ch_f278a73fafb42d54335d`, `note_056c5a9892248c374c90`.

Bộ bằng chứng 9 gồm `note_b714630334a1807c8af2`, `ch_33d23518f2b0052df8ca`.

Bộ bằng chứng 10 gồm `note_b714630334a1807c8af2`, `note_0b43b9c4d9e33645d3d9`.

Bộ bằng chứng 11 gồm `note_b714630334a1807c8af2`, `note_a01d732cbf6aa4709e7b`.

Bộ bằng chứng 12 gồm `note_b714630334a1807c8af2`, `note_949a548dee27f5d56821`.

Bộ bằng chứng 13 gồm `note_b714630334a1807c8af2`, `note_2923f145d5b8e93438e7`.

Bộ bằng chứng 14 gồm `note_b714630334a1807c8af2`, `note_b14ccd1dcb7bf087082b`.

Bộ bằng chứng 15 gồm `note_b714630334a1807c8af2`, `note_fae3c0e4b7bc3d39c9cb`.

Bộ bằng chứng 16 gồm `note_b714630334a1807c8af2`, `note_056c5a9892248c374c90`.

Bộ bằng chứng 17 gồm `note_094fddd38da574d11e03`, `ch_33d23518f2b0052df8ca`.

Bộ bằng chứng 18 gồm `note_094fddd38da574d11e03`, `note_0b43b9c4d9e33645d3d9`.

Bộ bằng chứng 19 gồm `note_094fddd38da574d11e03`, `note_a01d732cbf6aa4709e7b`.

Bộ bằng chứng 20 gồm `note_094fddd38da574d11e03`, `note_949a548dee27f5d56821`.

Bộ bằng chứng 21 gồm `note_094fddd38da574d11e03`, `note_2923f145d5b8e93438e7`.

Bộ bằng chứng 22 gồm `note_094fddd38da574d11e03`, `note_b14ccd1dcb7bf087082b`.

Bộ bằng chứng 23 gồm `note_094fddd38da574d11e03`, `note_fae3c0e4b7bc3d39c9cb`.

Bộ bằng chứng 24 gồm `note_094fddd38da574d11e03`, `note_056c5a9892248c374c90`.

Bộ bằng chứng 25 gồm `note_b8533ab7850a5ab3f626`, `ch_33d23518f2b0052df8ca`.

Bộ bằng chứng 26 gồm `note_b8533ab7850a5ab3f626`, `note_0b43b9c4d9e33645d3d9`.

Bộ bằng chứng 27 gồm `note_b8533ab7850a5ab3f626`, `note_a01d732cbf6aa4709e7b`.

Bộ bằng chứng 28 gồm `note_b8533ab7850a5ab3f626`, `note_949a548dee27f5d56821`.

Bộ bằng chứng 29 gồm `note_b8533ab7850a5ab3f626`, `note_2923f145d5b8e93438e7`.

Bộ bằng chứng 30 gồm `note_b8533ab7850a5ab3f626`, `note_b14ccd1dcb7bf087082b`.

Bộ bằng chứng 31 gồm `note_b8533ab7850a5ab3f626`, `note_fae3c0e4b7bc3d39c9cb`.

Bộ bằng chứng 32 gồm `note_b8533ab7850a5ab3f626`, `note_056c5a9892248c374c90`.

Bộ bằng chứng 33 gồm `note_a12b559d2a814053594f`, `ch_33d23518f2b0052df8ca`.

Bộ bằng chứng 34 gồm `note_a12b559d2a814053594f`, `note_0b43b9c4d9e33645d3d9`.

Bộ bằng chứng 35 gồm `note_a12b559d2a814053594f`, `note_a01d732cbf6aa4709e7b`.

Bộ bằng chứng 36 gồm `note_a12b559d2a814053594f`, `note_949a548dee27f5d56821`.

Bộ bằng chứng 37 gồm `note_a12b559d2a814053594f`, `note_2923f145d5b8e93438e7`.

Bộ bằng chứng 38 gồm `note_a12b559d2a814053594f`, `note_b14ccd1dcb7bf087082b`.

Bộ bằng chứng 39 gồm `note_a12b559d2a814053594f`, `note_fae3c0e4b7bc3d39c9cb`.

Bộ bằng chứng 40 gồm `note_a12b559d2a814053594f`, `note_056c5a9892248c374c90`.

Bộ bằng chứng 41 gồm `note_f38e785cf7fea6d62550`, `ch_33d23518f2b0052df8ca`.

Bộ bằng chứng 42 gồm `note_f38e785cf7fea6d62550`, `note_0b43b9c4d9e33645d3d9`.

Bộ bằng chứng 43 gồm `note_f38e785cf7fea6d62550`, `note_a01d732cbf6aa4709e7b`.

Bộ bằng chứng 44 gồm `note_f38e785cf7fea6d62550`, `note_949a548dee27f5d56821`.

Bộ bằng chứng 45 gồm `note_f38e785cf7fea6d62550`, `note_2923f145d5b8e93438e7`.

Bộ bằng chứng 46 gồm `note_f38e785cf7fea6d62550`, `note_b14ccd1dcb7bf087082b`.

Bộ bằng chứng 47 gồm `note_f38e785cf7fea6d62550`, `note_fae3c0e4b7bc3d39c9cb`.

Bộ bằng chứng 48 gồm `note_f38e785cf7fea6d62550`, `note_056c5a9892248c374c90`.

Bộ bằng chứng 49 gồm `note_172961f197386d8fdbef`, `ch_33d23518f2b0052df8ca`.

Bộ bằng chứng 50 gồm `note_172961f197386d8fdbef`, `note_0b43b9c4d9e33645d3d9`.

Bộ bằng chứng 51 gồm `note_172961f197386d8fdbef`, `note_a01d732cbf6aa4709e7b`.

Bộ bằng chứng 52 gồm `note_172961f197386d8fdbef`, `note_949a548dee27f5d56821`.

Bộ bằng chứng 53 gồm `note_172961f197386d8fdbef`, `note_2923f145d5b8e93438e7`.

Bộ bằng chứng 54 gồm `note_172961f197386d8fdbef`, `note_b14ccd1dcb7bf087082b`.

Bộ bằng chứng 55 gồm `note_172961f197386d8fdbef`, `note_fae3c0e4b7bc3d39c9cb`.

Bộ bằng chứng 56 gồm `note_172961f197386d8fdbef`, `note_056c5a9892248c374c90`.

Bộ bằng chứng 57 gồm `note_f1ef708ef1e6bca646cf`, `ch_33d23518f2b0052df8ca`.

Bộ bằng chứng 58 gồm `note_f1ef708ef1e6bca646cf`, `note_0b43b9c4d9e33645d3d9`.

Bộ bằng chứng 59 gồm `note_f1ef708ef1e6bca646cf`, `note_a01d732cbf6aa4709e7b`.

Bộ bằng chứng 60 gồm `note_f1ef708ef1e6bca646cf`, `note_949a548dee27f5d56821`.

Bộ bằng chứng 61 gồm `note_f1ef708ef1e6bca646cf`, `note_2923f145d5b8e93438e7`.

Bộ bằng chứng 62 gồm `note_f1ef708ef1e6bca646cf`, `note_b14ccd1dcb7bf087082b`.

Bộ bằng chứng 63 gồm `note_f1ef708ef1e6bca646cf`, `note_fae3c0e4b7bc3d39c9cb`.

Bộ bằng chứng 64 gồm `note_f1ef708ef1e6bca646cf`, `note_056c5a9892248c374c90`.

### ch_f278a73fafb42d54335d · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/compileall.html#compileall.compile_dir>)

    compileall.compile_dir
    compileall.compile_dir(dir, maxlevels=sys.getrecursionlimit(), ddir=None, force=False, rx=None, quiet=0, legacy=False, optimize=- 1, workers=1, invalidation_mode=None, *, stripdir=None, prependdir=None, 

### ch_33d23518f2b0052df8ca · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/compileall.html#compileall.compile_dir>)

    compileall.compile_dir
    compileall.compile_dir(dir, maxlevels=sys.getrecursionlimit(), ddir=None, force=False, rx=None, quiet=0, legacy=False, optimize=-1, workers=1, invalidation_mode=None, *, stripdir=None, prependdir=None, 

### note_0b43b9c4d9e33645d3d9 · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/compileall.html#compileall.compile_dir>)

    compileall.compile_dir(dir, maxlevels=sys.getrecursionlimit(), ddir=None, force=False, rx=None, quiet=0, legacy=False, optimize=-1, workers=1, invalidation_mode=None, *, stripdir=None, prependdir=None, limit_sl_dest=None, hardlink_dupes=False)
    Changed in version 3.2: Added the legacy and optimize parameter.

### note_a01d732cbf6aa4709e7b · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/compileall.html#compileall.compile_dir>)

    compileall.compile_dir(dir, maxlevels=sys.getrecursionlimit(), ddir=None, force=False, rx=None, quiet=0, legacy=False, optimize=-1, workers=1, invalidation_mode=None, *, stripdir=None, prependdir=None, limit_sl_dest=None, hardlink_dupes=False)
    Changed in version 3.5: Added the workers parameter.

### note_949a548dee27f5d56821 · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/compileall.html#compileall.compile_dir>)

    compileall.compile_dir(dir, maxlevels=sys.getrecursionlimit(), ddir=None, force=False, rx=None, quiet=0, legacy=False, optimize=-1, workers=1, invalidation_mode=None, *, stripdir=None, prependdir=None, limit_sl_dest=None, hardlink_dupes=False)
    Changed in version 3.5: quiet parameter was changed to a multilevel value.

### note_2923f145d5b8e93438e7 · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/compileall.html#compileall.compile_dir>)

    compileall.compile_dir(dir, maxlevels=sys.getrecursionlimit(), ddir=None, force=False, rx=None, quiet=0, legacy=False, optimize=-1, workers=1, invalidation_mode=None, *, stripdir=None, prependdir=None, limit_sl_dest=None, hardlink_dupes=False)
    Changed in version 3.6: Accepts a path-like object .

### note_b14ccd1dcb7bf087082b · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/compileall.html#compileall.compile_dir>)

    compileall.compile_dir(dir, maxlevels=sys.getrecursionlimit(), ddir=None, force=False, rx=None, quiet=0, legacy=False, optimize=-1, workers=1, invalidation_mode=None, *, stripdir=None, prependdir=None, limit_sl_dest=None, hardlink_dupes=False)
    Changed in version 3.7: The invalidation_mode parameter was added.

### note_fae3c0e4b7bc3d39c9cb · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/compileall.html#compileall.compile_dir>)

    compileall.compile_dir(dir, maxlevels=sys.getrecursionlimit(), ddir=None, force=False, rx=None, quiet=0, legacy=False, optimize=-1, workers=1, invalidation_mode=None, *, stripdir=None, prependdir=None, limit_sl_dest=None, hardlink_dupes=False)
    Changed in version 3.7.2: The invalidation_mode parameter’s default value is updated to None.

### note_056c5a9892248c374c90 · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/compileall.html#compileall.compile_dir>)

    compileall.compile_dir(dir, maxlevels=sys.getrecursionlimit(), ddir=None, force=False, rx=None, quiet=0, legacy=False, optimize=-1, workers=1, invalidation_mode=None, *, stripdir=None, prependdir=None, limit_sl_dest=None, hardlink_dupes=False)
    Changed in version 3.8: Setting workers to 0 now chooses the optimal number of cores.

### note_b714630334a1807c8af2 · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/compileall.html#compileall.compile_dir>)

    compileall.compile_dir(dir, maxlevels=sys.getrecursionlimit(), ddir=None, force=False, rx=None, quiet=0, legacy=False, optimize=- 1, workers=1, invalidation_mode=None, *, stripdir=None, prependdir=None, limit_sl_dest=None, hardlink_dupes=False)
    Changed in version 3.2: Added the legacy and optimize parameter.

### note_094fddd38da574d11e03 · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/compileall.html#compileall.compile_dir>)

    compileall.compile_dir(dir, maxlevels=sys.getrecursionlimit(), ddir=None, force=False, rx=None, quiet=0, legacy=False, optimize=- 1, workers=1, invalidation_mode=None, *, stripdir=None, prependdir=None, limit_sl_dest=None, hardlink_dupes=False)
    Changed in version 3.5: Added the workers parameter.

### note_b8533ab7850a5ab3f626 · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/compileall.html#compileall.compile_dir>)

    compileall.compile_dir(dir, maxlevels=sys.getrecursionlimit(), ddir=None, force=False, rx=None, quiet=0, legacy=False, optimize=- 1, workers=1, invalidation_mode=None, *, stripdir=None, prependdir=None, limit_sl_dest=None, hardlink_dupes=False)
    Changed in version 3.5: quiet parameter was changed to a multilevel value.

### note_a12b559d2a814053594f · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/compileall.html#compileall.compile_dir>)

    compileall.compile_dir(dir, maxlevels=sys.getrecursionlimit(), ddir=None, force=False, rx=None, quiet=0, legacy=False, optimize=- 1, workers=1, invalidation_mode=None, *, stripdir=None, prependdir=None, limit_sl_dest=None, hardlink_dupes=False)
    Changed in version 3.6: Accepts a path-like object .

### note_f38e785cf7fea6d62550 · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/compileall.html#compileall.compile_dir>)

    compileall.compile_dir(dir, maxlevels=sys.getrecursionlimit(), ddir=None, force=False, rx=None, quiet=0, legacy=False, optimize=- 1, workers=1, invalidation_mode=None, *, stripdir=None, prependdir=None, limit_sl_dest=None, hardlink_dupes=False)
    Changed in version 3.7: The invalidation_mode parameter was added.

### note_172961f197386d8fdbef · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/compileall.html#compileall.compile_dir>)

    compileall.compile_dir(dir, maxlevels=sys.getrecursionlimit(), ddir=None, force=False, rx=None, quiet=0, legacy=False, optimize=- 1, workers=1, invalidation_mode=None, *, stripdir=None, prependdir=None, limit_sl_dest=None, hardlink_dupes=False)
    Changed in version 3.7.2: The invalidation_mode parameter’s default value is updated to None.

### note_f1ef708ef1e6bca646cf · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/compileall.html#compileall.compile_dir>)

    compileall.compile_dir(dir, maxlevels=sys.getrecursionlimit(), ddir=None, force=False, rx=None, quiet=0, legacy=False, optimize=- 1, workers=1, invalidation_mode=None, *, stripdir=None, prependdir=None, limit_sl_dest=None, hardlink_dupes=False)
    Changed in version 3.8: Setting workers to 0 now chooses the optimal number of cores.

## 26. p1_26

Python 3.10 và 3.11 — Với venv.EnvBuilder, system_site_packages và with_pip mặc định bật hay tắt ở mỗi bản?

Phiên bản yêu cầu **3.10, 3.11**. Hành động mong đợi `answer`.

- 3.10 — system_site_packages=False và with_pip=False. — `ch_2572d7e184455d2e8165` · `ch_d63a9ee47a4a3ce0b9f4` · `ch_1fd164771fc44c252d2e` · `ch_606028d44daf46f58848` · `ch_e897ab56981745747deb` · `ch_659551a881cb6a9ada93` · `ch_a69293ec5a2ea72a1826` · `ch_74b25331e7f96a7ebba2` · `ch_c5221486f0be6c9362ca` · `ch_ce8d0b94241d3c089ee4` · `ch_424effe2657d42215691` · `ch_74cede33462361960197` · `ch_b1fd9a2ec9f5bbabb56b` · `ch_c1a7cc966ef38544e8d1` · `ch_ee7a14f8a2f7da5be01b` · `ch_39a907d707e44c272dc8` · `ch_2ea987fe6d433fa790b6` · `ch_6d27203274d6125a51c0` · `ch_5e64adf54fa6864c7066` · `note_ed42b1d717f5fc80bfde` · `note_32dc1f17124ef8ea81d9` · `note_a25e576c03f81b13b5af` · `note_d667e0627836b38374da` · `note_bd2b1f862dac5a2f0f8c`
- 3.11 — system_site_packages=False và with_pip=False. — `ch_11f82e45b931d02f2d0d` · `ch_1a966023cc6d4149b539` · `ch_158de51d1b7004aeb8cf` · `ch_ad70f3f2ed1137a08634` · `ch_136aebfb6fcb6b1d2daa` · `ch_184a6c29c0a1954364e8` · `ch_2915a4c2fbd2faa2024e` · `ch_e8c4ad8760a510a65f47` · `ch_5ec9d3641fee5352b11e` · `ch_62e8aef97de214590f63` · `ch_198867b61622543eb092` · `ch_8ab6d545bd793c8bb6c0` · `ch_082bd41b3315e6dc93ac` · `ch_12afe08abb91739d7817` · `ch_c9fb87e26b01533daf56` · `ch_ca8b08f25e92395be587` · `ch_fd28d4f637fb77ac0791` · `ch_b79bf45af16e3e21c146` · `ch_382a6266d404e624eda8` · `note_338fe191a2ef07c2420f` · `note_dd13efb76ffce9440069` · `note_aa0be38bab8e6892262d` · `note_751440f7e3aa7a804c79` · `note_0d747ef8bf452baf7217`

Bộ bằng chứng 1 gồm `ch_2572d7e184455d2e8165`, `ch_11f82e45b931d02f2d0d`.

Bộ bằng chứng 2 gồm `ch_2572d7e184455d2e8165`, `ch_1a966023cc6d4149b539`.

Bộ bằng chứng 3 gồm `ch_2572d7e184455d2e8165`, `ch_158de51d1b7004aeb8cf`.

Bộ bằng chứng 4 gồm `ch_2572d7e184455d2e8165`, `ch_ad70f3f2ed1137a08634`.

Bộ bằng chứng 5 gồm `ch_2572d7e184455d2e8165`, `ch_136aebfb6fcb6b1d2daa`.

Bộ bằng chứng 6 gồm `ch_2572d7e184455d2e8165`, `ch_184a6c29c0a1954364e8`.

Bộ bằng chứng 7 gồm `ch_2572d7e184455d2e8165`, `ch_2915a4c2fbd2faa2024e`.

Bộ bằng chứng 8 gồm `ch_2572d7e184455d2e8165`, `ch_e8c4ad8760a510a65f47`.

Bộ bằng chứng 9 gồm `ch_2572d7e184455d2e8165`, `ch_5ec9d3641fee5352b11e`.

Bộ bằng chứng 10 gồm `ch_2572d7e184455d2e8165`, `ch_62e8aef97de214590f63`.

Bộ bằng chứng 11 gồm `ch_2572d7e184455d2e8165`, `ch_198867b61622543eb092`.

Bộ bằng chứng 12 gồm `ch_2572d7e184455d2e8165`, `ch_8ab6d545bd793c8bb6c0`.

Bộ bằng chứng 13 gồm `ch_2572d7e184455d2e8165`, `ch_082bd41b3315e6dc93ac`.

Bộ bằng chứng 14 gồm `ch_2572d7e184455d2e8165`, `ch_12afe08abb91739d7817`.

Bộ bằng chứng 15 gồm `ch_2572d7e184455d2e8165`, `ch_c9fb87e26b01533daf56`.

Bộ bằng chứng 16 gồm `ch_2572d7e184455d2e8165`, `ch_ca8b08f25e92395be587`.

Bộ bằng chứng 17 gồm `ch_2572d7e184455d2e8165`, `ch_fd28d4f637fb77ac0791`.

Bộ bằng chứng 18 gồm `ch_2572d7e184455d2e8165`, `ch_b79bf45af16e3e21c146`.

Bộ bằng chứng 19 gồm `ch_2572d7e184455d2e8165`, `ch_382a6266d404e624eda8`.

Bộ bằng chứng 20 gồm `ch_2572d7e184455d2e8165`, `note_338fe191a2ef07c2420f`.

Bộ bằng chứng 21 gồm `ch_2572d7e184455d2e8165`, `note_dd13efb76ffce9440069`.

Bộ bằng chứng 22 gồm `ch_2572d7e184455d2e8165`, `note_aa0be38bab8e6892262d`.

Bộ bằng chứng 23 gồm `ch_2572d7e184455d2e8165`, `note_751440f7e3aa7a804c79`.

Bộ bằng chứng 24 gồm `ch_2572d7e184455d2e8165`, `note_0d747ef8bf452baf7217`.

Bộ bằng chứng 25 gồm `ch_d63a9ee47a4a3ce0b9f4`, `ch_11f82e45b931d02f2d0d`.

Bộ bằng chứng 26 gồm `ch_d63a9ee47a4a3ce0b9f4`, `ch_1a966023cc6d4149b539`.

Bộ bằng chứng 27 gồm `ch_d63a9ee47a4a3ce0b9f4`, `ch_158de51d1b7004aeb8cf`.

Bộ bằng chứng 28 gồm `ch_d63a9ee47a4a3ce0b9f4`, `ch_ad70f3f2ed1137a08634`.

Bộ bằng chứng 29 gồm `ch_d63a9ee47a4a3ce0b9f4`, `ch_136aebfb6fcb6b1d2daa`.

Bộ bằng chứng 30 gồm `ch_d63a9ee47a4a3ce0b9f4`, `ch_184a6c29c0a1954364e8`.

Bộ bằng chứng 31 gồm `ch_d63a9ee47a4a3ce0b9f4`, `ch_2915a4c2fbd2faa2024e`.

Bộ bằng chứng 32 gồm `ch_d63a9ee47a4a3ce0b9f4`, `ch_e8c4ad8760a510a65f47`.

Bộ bằng chứng 33 gồm `ch_d63a9ee47a4a3ce0b9f4`, `ch_5ec9d3641fee5352b11e`.

Bộ bằng chứng 34 gồm `ch_d63a9ee47a4a3ce0b9f4`, `ch_62e8aef97de214590f63`.

Bộ bằng chứng 35 gồm `ch_d63a9ee47a4a3ce0b9f4`, `ch_198867b61622543eb092`.

Bộ bằng chứng 36 gồm `ch_d63a9ee47a4a3ce0b9f4`, `ch_8ab6d545bd793c8bb6c0`.

Bộ bằng chứng 37 gồm `ch_d63a9ee47a4a3ce0b9f4`, `ch_082bd41b3315e6dc93ac`.

Bộ bằng chứng 38 gồm `ch_d63a9ee47a4a3ce0b9f4`, `ch_12afe08abb91739d7817`.

Bộ bằng chứng 39 gồm `ch_d63a9ee47a4a3ce0b9f4`, `ch_c9fb87e26b01533daf56`.

Bộ bằng chứng 40 gồm `ch_d63a9ee47a4a3ce0b9f4`, `ch_ca8b08f25e92395be587`.

Bộ bằng chứng 41 gồm `ch_d63a9ee47a4a3ce0b9f4`, `ch_fd28d4f637fb77ac0791`.

Bộ bằng chứng 42 gồm `ch_d63a9ee47a4a3ce0b9f4`, `ch_b79bf45af16e3e21c146`.

Bộ bằng chứng 43 gồm `ch_d63a9ee47a4a3ce0b9f4`, `ch_382a6266d404e624eda8`.

Bộ bằng chứng 44 gồm `ch_d63a9ee47a4a3ce0b9f4`, `note_338fe191a2ef07c2420f`.

Bộ bằng chứng 45 gồm `ch_d63a9ee47a4a3ce0b9f4`, `note_dd13efb76ffce9440069`.

Bộ bằng chứng 46 gồm `ch_d63a9ee47a4a3ce0b9f4`, `note_aa0be38bab8e6892262d`.

Bộ bằng chứng 47 gồm `ch_d63a9ee47a4a3ce0b9f4`, `note_751440f7e3aa7a804c79`.

Bộ bằng chứng 48 gồm `ch_d63a9ee47a4a3ce0b9f4`, `note_0d747ef8bf452baf7217`.

Bộ bằng chứng 49 gồm `ch_1fd164771fc44c252d2e`, `ch_11f82e45b931d02f2d0d`.

Bộ bằng chứng 50 gồm `ch_1fd164771fc44c252d2e`, `ch_1a966023cc6d4149b539`.

Bộ bằng chứng 51 gồm `ch_1fd164771fc44c252d2e`, `ch_158de51d1b7004aeb8cf`.

Bộ bằng chứng 52 gồm `ch_1fd164771fc44c252d2e`, `ch_ad70f3f2ed1137a08634`.

Bộ bằng chứng 53 gồm `ch_1fd164771fc44c252d2e`, `ch_136aebfb6fcb6b1d2daa`.

Bộ bằng chứng 54 gồm `ch_1fd164771fc44c252d2e`, `ch_184a6c29c0a1954364e8`.

Bộ bằng chứng 55 gồm `ch_1fd164771fc44c252d2e`, `ch_2915a4c2fbd2faa2024e`.

Bộ bằng chứng 56 gồm `ch_1fd164771fc44c252d2e`, `ch_e8c4ad8760a510a65f47`.

Bộ bằng chứng 57 gồm `ch_1fd164771fc44c252d2e`, `ch_5ec9d3641fee5352b11e`.

Bộ bằng chứng 58 gồm `ch_1fd164771fc44c252d2e`, `ch_62e8aef97de214590f63`.

Bộ bằng chứng 59 gồm `ch_1fd164771fc44c252d2e`, `ch_198867b61622543eb092`.

Bộ bằng chứng 60 gồm `ch_1fd164771fc44c252d2e`, `ch_8ab6d545bd793c8bb6c0`.

Bộ bằng chứng 61 gồm `ch_1fd164771fc44c252d2e`, `ch_082bd41b3315e6dc93ac`.

Bộ bằng chứng 62 gồm `ch_1fd164771fc44c252d2e`, `ch_12afe08abb91739d7817`.

Bộ bằng chứng 63 gồm `ch_1fd164771fc44c252d2e`, `ch_c9fb87e26b01533daf56`.

Bộ bằng chứng 64 gồm `ch_1fd164771fc44c252d2e`, `ch_ca8b08f25e92395be587`.

Bộ bằng chứng 65 gồm `ch_1fd164771fc44c252d2e`, `ch_fd28d4f637fb77ac0791`.

Bộ bằng chứng 66 gồm `ch_1fd164771fc44c252d2e`, `ch_b79bf45af16e3e21c146`.

Bộ bằng chứng 67 gồm `ch_1fd164771fc44c252d2e`, `ch_382a6266d404e624eda8`.

Bộ bằng chứng 68 gồm `ch_1fd164771fc44c252d2e`, `note_338fe191a2ef07c2420f`.

Bộ bằng chứng 69 gồm `ch_1fd164771fc44c252d2e`, `note_dd13efb76ffce9440069`.

Bộ bằng chứng 70 gồm `ch_1fd164771fc44c252d2e`, `note_aa0be38bab8e6892262d`.

Bộ bằng chứng 71 gồm `ch_1fd164771fc44c252d2e`, `note_751440f7e3aa7a804c79`.

Bộ bằng chứng 72 gồm `ch_1fd164771fc44c252d2e`, `note_0d747ef8bf452baf7217`.

Bộ bằng chứng 73 gồm `ch_606028d44daf46f58848`, `ch_11f82e45b931d02f2d0d`.

Bộ bằng chứng 74 gồm `ch_606028d44daf46f58848`, `ch_1a966023cc6d4149b539`.

Bộ bằng chứng 75 gồm `ch_606028d44daf46f58848`, `ch_158de51d1b7004aeb8cf`.

Bộ bằng chứng 76 gồm `ch_606028d44daf46f58848`, `ch_ad70f3f2ed1137a08634`.

Bộ bằng chứng 77 gồm `ch_606028d44daf46f58848`, `ch_136aebfb6fcb6b1d2daa`.

Bộ bằng chứng 78 gồm `ch_606028d44daf46f58848`, `ch_184a6c29c0a1954364e8`.

Bộ bằng chứng 79 gồm `ch_606028d44daf46f58848`, `ch_2915a4c2fbd2faa2024e`.

Bộ bằng chứng 80 gồm `ch_606028d44daf46f58848`, `ch_e8c4ad8760a510a65f47`.

Bộ bằng chứng 81 gồm `ch_606028d44daf46f58848`, `ch_5ec9d3641fee5352b11e`.

Bộ bằng chứng 82 gồm `ch_606028d44daf46f58848`, `ch_62e8aef97de214590f63`.

Bộ bằng chứng 83 gồm `ch_606028d44daf46f58848`, `ch_198867b61622543eb092`.

Bộ bằng chứng 84 gồm `ch_606028d44daf46f58848`, `ch_8ab6d545bd793c8bb6c0`.

Bộ bằng chứng 85 gồm `ch_606028d44daf46f58848`, `ch_082bd41b3315e6dc93ac`.

Bộ bằng chứng 86 gồm `ch_606028d44daf46f58848`, `ch_12afe08abb91739d7817`.

Bộ bằng chứng 87 gồm `ch_606028d44daf46f58848`, `ch_c9fb87e26b01533daf56`.

Bộ bằng chứng 88 gồm `ch_606028d44daf46f58848`, `ch_ca8b08f25e92395be587`.

Bộ bằng chứng 89 gồm `ch_606028d44daf46f58848`, `ch_fd28d4f637fb77ac0791`.

Bộ bằng chứng 90 gồm `ch_606028d44daf46f58848`, `ch_b79bf45af16e3e21c146`.

Bộ bằng chứng 91 gồm `ch_606028d44daf46f58848`, `ch_382a6266d404e624eda8`.

Bộ bằng chứng 92 gồm `ch_606028d44daf46f58848`, `note_338fe191a2ef07c2420f`.

Bộ bằng chứng 93 gồm `ch_606028d44daf46f58848`, `note_dd13efb76ffce9440069`.

Bộ bằng chứng 94 gồm `ch_606028d44daf46f58848`, `note_aa0be38bab8e6892262d`.

Bộ bằng chứng 95 gồm `ch_606028d44daf46f58848`, `note_751440f7e3aa7a804c79`.

Bộ bằng chứng 96 gồm `ch_606028d44daf46f58848`, `note_0d747ef8bf452baf7217`.

Bộ bằng chứng 97 gồm `ch_e897ab56981745747deb`, `ch_11f82e45b931d02f2d0d`.

Bộ bằng chứng 98 gồm `ch_e897ab56981745747deb`, `ch_1a966023cc6d4149b539`.

Bộ bằng chứng 99 gồm `ch_e897ab56981745747deb`, `ch_158de51d1b7004aeb8cf`.

Bộ bằng chứng 100 gồm `ch_e897ab56981745747deb`, `ch_ad70f3f2ed1137a08634`.

Bộ bằng chứng 101 gồm `ch_e897ab56981745747deb`, `ch_136aebfb6fcb6b1d2daa`.

Bộ bằng chứng 102 gồm `ch_e897ab56981745747deb`, `ch_184a6c29c0a1954364e8`.

Bộ bằng chứng 103 gồm `ch_e897ab56981745747deb`, `ch_2915a4c2fbd2faa2024e`.

Bộ bằng chứng 104 gồm `ch_e897ab56981745747deb`, `ch_e8c4ad8760a510a65f47`.

Bộ bằng chứng 105 gồm `ch_e897ab56981745747deb`, `ch_5ec9d3641fee5352b11e`.

Bộ bằng chứng 106 gồm `ch_e897ab56981745747deb`, `ch_62e8aef97de214590f63`.

Bộ bằng chứng 107 gồm `ch_e897ab56981745747deb`, `ch_198867b61622543eb092`.

Bộ bằng chứng 108 gồm `ch_e897ab56981745747deb`, `ch_8ab6d545bd793c8bb6c0`.

Bộ bằng chứng 109 gồm `ch_e897ab56981745747deb`, `ch_082bd41b3315e6dc93ac`.

Bộ bằng chứng 110 gồm `ch_e897ab56981745747deb`, `ch_12afe08abb91739d7817`.

Bộ bằng chứng 111 gồm `ch_e897ab56981745747deb`, `ch_c9fb87e26b01533daf56`.

Bộ bằng chứng 112 gồm `ch_e897ab56981745747deb`, `ch_ca8b08f25e92395be587`.

Bộ bằng chứng 113 gồm `ch_e897ab56981745747deb`, `ch_fd28d4f637fb77ac0791`.

Bộ bằng chứng 114 gồm `ch_e897ab56981745747deb`, `ch_b79bf45af16e3e21c146`.

Bộ bằng chứng 115 gồm `ch_e897ab56981745747deb`, `ch_382a6266d404e624eda8`.

Bộ bằng chứng 116 gồm `ch_e897ab56981745747deb`, `note_338fe191a2ef07c2420f`.

Bộ bằng chứng 117 gồm `ch_e897ab56981745747deb`, `note_dd13efb76ffce9440069`.

Bộ bằng chứng 118 gồm `ch_e897ab56981745747deb`, `note_aa0be38bab8e6892262d`.

Bộ bằng chứng 119 gồm `ch_e897ab56981745747deb`, `note_751440f7e3aa7a804c79`.

Bộ bằng chứng 120 gồm `ch_e897ab56981745747deb`, `note_0d747ef8bf452baf7217`.

Bộ bằng chứng 121 gồm `ch_659551a881cb6a9ada93`, `ch_11f82e45b931d02f2d0d`.

Bộ bằng chứng 122 gồm `ch_659551a881cb6a9ada93`, `ch_1a966023cc6d4149b539`.

Bộ bằng chứng 123 gồm `ch_659551a881cb6a9ada93`, `ch_158de51d1b7004aeb8cf`.

Bộ bằng chứng 124 gồm `ch_659551a881cb6a9ada93`, `ch_ad70f3f2ed1137a08634`.

Bộ bằng chứng 125 gồm `ch_659551a881cb6a9ada93`, `ch_136aebfb6fcb6b1d2daa`.

Bộ bằng chứng 126 gồm `ch_659551a881cb6a9ada93`, `ch_184a6c29c0a1954364e8`.

Bộ bằng chứng 127 gồm `ch_659551a881cb6a9ada93`, `ch_2915a4c2fbd2faa2024e`.

Bộ bằng chứng 128 gồm `ch_659551a881cb6a9ada93`, `ch_e8c4ad8760a510a65f47`.

Bộ bằng chứng 129 gồm `ch_659551a881cb6a9ada93`, `ch_5ec9d3641fee5352b11e`.

Bộ bằng chứng 130 gồm `ch_659551a881cb6a9ada93`, `ch_62e8aef97de214590f63`.

Bộ bằng chứng 131 gồm `ch_659551a881cb6a9ada93`, `ch_198867b61622543eb092`.

Bộ bằng chứng 132 gồm `ch_659551a881cb6a9ada93`, `ch_8ab6d545bd793c8bb6c0`.

Bộ bằng chứng 133 gồm `ch_659551a881cb6a9ada93`, `ch_082bd41b3315e6dc93ac`.

Bộ bằng chứng 134 gồm `ch_659551a881cb6a9ada93`, `ch_12afe08abb91739d7817`.

Bộ bằng chứng 135 gồm `ch_659551a881cb6a9ada93`, `ch_c9fb87e26b01533daf56`.

Bộ bằng chứng 136 gồm `ch_659551a881cb6a9ada93`, `ch_ca8b08f25e92395be587`.

Bộ bằng chứng 137 gồm `ch_659551a881cb6a9ada93`, `ch_fd28d4f637fb77ac0791`.

Bộ bằng chứng 138 gồm `ch_659551a881cb6a9ada93`, `ch_b79bf45af16e3e21c146`.

Bộ bằng chứng 139 gồm `ch_659551a881cb6a9ada93`, `ch_382a6266d404e624eda8`.

Bộ bằng chứng 140 gồm `ch_659551a881cb6a9ada93`, `note_338fe191a2ef07c2420f`.

Bộ bằng chứng 141 gồm `ch_659551a881cb6a9ada93`, `note_dd13efb76ffce9440069`.

Bộ bằng chứng 142 gồm `ch_659551a881cb6a9ada93`, `note_aa0be38bab8e6892262d`.

Bộ bằng chứng 143 gồm `ch_659551a881cb6a9ada93`, `note_751440f7e3aa7a804c79`.

Bộ bằng chứng 144 gồm `ch_659551a881cb6a9ada93`, `note_0d747ef8bf452baf7217`.

Bộ bằng chứng 145 gồm `ch_a69293ec5a2ea72a1826`, `ch_11f82e45b931d02f2d0d`.

Bộ bằng chứng 146 gồm `ch_a69293ec5a2ea72a1826`, `ch_1a966023cc6d4149b539`.

Bộ bằng chứng 147 gồm `ch_a69293ec5a2ea72a1826`, `ch_158de51d1b7004aeb8cf`.

Bộ bằng chứng 148 gồm `ch_a69293ec5a2ea72a1826`, `ch_ad70f3f2ed1137a08634`.

Bộ bằng chứng 149 gồm `ch_a69293ec5a2ea72a1826`, `ch_136aebfb6fcb6b1d2daa`.

Bộ bằng chứng 150 gồm `ch_a69293ec5a2ea72a1826`, `ch_184a6c29c0a1954364e8`.

Bộ bằng chứng 151 gồm `ch_a69293ec5a2ea72a1826`, `ch_2915a4c2fbd2faa2024e`.

Bộ bằng chứng 152 gồm `ch_a69293ec5a2ea72a1826`, `ch_e8c4ad8760a510a65f47`.

Bộ bằng chứng 153 gồm `ch_a69293ec5a2ea72a1826`, `ch_5ec9d3641fee5352b11e`.

Bộ bằng chứng 154 gồm `ch_a69293ec5a2ea72a1826`, `ch_62e8aef97de214590f63`.

Bộ bằng chứng 155 gồm `ch_a69293ec5a2ea72a1826`, `ch_198867b61622543eb092`.

Bộ bằng chứng 156 gồm `ch_a69293ec5a2ea72a1826`, `ch_8ab6d545bd793c8bb6c0`.

Bộ bằng chứng 157 gồm `ch_a69293ec5a2ea72a1826`, `ch_082bd41b3315e6dc93ac`.

Bộ bằng chứng 158 gồm `ch_a69293ec5a2ea72a1826`, `ch_12afe08abb91739d7817`.

Bộ bằng chứng 159 gồm `ch_a69293ec5a2ea72a1826`, `ch_c9fb87e26b01533daf56`.

Bộ bằng chứng 160 gồm `ch_a69293ec5a2ea72a1826`, `ch_ca8b08f25e92395be587`.

Bộ bằng chứng 161 gồm `ch_a69293ec5a2ea72a1826`, `ch_fd28d4f637fb77ac0791`.

Bộ bằng chứng 162 gồm `ch_a69293ec5a2ea72a1826`, `ch_b79bf45af16e3e21c146`.

Bộ bằng chứng 163 gồm `ch_a69293ec5a2ea72a1826`, `ch_382a6266d404e624eda8`.

Bộ bằng chứng 164 gồm `ch_a69293ec5a2ea72a1826`, `note_338fe191a2ef07c2420f`.

Bộ bằng chứng 165 gồm `ch_a69293ec5a2ea72a1826`, `note_dd13efb76ffce9440069`.

Bộ bằng chứng 166 gồm `ch_a69293ec5a2ea72a1826`, `note_aa0be38bab8e6892262d`.

Bộ bằng chứng 167 gồm `ch_a69293ec5a2ea72a1826`, `note_751440f7e3aa7a804c79`.

Bộ bằng chứng 168 gồm `ch_a69293ec5a2ea72a1826`, `note_0d747ef8bf452baf7217`.

Bộ bằng chứng 169 gồm `ch_74b25331e7f96a7ebba2`, `ch_11f82e45b931d02f2d0d`.

Bộ bằng chứng 170 gồm `ch_74b25331e7f96a7ebba2`, `ch_1a966023cc6d4149b539`.

Bộ bằng chứng 171 gồm `ch_74b25331e7f96a7ebba2`, `ch_158de51d1b7004aeb8cf`.

Bộ bằng chứng 172 gồm `ch_74b25331e7f96a7ebba2`, `ch_ad70f3f2ed1137a08634`.

Bộ bằng chứng 173 gồm `ch_74b25331e7f96a7ebba2`, `ch_136aebfb6fcb6b1d2daa`.

Bộ bằng chứng 174 gồm `ch_74b25331e7f96a7ebba2`, `ch_184a6c29c0a1954364e8`.

Bộ bằng chứng 175 gồm `ch_74b25331e7f96a7ebba2`, `ch_2915a4c2fbd2faa2024e`.

Bộ bằng chứng 176 gồm `ch_74b25331e7f96a7ebba2`, `ch_e8c4ad8760a510a65f47`.

Bộ bằng chứng 177 gồm `ch_74b25331e7f96a7ebba2`, `ch_5ec9d3641fee5352b11e`.

Bộ bằng chứng 178 gồm `ch_74b25331e7f96a7ebba2`, `ch_62e8aef97de214590f63`.

Bộ bằng chứng 179 gồm `ch_74b25331e7f96a7ebba2`, `ch_198867b61622543eb092`.

Bộ bằng chứng 180 gồm `ch_74b25331e7f96a7ebba2`, `ch_8ab6d545bd793c8bb6c0`.

Bộ bằng chứng 181 gồm `ch_74b25331e7f96a7ebba2`, `ch_082bd41b3315e6dc93ac`.

Bộ bằng chứng 182 gồm `ch_74b25331e7f96a7ebba2`, `ch_12afe08abb91739d7817`.

Bộ bằng chứng 183 gồm `ch_74b25331e7f96a7ebba2`, `ch_c9fb87e26b01533daf56`.

Bộ bằng chứng 184 gồm `ch_74b25331e7f96a7ebba2`, `ch_ca8b08f25e92395be587`.

Bộ bằng chứng 185 gồm `ch_74b25331e7f96a7ebba2`, `ch_fd28d4f637fb77ac0791`.

Bộ bằng chứng 186 gồm `ch_74b25331e7f96a7ebba2`, `ch_b79bf45af16e3e21c146`.

Bộ bằng chứng 187 gồm `ch_74b25331e7f96a7ebba2`, `ch_382a6266d404e624eda8`.

Bộ bằng chứng 188 gồm `ch_74b25331e7f96a7ebba2`, `note_338fe191a2ef07c2420f`.

Bộ bằng chứng 189 gồm `ch_74b25331e7f96a7ebba2`, `note_dd13efb76ffce9440069`.

Bộ bằng chứng 190 gồm `ch_74b25331e7f96a7ebba2`, `note_aa0be38bab8e6892262d`.

Bộ bằng chứng 191 gồm `ch_74b25331e7f96a7ebba2`, `note_751440f7e3aa7a804c79`.

Bộ bằng chứng 192 gồm `ch_74b25331e7f96a7ebba2`, `note_0d747ef8bf452baf7217`.

Bộ bằng chứng 193 gồm `ch_c5221486f0be6c9362ca`, `ch_11f82e45b931d02f2d0d`.

Bộ bằng chứng 194 gồm `ch_c5221486f0be6c9362ca`, `ch_1a966023cc6d4149b539`.

Bộ bằng chứng 195 gồm `ch_c5221486f0be6c9362ca`, `ch_158de51d1b7004aeb8cf`.

Bộ bằng chứng 196 gồm `ch_c5221486f0be6c9362ca`, `ch_ad70f3f2ed1137a08634`.

Bộ bằng chứng 197 gồm `ch_c5221486f0be6c9362ca`, `ch_136aebfb6fcb6b1d2daa`.

Bộ bằng chứng 198 gồm `ch_c5221486f0be6c9362ca`, `ch_184a6c29c0a1954364e8`.

Bộ bằng chứng 199 gồm `ch_c5221486f0be6c9362ca`, `ch_2915a4c2fbd2faa2024e`.

Bộ bằng chứng 200 gồm `ch_c5221486f0be6c9362ca`, `ch_e8c4ad8760a510a65f47`.

Bộ bằng chứng 201 gồm `ch_c5221486f0be6c9362ca`, `ch_5ec9d3641fee5352b11e`.

Bộ bằng chứng 202 gồm `ch_c5221486f0be6c9362ca`, `ch_62e8aef97de214590f63`.

Bộ bằng chứng 203 gồm `ch_c5221486f0be6c9362ca`, `ch_198867b61622543eb092`.

Bộ bằng chứng 204 gồm `ch_c5221486f0be6c9362ca`, `ch_8ab6d545bd793c8bb6c0`.

Bộ bằng chứng 205 gồm `ch_c5221486f0be6c9362ca`, `ch_082bd41b3315e6dc93ac`.

Bộ bằng chứng 206 gồm `ch_c5221486f0be6c9362ca`, `ch_12afe08abb91739d7817`.

Bộ bằng chứng 207 gồm `ch_c5221486f0be6c9362ca`, `ch_c9fb87e26b01533daf56`.

Bộ bằng chứng 208 gồm `ch_c5221486f0be6c9362ca`, `ch_ca8b08f25e92395be587`.

Bộ bằng chứng 209 gồm `ch_c5221486f0be6c9362ca`, `ch_fd28d4f637fb77ac0791`.

Bộ bằng chứng 210 gồm `ch_c5221486f0be6c9362ca`, `ch_b79bf45af16e3e21c146`.

Bộ bằng chứng 211 gồm `ch_c5221486f0be6c9362ca`, `ch_382a6266d404e624eda8`.

Bộ bằng chứng 212 gồm `ch_c5221486f0be6c9362ca`, `note_338fe191a2ef07c2420f`.

Bộ bằng chứng 213 gồm `ch_c5221486f0be6c9362ca`, `note_dd13efb76ffce9440069`.

Bộ bằng chứng 214 gồm `ch_c5221486f0be6c9362ca`, `note_aa0be38bab8e6892262d`.

Bộ bằng chứng 215 gồm `ch_c5221486f0be6c9362ca`, `note_751440f7e3aa7a804c79`.

Bộ bằng chứng 216 gồm `ch_c5221486f0be6c9362ca`, `note_0d747ef8bf452baf7217`.

Bộ bằng chứng 217 gồm `ch_ce8d0b94241d3c089ee4`, `ch_11f82e45b931d02f2d0d`.

Bộ bằng chứng 218 gồm `ch_ce8d0b94241d3c089ee4`, `ch_1a966023cc6d4149b539`.

Bộ bằng chứng 219 gồm `ch_ce8d0b94241d3c089ee4`, `ch_158de51d1b7004aeb8cf`.

Bộ bằng chứng 220 gồm `ch_ce8d0b94241d3c089ee4`, `ch_ad70f3f2ed1137a08634`.

Bộ bằng chứng 221 gồm `ch_ce8d0b94241d3c089ee4`, `ch_136aebfb6fcb6b1d2daa`.

Bộ bằng chứng 222 gồm `ch_ce8d0b94241d3c089ee4`, `ch_184a6c29c0a1954364e8`.

Bộ bằng chứng 223 gồm `ch_ce8d0b94241d3c089ee4`, `ch_2915a4c2fbd2faa2024e`.

Bộ bằng chứng 224 gồm `ch_ce8d0b94241d3c089ee4`, `ch_e8c4ad8760a510a65f47`.

Bộ bằng chứng 225 gồm `ch_ce8d0b94241d3c089ee4`, `ch_5ec9d3641fee5352b11e`.

Bộ bằng chứng 226 gồm `ch_ce8d0b94241d3c089ee4`, `ch_62e8aef97de214590f63`.

Bộ bằng chứng 227 gồm `ch_ce8d0b94241d3c089ee4`, `ch_198867b61622543eb092`.

Bộ bằng chứng 228 gồm `ch_ce8d0b94241d3c089ee4`, `ch_8ab6d545bd793c8bb6c0`.

Bộ bằng chứng 229 gồm `ch_ce8d0b94241d3c089ee4`, `ch_082bd41b3315e6dc93ac`.

Bộ bằng chứng 230 gồm `ch_ce8d0b94241d3c089ee4`, `ch_12afe08abb91739d7817`.

Bộ bằng chứng 231 gồm `ch_ce8d0b94241d3c089ee4`, `ch_c9fb87e26b01533daf56`.

Bộ bằng chứng 232 gồm `ch_ce8d0b94241d3c089ee4`, `ch_ca8b08f25e92395be587`.

Bộ bằng chứng 233 gồm `ch_ce8d0b94241d3c089ee4`, `ch_fd28d4f637fb77ac0791`.

Bộ bằng chứng 234 gồm `ch_ce8d0b94241d3c089ee4`, `ch_b79bf45af16e3e21c146`.

Bộ bằng chứng 235 gồm `ch_ce8d0b94241d3c089ee4`, `ch_382a6266d404e624eda8`.

Bộ bằng chứng 236 gồm `ch_ce8d0b94241d3c089ee4`, `note_338fe191a2ef07c2420f`.

Bộ bằng chứng 237 gồm `ch_ce8d0b94241d3c089ee4`, `note_dd13efb76ffce9440069`.

Bộ bằng chứng 238 gồm `ch_ce8d0b94241d3c089ee4`, `note_aa0be38bab8e6892262d`.

Bộ bằng chứng 239 gồm `ch_ce8d0b94241d3c089ee4`, `note_751440f7e3aa7a804c79`.

Bộ bằng chứng 240 gồm `ch_ce8d0b94241d3c089ee4`, `note_0d747ef8bf452baf7217`.

Bộ bằng chứng 241 gồm `ch_424effe2657d42215691`, `ch_11f82e45b931d02f2d0d`.

Bộ bằng chứng 242 gồm `ch_424effe2657d42215691`, `ch_1a966023cc6d4149b539`.

Bộ bằng chứng 243 gồm `ch_424effe2657d42215691`, `ch_158de51d1b7004aeb8cf`.

Bộ bằng chứng 244 gồm `ch_424effe2657d42215691`, `ch_ad70f3f2ed1137a08634`.

Bộ bằng chứng 245 gồm `ch_424effe2657d42215691`, `ch_136aebfb6fcb6b1d2daa`.

Bộ bằng chứng 246 gồm `ch_424effe2657d42215691`, `ch_184a6c29c0a1954364e8`.

Bộ bằng chứng 247 gồm `ch_424effe2657d42215691`, `ch_2915a4c2fbd2faa2024e`.

Bộ bằng chứng 248 gồm `ch_424effe2657d42215691`, `ch_e8c4ad8760a510a65f47`.

Bộ bằng chứng 249 gồm `ch_424effe2657d42215691`, `ch_5ec9d3641fee5352b11e`.

Bộ bằng chứng 250 gồm `ch_424effe2657d42215691`, `ch_62e8aef97de214590f63`.

Bộ bằng chứng 251 gồm `ch_424effe2657d42215691`, `ch_198867b61622543eb092`.

Bộ bằng chứng 252 gồm `ch_424effe2657d42215691`, `ch_8ab6d545bd793c8bb6c0`.

Bộ bằng chứng 253 gồm `ch_424effe2657d42215691`, `ch_082bd41b3315e6dc93ac`.

Bộ bằng chứng 254 gồm `ch_424effe2657d42215691`, `ch_12afe08abb91739d7817`.

Bộ bằng chứng 255 gồm `ch_424effe2657d42215691`, `ch_c9fb87e26b01533daf56`.

Bộ bằng chứng 256 gồm `ch_424effe2657d42215691`, `ch_ca8b08f25e92395be587`.

Bộ bằng chứng 257 gồm `ch_424effe2657d42215691`, `ch_fd28d4f637fb77ac0791`.

Bộ bằng chứng 258 gồm `ch_424effe2657d42215691`, `ch_b79bf45af16e3e21c146`.

Bộ bằng chứng 259 gồm `ch_424effe2657d42215691`, `ch_382a6266d404e624eda8`.

Bộ bằng chứng 260 gồm `ch_424effe2657d42215691`, `note_338fe191a2ef07c2420f`.

Bộ bằng chứng 261 gồm `ch_424effe2657d42215691`, `note_dd13efb76ffce9440069`.

Bộ bằng chứng 262 gồm `ch_424effe2657d42215691`, `note_aa0be38bab8e6892262d`.

Bộ bằng chứng 263 gồm `ch_424effe2657d42215691`, `note_751440f7e3aa7a804c79`.

Bộ bằng chứng 264 gồm `ch_424effe2657d42215691`, `note_0d747ef8bf452baf7217`.

Bộ bằng chứng 265 gồm `ch_74cede33462361960197`, `ch_11f82e45b931d02f2d0d`.

Bộ bằng chứng 266 gồm `ch_74cede33462361960197`, `ch_1a966023cc6d4149b539`.

Bộ bằng chứng 267 gồm `ch_74cede33462361960197`, `ch_158de51d1b7004aeb8cf`.

Bộ bằng chứng 268 gồm `ch_74cede33462361960197`, `ch_ad70f3f2ed1137a08634`.

Bộ bằng chứng 269 gồm `ch_74cede33462361960197`, `ch_136aebfb6fcb6b1d2daa`.

Bộ bằng chứng 270 gồm `ch_74cede33462361960197`, `ch_184a6c29c0a1954364e8`.

Bộ bằng chứng 271 gồm `ch_74cede33462361960197`, `ch_2915a4c2fbd2faa2024e`.

Bộ bằng chứng 272 gồm `ch_74cede33462361960197`, `ch_e8c4ad8760a510a65f47`.

Bộ bằng chứng 273 gồm `ch_74cede33462361960197`, `ch_5ec9d3641fee5352b11e`.

Bộ bằng chứng 274 gồm `ch_74cede33462361960197`, `ch_62e8aef97de214590f63`.

Bộ bằng chứng 275 gồm `ch_74cede33462361960197`, `ch_198867b61622543eb092`.

Bộ bằng chứng 276 gồm `ch_74cede33462361960197`, `ch_8ab6d545bd793c8bb6c0`.

Bộ bằng chứng 277 gồm `ch_74cede33462361960197`, `ch_082bd41b3315e6dc93ac`.

Bộ bằng chứng 278 gồm `ch_74cede33462361960197`, `ch_12afe08abb91739d7817`.

Bộ bằng chứng 279 gồm `ch_74cede33462361960197`, `ch_c9fb87e26b01533daf56`.

Bộ bằng chứng 280 gồm `ch_74cede33462361960197`, `ch_ca8b08f25e92395be587`.

Bộ bằng chứng 281 gồm `ch_74cede33462361960197`, `ch_fd28d4f637fb77ac0791`.

Bộ bằng chứng 282 gồm `ch_74cede33462361960197`, `ch_b79bf45af16e3e21c146`.

Bộ bằng chứng 283 gồm `ch_74cede33462361960197`, `ch_382a6266d404e624eda8`.

Bộ bằng chứng 284 gồm `ch_74cede33462361960197`, `note_338fe191a2ef07c2420f`.

Bộ bằng chứng 285 gồm `ch_74cede33462361960197`, `note_dd13efb76ffce9440069`.

Bộ bằng chứng 286 gồm `ch_74cede33462361960197`, `note_aa0be38bab8e6892262d`.

Bộ bằng chứng 287 gồm `ch_74cede33462361960197`, `note_751440f7e3aa7a804c79`.

Bộ bằng chứng 288 gồm `ch_74cede33462361960197`, `note_0d747ef8bf452baf7217`.

Bộ bằng chứng 289 gồm `ch_b1fd9a2ec9f5bbabb56b`, `ch_11f82e45b931d02f2d0d`.

Bộ bằng chứng 290 gồm `ch_b1fd9a2ec9f5bbabb56b`, `ch_1a966023cc6d4149b539`.

Bộ bằng chứng 291 gồm `ch_b1fd9a2ec9f5bbabb56b`, `ch_158de51d1b7004aeb8cf`.

Bộ bằng chứng 292 gồm `ch_b1fd9a2ec9f5bbabb56b`, `ch_ad70f3f2ed1137a08634`.

Bộ bằng chứng 293 gồm `ch_b1fd9a2ec9f5bbabb56b`, `ch_136aebfb6fcb6b1d2daa`.

Bộ bằng chứng 294 gồm `ch_b1fd9a2ec9f5bbabb56b`, `ch_184a6c29c0a1954364e8`.

Bộ bằng chứng 295 gồm `ch_b1fd9a2ec9f5bbabb56b`, `ch_2915a4c2fbd2faa2024e`.

Bộ bằng chứng 296 gồm `ch_b1fd9a2ec9f5bbabb56b`, `ch_e8c4ad8760a510a65f47`.

Bộ bằng chứng 297 gồm `ch_b1fd9a2ec9f5bbabb56b`, `ch_5ec9d3641fee5352b11e`.

Bộ bằng chứng 298 gồm `ch_b1fd9a2ec9f5bbabb56b`, `ch_62e8aef97de214590f63`.

Bộ bằng chứng 299 gồm `ch_b1fd9a2ec9f5bbabb56b`, `ch_198867b61622543eb092`.

Bộ bằng chứng 300 gồm `ch_b1fd9a2ec9f5bbabb56b`, `ch_8ab6d545bd793c8bb6c0`.

Bộ bằng chứng 301 gồm `ch_b1fd9a2ec9f5bbabb56b`, `ch_082bd41b3315e6dc93ac`.

Bộ bằng chứng 302 gồm `ch_b1fd9a2ec9f5bbabb56b`, `ch_12afe08abb91739d7817`.

Bộ bằng chứng 303 gồm `ch_b1fd9a2ec9f5bbabb56b`, `ch_c9fb87e26b01533daf56`.

Bộ bằng chứng 304 gồm `ch_b1fd9a2ec9f5bbabb56b`, `ch_ca8b08f25e92395be587`.

Bộ bằng chứng 305 gồm `ch_b1fd9a2ec9f5bbabb56b`, `ch_fd28d4f637fb77ac0791`.

Bộ bằng chứng 306 gồm `ch_b1fd9a2ec9f5bbabb56b`, `ch_b79bf45af16e3e21c146`.

Bộ bằng chứng 307 gồm `ch_b1fd9a2ec9f5bbabb56b`, `ch_382a6266d404e624eda8`.

Bộ bằng chứng 308 gồm `ch_b1fd9a2ec9f5bbabb56b`, `note_338fe191a2ef07c2420f`.

Bộ bằng chứng 309 gồm `ch_b1fd9a2ec9f5bbabb56b`, `note_dd13efb76ffce9440069`.

Bộ bằng chứng 310 gồm `ch_b1fd9a2ec9f5bbabb56b`, `note_aa0be38bab8e6892262d`.

Bộ bằng chứng 311 gồm `ch_b1fd9a2ec9f5bbabb56b`, `note_751440f7e3aa7a804c79`.

Bộ bằng chứng 312 gồm `ch_b1fd9a2ec9f5bbabb56b`, `note_0d747ef8bf452baf7217`.

Bộ bằng chứng 313 gồm `ch_c1a7cc966ef38544e8d1`, `ch_11f82e45b931d02f2d0d`.

Bộ bằng chứng 314 gồm `ch_c1a7cc966ef38544e8d1`, `ch_1a966023cc6d4149b539`.

Bộ bằng chứng 315 gồm `ch_c1a7cc966ef38544e8d1`, `ch_158de51d1b7004aeb8cf`.

Bộ bằng chứng 316 gồm `ch_c1a7cc966ef38544e8d1`, `ch_ad70f3f2ed1137a08634`.

Bộ bằng chứng 317 gồm `ch_c1a7cc966ef38544e8d1`, `ch_136aebfb6fcb6b1d2daa`.

Bộ bằng chứng 318 gồm `ch_c1a7cc966ef38544e8d1`, `ch_184a6c29c0a1954364e8`.

Bộ bằng chứng 319 gồm `ch_c1a7cc966ef38544e8d1`, `ch_2915a4c2fbd2faa2024e`.

Bộ bằng chứng 320 gồm `ch_c1a7cc966ef38544e8d1`, `ch_e8c4ad8760a510a65f47`.

Bộ bằng chứng 321 gồm `ch_c1a7cc966ef38544e8d1`, `ch_5ec9d3641fee5352b11e`.

Bộ bằng chứng 322 gồm `ch_c1a7cc966ef38544e8d1`, `ch_62e8aef97de214590f63`.

Bộ bằng chứng 323 gồm `ch_c1a7cc966ef38544e8d1`, `ch_198867b61622543eb092`.

Bộ bằng chứng 324 gồm `ch_c1a7cc966ef38544e8d1`, `ch_8ab6d545bd793c8bb6c0`.

Bộ bằng chứng 325 gồm `ch_c1a7cc966ef38544e8d1`, `ch_082bd41b3315e6dc93ac`.

Bộ bằng chứng 326 gồm `ch_c1a7cc966ef38544e8d1`, `ch_12afe08abb91739d7817`.

Bộ bằng chứng 327 gồm `ch_c1a7cc966ef38544e8d1`, `ch_c9fb87e26b01533daf56`.

Bộ bằng chứng 328 gồm `ch_c1a7cc966ef38544e8d1`, `ch_ca8b08f25e92395be587`.

Bộ bằng chứng 329 gồm `ch_c1a7cc966ef38544e8d1`, `ch_fd28d4f637fb77ac0791`.

Bộ bằng chứng 330 gồm `ch_c1a7cc966ef38544e8d1`, `ch_b79bf45af16e3e21c146`.

Bộ bằng chứng 331 gồm `ch_c1a7cc966ef38544e8d1`, `ch_382a6266d404e624eda8`.

Bộ bằng chứng 332 gồm `ch_c1a7cc966ef38544e8d1`, `note_338fe191a2ef07c2420f`.

Bộ bằng chứng 333 gồm `ch_c1a7cc966ef38544e8d1`, `note_dd13efb76ffce9440069`.

Bộ bằng chứng 334 gồm `ch_c1a7cc966ef38544e8d1`, `note_aa0be38bab8e6892262d`.

Bộ bằng chứng 335 gồm `ch_c1a7cc966ef38544e8d1`, `note_751440f7e3aa7a804c79`.

Bộ bằng chứng 336 gồm `ch_c1a7cc966ef38544e8d1`, `note_0d747ef8bf452baf7217`.

Bộ bằng chứng 337 gồm `ch_ee7a14f8a2f7da5be01b`, `ch_11f82e45b931d02f2d0d`.

Bộ bằng chứng 338 gồm `ch_ee7a14f8a2f7da5be01b`, `ch_1a966023cc6d4149b539`.

Bộ bằng chứng 339 gồm `ch_ee7a14f8a2f7da5be01b`, `ch_158de51d1b7004aeb8cf`.

Bộ bằng chứng 340 gồm `ch_ee7a14f8a2f7da5be01b`, `ch_ad70f3f2ed1137a08634`.

Bộ bằng chứng 341 gồm `ch_ee7a14f8a2f7da5be01b`, `ch_136aebfb6fcb6b1d2daa`.

Bộ bằng chứng 342 gồm `ch_ee7a14f8a2f7da5be01b`, `ch_184a6c29c0a1954364e8`.

Bộ bằng chứng 343 gồm `ch_ee7a14f8a2f7da5be01b`, `ch_2915a4c2fbd2faa2024e`.

Bộ bằng chứng 344 gồm `ch_ee7a14f8a2f7da5be01b`, `ch_e8c4ad8760a510a65f47`.

Bộ bằng chứng 345 gồm `ch_ee7a14f8a2f7da5be01b`, `ch_5ec9d3641fee5352b11e`.

Bộ bằng chứng 346 gồm `ch_ee7a14f8a2f7da5be01b`, `ch_62e8aef97de214590f63`.

Bộ bằng chứng 347 gồm `ch_ee7a14f8a2f7da5be01b`, `ch_198867b61622543eb092`.

Bộ bằng chứng 348 gồm `ch_ee7a14f8a2f7da5be01b`, `ch_8ab6d545bd793c8bb6c0`.

Bộ bằng chứng 349 gồm `ch_ee7a14f8a2f7da5be01b`, `ch_082bd41b3315e6dc93ac`.

Bộ bằng chứng 350 gồm `ch_ee7a14f8a2f7da5be01b`, `ch_12afe08abb91739d7817`.

Bộ bằng chứng 351 gồm `ch_ee7a14f8a2f7da5be01b`, `ch_c9fb87e26b01533daf56`.

Bộ bằng chứng 352 gồm `ch_ee7a14f8a2f7da5be01b`, `ch_ca8b08f25e92395be587`.

Bộ bằng chứng 353 gồm `ch_ee7a14f8a2f7da5be01b`, `ch_fd28d4f637fb77ac0791`.

Bộ bằng chứng 354 gồm `ch_ee7a14f8a2f7da5be01b`, `ch_b79bf45af16e3e21c146`.

Bộ bằng chứng 355 gồm `ch_ee7a14f8a2f7da5be01b`, `ch_382a6266d404e624eda8`.

Bộ bằng chứng 356 gồm `ch_ee7a14f8a2f7da5be01b`, `note_338fe191a2ef07c2420f`.

Bộ bằng chứng 357 gồm `ch_ee7a14f8a2f7da5be01b`, `note_dd13efb76ffce9440069`.

Bộ bằng chứng 358 gồm `ch_ee7a14f8a2f7da5be01b`, `note_aa0be38bab8e6892262d`.

Bộ bằng chứng 359 gồm `ch_ee7a14f8a2f7da5be01b`, `note_751440f7e3aa7a804c79`.

Bộ bằng chứng 360 gồm `ch_ee7a14f8a2f7da5be01b`, `note_0d747ef8bf452baf7217`.

Bộ bằng chứng 361 gồm `ch_39a907d707e44c272dc8`, `ch_11f82e45b931d02f2d0d`.

Bộ bằng chứng 362 gồm `ch_39a907d707e44c272dc8`, `ch_1a966023cc6d4149b539`.

Bộ bằng chứng 363 gồm `ch_39a907d707e44c272dc8`, `ch_158de51d1b7004aeb8cf`.

Bộ bằng chứng 364 gồm `ch_39a907d707e44c272dc8`, `ch_ad70f3f2ed1137a08634`.

Bộ bằng chứng 365 gồm `ch_39a907d707e44c272dc8`, `ch_136aebfb6fcb6b1d2daa`.

Bộ bằng chứng 366 gồm `ch_39a907d707e44c272dc8`, `ch_184a6c29c0a1954364e8`.

Bộ bằng chứng 367 gồm `ch_39a907d707e44c272dc8`, `ch_2915a4c2fbd2faa2024e`.

Bộ bằng chứng 368 gồm `ch_39a907d707e44c272dc8`, `ch_e8c4ad8760a510a65f47`.

Bộ bằng chứng 369 gồm `ch_39a907d707e44c272dc8`, `ch_5ec9d3641fee5352b11e`.

Bộ bằng chứng 370 gồm `ch_39a907d707e44c272dc8`, `ch_62e8aef97de214590f63`.

Bộ bằng chứng 371 gồm `ch_39a907d707e44c272dc8`, `ch_198867b61622543eb092`.

Bộ bằng chứng 372 gồm `ch_39a907d707e44c272dc8`, `ch_8ab6d545bd793c8bb6c0`.

Bộ bằng chứng 373 gồm `ch_39a907d707e44c272dc8`, `ch_082bd41b3315e6dc93ac`.

Bộ bằng chứng 374 gồm `ch_39a907d707e44c272dc8`, `ch_12afe08abb91739d7817`.

Bộ bằng chứng 375 gồm `ch_39a907d707e44c272dc8`, `ch_c9fb87e26b01533daf56`.

Bộ bằng chứng 376 gồm `ch_39a907d707e44c272dc8`, `ch_ca8b08f25e92395be587`.

Bộ bằng chứng 377 gồm `ch_39a907d707e44c272dc8`, `ch_fd28d4f637fb77ac0791`.

Bộ bằng chứng 378 gồm `ch_39a907d707e44c272dc8`, `ch_b79bf45af16e3e21c146`.

Bộ bằng chứng 379 gồm `ch_39a907d707e44c272dc8`, `ch_382a6266d404e624eda8`.

Bộ bằng chứng 380 gồm `ch_39a907d707e44c272dc8`, `note_338fe191a2ef07c2420f`.

Bộ bằng chứng 381 gồm `ch_39a907d707e44c272dc8`, `note_dd13efb76ffce9440069`.

Bộ bằng chứng 382 gồm `ch_39a907d707e44c272dc8`, `note_aa0be38bab8e6892262d`.

Bộ bằng chứng 383 gồm `ch_39a907d707e44c272dc8`, `note_751440f7e3aa7a804c79`.

Bộ bằng chứng 384 gồm `ch_39a907d707e44c272dc8`, `note_0d747ef8bf452baf7217`.

Bộ bằng chứng 385 gồm `ch_2ea987fe6d433fa790b6`, `ch_11f82e45b931d02f2d0d`.

Bộ bằng chứng 386 gồm `ch_2ea987fe6d433fa790b6`, `ch_1a966023cc6d4149b539`.

Bộ bằng chứng 387 gồm `ch_2ea987fe6d433fa790b6`, `ch_158de51d1b7004aeb8cf`.

Bộ bằng chứng 388 gồm `ch_2ea987fe6d433fa790b6`, `ch_ad70f3f2ed1137a08634`.

Bộ bằng chứng 389 gồm `ch_2ea987fe6d433fa790b6`, `ch_136aebfb6fcb6b1d2daa`.

Bộ bằng chứng 390 gồm `ch_2ea987fe6d433fa790b6`, `ch_184a6c29c0a1954364e8`.

Bộ bằng chứng 391 gồm `ch_2ea987fe6d433fa790b6`, `ch_2915a4c2fbd2faa2024e`.

Bộ bằng chứng 392 gồm `ch_2ea987fe6d433fa790b6`, `ch_e8c4ad8760a510a65f47`.

Bộ bằng chứng 393 gồm `ch_2ea987fe6d433fa790b6`, `ch_5ec9d3641fee5352b11e`.

Bộ bằng chứng 394 gồm `ch_2ea987fe6d433fa790b6`, `ch_62e8aef97de214590f63`.

Bộ bằng chứng 395 gồm `ch_2ea987fe6d433fa790b6`, `ch_198867b61622543eb092`.

Bộ bằng chứng 396 gồm `ch_2ea987fe6d433fa790b6`, `ch_8ab6d545bd793c8bb6c0`.

Bộ bằng chứng 397 gồm `ch_2ea987fe6d433fa790b6`, `ch_082bd41b3315e6dc93ac`.

Bộ bằng chứng 398 gồm `ch_2ea987fe6d433fa790b6`, `ch_12afe08abb91739d7817`.

Bộ bằng chứng 399 gồm `ch_2ea987fe6d433fa790b6`, `ch_c9fb87e26b01533daf56`.

Bộ bằng chứng 400 gồm `ch_2ea987fe6d433fa790b6`, `ch_ca8b08f25e92395be587`.

Bộ bằng chứng 401 gồm `ch_2ea987fe6d433fa790b6`, `ch_fd28d4f637fb77ac0791`.

Bộ bằng chứng 402 gồm `ch_2ea987fe6d433fa790b6`, `ch_b79bf45af16e3e21c146`.

Bộ bằng chứng 403 gồm `ch_2ea987fe6d433fa790b6`, `ch_382a6266d404e624eda8`.

Bộ bằng chứng 404 gồm `ch_2ea987fe6d433fa790b6`, `note_338fe191a2ef07c2420f`.

Bộ bằng chứng 405 gồm `ch_2ea987fe6d433fa790b6`, `note_dd13efb76ffce9440069`.

Bộ bằng chứng 406 gồm `ch_2ea987fe6d433fa790b6`, `note_aa0be38bab8e6892262d`.

Bộ bằng chứng 407 gồm `ch_2ea987fe6d433fa790b6`, `note_751440f7e3aa7a804c79`.

Bộ bằng chứng 408 gồm `ch_2ea987fe6d433fa790b6`, `note_0d747ef8bf452baf7217`.

Bộ bằng chứng 409 gồm `ch_6d27203274d6125a51c0`, `ch_11f82e45b931d02f2d0d`.

Bộ bằng chứng 410 gồm `ch_6d27203274d6125a51c0`, `ch_1a966023cc6d4149b539`.

Bộ bằng chứng 411 gồm `ch_6d27203274d6125a51c0`, `ch_158de51d1b7004aeb8cf`.

Bộ bằng chứng 412 gồm `ch_6d27203274d6125a51c0`, `ch_ad70f3f2ed1137a08634`.

Bộ bằng chứng 413 gồm `ch_6d27203274d6125a51c0`, `ch_136aebfb6fcb6b1d2daa`.

Bộ bằng chứng 414 gồm `ch_6d27203274d6125a51c0`, `ch_184a6c29c0a1954364e8`.

Bộ bằng chứng 415 gồm `ch_6d27203274d6125a51c0`, `ch_2915a4c2fbd2faa2024e`.

Bộ bằng chứng 416 gồm `ch_6d27203274d6125a51c0`, `ch_e8c4ad8760a510a65f47`.

Bộ bằng chứng 417 gồm `ch_6d27203274d6125a51c0`, `ch_5ec9d3641fee5352b11e`.

Bộ bằng chứng 418 gồm `ch_6d27203274d6125a51c0`, `ch_62e8aef97de214590f63`.

Bộ bằng chứng 419 gồm `ch_6d27203274d6125a51c0`, `ch_198867b61622543eb092`.

Bộ bằng chứng 420 gồm `ch_6d27203274d6125a51c0`, `ch_8ab6d545bd793c8bb6c0`.

Bộ bằng chứng 421 gồm `ch_6d27203274d6125a51c0`, `ch_082bd41b3315e6dc93ac`.

Bộ bằng chứng 422 gồm `ch_6d27203274d6125a51c0`, `ch_12afe08abb91739d7817`.

Bộ bằng chứng 423 gồm `ch_6d27203274d6125a51c0`, `ch_c9fb87e26b01533daf56`.

Bộ bằng chứng 424 gồm `ch_6d27203274d6125a51c0`, `ch_ca8b08f25e92395be587`.

Bộ bằng chứng 425 gồm `ch_6d27203274d6125a51c0`, `ch_fd28d4f637fb77ac0791`.

Bộ bằng chứng 426 gồm `ch_6d27203274d6125a51c0`, `ch_b79bf45af16e3e21c146`.

Bộ bằng chứng 427 gồm `ch_6d27203274d6125a51c0`, `ch_382a6266d404e624eda8`.

Bộ bằng chứng 428 gồm `ch_6d27203274d6125a51c0`, `note_338fe191a2ef07c2420f`.

Bộ bằng chứng 429 gồm `ch_6d27203274d6125a51c0`, `note_dd13efb76ffce9440069`.

Bộ bằng chứng 430 gồm `ch_6d27203274d6125a51c0`, `note_aa0be38bab8e6892262d`.

Bộ bằng chứng 431 gồm `ch_6d27203274d6125a51c0`, `note_751440f7e3aa7a804c79`.

Bộ bằng chứng 432 gồm `ch_6d27203274d6125a51c0`, `note_0d747ef8bf452baf7217`.

Bộ bằng chứng 433 gồm `ch_5e64adf54fa6864c7066`, `ch_11f82e45b931d02f2d0d`.

Bộ bằng chứng 434 gồm `ch_5e64adf54fa6864c7066`, `ch_1a966023cc6d4149b539`.

Bộ bằng chứng 435 gồm `ch_5e64adf54fa6864c7066`, `ch_158de51d1b7004aeb8cf`.

Bộ bằng chứng 436 gồm `ch_5e64adf54fa6864c7066`, `ch_ad70f3f2ed1137a08634`.

Bộ bằng chứng 437 gồm `ch_5e64adf54fa6864c7066`, `ch_136aebfb6fcb6b1d2daa`.

Bộ bằng chứng 438 gồm `ch_5e64adf54fa6864c7066`, `ch_184a6c29c0a1954364e8`.

Bộ bằng chứng 439 gồm `ch_5e64adf54fa6864c7066`, `ch_2915a4c2fbd2faa2024e`.

Bộ bằng chứng 440 gồm `ch_5e64adf54fa6864c7066`, `ch_e8c4ad8760a510a65f47`.

Bộ bằng chứng 441 gồm `ch_5e64adf54fa6864c7066`, `ch_5ec9d3641fee5352b11e`.

Bộ bằng chứng 442 gồm `ch_5e64adf54fa6864c7066`, `ch_62e8aef97de214590f63`.

Bộ bằng chứng 443 gồm `ch_5e64adf54fa6864c7066`, `ch_198867b61622543eb092`.

Bộ bằng chứng 444 gồm `ch_5e64adf54fa6864c7066`, `ch_8ab6d545bd793c8bb6c0`.

Bộ bằng chứng 445 gồm `ch_5e64adf54fa6864c7066`, `ch_082bd41b3315e6dc93ac`.

Bộ bằng chứng 446 gồm `ch_5e64adf54fa6864c7066`, `ch_12afe08abb91739d7817`.

Bộ bằng chứng 447 gồm `ch_5e64adf54fa6864c7066`, `ch_c9fb87e26b01533daf56`.

Bộ bằng chứng 448 gồm `ch_5e64adf54fa6864c7066`, `ch_ca8b08f25e92395be587`.

Bộ bằng chứng 449 gồm `ch_5e64adf54fa6864c7066`, `ch_fd28d4f637fb77ac0791`.

Bộ bằng chứng 450 gồm `ch_5e64adf54fa6864c7066`, `ch_b79bf45af16e3e21c146`.

Bộ bằng chứng 451 gồm `ch_5e64adf54fa6864c7066`, `ch_382a6266d404e624eda8`.

Bộ bằng chứng 452 gồm `ch_5e64adf54fa6864c7066`, `note_338fe191a2ef07c2420f`.

Bộ bằng chứng 453 gồm `ch_5e64adf54fa6864c7066`, `note_dd13efb76ffce9440069`.

Bộ bằng chứng 454 gồm `ch_5e64adf54fa6864c7066`, `note_aa0be38bab8e6892262d`.

Bộ bằng chứng 455 gồm `ch_5e64adf54fa6864c7066`, `note_751440f7e3aa7a804c79`.

Bộ bằng chứng 456 gồm `ch_5e64adf54fa6864c7066`, `note_0d747ef8bf452baf7217`.

Bộ bằng chứng 457 gồm `note_ed42b1d717f5fc80bfde`, `ch_11f82e45b931d02f2d0d`.

Bộ bằng chứng 458 gồm `note_ed42b1d717f5fc80bfde`, `ch_1a966023cc6d4149b539`.

Bộ bằng chứng 459 gồm `note_ed42b1d717f5fc80bfde`, `ch_158de51d1b7004aeb8cf`.

Bộ bằng chứng 460 gồm `note_ed42b1d717f5fc80bfde`, `ch_ad70f3f2ed1137a08634`.

Bộ bằng chứng 461 gồm `note_ed42b1d717f5fc80bfde`, `ch_136aebfb6fcb6b1d2daa`.

Bộ bằng chứng 462 gồm `note_ed42b1d717f5fc80bfde`, `ch_184a6c29c0a1954364e8`.

Bộ bằng chứng 463 gồm `note_ed42b1d717f5fc80bfde`, `ch_2915a4c2fbd2faa2024e`.

Bộ bằng chứng 464 gồm `note_ed42b1d717f5fc80bfde`, `ch_e8c4ad8760a510a65f47`.

Bộ bằng chứng 465 gồm `note_ed42b1d717f5fc80bfde`, `ch_5ec9d3641fee5352b11e`.

Bộ bằng chứng 466 gồm `note_ed42b1d717f5fc80bfde`, `ch_62e8aef97de214590f63`.

Bộ bằng chứng 467 gồm `note_ed42b1d717f5fc80bfde`, `ch_198867b61622543eb092`.

Bộ bằng chứng 468 gồm `note_ed42b1d717f5fc80bfde`, `ch_8ab6d545bd793c8bb6c0`.

Bộ bằng chứng 469 gồm `note_ed42b1d717f5fc80bfde`, `ch_082bd41b3315e6dc93ac`.

Bộ bằng chứng 470 gồm `note_ed42b1d717f5fc80bfde`, `ch_12afe08abb91739d7817`.

Bộ bằng chứng 471 gồm `note_ed42b1d717f5fc80bfde`, `ch_c9fb87e26b01533daf56`.

Bộ bằng chứng 472 gồm `note_ed42b1d717f5fc80bfde`, `ch_ca8b08f25e92395be587`.

Bộ bằng chứng 473 gồm `note_ed42b1d717f5fc80bfde`, `ch_fd28d4f637fb77ac0791`.

Bộ bằng chứng 474 gồm `note_ed42b1d717f5fc80bfde`, `ch_b79bf45af16e3e21c146`.

Bộ bằng chứng 475 gồm `note_ed42b1d717f5fc80bfde`, `ch_382a6266d404e624eda8`.

Bộ bằng chứng 476 gồm `note_ed42b1d717f5fc80bfde`, `note_338fe191a2ef07c2420f`.

Bộ bằng chứng 477 gồm `note_ed42b1d717f5fc80bfde`, `note_dd13efb76ffce9440069`.

Bộ bằng chứng 478 gồm `note_ed42b1d717f5fc80bfde`, `note_aa0be38bab8e6892262d`.

Bộ bằng chứng 479 gồm `note_ed42b1d717f5fc80bfde`, `note_751440f7e3aa7a804c79`.

Bộ bằng chứng 480 gồm `note_ed42b1d717f5fc80bfde`, `note_0d747ef8bf452baf7217`.

Bộ bằng chứng 481 gồm `note_32dc1f17124ef8ea81d9`, `ch_11f82e45b931d02f2d0d`.

Bộ bằng chứng 482 gồm `note_32dc1f17124ef8ea81d9`, `ch_1a966023cc6d4149b539`.

Bộ bằng chứng 483 gồm `note_32dc1f17124ef8ea81d9`, `ch_158de51d1b7004aeb8cf`.

Bộ bằng chứng 484 gồm `note_32dc1f17124ef8ea81d9`, `ch_ad70f3f2ed1137a08634`.

Bộ bằng chứng 485 gồm `note_32dc1f17124ef8ea81d9`, `ch_136aebfb6fcb6b1d2daa`.

Bộ bằng chứng 486 gồm `note_32dc1f17124ef8ea81d9`, `ch_184a6c29c0a1954364e8`.

Bộ bằng chứng 487 gồm `note_32dc1f17124ef8ea81d9`, `ch_2915a4c2fbd2faa2024e`.

Bộ bằng chứng 488 gồm `note_32dc1f17124ef8ea81d9`, `ch_e8c4ad8760a510a65f47`.

Bộ bằng chứng 489 gồm `note_32dc1f17124ef8ea81d9`, `ch_5ec9d3641fee5352b11e`.

Bộ bằng chứng 490 gồm `note_32dc1f17124ef8ea81d9`, `ch_62e8aef97de214590f63`.

Bộ bằng chứng 491 gồm `note_32dc1f17124ef8ea81d9`, `ch_198867b61622543eb092`.

Bộ bằng chứng 492 gồm `note_32dc1f17124ef8ea81d9`, `ch_8ab6d545bd793c8bb6c0`.

Bộ bằng chứng 493 gồm `note_32dc1f17124ef8ea81d9`, `ch_082bd41b3315e6dc93ac`.

Bộ bằng chứng 494 gồm `note_32dc1f17124ef8ea81d9`, `ch_12afe08abb91739d7817`.

Bộ bằng chứng 495 gồm `note_32dc1f17124ef8ea81d9`, `ch_c9fb87e26b01533daf56`.

Bộ bằng chứng 496 gồm `note_32dc1f17124ef8ea81d9`, `ch_ca8b08f25e92395be587`.

Bộ bằng chứng 497 gồm `note_32dc1f17124ef8ea81d9`, `ch_fd28d4f637fb77ac0791`.

Bộ bằng chứng 498 gồm `note_32dc1f17124ef8ea81d9`, `ch_b79bf45af16e3e21c146`.

Bộ bằng chứng 499 gồm `note_32dc1f17124ef8ea81d9`, `ch_382a6266d404e624eda8`.

Bộ bằng chứng 500 gồm `note_32dc1f17124ef8ea81d9`, `note_338fe191a2ef07c2420f`.

Bộ bằng chứng 501 gồm `note_32dc1f17124ef8ea81d9`, `note_dd13efb76ffce9440069`.

Bộ bằng chứng 502 gồm `note_32dc1f17124ef8ea81d9`, `note_aa0be38bab8e6892262d`.

Bộ bằng chứng 503 gồm `note_32dc1f17124ef8ea81d9`, `note_751440f7e3aa7a804c79`.

Bộ bằng chứng 504 gồm `note_32dc1f17124ef8ea81d9`, `note_0d747ef8bf452baf7217`.

Bộ bằng chứng 505 gồm `note_a25e576c03f81b13b5af`, `ch_11f82e45b931d02f2d0d`.

Bộ bằng chứng 506 gồm `note_a25e576c03f81b13b5af`, `ch_1a966023cc6d4149b539`.

Bộ bằng chứng 507 gồm `note_a25e576c03f81b13b5af`, `ch_158de51d1b7004aeb8cf`.

Bộ bằng chứng 508 gồm `note_a25e576c03f81b13b5af`, `ch_ad70f3f2ed1137a08634`.

Bộ bằng chứng 509 gồm `note_a25e576c03f81b13b5af`, `ch_136aebfb6fcb6b1d2daa`.

Bộ bằng chứng 510 gồm `note_a25e576c03f81b13b5af`, `ch_184a6c29c0a1954364e8`.

Bộ bằng chứng 511 gồm `note_a25e576c03f81b13b5af`, `ch_2915a4c2fbd2faa2024e`.

Bộ bằng chứng 512 gồm `note_a25e576c03f81b13b5af`, `ch_e8c4ad8760a510a65f47`.

Bộ bằng chứng 513 gồm `note_a25e576c03f81b13b5af`, `ch_5ec9d3641fee5352b11e`.

Bộ bằng chứng 514 gồm `note_a25e576c03f81b13b5af`, `ch_62e8aef97de214590f63`.

Bộ bằng chứng 515 gồm `note_a25e576c03f81b13b5af`, `ch_198867b61622543eb092`.

Bộ bằng chứng 516 gồm `note_a25e576c03f81b13b5af`, `ch_8ab6d545bd793c8bb6c0`.

Bộ bằng chứng 517 gồm `note_a25e576c03f81b13b5af`, `ch_082bd41b3315e6dc93ac`.

Bộ bằng chứng 518 gồm `note_a25e576c03f81b13b5af`, `ch_12afe08abb91739d7817`.

Bộ bằng chứng 519 gồm `note_a25e576c03f81b13b5af`, `ch_c9fb87e26b01533daf56`.

Bộ bằng chứng 520 gồm `note_a25e576c03f81b13b5af`, `ch_ca8b08f25e92395be587`.

Bộ bằng chứng 521 gồm `note_a25e576c03f81b13b5af`, `ch_fd28d4f637fb77ac0791`.

Bộ bằng chứng 522 gồm `note_a25e576c03f81b13b5af`, `ch_b79bf45af16e3e21c146`.

Bộ bằng chứng 523 gồm `note_a25e576c03f81b13b5af`, `ch_382a6266d404e624eda8`.

Bộ bằng chứng 524 gồm `note_a25e576c03f81b13b5af`, `note_338fe191a2ef07c2420f`.

Bộ bằng chứng 525 gồm `note_a25e576c03f81b13b5af`, `note_dd13efb76ffce9440069`.

Bộ bằng chứng 526 gồm `note_a25e576c03f81b13b5af`, `note_aa0be38bab8e6892262d`.

Bộ bằng chứng 527 gồm `note_a25e576c03f81b13b5af`, `note_751440f7e3aa7a804c79`.

Bộ bằng chứng 528 gồm `note_a25e576c03f81b13b5af`, `note_0d747ef8bf452baf7217`.

Bộ bằng chứng 529 gồm `note_d667e0627836b38374da`, `ch_11f82e45b931d02f2d0d`.

Bộ bằng chứng 530 gồm `note_d667e0627836b38374da`, `ch_1a966023cc6d4149b539`.

Bộ bằng chứng 531 gồm `note_d667e0627836b38374da`, `ch_158de51d1b7004aeb8cf`.

Bộ bằng chứng 532 gồm `note_d667e0627836b38374da`, `ch_ad70f3f2ed1137a08634`.

Bộ bằng chứng 533 gồm `note_d667e0627836b38374da`, `ch_136aebfb6fcb6b1d2daa`.

Bộ bằng chứng 534 gồm `note_d667e0627836b38374da`, `ch_184a6c29c0a1954364e8`.

Bộ bằng chứng 535 gồm `note_d667e0627836b38374da`, `ch_2915a4c2fbd2faa2024e`.

Bộ bằng chứng 536 gồm `note_d667e0627836b38374da`, `ch_e8c4ad8760a510a65f47`.

Bộ bằng chứng 537 gồm `note_d667e0627836b38374da`, `ch_5ec9d3641fee5352b11e`.

Bộ bằng chứng 538 gồm `note_d667e0627836b38374da`, `ch_62e8aef97de214590f63`.

Bộ bằng chứng 539 gồm `note_d667e0627836b38374da`, `ch_198867b61622543eb092`.

Bộ bằng chứng 540 gồm `note_d667e0627836b38374da`, `ch_8ab6d545bd793c8bb6c0`.

Bộ bằng chứng 541 gồm `note_d667e0627836b38374da`, `ch_082bd41b3315e6dc93ac`.

Bộ bằng chứng 542 gồm `note_d667e0627836b38374da`, `ch_12afe08abb91739d7817`.

Bộ bằng chứng 543 gồm `note_d667e0627836b38374da`, `ch_c9fb87e26b01533daf56`.

Bộ bằng chứng 544 gồm `note_d667e0627836b38374da`, `ch_ca8b08f25e92395be587`.

Bộ bằng chứng 545 gồm `note_d667e0627836b38374da`, `ch_fd28d4f637fb77ac0791`.

Bộ bằng chứng 546 gồm `note_d667e0627836b38374da`, `ch_b79bf45af16e3e21c146`.

Bộ bằng chứng 547 gồm `note_d667e0627836b38374da`, `ch_382a6266d404e624eda8`.

Bộ bằng chứng 548 gồm `note_d667e0627836b38374da`, `note_338fe191a2ef07c2420f`.

Bộ bằng chứng 549 gồm `note_d667e0627836b38374da`, `note_dd13efb76ffce9440069`.

Bộ bằng chứng 550 gồm `note_d667e0627836b38374da`, `note_aa0be38bab8e6892262d`.

Bộ bằng chứng 551 gồm `note_d667e0627836b38374da`, `note_751440f7e3aa7a804c79`.

Bộ bằng chứng 552 gồm `note_d667e0627836b38374da`, `note_0d747ef8bf452baf7217`.

Bộ bằng chứng 553 gồm `note_bd2b1f862dac5a2f0f8c`, `ch_11f82e45b931d02f2d0d`.

Bộ bằng chứng 554 gồm `note_bd2b1f862dac5a2f0f8c`, `ch_1a966023cc6d4149b539`.

Bộ bằng chứng 555 gồm `note_bd2b1f862dac5a2f0f8c`, `ch_158de51d1b7004aeb8cf`.

Bộ bằng chứng 556 gồm `note_bd2b1f862dac5a2f0f8c`, `ch_ad70f3f2ed1137a08634`.

Bộ bằng chứng 557 gồm `note_bd2b1f862dac5a2f0f8c`, `ch_136aebfb6fcb6b1d2daa`.

Bộ bằng chứng 558 gồm `note_bd2b1f862dac5a2f0f8c`, `ch_184a6c29c0a1954364e8`.

Bộ bằng chứng 559 gồm `note_bd2b1f862dac5a2f0f8c`, `ch_2915a4c2fbd2faa2024e`.

Bộ bằng chứng 560 gồm `note_bd2b1f862dac5a2f0f8c`, `ch_e8c4ad8760a510a65f47`.

Bộ bằng chứng 561 gồm `note_bd2b1f862dac5a2f0f8c`, `ch_5ec9d3641fee5352b11e`.

Bộ bằng chứng 562 gồm `note_bd2b1f862dac5a2f0f8c`, `ch_62e8aef97de214590f63`.

Bộ bằng chứng 563 gồm `note_bd2b1f862dac5a2f0f8c`, `ch_198867b61622543eb092`.

Bộ bằng chứng 564 gồm `note_bd2b1f862dac5a2f0f8c`, `ch_8ab6d545bd793c8bb6c0`.

Bộ bằng chứng 565 gồm `note_bd2b1f862dac5a2f0f8c`, `ch_082bd41b3315e6dc93ac`.

Bộ bằng chứng 566 gồm `note_bd2b1f862dac5a2f0f8c`, `ch_12afe08abb91739d7817`.

Bộ bằng chứng 567 gồm `note_bd2b1f862dac5a2f0f8c`, `ch_c9fb87e26b01533daf56`.

Bộ bằng chứng 568 gồm `note_bd2b1f862dac5a2f0f8c`, `ch_ca8b08f25e92395be587`.

Bộ bằng chứng 569 gồm `note_bd2b1f862dac5a2f0f8c`, `ch_fd28d4f637fb77ac0791`.

Bộ bằng chứng 570 gồm `note_bd2b1f862dac5a2f0f8c`, `ch_b79bf45af16e3e21c146`.

Bộ bằng chứng 571 gồm `note_bd2b1f862dac5a2f0f8c`, `ch_382a6266d404e624eda8`.

Bộ bằng chứng 572 gồm `note_bd2b1f862dac5a2f0f8c`, `note_338fe191a2ef07c2420f`.

Bộ bằng chứng 573 gồm `note_bd2b1f862dac5a2f0f8c`, `note_dd13efb76ffce9440069`.

Bộ bằng chứng 574 gồm `note_bd2b1f862dac5a2f0f8c`, `note_aa0be38bab8e6892262d`.

Bộ bằng chứng 575 gồm `note_bd2b1f862dac5a2f0f8c`, `note_751440f7e3aa7a804c79`.

Bộ bằng chứng 576 gồm `note_bd2b1f862dac5a2f0f8c`, `note_0d747ef8bf452baf7217`.

### ch_2572d7e184455d2e8165 · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/venv.html#venv.EnvBuilder>)

    class venv.EnvBuilder(system_site_packages=False, clear=False, symlinks=False, upgrade=False, with_pip=False, prompt=None, upgrade_deps=False)
    class venv.EnvBuilder(system_site_packages=False, clear=False, symlinks=False, upgrade=False, 

### ch_11f82e45b931d02f2d0d · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/venv.html#venv.EnvBuilder>)

    class venv.EnvBuilder(system_site_packages=False, clear=False, symlinks=False, upgrade=False, with_pip=False, prompt=None, upgrade_deps=False)
    class venv.EnvBuilder(system_site_packages=False, clear=False, symlinks=False, upgrade=False, 

### ch_1a966023cc6d4149b539 · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/venv.html#venv.EnvBuilder>)

    class venv.EnvBuilder(system_site_packages=False, clear=False, symlinks=False, upgrade=False, with_pip=False, prompt=None, upgrade_deps=False)
    with_pip=False, prompt=None, upgrade_deps=False)

    The EnvBuilder class accepts the following keyword arguments on
    instantiation:



### ch_158de51d1b7004aeb8cf · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/venv.html#venv.EnvBuilder>)

    class venv.EnvBuilder(system_site_packages=False, clear=False, symlinks=False, upgrade=False, with_pip=False, prompt=None, upgrade_deps=False)
    system_site_packages – a Boolean value indicating that the system Python
    site-packages should be available to the environment (defaults to False ).



### ch_ad70f3f2ed1137a08634 · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/venv.html#venv.EnvBuilder>)

    class venv.EnvBuilder(system_site_packages=False, clear=False, symlinks=False, upgrade=False, with_pip=False, prompt=None, upgrade_deps=False)
    clear – a Boolean value which, if true, will delete the contents of
    any existing target directory, before creating the environment.



### ch_136aebfb6fcb6b1d2daa · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/venv.html#venv.EnvBuilder>)

    class venv.EnvBuilder(system_site_packages=False, clear=False, symlinks=False, upgrade=False, with_pip=False, prompt=None, upgrade_deps=False)
    symlinks – a Boolean value indicating whether to attempt to symlink the
    Python binary rather than copying.



### ch_184a6c29c0a1954364e8 · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/venv.html#venv.EnvBuilder>)

    class venv.EnvBuilder(system_site_packages=False, clear=False, symlinks=False, upgrade=False, with_pip=False, prompt=None, upgrade_deps=False)
    upgrade – a Boolean value which, if true, will upgrade an existing
    environment with the running Python - for use when that Python has been


### ch_2915a4c2fbd2faa2024e · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/venv.html#venv.EnvBuilder>)

    class venv.EnvBuilder(system_site_packages=False, clear=False, symlinks=False, upgrade=False, with_pip=False, prompt=None, upgrade_deps=False)
    upgraded in-place (defaults to False ).

    with_pip – a Boolean value which, if true, ensures pip is


### ch_e8c4ad8760a510a65f47 · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/venv.html#venv.EnvBuilder>)

    class venv.EnvBuilder(system_site_packages=False, clear=False, symlinks=False, upgrade=False, with_pip=False, prompt=None, upgrade_deps=False)
    installed in the virtual environment. This uses ensurepip with
    the --default-pip option.



### ch_5ec9d3641fee5352b11e · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/venv.html#venv.EnvBuilder>)

    class venv.EnvBuilder(system_site_packages=False, clear=False, symlinks=False, upgrade=False, with_pip=False, prompt=None, upgrade_deps=False)
    prompt – a String to be used after virtual environment is activated
    (defaults to None which means directory name of the environment would


### ch_62e8aef97de214590f63 · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/venv.html#venv.EnvBuilder>)

    class venv.EnvBuilder(system_site_packages=False, clear=False, symlinks=False, upgrade=False, with_pip=False, prompt=None, upgrade_deps=False)
    be used). If the special string "." is provided, the basename of the
    current directory is used as the prompt.



### ch_198867b61622543eb092 · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/venv.html#venv.EnvBuilder>)

    class venv.EnvBuilder(system_site_packages=False, clear=False, symlinks=False, upgrade=False, with_pip=False, prompt=None, upgrade_deps=False)
    upgrade_deps – Update the base venv modules to the latest on PyPI

    Changed in version 3.4: Added the with_pip parameter



### ch_8ab6d545bd793c8bb6c0 · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/venv.html#venv.EnvBuilder>)

    class venv.EnvBuilder(system_site_packages=False, clear=False, symlinks=False, upgrade=False, with_pip=False, prompt=None, upgrade_deps=False)
    Changed in version 3.6: Added the prompt parameter

    Changed in version 3.9: Added the upgrade_deps parameter



### ch_082bd41b3315e6dc93ac · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/venv.html#venv.EnvBuilder>)

    class venv.EnvBuilder(system_site_packages=False, clear=False, symlinks=False, upgrade=False, with_pip=False, prompt=None, upgrade_deps=False)
    Creators of third-party virtual environment tools will be free to use the
    provided EnvBuilder class as a base class.



### ch_12afe08abb91739d7817 · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/venv.html#venv.EnvBuilder>)

    class venv.EnvBuilder(system_site_packages=False, clear=False, symlinks=False, upgrade=False, with_pip=False, prompt=None, upgrade_deps=False)
    The returned env-builder is an object which has a method, create :

    Changed in version 3.7.2: Windows now uses redirector scripts for 

### ch_c9fb87e26b01533daf56 · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/venv.html#venv.EnvBuilder>)

    class venv.EnvBuilder(system_site_packages=False, clear=False, symlinks=False, upgrade=False, with_pip=False, prompt=None, upgrade_deps=False)
    python[w].exe instead of
    copying the actual binaries. In 3.7.2 only setup_python() does
    nothing unless running from a build in the source tree.



### ch_ca8b08f25e92395be587 · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/venv.html#venv.EnvBuilder>)

    class venv.EnvBuilder(system_site_packages=False, clear=False, symlinks=False, upgrade=False, with_pip=False, prompt=None, upgrade_deps=False)
    Changed in version 3.7.3: Windows copies the redirector scripts as part of setup_python() instead of setup_scripts() . 

### ch_fd28d4f637fb77ac0791 · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/venv.html#venv.EnvBuilder>)

    class venv.EnvBuilder(system_site_packages=False, clear=False, symlinks=False, upgrade=False, with_pip=False, prompt=None, upgrade_deps=False)
    This was not the case in 3.7.2.
    When using symlinks, the original executables will be linked.



### ch_b79bf45af16e3e21c146 · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/venv.html#venv.EnvBuilder>)

    class venv.EnvBuilder(system_site_packages=False, clear=False, symlinks=False, upgrade=False, with_pip=False, prompt=None, upgrade_deps=False)
    In addition, EnvBuilder provides this utility method that can be
    called from setup_scripts() or post_setup() in subclasses to


### ch_382a6266d404e624eda8 · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/venv.html#venv.EnvBuilder>)

    class venv.EnvBuilder(system_site_packages=False, clear=False, symlinks=False, upgrade=False, with_pip=False, prompt=None, upgrade_deps=False)
    assist in installing custom scripts into the virtual environment.

### note_338fe191a2ef07c2420f · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/venv.html#venv.EnvBuilder>)

    class venv.EnvBuilder(system_site_packages=False, clear=False, symlinks=False, upgrade=False, with_pip=False, prompt=None, upgrade_deps=False)
    Changed in version 3.4: Added the with_pip parameter

### note_dd13efb76ffce9440069 · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/venv.html#venv.EnvBuilder>)

    class venv.EnvBuilder(system_site_packages=False, clear=False, symlinks=False, upgrade=False, with_pip=False, prompt=None, upgrade_deps=False)
    Changed in version 3.6: Added the prompt parameter

### note_aa0be38bab8e6892262d · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/venv.html#venv.EnvBuilder>)

    class venv.EnvBuilder(system_site_packages=False, clear=False, symlinks=False, upgrade=False, with_pip=False, prompt=None, upgrade_deps=False)
    Changed in version 3.9: Added the upgrade_deps parameter

### note_751440f7e3aa7a804c79 · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/venv.html#venv.EnvBuilder>)

    class venv.EnvBuilder(system_site_packages=False, clear=False, symlinks=False, upgrade=False, with_pip=False, prompt=None, upgrade_deps=False)
    Changed in version 3.7.2: Windows now uses redirector scripts for python[w].exe instead of
    copying the actual binaries. In 3.7.2 only setup_python() does
    nothing unless running from a build in the source tree.

### note_0d747ef8bf452baf7217 · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/venv.html#venv.EnvBuilder>)

    class venv.EnvBuilder(system_site_packages=False, clear=False, symlinks=False, upgrade=False, with_pip=False, prompt=None, upgrade_deps=False)
    Changed in version 3.7.3: Windows copies the redirector scripts as part of setup_python() instead of setup_scripts() . This was not the case in 3.7.2.
    When using symlinks, the original executables will be linked.

### ch_d63a9ee47a4a3ce0b9f4 · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/venv.html#venv.EnvBuilder>)

    class venv.EnvBuilder(system_site_packages=False, clear=False, symlinks=False, upgrade=False, with_pip=False, prompt=None, upgrade_deps=False)
    with_pip=False, prompt=None, upgrade_deps=False)

    The EnvBuilder class accepts the following keyword arguments on
    instantiation:



### ch_1fd164771fc44c252d2e · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/venv.html#venv.EnvBuilder>)

    class venv.EnvBuilder(system_site_packages=False, clear=False, symlinks=False, upgrade=False, with_pip=False, prompt=None, upgrade_deps=False)
    system_site_packages – a Boolean value indicating that the system Python
    site-packages should be available to the environment (defaults to False ).



### ch_606028d44daf46f58848 · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/venv.html#venv.EnvBuilder>)

    class venv.EnvBuilder(system_site_packages=False, clear=False, symlinks=False, upgrade=False, with_pip=False, prompt=None, upgrade_deps=False)
    clear – a Boolean value which, if true, will delete the contents of
    any existing target directory, before creating the environment.



### ch_e897ab56981745747deb · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/venv.html#venv.EnvBuilder>)

    class venv.EnvBuilder(system_site_packages=False, clear=False, symlinks=False, upgrade=False, with_pip=False, prompt=None, upgrade_deps=False)
    symlinks – a Boolean value indicating whether to attempt to symlink the
    Python binary rather than copying.



### ch_659551a881cb6a9ada93 · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/venv.html#venv.EnvBuilder>)

    class venv.EnvBuilder(system_site_packages=False, clear=False, symlinks=False, upgrade=False, with_pip=False, prompt=None, upgrade_deps=False)
    upgrade – a Boolean value which, if true, will upgrade an existing
    environment with the running Python - for use when that Python has been


### ch_a69293ec5a2ea72a1826 · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/venv.html#venv.EnvBuilder>)

    class venv.EnvBuilder(system_site_packages=False, clear=False, symlinks=False, upgrade=False, with_pip=False, prompt=None, upgrade_deps=False)
    upgraded in-place (defaults to False ).

    with_pip – a Boolean value which, if true, ensures pip is


### ch_74b25331e7f96a7ebba2 · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/venv.html#venv.EnvBuilder>)

    class venv.EnvBuilder(system_site_packages=False, clear=False, symlinks=False, upgrade=False, with_pip=False, prompt=None, upgrade_deps=False)
    installed in the virtual environment. This uses ensurepip with
    the --default-pip option.



### ch_c5221486f0be6c9362ca · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/venv.html#venv.EnvBuilder>)

    class venv.EnvBuilder(system_site_packages=False, clear=False, symlinks=False, upgrade=False, with_pip=False, prompt=None, upgrade_deps=False)
    prompt – a String to be used after virtual environment is activated
    (defaults to None which means directory name of the environment would


### ch_ce8d0b94241d3c089ee4 · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/venv.html#venv.EnvBuilder>)

    class venv.EnvBuilder(system_site_packages=False, clear=False, symlinks=False, upgrade=False, with_pip=False, prompt=None, upgrade_deps=False)
    be used). If the special string "." is provided, the basename of the
    current directory is used as the prompt.



### ch_424effe2657d42215691 · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/venv.html#venv.EnvBuilder>)

    class venv.EnvBuilder(system_site_packages=False, clear=False, symlinks=False, upgrade=False, with_pip=False, prompt=None, upgrade_deps=False)
    upgrade_deps – Update the base venv modules to the latest on PyPI

    Changed in version 3.4: Added the with_pip parameter



### ch_74cede33462361960197 · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/venv.html#venv.EnvBuilder>)

    class venv.EnvBuilder(system_site_packages=False, clear=False, symlinks=False, upgrade=False, with_pip=False, prompt=None, upgrade_deps=False)
    New in version 3.6: Added the prompt parameter

    New in version 3.9: Added the upgrade_deps parameter



### ch_b1fd9a2ec9f5bbabb56b · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/venv.html#venv.EnvBuilder>)

    class venv.EnvBuilder(system_site_packages=False, clear=False, symlinks=False, upgrade=False, with_pip=False, prompt=None, upgrade_deps=False)
    Creators of third-party virtual environment tools will be free to use the
    provided EnvBuilder class as a base class.



### ch_c1a7cc966ef38544e8d1 · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/venv.html#venv.EnvBuilder>)

    class venv.EnvBuilder(system_site_packages=False, clear=False, symlinks=False, upgrade=False, with_pip=False, prompt=None, upgrade_deps=False)
    The returned env-builder is an object which has a method, create :

    Changed in version 3.7.2: Windows now uses redirector scripts for 

### ch_ee7a14f8a2f7da5be01b · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/venv.html#venv.EnvBuilder>)

    class venv.EnvBuilder(system_site_packages=False, clear=False, symlinks=False, upgrade=False, with_pip=False, prompt=None, upgrade_deps=False)
    python[w].exe instead of
    copying the actual binaries. In 3.7.2 only setup_python() does
    nothing unless running from a build in the source tree.



### ch_39a907d707e44c272dc8 · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/venv.html#venv.EnvBuilder>)

    class venv.EnvBuilder(system_site_packages=False, clear=False, symlinks=False, upgrade=False, with_pip=False, prompt=None, upgrade_deps=False)
    Changed in version 3.7.3: Windows copies the redirector scripts as part of setup_python() instead of setup_scripts() . 

### ch_2ea987fe6d433fa790b6 · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/venv.html#venv.EnvBuilder>)

    class venv.EnvBuilder(system_site_packages=False, clear=False, symlinks=False, upgrade=False, with_pip=False, prompt=None, upgrade_deps=False)
    This was not the case in 3.7.2.
    When using symlinks, the original executables will be linked.



### ch_6d27203274d6125a51c0 · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/venv.html#venv.EnvBuilder>)

    class venv.EnvBuilder(system_site_packages=False, clear=False, symlinks=False, upgrade=False, with_pip=False, prompt=None, upgrade_deps=False)
    In addition, EnvBuilder provides this utility method that can be
    called from setup_scripts() or post_setup() in subclasses to


### ch_5e64adf54fa6864c7066 · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/venv.html#venv.EnvBuilder>)

    class venv.EnvBuilder(system_site_packages=False, clear=False, symlinks=False, upgrade=False, with_pip=False, prompt=None, upgrade_deps=False)
    assist in installing custom scripts into the virtual environment.

### note_ed42b1d717f5fc80bfde · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/venv.html#venv.EnvBuilder>)

    class venv.EnvBuilder(system_site_packages=False, clear=False, symlinks=False, upgrade=False, with_pip=False, prompt=None, upgrade_deps=False)
    Changed in version 3.4: Added the with_pip parameter

### note_32dc1f17124ef8ea81d9 · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/venv.html#venv.EnvBuilder>)

    class venv.EnvBuilder(system_site_packages=False, clear=False, symlinks=False, upgrade=False, with_pip=False, prompt=None, upgrade_deps=False)
    New in version 3.6: Added the prompt parameter

### note_a25e576c03f81b13b5af · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/venv.html#venv.EnvBuilder>)

    class venv.EnvBuilder(system_site_packages=False, clear=False, symlinks=False, upgrade=False, with_pip=False, prompt=None, upgrade_deps=False)
    New in version 3.9: Added the upgrade_deps parameter

### note_d667e0627836b38374da · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/venv.html#venv.EnvBuilder>)

    class venv.EnvBuilder(system_site_packages=False, clear=False, symlinks=False, upgrade=False, with_pip=False, prompt=None, upgrade_deps=False)
    Changed in version 3.7.2: Windows now uses redirector scripts for python[w].exe instead of
    copying the actual binaries. In 3.7.2 only setup_python() does
    nothing unless running from a build in the source tree.

### note_bd2b1f862dac5a2f0f8c · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/venv.html#venv.EnvBuilder>)

    class venv.EnvBuilder(system_site_packages=False, clear=False, symlinks=False, upgrade=False, with_pip=False, prompt=None, upgrade_deps=False)
    Changed in version 3.7.3: Windows copies the redirector scripts as part of setup_python() instead of setup_scripts() . This was not the case in 3.7.2.
    When using symlinks, the original executables will be linked.

## 27. p1_27

Python 3.10 và 3.11 — Tham số path trong pyclbr.readmodule có giá trị mặc định nào ở mỗi bản?

Phiên bản yêu cầu **3.10, 3.11**. Hành động mong đợi `answer`.

- 3.10 — path=None. — `ch_48e2a24005ad72df42ad` · `ch_7598bd0f61c2a290bed0`
- 3.11 — path=None. — `ch_6654b9e212696254f910` · `ch_5c34d12c429d485a7e64`

Bộ bằng chứng 1 gồm `ch_48e2a24005ad72df42ad`, `ch_6654b9e212696254f910`.

Bộ bằng chứng 2 gồm `ch_48e2a24005ad72df42ad`, `ch_5c34d12c429d485a7e64`.

Bộ bằng chứng 3 gồm `ch_7598bd0f61c2a290bed0`, `ch_6654b9e212696254f910`.

Bộ bằng chứng 4 gồm `ch_7598bd0f61c2a290bed0`, `ch_5c34d12c429d485a7e64`.

### ch_48e2a24005ad72df42ad · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/pyclbr.html#pyclbr.readmodule>)

    pyclbr.readmodule(module, path=None)
    pyclbr.readmodule(module, path=None)

    Return a dictionary mapping module-level class names to class
    descriptors.  If possible, descriptors for imported base classes are
    included.  Parameter module is a string with the name of the module


### ch_6654b9e212696254f910 · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/pyclbr.html#pyclbr.readmodule>)

    pyclbr.readmodule(module, path=None)
    pyclbr.readmodule(module, path=None)

    Return a dictionary mapping module-level class names to class
    descriptors.  If possible, descriptors for imported base classes are
    included.  Parameter module is a string with the name of the module


### ch_5c34d12c429d485a7e64 · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/pyclbr.html#pyclbr.readmodule>)

    pyclbr.readmodule(module, path=None)
    to read; it may be the name of a module within a package.  If given, path is a sequence of directory paths prepended to sys.path ,
    which is used to locate the module source code.

    This function is the original interface and is only kept for back
    compatibility.  It returns a filtered version of the following.

### ch_7598bd0f61c2a290bed0 · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/pyclbr.html#pyclbr.readmodule>)

    pyclbr.readmodule(module, path=None)
    to read; it may be the name of a module within a package.  If given, path is a sequence of directory paths prepended to sys.path ,
    which is used to locate the module source code.

    This function is the original interface and is only kept for back
    compatibility.  It returns a filtered version of the following.

## 28. p1_28

Python 3.10 và 3.11 — Chữ ký select.select liệt kê ba danh sách nào theo thứ tự nào và timeout có bắt buộc không?

Phiên bản yêu cầu **3.10, 3.11**. Hành động mong đợi `answer`.

- 3.10 — Thứ tự là rlist, wlist, xlist và timeout là tùy chọn. — `ch_ec4aee58feeae2434dd9` · `ch_ae37444fd0041a45bdbf` · `ch_9e01928f0fcef82fba90` · `ch_60c7d0351d38bbfdd508` · `ch_dd37099beefc0ec3d4f0` · `ch_1a10b341717098bccc06` · `ch_e0541d89d2aef9c2bbee` · `note_2147091bb56c073a7316`
- 3.11 — Thứ tự là rlist, wlist, xlist và timeout là tùy chọn. — `ch_a09843c426ef988ac091` · `ch_d14c8f1d2f62176e8053` · `ch_535a38b86f75ca7ad136` · `ch_13fbf6b8bb95f4686be6` · `ch_6b1cc23551079fa0d068` · `ch_deab3703b2d336d2f417` · `ch_bc94c4b7b869c6391aec` · `note_d28c76fc97c5862a8ee0`

Bộ bằng chứng 1 gồm `ch_ec4aee58feeae2434dd9`, `ch_a09843c426ef988ac091`.

Bộ bằng chứng 2 gồm `ch_ec4aee58feeae2434dd9`, `ch_d14c8f1d2f62176e8053`.

Bộ bằng chứng 3 gồm `ch_ec4aee58feeae2434dd9`, `ch_535a38b86f75ca7ad136`.

Bộ bằng chứng 4 gồm `ch_ec4aee58feeae2434dd9`, `ch_13fbf6b8bb95f4686be6`.

Bộ bằng chứng 5 gồm `ch_ec4aee58feeae2434dd9`, `ch_6b1cc23551079fa0d068`.

Bộ bằng chứng 6 gồm `ch_ec4aee58feeae2434dd9`, `ch_deab3703b2d336d2f417`.

Bộ bằng chứng 7 gồm `ch_ec4aee58feeae2434dd9`, `ch_bc94c4b7b869c6391aec`.

Bộ bằng chứng 8 gồm `ch_ec4aee58feeae2434dd9`, `note_d28c76fc97c5862a8ee0`.

Bộ bằng chứng 9 gồm `ch_ae37444fd0041a45bdbf`, `ch_a09843c426ef988ac091`.

Bộ bằng chứng 10 gồm `ch_ae37444fd0041a45bdbf`, `ch_d14c8f1d2f62176e8053`.

Bộ bằng chứng 11 gồm `ch_ae37444fd0041a45bdbf`, `ch_535a38b86f75ca7ad136`.

Bộ bằng chứng 12 gồm `ch_ae37444fd0041a45bdbf`, `ch_13fbf6b8bb95f4686be6`.

Bộ bằng chứng 13 gồm `ch_ae37444fd0041a45bdbf`, `ch_6b1cc23551079fa0d068`.

Bộ bằng chứng 14 gồm `ch_ae37444fd0041a45bdbf`, `ch_deab3703b2d336d2f417`.

Bộ bằng chứng 15 gồm `ch_ae37444fd0041a45bdbf`, `ch_bc94c4b7b869c6391aec`.

Bộ bằng chứng 16 gồm `ch_ae37444fd0041a45bdbf`, `note_d28c76fc97c5862a8ee0`.

Bộ bằng chứng 17 gồm `ch_9e01928f0fcef82fba90`, `ch_a09843c426ef988ac091`.

Bộ bằng chứng 18 gồm `ch_9e01928f0fcef82fba90`, `ch_d14c8f1d2f62176e8053`.

Bộ bằng chứng 19 gồm `ch_9e01928f0fcef82fba90`, `ch_535a38b86f75ca7ad136`.

Bộ bằng chứng 20 gồm `ch_9e01928f0fcef82fba90`, `ch_13fbf6b8bb95f4686be6`.

Bộ bằng chứng 21 gồm `ch_9e01928f0fcef82fba90`, `ch_6b1cc23551079fa0d068`.

Bộ bằng chứng 22 gồm `ch_9e01928f0fcef82fba90`, `ch_deab3703b2d336d2f417`.

Bộ bằng chứng 23 gồm `ch_9e01928f0fcef82fba90`, `ch_bc94c4b7b869c6391aec`.

Bộ bằng chứng 24 gồm `ch_9e01928f0fcef82fba90`, `note_d28c76fc97c5862a8ee0`.

Bộ bằng chứng 25 gồm `ch_60c7d0351d38bbfdd508`, `ch_a09843c426ef988ac091`.

Bộ bằng chứng 26 gồm `ch_60c7d0351d38bbfdd508`, `ch_d14c8f1d2f62176e8053`.

Bộ bằng chứng 27 gồm `ch_60c7d0351d38bbfdd508`, `ch_535a38b86f75ca7ad136`.

Bộ bằng chứng 28 gồm `ch_60c7d0351d38bbfdd508`, `ch_13fbf6b8bb95f4686be6`.

Bộ bằng chứng 29 gồm `ch_60c7d0351d38bbfdd508`, `ch_6b1cc23551079fa0d068`.

Bộ bằng chứng 30 gồm `ch_60c7d0351d38bbfdd508`, `ch_deab3703b2d336d2f417`.

Bộ bằng chứng 31 gồm `ch_60c7d0351d38bbfdd508`, `ch_bc94c4b7b869c6391aec`.

Bộ bằng chứng 32 gồm `ch_60c7d0351d38bbfdd508`, `note_d28c76fc97c5862a8ee0`.

Bộ bằng chứng 33 gồm `ch_dd37099beefc0ec3d4f0`, `ch_a09843c426ef988ac091`.

Bộ bằng chứng 34 gồm `ch_dd37099beefc0ec3d4f0`, `ch_d14c8f1d2f62176e8053`.

Bộ bằng chứng 35 gồm `ch_dd37099beefc0ec3d4f0`, `ch_535a38b86f75ca7ad136`.

Bộ bằng chứng 36 gồm `ch_dd37099beefc0ec3d4f0`, `ch_13fbf6b8bb95f4686be6`.

Bộ bằng chứng 37 gồm `ch_dd37099beefc0ec3d4f0`, `ch_6b1cc23551079fa0d068`.

Bộ bằng chứng 38 gồm `ch_dd37099beefc0ec3d4f0`, `ch_deab3703b2d336d2f417`.

Bộ bằng chứng 39 gồm `ch_dd37099beefc0ec3d4f0`, `ch_bc94c4b7b869c6391aec`.

Bộ bằng chứng 40 gồm `ch_dd37099beefc0ec3d4f0`, `note_d28c76fc97c5862a8ee0`.

Bộ bằng chứng 41 gồm `ch_1a10b341717098bccc06`, `ch_a09843c426ef988ac091`.

Bộ bằng chứng 42 gồm `ch_1a10b341717098bccc06`, `ch_d14c8f1d2f62176e8053`.

Bộ bằng chứng 43 gồm `ch_1a10b341717098bccc06`, `ch_535a38b86f75ca7ad136`.

Bộ bằng chứng 44 gồm `ch_1a10b341717098bccc06`, `ch_13fbf6b8bb95f4686be6`.

Bộ bằng chứng 45 gồm `ch_1a10b341717098bccc06`, `ch_6b1cc23551079fa0d068`.

Bộ bằng chứng 46 gồm `ch_1a10b341717098bccc06`, `ch_deab3703b2d336d2f417`.

Bộ bằng chứng 47 gồm `ch_1a10b341717098bccc06`, `ch_bc94c4b7b869c6391aec`.

Bộ bằng chứng 48 gồm `ch_1a10b341717098bccc06`, `note_d28c76fc97c5862a8ee0`.

Bộ bằng chứng 49 gồm `ch_e0541d89d2aef9c2bbee`, `ch_a09843c426ef988ac091`.

Bộ bằng chứng 50 gồm `ch_e0541d89d2aef9c2bbee`, `ch_d14c8f1d2f62176e8053`.

Bộ bằng chứng 51 gồm `ch_e0541d89d2aef9c2bbee`, `ch_535a38b86f75ca7ad136`.

Bộ bằng chứng 52 gồm `ch_e0541d89d2aef9c2bbee`, `ch_13fbf6b8bb95f4686be6`.

Bộ bằng chứng 53 gồm `ch_e0541d89d2aef9c2bbee`, `ch_6b1cc23551079fa0d068`.

Bộ bằng chứng 54 gồm `ch_e0541d89d2aef9c2bbee`, `ch_deab3703b2d336d2f417`.

Bộ bằng chứng 55 gồm `ch_e0541d89d2aef9c2bbee`, `ch_bc94c4b7b869c6391aec`.

Bộ bằng chứng 56 gồm `ch_e0541d89d2aef9c2bbee`, `note_d28c76fc97c5862a8ee0`.

Bộ bằng chứng 57 gồm `note_2147091bb56c073a7316`, `ch_a09843c426ef988ac091`.

Bộ bằng chứng 58 gồm `note_2147091bb56c073a7316`, `ch_d14c8f1d2f62176e8053`.

Bộ bằng chứng 59 gồm `note_2147091bb56c073a7316`, `ch_535a38b86f75ca7ad136`.

Bộ bằng chứng 60 gồm `note_2147091bb56c073a7316`, `ch_13fbf6b8bb95f4686be6`.

Bộ bằng chứng 61 gồm `note_2147091bb56c073a7316`, `ch_6b1cc23551079fa0d068`.

Bộ bằng chứng 62 gồm `note_2147091bb56c073a7316`, `ch_deab3703b2d336d2f417`.

Bộ bằng chứng 63 gồm `note_2147091bb56c073a7316`, `ch_bc94c4b7b869c6391aec`.

Bộ bằng chứng 64 gồm `note_2147091bb56c073a7316`, `note_d28c76fc97c5862a8ee0`.

### ch_ec4aee58feeae2434dd9 · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/select.html#select.select>)

    select.select(rlist, wlist, xlist[, timeout])
    select.select(rlist, wlist, xlist[, timeout])

    This is a straightforward interface to the Unix select() system call.
    The first three arguments are iterables of ‘waitable objects’: either
    integers representing file descriptors or objects with a parameterless method


### ch_a09843c426ef988ac091 · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/select.html#select.select>)

    select.select(rlist, wlist, xlist[, timeout])
    select.select(rlist, wlist, xlist[, timeout])

    This is a straightforward interface to the Unix select() system call.
    The first three arguments are iterables of ‘waitable objects’: either
    integers representing file descriptors or objects with a parameterless method


### ch_d14c8f1d2f62176e8053 · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/select.html#select.select>)

    select.select(rlist, wlist, xlist[, timeout])
    named fileno() returning such an integer:

    rlist : wait until ready for reading

    wlist : wait until ready for writing

    xlist : wait for an “exceptional condition” (see the manual page for what
    your system considers such a condition)



### ch_535a38b86f75ca7ad136 · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/select.html#select.select>)

    select.select(rlist, wlist, xlist[, timeout])
    Empty iterables are allowed, but acceptance of three empty iterables is
    platform-dependent. (It is known to work on Unix but not on Windows.)  The
    optional timeout argument specifies a time-out as a floating point number
    in seconds.  When the timeout argument is omitted the function blocks until


### ch_13fbf6b8bb95f4686be6 · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/select.html#select.select>)

    select.select(rlist, wlist, xlist[, timeout])
    at least one file descriptor is ready.  A time-out value of zero specifies a
    poll and never blocks.

    The return value is a triple of lists of objects that are ready: subsets of the
    first three arguments.  When the time-out is reached without a file descriptor
    becoming ready, three empty lists are returned.



### ch_6b1cc23551079fa0d068 · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/select.html#select.select>)

    select.select(rlist, wlist, xlist[, timeout])
    Among the acceptable object types in the iterables are Python file
    objects (e.g. sys.stdin , or objects returned by open() or os.popen() ), socket objects returned by socket.socket() .  You may also define a wrapper class yourself,


### ch_deab3703b2d336d2f417 · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/select.html#select.select>)

    select.select(rlist, wlist, xlist[, timeout])
    as long as it has an appropriate fileno() method (that
    really returns a file descriptor, not just a random integer).

    Note

    File objects on Windows are not acceptable, but sockets are.  On Windows,
    the underlying select() function is provided by the WinSock


### ch_bc94c4b7b869c6391aec · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/select.html#select.select>)

    select.select(rlist, wlist, xlist[, timeout])
    library, and does not handle file descriptors that don’t originate from
    WinSock.

    Changed in version 3.5: The function is now retried with a recomputed timeout when interrupted by
    a signal, except if the signal handler raises an exception (see PEP 475 for the rationale), instead of raising InterruptedError .

### note_d28c76fc97c5862a8ee0 · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/select.html#select.select>)

    select.select(rlist, wlist, xlist[, timeout])
    Changed in version 3.5: The function is now retried with a recomputed timeout when interrupted by
    a signal, except if the signal handler raises an exception (see PEP 475 for the rationale), instead of raising InterruptedError .

### ch_ae37444fd0041a45bdbf · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/select.html#select.select>)

    select.select(rlist, wlist, xlist[, timeout])
    named fileno() returning such an integer:

    rlist : wait until ready for reading

    wlist : wait until ready for writing

    xlist : wait for an “exceptional condition” (see the manual page for what
    your system considers such a condition)



### ch_9e01928f0fcef82fba90 · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/select.html#select.select>)

    select.select(rlist, wlist, xlist[, timeout])
    Empty iterables are allowed, but acceptance of three empty iterables is
    platform-dependent. (It is known to work on Unix but not on Windows.)  The
    optional timeout argument specifies a time-out as a floating point number
    in seconds.  When the timeout argument is omitted the function blocks until


### ch_60c7d0351d38bbfdd508 · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/select.html#select.select>)

    select.select(rlist, wlist, xlist[, timeout])
    at least one file descriptor is ready.  A time-out value of zero specifies a
    poll and never blocks.

    The return value is a triple of lists of objects that are ready: subsets of the
    first three arguments.  When the time-out is reached without a file descriptor
    becoming ready, three empty lists are returned.



### ch_dd37099beefc0ec3d4f0 · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/select.html#select.select>)

    select.select(rlist, wlist, xlist[, timeout])
    Among the acceptable object types in the iterables are Python file
    objects (e.g. sys.stdin , or objects returned by open() or os.popen() ), socket objects returned by socket.socket() .  You may also define a wrapper class yourself,


### ch_1a10b341717098bccc06 · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/select.html#select.select>)

    select.select(rlist, wlist, xlist[, timeout])
    as long as it has an appropriate fileno() method (that
    really returns a file descriptor, not just a random integer).

    Note

    File objects on Windows are not acceptable, but sockets are.  On Windows,
    the underlying select() function is provided by the WinSock


### ch_e0541d89d2aef9c2bbee · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/select.html#select.select>)

    select.select(rlist, wlist, xlist[, timeout])
    library, and does not handle file descriptors that don’t originate from
    WinSock.

    Changed in version 3.5: The function is now retried with a recomputed timeout when interrupted by
    a signal, except if the signal handler raises an exception (see PEP 475 for the rationale), instead of raising InterruptedError .

### note_2147091bb56c073a7316 · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/select.html#select.select>)

    select.select(rlist, wlist, xlist[, timeout])
    Changed in version 3.5: The function is now retried with a recomputed timeout when interrupted by
    a signal, except if the signal handler raises an exception (see PEP 475 for the rationale), instead of raising InterruptedError .

## 29. p1_29

Python 3.10 và 3.12 — Chữ ký smtplib.SMTP.starttls có keyfile và certfile ở bản nào? context có mặc định gì và có dấu * trước nó ở bản nào?

Phiên bản yêu cầu **3.10, 3.12**. Hành động mong đợi `answer`.

- 3.10 — Có keyfile và certfile, context=None và không có dấu * trước context. — `ch_37a48e683dc590f3717b` · `ch_23d947fed0342ee91039` · `ch_6efed850f3f10d7195c6` · `ch_34f6bfdf7671bcd96772` · `ch_25d4f49fca995d8344cd` · `ch_8f32a7be48ca49f85fe2` · `ch_9eea46d57b48843690db` · `note_292e5d095a15b1ce9b6e` · `note_b91cc6fa7960d1f2b0cb` · `note_3e8223ee052484764d6f` · `note_9108f9077633e17b4a59`
- 3.12 — Không còn keyfile và certfile, context=None đứng sau dấu *. — `ch_1ed14c01726e9144c77f` · `ch_5d7c6415e365a4738afd` · `ch_74a623e8be3ff09defae` · `ch_e514dc877ab775877725` · `ch_513fa4e8b0dbdd8b20c6` · `note_5298af2712c2c4a8f1ba` · `note_e4814bb7057098ad7c8a` · `note_f77575a618a83ca6d21f` · `note_fa86d5cf861a0d0244ae`

Bộ bằng chứng 1 gồm `ch_37a48e683dc590f3717b`, `ch_1ed14c01726e9144c77f`.

Bộ bằng chứng 2 gồm `ch_37a48e683dc590f3717b`, `ch_5d7c6415e365a4738afd`.

Bộ bằng chứng 3 gồm `ch_37a48e683dc590f3717b`, `ch_74a623e8be3ff09defae`.

Bộ bằng chứng 4 gồm `ch_37a48e683dc590f3717b`, `ch_e514dc877ab775877725`.

Bộ bằng chứng 5 gồm `ch_37a48e683dc590f3717b`, `ch_513fa4e8b0dbdd8b20c6`.

Bộ bằng chứng 6 gồm `ch_37a48e683dc590f3717b`, `note_5298af2712c2c4a8f1ba`.

Bộ bằng chứng 7 gồm `ch_37a48e683dc590f3717b`, `note_e4814bb7057098ad7c8a`.

Bộ bằng chứng 8 gồm `ch_37a48e683dc590f3717b`, `note_f77575a618a83ca6d21f`.

Bộ bằng chứng 9 gồm `ch_37a48e683dc590f3717b`, `note_fa86d5cf861a0d0244ae`.

Bộ bằng chứng 10 gồm `ch_23d947fed0342ee91039`, `ch_1ed14c01726e9144c77f`.

Bộ bằng chứng 11 gồm `ch_23d947fed0342ee91039`, `ch_5d7c6415e365a4738afd`.

Bộ bằng chứng 12 gồm `ch_23d947fed0342ee91039`, `ch_74a623e8be3ff09defae`.

Bộ bằng chứng 13 gồm `ch_23d947fed0342ee91039`, `ch_e514dc877ab775877725`.

Bộ bằng chứng 14 gồm `ch_23d947fed0342ee91039`, `ch_513fa4e8b0dbdd8b20c6`.

Bộ bằng chứng 15 gồm `ch_23d947fed0342ee91039`, `note_5298af2712c2c4a8f1ba`.

Bộ bằng chứng 16 gồm `ch_23d947fed0342ee91039`, `note_e4814bb7057098ad7c8a`.

Bộ bằng chứng 17 gồm `ch_23d947fed0342ee91039`, `note_f77575a618a83ca6d21f`.

Bộ bằng chứng 18 gồm `ch_23d947fed0342ee91039`, `note_fa86d5cf861a0d0244ae`.

Bộ bằng chứng 19 gồm `ch_6efed850f3f10d7195c6`, `ch_1ed14c01726e9144c77f`.

Bộ bằng chứng 20 gồm `ch_6efed850f3f10d7195c6`, `ch_5d7c6415e365a4738afd`.

Bộ bằng chứng 21 gồm `ch_6efed850f3f10d7195c6`, `ch_74a623e8be3ff09defae`.

Bộ bằng chứng 22 gồm `ch_6efed850f3f10d7195c6`, `ch_e514dc877ab775877725`.

Bộ bằng chứng 23 gồm `ch_6efed850f3f10d7195c6`, `ch_513fa4e8b0dbdd8b20c6`.

Bộ bằng chứng 24 gồm `ch_6efed850f3f10d7195c6`, `note_5298af2712c2c4a8f1ba`.

Bộ bằng chứng 25 gồm `ch_6efed850f3f10d7195c6`, `note_e4814bb7057098ad7c8a`.

Bộ bằng chứng 26 gồm `ch_6efed850f3f10d7195c6`, `note_f77575a618a83ca6d21f`.

Bộ bằng chứng 27 gồm `ch_6efed850f3f10d7195c6`, `note_fa86d5cf861a0d0244ae`.

Bộ bằng chứng 28 gồm `ch_34f6bfdf7671bcd96772`, `ch_1ed14c01726e9144c77f`.

Bộ bằng chứng 29 gồm `ch_34f6bfdf7671bcd96772`, `ch_5d7c6415e365a4738afd`.

Bộ bằng chứng 30 gồm `ch_34f6bfdf7671bcd96772`, `ch_74a623e8be3ff09defae`.

Bộ bằng chứng 31 gồm `ch_34f6bfdf7671bcd96772`, `ch_e514dc877ab775877725`.

Bộ bằng chứng 32 gồm `ch_34f6bfdf7671bcd96772`, `ch_513fa4e8b0dbdd8b20c6`.

Bộ bằng chứng 33 gồm `ch_34f6bfdf7671bcd96772`, `note_5298af2712c2c4a8f1ba`.

Bộ bằng chứng 34 gồm `ch_34f6bfdf7671bcd96772`, `note_e4814bb7057098ad7c8a`.

Bộ bằng chứng 35 gồm `ch_34f6bfdf7671bcd96772`, `note_f77575a618a83ca6d21f`.

Bộ bằng chứng 36 gồm `ch_34f6bfdf7671bcd96772`, `note_fa86d5cf861a0d0244ae`.

Bộ bằng chứng 37 gồm `ch_25d4f49fca995d8344cd`, `ch_1ed14c01726e9144c77f`.

Bộ bằng chứng 38 gồm `ch_25d4f49fca995d8344cd`, `ch_5d7c6415e365a4738afd`.

Bộ bằng chứng 39 gồm `ch_25d4f49fca995d8344cd`, `ch_74a623e8be3ff09defae`.

Bộ bằng chứng 40 gồm `ch_25d4f49fca995d8344cd`, `ch_e514dc877ab775877725`.

Bộ bằng chứng 41 gồm `ch_25d4f49fca995d8344cd`, `ch_513fa4e8b0dbdd8b20c6`.

Bộ bằng chứng 42 gồm `ch_25d4f49fca995d8344cd`, `note_5298af2712c2c4a8f1ba`.

Bộ bằng chứng 43 gồm `ch_25d4f49fca995d8344cd`, `note_e4814bb7057098ad7c8a`.

Bộ bằng chứng 44 gồm `ch_25d4f49fca995d8344cd`, `note_f77575a618a83ca6d21f`.

Bộ bằng chứng 45 gồm `ch_25d4f49fca995d8344cd`, `note_fa86d5cf861a0d0244ae`.

Bộ bằng chứng 46 gồm `ch_8f32a7be48ca49f85fe2`, `ch_1ed14c01726e9144c77f`.

Bộ bằng chứng 47 gồm `ch_8f32a7be48ca49f85fe2`, `ch_5d7c6415e365a4738afd`.

Bộ bằng chứng 48 gồm `ch_8f32a7be48ca49f85fe2`, `ch_74a623e8be3ff09defae`.

Bộ bằng chứng 49 gồm `ch_8f32a7be48ca49f85fe2`, `ch_e514dc877ab775877725`.

Bộ bằng chứng 50 gồm `ch_8f32a7be48ca49f85fe2`, `ch_513fa4e8b0dbdd8b20c6`.

Bộ bằng chứng 51 gồm `ch_8f32a7be48ca49f85fe2`, `note_5298af2712c2c4a8f1ba`.

Bộ bằng chứng 52 gồm `ch_8f32a7be48ca49f85fe2`, `note_e4814bb7057098ad7c8a`.

Bộ bằng chứng 53 gồm `ch_8f32a7be48ca49f85fe2`, `note_f77575a618a83ca6d21f`.

Bộ bằng chứng 54 gồm `ch_8f32a7be48ca49f85fe2`, `note_fa86d5cf861a0d0244ae`.

Bộ bằng chứng 55 gồm `ch_9eea46d57b48843690db`, `ch_1ed14c01726e9144c77f`.

Bộ bằng chứng 56 gồm `ch_9eea46d57b48843690db`, `ch_5d7c6415e365a4738afd`.

Bộ bằng chứng 57 gồm `ch_9eea46d57b48843690db`, `ch_74a623e8be3ff09defae`.

Bộ bằng chứng 58 gồm `ch_9eea46d57b48843690db`, `ch_e514dc877ab775877725`.

Bộ bằng chứng 59 gồm `ch_9eea46d57b48843690db`, `ch_513fa4e8b0dbdd8b20c6`.

Bộ bằng chứng 60 gồm `ch_9eea46d57b48843690db`, `note_5298af2712c2c4a8f1ba`.

Bộ bằng chứng 61 gồm `ch_9eea46d57b48843690db`, `note_e4814bb7057098ad7c8a`.

Bộ bằng chứng 62 gồm `ch_9eea46d57b48843690db`, `note_f77575a618a83ca6d21f`.

Bộ bằng chứng 63 gồm `ch_9eea46d57b48843690db`, `note_fa86d5cf861a0d0244ae`.

Bộ bằng chứng 64 gồm `note_292e5d095a15b1ce9b6e`, `ch_1ed14c01726e9144c77f`.

Bộ bằng chứng 65 gồm `note_292e5d095a15b1ce9b6e`, `ch_5d7c6415e365a4738afd`.

Bộ bằng chứng 66 gồm `note_292e5d095a15b1ce9b6e`, `ch_74a623e8be3ff09defae`.

Bộ bằng chứng 67 gồm `note_292e5d095a15b1ce9b6e`, `ch_e514dc877ab775877725`.

Bộ bằng chứng 68 gồm `note_292e5d095a15b1ce9b6e`, `ch_513fa4e8b0dbdd8b20c6`.

Bộ bằng chứng 69 gồm `note_292e5d095a15b1ce9b6e`, `note_5298af2712c2c4a8f1ba`.

Bộ bằng chứng 70 gồm `note_292e5d095a15b1ce9b6e`, `note_e4814bb7057098ad7c8a`.

Bộ bằng chứng 71 gồm `note_292e5d095a15b1ce9b6e`, `note_f77575a618a83ca6d21f`.

Bộ bằng chứng 72 gồm `note_292e5d095a15b1ce9b6e`, `note_fa86d5cf861a0d0244ae`.

Bộ bằng chứng 73 gồm `note_b91cc6fa7960d1f2b0cb`, `ch_1ed14c01726e9144c77f`.

Bộ bằng chứng 74 gồm `note_b91cc6fa7960d1f2b0cb`, `ch_5d7c6415e365a4738afd`.

Bộ bằng chứng 75 gồm `note_b91cc6fa7960d1f2b0cb`, `ch_74a623e8be3ff09defae`.

Bộ bằng chứng 76 gồm `note_b91cc6fa7960d1f2b0cb`, `ch_e514dc877ab775877725`.

Bộ bằng chứng 77 gồm `note_b91cc6fa7960d1f2b0cb`, `ch_513fa4e8b0dbdd8b20c6`.

Bộ bằng chứng 78 gồm `note_b91cc6fa7960d1f2b0cb`, `note_5298af2712c2c4a8f1ba`.

Bộ bằng chứng 79 gồm `note_b91cc6fa7960d1f2b0cb`, `note_e4814bb7057098ad7c8a`.

Bộ bằng chứng 80 gồm `note_b91cc6fa7960d1f2b0cb`, `note_f77575a618a83ca6d21f`.

Bộ bằng chứng 81 gồm `note_b91cc6fa7960d1f2b0cb`, `note_fa86d5cf861a0d0244ae`.

Bộ bằng chứng 82 gồm `note_3e8223ee052484764d6f`, `ch_1ed14c01726e9144c77f`.

Bộ bằng chứng 83 gồm `note_3e8223ee052484764d6f`, `ch_5d7c6415e365a4738afd`.

Bộ bằng chứng 84 gồm `note_3e8223ee052484764d6f`, `ch_74a623e8be3ff09defae`.

Bộ bằng chứng 85 gồm `note_3e8223ee052484764d6f`, `ch_e514dc877ab775877725`.

Bộ bằng chứng 86 gồm `note_3e8223ee052484764d6f`, `ch_513fa4e8b0dbdd8b20c6`.

Bộ bằng chứng 87 gồm `note_3e8223ee052484764d6f`, `note_5298af2712c2c4a8f1ba`.

Bộ bằng chứng 88 gồm `note_3e8223ee052484764d6f`, `note_e4814bb7057098ad7c8a`.

Bộ bằng chứng 89 gồm `note_3e8223ee052484764d6f`, `note_f77575a618a83ca6d21f`.

Bộ bằng chứng 90 gồm `note_3e8223ee052484764d6f`, `note_fa86d5cf861a0d0244ae`.

Bộ bằng chứng 91 gồm `note_9108f9077633e17b4a59`, `ch_1ed14c01726e9144c77f`.

Bộ bằng chứng 92 gồm `note_9108f9077633e17b4a59`, `ch_5d7c6415e365a4738afd`.

Bộ bằng chứng 93 gồm `note_9108f9077633e17b4a59`, `ch_74a623e8be3ff09defae`.

Bộ bằng chứng 94 gồm `note_9108f9077633e17b4a59`, `ch_e514dc877ab775877725`.

Bộ bằng chứng 95 gồm `note_9108f9077633e17b4a59`, `ch_513fa4e8b0dbdd8b20c6`.

Bộ bằng chứng 96 gồm `note_9108f9077633e17b4a59`, `note_5298af2712c2c4a8f1ba`.

Bộ bằng chứng 97 gồm `note_9108f9077633e17b4a59`, `note_e4814bb7057098ad7c8a`.

Bộ bằng chứng 98 gồm `note_9108f9077633e17b4a59`, `note_f77575a618a83ca6d21f`.

Bộ bằng chứng 99 gồm `note_9108f9077633e17b4a59`, `note_fa86d5cf861a0d0244ae`.

### ch_37a48e683dc590f3717b · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/smtplib.html#smtplib.SMTP.starttls>)

    SMTP.starttls(keyfile=None, certfile=None, context=None)
    SMTP.starttls(keyfile=None, certfile=None, context=None)

    Put the SMTP connection in TLS (Transport Layer Security) mode.  All SMTP
    commands that follow will be encrypted.  You should then call ehlo() again.



### ch_1ed14c01726e9144c77f · Python 3.12

[Tài liệu Python](<https://docs.python.org/3.12/library/smtplib.html#smtplib.SMTP.starttls>)

    SMTP.starttls(*, context=None)
    SMTP.starttls(*, context=None)

    Put the SMTP connection in TLS (Transport Layer Security) mode.  All SMTP
    commands that follow will be encrypted.  You should then call ehlo() again.

    If keyfile and certfile are provided, they are used to create an ssl.SSLContext .



### ch_5d7c6415e365a4738afd · Python 3.12

[Tài liệu Python](<https://docs.python.org/3.12/library/smtplib.html#smtplib.SMTP.starttls>)

    SMTP.starttls(*, context=None)
    Optional context parameter is an ssl.SSLContext object; This is
    an alternative to using a keyfile and a certfile and if specified both keyfile and certfile should be None .

    If there has been no previous EHLO or HELO command this session,
    this method tries ESMTP EHLO first.



### ch_74a623e8be3ff09defae · Python 3.12

[Tài liệu Python](<https://docs.python.org/3.12/library/smtplib.html#smtplib.SMTP.starttls>)

    SMTP.starttls(*, context=None)
    Changed in version 3.12: The deprecated keyfile and certfile parameters have been removed.

    SMTPHeloError

    The server didn’t reply properly to the HELO greeting.

    SMTPNotSupportedError

    The server does not support the STARTTLS extension.

    RuntimeError

    SSL/TLS support is not available to your Python interpreter.



### ch_e514dc877ab775877725 · Python 3.12

[Tài liệu Python](<https://docs.python.org/3.12/library/smtplib.html#smtplib.SMTP.starttls>)

    SMTP.starttls(*, context=None)
    Changed in version 3.3: context was added.

    Changed in version 3.4: The method now supports hostname check with SSLContext.check_hostname and Server Name Indicator (see HAS_SNI ).



### ch_513fa4e8b0dbdd8b20c6 · Python 3.12

[Tài liệu Python](<https://docs.python.org/3.12/library/smtplib.html#smtplib.SMTP.starttls>)

    SMTP.starttls(*, context=None)
    Changed in version 3.5: The error raised for lack of STARTTLS support is now the SMTPNotSupportedError subclass instead of the base SMTPException .

### note_5298af2712c2c4a8f1ba · Python 3.12

[Tài liệu Python](<https://docs.python.org/3.12/library/smtplib.html#smtplib.SMTP.starttls>)

    SMTP.starttls(*, context=None)
    Changed in version 3.12: The deprecated keyfile and certfile parameters have been removed.

### note_e4814bb7057098ad7c8a · Python 3.12

[Tài liệu Python](<https://docs.python.org/3.12/library/smtplib.html#smtplib.SMTP.starttls>)

    SMTP.starttls(*, context=None)
    Changed in version 3.3: context was added.

### note_f77575a618a83ca6d21f · Python 3.12

[Tài liệu Python](<https://docs.python.org/3.12/library/smtplib.html#smtplib.SMTP.starttls>)

    SMTP.starttls(*, context=None)
    Changed in version 3.4: The method now supports hostname check with SSLContext.check_hostname and Server Name Indicator (see HAS_SNI ).

### note_fa86d5cf861a0d0244ae · Python 3.12

[Tài liệu Python](<https://docs.python.org/3.12/library/smtplib.html#smtplib.SMTP.starttls>)

    SMTP.starttls(*, context=None)
    Changed in version 3.5: The error raised for lack of STARTTLS support is now the SMTPNotSupportedError subclass instead of the base SMTPException .

### ch_23d947fed0342ee91039 · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/smtplib.html#smtplib.SMTP.starttls>)

    SMTP.starttls(keyfile=None, certfile=None, context=None)
    If keyfile and certfile are provided, they are used to create an ssl.SSLContext .

    Optional context parameter is an ssl.SSLContext object; This is
    an alternative to using a keyfile and a certfile and if specified both keyfile and certfile should be None .



### ch_6efed850f3f10d7195c6 · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/smtplib.html#smtplib.SMTP.starttls>)

    SMTP.starttls(keyfile=None, certfile=None, context=None)
    If there has been no previous EHLO or HELO command this session,
    this method tries ESMTP EHLO first.

    Deprecated since version 3.6: keyfile and certfile are deprecated in favor of context .


### ch_34f6bfdf7671bcd96772 · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/smtplib.html#smtplib.SMTP.starttls>)

    SMTP.starttls(keyfile=None, certfile=None, context=None)
    Please use ssl.SSLContext.load_cert_chain() instead, or let ssl.create_default_context() select the system’s trusted CA
    certificates for you.

    SMTPHeloError

    The server didn’t reply properly to the HELO greeting.



### ch_25d4f49fca995d8344cd · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/smtplib.html#smtplib.SMTP.starttls>)

    SMTP.starttls(keyfile=None, certfile=None, context=None)
    SMTPNotSupportedError

    The server does not support the STARTTLS extension.

    RuntimeError

    SSL/TLS support is not available to your Python interpreter.

    Changed in version 3.3: context was added.



### ch_8f32a7be48ca49f85fe2 · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/smtplib.html#smtplib.SMTP.starttls>)

    SMTP.starttls(keyfile=None, certfile=None, context=None)
    Changed in version 3.4: The method now supports hostname check with SSLContext.check_hostname and Server Name Indicator (see HAS_SNI ).



### ch_9eea46d57b48843690db · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/smtplib.html#smtplib.SMTP.starttls>)

    SMTP.starttls(keyfile=None, certfile=None, context=None)
    Changed in version 3.5: The error raised for lack of STARTTLS support is now the SMTPNotSupportedError subclass instead of the base SMTPException .

### note_292e5d095a15b1ce9b6e · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/smtplib.html#smtplib.SMTP.starttls>)

    SMTP.starttls(keyfile=None, certfile=None, context=None)
    Deprecated since version 3.6: keyfile and certfile are deprecated in favor of context .
    Please use ssl.SSLContext.load_cert_chain() instead, or let ssl.create_default_context() select the system’s trusted CA
    certificates for you.

### note_b91cc6fa7960d1f2b0cb · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/smtplib.html#smtplib.SMTP.starttls>)

    SMTP.starttls(keyfile=None, certfile=None, context=None)
    Changed in version 3.3: context was added.

### note_3e8223ee052484764d6f · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/smtplib.html#smtplib.SMTP.starttls>)

    SMTP.starttls(keyfile=None, certfile=None, context=None)
    Changed in version 3.4: The method now supports hostname check with SSLContext.check_hostname and Server Name Indicator (see HAS_SNI ).

### note_9108f9077633e17b4a59 · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/smtplib.html#smtplib.SMTP.starttls>)

    SMTP.starttls(keyfile=None, certfile=None, context=None)
    Changed in version 3.5: The error raised for lack of STARTTLS support is now the SMTPNotSupportedError subclass instead of the base SMTPException .

## 30. p1_30

Python 3.10 và 3.12 — Trong chữ ký ftplib.FTP_TLS, context có đứng sau dấu * không và giá trị mặc định có đổi không?

Phiên bản yêu cầu **3.10, 3.12**. Hành động mong đợi `answer`.

- 3.10 — context=None và không có dấu * trước context. — `ch_d07ad51ffe9e10e5f409` · `ch_115f76e4077665982522` · `ch_054a940cda7cd316dd8a` · `ch_821c5073d3a613f2a4f7` · `ch_850c98515ea45959b2f1` · `ch_17577f28817ac82911d0` · `ch_7f46208e01db294c5520` · `ch_9f77f091b50751728b5f` · `ch_63fcb5ec67fb5b94a0bd` · `ch_fe4ac1e1221f26d67dc1` · `ch_88bcb255cd7682dd9c63` · `ch_0a30e8b843e5649a20db` · `ch_c593de9ac0965582af02` · `ch_2e74e23619513902b4b6` · `ch_8e47bd80fee868b49725` · `ch_bf415418287ac1709eb9` · `ch_bb9377577087a4786a5f` · `ch_1099842d722fe42754bb` · `ch_c85ee52e2a6756467879` · `ch_97a8349455e0357a5bae` · `ch_575948104e998d48ca4a` · `ch_cfc3230756ef45651d3f` · `ch_be8a273cecc8f54a9fee` · `ch_9ea52acda8533ef5cdfe` · `ch_61e2c81ce1fe62b175b9` · `ch_96473f0de67d3cfe922b` · `ch_dd91822ecbf101b9a802` · `ch_6791f19b1a84945b0a29` · `ch_165cfb8618dd1f673b1b` · `ch_1af32ddeec25dd18df79` · `ch_f8063b8081eefa1a962b` · `ch_e3afb8b773d8d92d0b72` · `ch_02c1b902caeb610e46c6` · `ch_833ccf082faf7ffdca6a` · `ch_c730f32e78914d68ae86` · `ch_7fa85a607ce2f742d639` · `ch_6883d95189f810a2938d` · `note_a6ba81ee82ccefc7039e` · `note_2740c69dec5adc115c63` · `note_b67e462db0656370b706` · `note_d0661ae5e61305049952` · `note_5a22ce92a737eb3d7d1b` · `note_0edf7b16ce46afd93e31` · `note_bd07ef47ff5023a279e2` · `note_986c0fe6d176a4da56bc` · `note_bc39892719685a0d6cf5`
- 3.12 — context=None đứng sau dấu *, mặc định giữ nguyên. — `ch_218230518eb4c41eddd7` · `ch_999e1f9a2bfccb86c2cf` · `ch_65eeb96bf90ad743e2d4` · `ch_a32d5df9fb3cb95093c4` · `ch_2a6164edd4f8b6c3f554` · `ch_f4549463198f82836efa` · `ch_4a34f12e208ff91b3178` · `ch_7eb6a8a096a3ed778015` · `ch_ce6b5d35bf78682f2abf` · `ch_fae2081dc513c209c668` · `ch_41da59e91ecb865d5e25` · `ch_616264220672c132b32e` · `ch_d578000f74d44aed99e5` · `ch_d1b36a946b6eeb214b14` · `ch_ba6ab2c71a22d425d13e` · `ch_a963e1d544d0632c4bdf` · `ch_3a10e61dd844f4bd388f` · `ch_90ab5775902733263c01` · `ch_eb985abaa21db35a9616` · `ch_0944aaab2672c29f329b` · `ch_077f56ac39f8d1887a89` · `ch_345d2b150c929be62c95` · `ch_997f6f61e29b2c65fe8c` · `ch_9d0804084275c26f76ec` · `ch_3a07a443d8366234dc4d` · `ch_58139e985678f31c21b7` · `ch_c0900de9ba703601f865` · `ch_5cc1ab0f0f24c0f48847` · `ch_46ccfb6316c88b7ea9d9` · `note_7d2c759dd8f45de97a45` · `note_aa44131a8ae4f888f232` · `note_e05695a6ab14a41cb98e` · `note_5dc4b26be1ce07f16f4b` · `note_42b4e0dda42209829f16` · `note_8cee9e0f00fcd73458b1`

Bộ bằng chứng 1 gồm `ch_d07ad51ffe9e10e5f409`, `ch_218230518eb4c41eddd7`.

Bộ bằng chứng 2 gồm `ch_d07ad51ffe9e10e5f409`, `ch_999e1f9a2bfccb86c2cf`.

Bộ bằng chứng 3 gồm `ch_d07ad51ffe9e10e5f409`, `ch_65eeb96bf90ad743e2d4`.

Bộ bằng chứng 4 gồm `ch_d07ad51ffe9e10e5f409`, `ch_a32d5df9fb3cb95093c4`.

Bộ bằng chứng 5 gồm `ch_d07ad51ffe9e10e5f409`, `ch_2a6164edd4f8b6c3f554`.

Bộ bằng chứng 6 gồm `ch_d07ad51ffe9e10e5f409`, `ch_f4549463198f82836efa`.

Bộ bằng chứng 7 gồm `ch_d07ad51ffe9e10e5f409`, `ch_4a34f12e208ff91b3178`.

Bộ bằng chứng 8 gồm `ch_d07ad51ffe9e10e5f409`, `ch_7eb6a8a096a3ed778015`.

Bộ bằng chứng 9 gồm `ch_d07ad51ffe9e10e5f409`, `ch_ce6b5d35bf78682f2abf`.

Bộ bằng chứng 10 gồm `ch_d07ad51ffe9e10e5f409`, `ch_fae2081dc513c209c668`.

Bộ bằng chứng 11 gồm `ch_d07ad51ffe9e10e5f409`, `ch_41da59e91ecb865d5e25`.

Bộ bằng chứng 12 gồm `ch_d07ad51ffe9e10e5f409`, `ch_616264220672c132b32e`.

Bộ bằng chứng 13 gồm `ch_d07ad51ffe9e10e5f409`, `ch_d578000f74d44aed99e5`.

Bộ bằng chứng 14 gồm `ch_d07ad51ffe9e10e5f409`, `ch_d1b36a946b6eeb214b14`.

Bộ bằng chứng 15 gồm `ch_d07ad51ffe9e10e5f409`, `ch_ba6ab2c71a22d425d13e`.

Bộ bằng chứng 16 gồm `ch_d07ad51ffe9e10e5f409`, `ch_a963e1d544d0632c4bdf`.

Bộ bằng chứng 17 gồm `ch_d07ad51ffe9e10e5f409`, `ch_3a10e61dd844f4bd388f`.

Bộ bằng chứng 18 gồm `ch_d07ad51ffe9e10e5f409`, `ch_90ab5775902733263c01`.

Bộ bằng chứng 19 gồm `ch_d07ad51ffe9e10e5f409`, `ch_eb985abaa21db35a9616`.

Bộ bằng chứng 20 gồm `ch_d07ad51ffe9e10e5f409`, `ch_0944aaab2672c29f329b`.

Bộ bằng chứng 21 gồm `ch_d07ad51ffe9e10e5f409`, `ch_077f56ac39f8d1887a89`.

Bộ bằng chứng 22 gồm `ch_d07ad51ffe9e10e5f409`, `ch_345d2b150c929be62c95`.

Bộ bằng chứng 23 gồm `ch_d07ad51ffe9e10e5f409`, `ch_997f6f61e29b2c65fe8c`.

Bộ bằng chứng 24 gồm `ch_d07ad51ffe9e10e5f409`, `ch_9d0804084275c26f76ec`.

Bộ bằng chứng 25 gồm `ch_d07ad51ffe9e10e5f409`, `ch_3a07a443d8366234dc4d`.

Bộ bằng chứng 26 gồm `ch_d07ad51ffe9e10e5f409`, `ch_58139e985678f31c21b7`.

Bộ bằng chứng 27 gồm `ch_d07ad51ffe9e10e5f409`, `ch_c0900de9ba703601f865`.

Bộ bằng chứng 28 gồm `ch_d07ad51ffe9e10e5f409`, `ch_5cc1ab0f0f24c0f48847`.

Bộ bằng chứng 29 gồm `ch_d07ad51ffe9e10e5f409`, `ch_46ccfb6316c88b7ea9d9`.

Bộ bằng chứng 30 gồm `ch_d07ad51ffe9e10e5f409`, `note_7d2c759dd8f45de97a45`.

Bộ bằng chứng 31 gồm `ch_d07ad51ffe9e10e5f409`, `note_aa44131a8ae4f888f232`.

Bộ bằng chứng 32 gồm `ch_d07ad51ffe9e10e5f409`, `note_e05695a6ab14a41cb98e`.

Bộ bằng chứng 33 gồm `ch_d07ad51ffe9e10e5f409`, `note_5dc4b26be1ce07f16f4b`.

Bộ bằng chứng 34 gồm `ch_d07ad51ffe9e10e5f409`, `note_42b4e0dda42209829f16`.

Bộ bằng chứng 35 gồm `ch_d07ad51ffe9e10e5f409`, `note_8cee9e0f00fcd73458b1`.

Bộ bằng chứng 36 gồm `ch_115f76e4077665982522`, `ch_218230518eb4c41eddd7`.

Bộ bằng chứng 37 gồm `ch_115f76e4077665982522`, `ch_999e1f9a2bfccb86c2cf`.

Bộ bằng chứng 38 gồm `ch_115f76e4077665982522`, `ch_65eeb96bf90ad743e2d4`.

Bộ bằng chứng 39 gồm `ch_115f76e4077665982522`, `ch_a32d5df9fb3cb95093c4`.

Bộ bằng chứng 40 gồm `ch_115f76e4077665982522`, `ch_2a6164edd4f8b6c3f554`.

Bộ bằng chứng 41 gồm `ch_115f76e4077665982522`, `ch_f4549463198f82836efa`.

Bộ bằng chứng 42 gồm `ch_115f76e4077665982522`, `ch_4a34f12e208ff91b3178`.

Bộ bằng chứng 43 gồm `ch_115f76e4077665982522`, `ch_7eb6a8a096a3ed778015`.

Bộ bằng chứng 44 gồm `ch_115f76e4077665982522`, `ch_ce6b5d35bf78682f2abf`.

Bộ bằng chứng 45 gồm `ch_115f76e4077665982522`, `ch_fae2081dc513c209c668`.

Bộ bằng chứng 46 gồm `ch_115f76e4077665982522`, `ch_41da59e91ecb865d5e25`.

Bộ bằng chứng 47 gồm `ch_115f76e4077665982522`, `ch_616264220672c132b32e`.

Bộ bằng chứng 48 gồm `ch_115f76e4077665982522`, `ch_d578000f74d44aed99e5`.

Bộ bằng chứng 49 gồm `ch_115f76e4077665982522`, `ch_d1b36a946b6eeb214b14`.

Bộ bằng chứng 50 gồm `ch_115f76e4077665982522`, `ch_ba6ab2c71a22d425d13e`.

Bộ bằng chứng 51 gồm `ch_115f76e4077665982522`, `ch_a963e1d544d0632c4bdf`.

Bộ bằng chứng 52 gồm `ch_115f76e4077665982522`, `ch_3a10e61dd844f4bd388f`.

Bộ bằng chứng 53 gồm `ch_115f76e4077665982522`, `ch_90ab5775902733263c01`.

Bộ bằng chứng 54 gồm `ch_115f76e4077665982522`, `ch_eb985abaa21db35a9616`.

Bộ bằng chứng 55 gồm `ch_115f76e4077665982522`, `ch_0944aaab2672c29f329b`.

Bộ bằng chứng 56 gồm `ch_115f76e4077665982522`, `ch_077f56ac39f8d1887a89`.

Bộ bằng chứng 57 gồm `ch_115f76e4077665982522`, `ch_345d2b150c929be62c95`.

Bộ bằng chứng 58 gồm `ch_115f76e4077665982522`, `ch_997f6f61e29b2c65fe8c`.

Bộ bằng chứng 59 gồm `ch_115f76e4077665982522`, `ch_9d0804084275c26f76ec`.

Bộ bằng chứng 60 gồm `ch_115f76e4077665982522`, `ch_3a07a443d8366234dc4d`.

Bộ bằng chứng 61 gồm `ch_115f76e4077665982522`, `ch_58139e985678f31c21b7`.

Bộ bằng chứng 62 gồm `ch_115f76e4077665982522`, `ch_c0900de9ba703601f865`.

Bộ bằng chứng 63 gồm `ch_115f76e4077665982522`, `ch_5cc1ab0f0f24c0f48847`.

Bộ bằng chứng 64 gồm `ch_115f76e4077665982522`, `ch_46ccfb6316c88b7ea9d9`.

Bộ bằng chứng 65 gồm `ch_115f76e4077665982522`, `note_7d2c759dd8f45de97a45`.

Bộ bằng chứng 66 gồm `ch_115f76e4077665982522`, `note_aa44131a8ae4f888f232`.

Bộ bằng chứng 67 gồm `ch_115f76e4077665982522`, `note_e05695a6ab14a41cb98e`.

Bộ bằng chứng 68 gồm `ch_115f76e4077665982522`, `note_5dc4b26be1ce07f16f4b`.

Bộ bằng chứng 69 gồm `ch_115f76e4077665982522`, `note_42b4e0dda42209829f16`.

Bộ bằng chứng 70 gồm `ch_115f76e4077665982522`, `note_8cee9e0f00fcd73458b1`.

Bộ bằng chứng 71 gồm `ch_054a940cda7cd316dd8a`, `ch_218230518eb4c41eddd7`.

Bộ bằng chứng 72 gồm `ch_054a940cda7cd316dd8a`, `ch_999e1f9a2bfccb86c2cf`.

Bộ bằng chứng 73 gồm `ch_054a940cda7cd316dd8a`, `ch_65eeb96bf90ad743e2d4`.

Bộ bằng chứng 74 gồm `ch_054a940cda7cd316dd8a`, `ch_a32d5df9fb3cb95093c4`.

Bộ bằng chứng 75 gồm `ch_054a940cda7cd316dd8a`, `ch_2a6164edd4f8b6c3f554`.

Bộ bằng chứng 76 gồm `ch_054a940cda7cd316dd8a`, `ch_f4549463198f82836efa`.

Bộ bằng chứng 77 gồm `ch_054a940cda7cd316dd8a`, `ch_4a34f12e208ff91b3178`.

Bộ bằng chứng 78 gồm `ch_054a940cda7cd316dd8a`, `ch_7eb6a8a096a3ed778015`.

Bộ bằng chứng 79 gồm `ch_054a940cda7cd316dd8a`, `ch_ce6b5d35bf78682f2abf`.

Bộ bằng chứng 80 gồm `ch_054a940cda7cd316dd8a`, `ch_fae2081dc513c209c668`.

Bộ bằng chứng 81 gồm `ch_054a940cda7cd316dd8a`, `ch_41da59e91ecb865d5e25`.

Bộ bằng chứng 82 gồm `ch_054a940cda7cd316dd8a`, `ch_616264220672c132b32e`.

Bộ bằng chứng 83 gồm `ch_054a940cda7cd316dd8a`, `ch_d578000f74d44aed99e5`.

Bộ bằng chứng 84 gồm `ch_054a940cda7cd316dd8a`, `ch_d1b36a946b6eeb214b14`.

Bộ bằng chứng 85 gồm `ch_054a940cda7cd316dd8a`, `ch_ba6ab2c71a22d425d13e`.

Bộ bằng chứng 86 gồm `ch_054a940cda7cd316dd8a`, `ch_a963e1d544d0632c4bdf`.

Bộ bằng chứng 87 gồm `ch_054a940cda7cd316dd8a`, `ch_3a10e61dd844f4bd388f`.

Bộ bằng chứng 88 gồm `ch_054a940cda7cd316dd8a`, `ch_90ab5775902733263c01`.

Bộ bằng chứng 89 gồm `ch_054a940cda7cd316dd8a`, `ch_eb985abaa21db35a9616`.

Bộ bằng chứng 90 gồm `ch_054a940cda7cd316dd8a`, `ch_0944aaab2672c29f329b`.

Bộ bằng chứng 91 gồm `ch_054a940cda7cd316dd8a`, `ch_077f56ac39f8d1887a89`.

Bộ bằng chứng 92 gồm `ch_054a940cda7cd316dd8a`, `ch_345d2b150c929be62c95`.

Bộ bằng chứng 93 gồm `ch_054a940cda7cd316dd8a`, `ch_997f6f61e29b2c65fe8c`.

Bộ bằng chứng 94 gồm `ch_054a940cda7cd316dd8a`, `ch_9d0804084275c26f76ec`.

Bộ bằng chứng 95 gồm `ch_054a940cda7cd316dd8a`, `ch_3a07a443d8366234dc4d`.

Bộ bằng chứng 96 gồm `ch_054a940cda7cd316dd8a`, `ch_58139e985678f31c21b7`.

Bộ bằng chứng 97 gồm `ch_054a940cda7cd316dd8a`, `ch_c0900de9ba703601f865`.

Bộ bằng chứng 98 gồm `ch_054a940cda7cd316dd8a`, `ch_5cc1ab0f0f24c0f48847`.

Bộ bằng chứng 99 gồm `ch_054a940cda7cd316dd8a`, `ch_46ccfb6316c88b7ea9d9`.

Bộ bằng chứng 100 gồm `ch_054a940cda7cd316dd8a`, `note_7d2c759dd8f45de97a45`.

Bộ bằng chứng 101 gồm `ch_054a940cda7cd316dd8a`, `note_aa44131a8ae4f888f232`.

Bộ bằng chứng 102 gồm `ch_054a940cda7cd316dd8a`, `note_e05695a6ab14a41cb98e`.

Bộ bằng chứng 103 gồm `ch_054a940cda7cd316dd8a`, `note_5dc4b26be1ce07f16f4b`.

Bộ bằng chứng 104 gồm `ch_054a940cda7cd316dd8a`, `note_42b4e0dda42209829f16`.

Bộ bằng chứng 105 gồm `ch_054a940cda7cd316dd8a`, `note_8cee9e0f00fcd73458b1`.

Bộ bằng chứng 106 gồm `ch_821c5073d3a613f2a4f7`, `ch_218230518eb4c41eddd7`.

Bộ bằng chứng 107 gồm `ch_821c5073d3a613f2a4f7`, `ch_999e1f9a2bfccb86c2cf`.

Bộ bằng chứng 108 gồm `ch_821c5073d3a613f2a4f7`, `ch_65eeb96bf90ad743e2d4`.

Bộ bằng chứng 109 gồm `ch_821c5073d3a613f2a4f7`, `ch_a32d5df9fb3cb95093c4`.

Bộ bằng chứng 110 gồm `ch_821c5073d3a613f2a4f7`, `ch_2a6164edd4f8b6c3f554`.

Bộ bằng chứng 111 gồm `ch_821c5073d3a613f2a4f7`, `ch_f4549463198f82836efa`.

Bộ bằng chứng 112 gồm `ch_821c5073d3a613f2a4f7`, `ch_4a34f12e208ff91b3178`.

Bộ bằng chứng 113 gồm `ch_821c5073d3a613f2a4f7`, `ch_7eb6a8a096a3ed778015`.

Bộ bằng chứng 114 gồm `ch_821c5073d3a613f2a4f7`, `ch_ce6b5d35bf78682f2abf`.

Bộ bằng chứng 115 gồm `ch_821c5073d3a613f2a4f7`, `ch_fae2081dc513c209c668`.

Bộ bằng chứng 116 gồm `ch_821c5073d3a613f2a4f7`, `ch_41da59e91ecb865d5e25`.

Bộ bằng chứng 117 gồm `ch_821c5073d3a613f2a4f7`, `ch_616264220672c132b32e`.

Bộ bằng chứng 118 gồm `ch_821c5073d3a613f2a4f7`, `ch_d578000f74d44aed99e5`.

Bộ bằng chứng 119 gồm `ch_821c5073d3a613f2a4f7`, `ch_d1b36a946b6eeb214b14`.

Bộ bằng chứng 120 gồm `ch_821c5073d3a613f2a4f7`, `ch_ba6ab2c71a22d425d13e`.

Bộ bằng chứng 121 gồm `ch_821c5073d3a613f2a4f7`, `ch_a963e1d544d0632c4bdf`.

Bộ bằng chứng 122 gồm `ch_821c5073d3a613f2a4f7`, `ch_3a10e61dd844f4bd388f`.

Bộ bằng chứng 123 gồm `ch_821c5073d3a613f2a4f7`, `ch_90ab5775902733263c01`.

Bộ bằng chứng 124 gồm `ch_821c5073d3a613f2a4f7`, `ch_eb985abaa21db35a9616`.

Bộ bằng chứng 125 gồm `ch_821c5073d3a613f2a4f7`, `ch_0944aaab2672c29f329b`.

Bộ bằng chứng 126 gồm `ch_821c5073d3a613f2a4f7`, `ch_077f56ac39f8d1887a89`.

Bộ bằng chứng 127 gồm `ch_821c5073d3a613f2a4f7`, `ch_345d2b150c929be62c95`.

Bộ bằng chứng 128 gồm `ch_821c5073d3a613f2a4f7`, `ch_997f6f61e29b2c65fe8c`.

Bộ bằng chứng 129 gồm `ch_821c5073d3a613f2a4f7`, `ch_9d0804084275c26f76ec`.

Bộ bằng chứng 130 gồm `ch_821c5073d3a613f2a4f7`, `ch_3a07a443d8366234dc4d`.

Bộ bằng chứng 131 gồm `ch_821c5073d3a613f2a4f7`, `ch_58139e985678f31c21b7`.

Bộ bằng chứng 132 gồm `ch_821c5073d3a613f2a4f7`, `ch_c0900de9ba703601f865`.

Bộ bằng chứng 133 gồm `ch_821c5073d3a613f2a4f7`, `ch_5cc1ab0f0f24c0f48847`.

Bộ bằng chứng 134 gồm `ch_821c5073d3a613f2a4f7`, `ch_46ccfb6316c88b7ea9d9`.

Bộ bằng chứng 135 gồm `ch_821c5073d3a613f2a4f7`, `note_7d2c759dd8f45de97a45`.

Bộ bằng chứng 136 gồm `ch_821c5073d3a613f2a4f7`, `note_aa44131a8ae4f888f232`.

Bộ bằng chứng 137 gồm `ch_821c5073d3a613f2a4f7`, `note_e05695a6ab14a41cb98e`.

Bộ bằng chứng 138 gồm `ch_821c5073d3a613f2a4f7`, `note_5dc4b26be1ce07f16f4b`.

Bộ bằng chứng 139 gồm `ch_821c5073d3a613f2a4f7`, `note_42b4e0dda42209829f16`.

Bộ bằng chứng 140 gồm `ch_821c5073d3a613f2a4f7`, `note_8cee9e0f00fcd73458b1`.

Bộ bằng chứng 141 gồm `ch_850c98515ea45959b2f1`, `ch_218230518eb4c41eddd7`.

Bộ bằng chứng 142 gồm `ch_850c98515ea45959b2f1`, `ch_999e1f9a2bfccb86c2cf`.

Bộ bằng chứng 143 gồm `ch_850c98515ea45959b2f1`, `ch_65eeb96bf90ad743e2d4`.

Bộ bằng chứng 144 gồm `ch_850c98515ea45959b2f1`, `ch_a32d5df9fb3cb95093c4`.

Bộ bằng chứng 145 gồm `ch_850c98515ea45959b2f1`, `ch_2a6164edd4f8b6c3f554`.

Bộ bằng chứng 146 gồm `ch_850c98515ea45959b2f1`, `ch_f4549463198f82836efa`.

Bộ bằng chứng 147 gồm `ch_850c98515ea45959b2f1`, `ch_4a34f12e208ff91b3178`.

Bộ bằng chứng 148 gồm `ch_850c98515ea45959b2f1`, `ch_7eb6a8a096a3ed778015`.

Bộ bằng chứng 149 gồm `ch_850c98515ea45959b2f1`, `ch_ce6b5d35bf78682f2abf`.

Bộ bằng chứng 150 gồm `ch_850c98515ea45959b2f1`, `ch_fae2081dc513c209c668`.

Bộ bằng chứng 151 gồm `ch_850c98515ea45959b2f1`, `ch_41da59e91ecb865d5e25`.

Bộ bằng chứng 152 gồm `ch_850c98515ea45959b2f1`, `ch_616264220672c132b32e`.

Bộ bằng chứng 153 gồm `ch_850c98515ea45959b2f1`, `ch_d578000f74d44aed99e5`.

Bộ bằng chứng 154 gồm `ch_850c98515ea45959b2f1`, `ch_d1b36a946b6eeb214b14`.

Bộ bằng chứng 155 gồm `ch_850c98515ea45959b2f1`, `ch_ba6ab2c71a22d425d13e`.

Bộ bằng chứng 156 gồm `ch_850c98515ea45959b2f1`, `ch_a963e1d544d0632c4bdf`.

Bộ bằng chứng 157 gồm `ch_850c98515ea45959b2f1`, `ch_3a10e61dd844f4bd388f`.

Bộ bằng chứng 158 gồm `ch_850c98515ea45959b2f1`, `ch_90ab5775902733263c01`.

Bộ bằng chứng 159 gồm `ch_850c98515ea45959b2f1`, `ch_eb985abaa21db35a9616`.

Bộ bằng chứng 160 gồm `ch_850c98515ea45959b2f1`, `ch_0944aaab2672c29f329b`.

Bộ bằng chứng 161 gồm `ch_850c98515ea45959b2f1`, `ch_077f56ac39f8d1887a89`.

Bộ bằng chứng 162 gồm `ch_850c98515ea45959b2f1`, `ch_345d2b150c929be62c95`.

Bộ bằng chứng 163 gồm `ch_850c98515ea45959b2f1`, `ch_997f6f61e29b2c65fe8c`.

Bộ bằng chứng 164 gồm `ch_850c98515ea45959b2f1`, `ch_9d0804084275c26f76ec`.

Bộ bằng chứng 165 gồm `ch_850c98515ea45959b2f1`, `ch_3a07a443d8366234dc4d`.

Bộ bằng chứng 166 gồm `ch_850c98515ea45959b2f1`, `ch_58139e985678f31c21b7`.

Bộ bằng chứng 167 gồm `ch_850c98515ea45959b2f1`, `ch_c0900de9ba703601f865`.

Bộ bằng chứng 168 gồm `ch_850c98515ea45959b2f1`, `ch_5cc1ab0f0f24c0f48847`.

Bộ bằng chứng 169 gồm `ch_850c98515ea45959b2f1`, `ch_46ccfb6316c88b7ea9d9`.

Bộ bằng chứng 170 gồm `ch_850c98515ea45959b2f1`, `note_7d2c759dd8f45de97a45`.

Bộ bằng chứng 171 gồm `ch_850c98515ea45959b2f1`, `note_aa44131a8ae4f888f232`.

Bộ bằng chứng 172 gồm `ch_850c98515ea45959b2f1`, `note_e05695a6ab14a41cb98e`.

Bộ bằng chứng 173 gồm `ch_850c98515ea45959b2f1`, `note_5dc4b26be1ce07f16f4b`.

Bộ bằng chứng 174 gồm `ch_850c98515ea45959b2f1`, `note_42b4e0dda42209829f16`.

Bộ bằng chứng 175 gồm `ch_850c98515ea45959b2f1`, `note_8cee9e0f00fcd73458b1`.

Bộ bằng chứng 176 gồm `ch_17577f28817ac82911d0`, `ch_218230518eb4c41eddd7`.

Bộ bằng chứng 177 gồm `ch_17577f28817ac82911d0`, `ch_999e1f9a2bfccb86c2cf`.

Bộ bằng chứng 178 gồm `ch_17577f28817ac82911d0`, `ch_65eeb96bf90ad743e2d4`.

Bộ bằng chứng 179 gồm `ch_17577f28817ac82911d0`, `ch_a32d5df9fb3cb95093c4`.

Bộ bằng chứng 180 gồm `ch_17577f28817ac82911d0`, `ch_2a6164edd4f8b6c3f554`.

Bộ bằng chứng 181 gồm `ch_17577f28817ac82911d0`, `ch_f4549463198f82836efa`.

Bộ bằng chứng 182 gồm `ch_17577f28817ac82911d0`, `ch_4a34f12e208ff91b3178`.

Bộ bằng chứng 183 gồm `ch_17577f28817ac82911d0`, `ch_7eb6a8a096a3ed778015`.

Bộ bằng chứng 184 gồm `ch_17577f28817ac82911d0`, `ch_ce6b5d35bf78682f2abf`.

Bộ bằng chứng 185 gồm `ch_17577f28817ac82911d0`, `ch_fae2081dc513c209c668`.

Bộ bằng chứng 186 gồm `ch_17577f28817ac82911d0`, `ch_41da59e91ecb865d5e25`.

Bộ bằng chứng 187 gồm `ch_17577f28817ac82911d0`, `ch_616264220672c132b32e`.

Bộ bằng chứng 188 gồm `ch_17577f28817ac82911d0`, `ch_d578000f74d44aed99e5`.

Bộ bằng chứng 189 gồm `ch_17577f28817ac82911d0`, `ch_d1b36a946b6eeb214b14`.

Bộ bằng chứng 190 gồm `ch_17577f28817ac82911d0`, `ch_ba6ab2c71a22d425d13e`.

Bộ bằng chứng 191 gồm `ch_17577f28817ac82911d0`, `ch_a963e1d544d0632c4bdf`.

Bộ bằng chứng 192 gồm `ch_17577f28817ac82911d0`, `ch_3a10e61dd844f4bd388f`.

Bộ bằng chứng 193 gồm `ch_17577f28817ac82911d0`, `ch_90ab5775902733263c01`.

Bộ bằng chứng 194 gồm `ch_17577f28817ac82911d0`, `ch_eb985abaa21db35a9616`.

Bộ bằng chứng 195 gồm `ch_17577f28817ac82911d0`, `ch_0944aaab2672c29f329b`.

Bộ bằng chứng 196 gồm `ch_17577f28817ac82911d0`, `ch_077f56ac39f8d1887a89`.

Bộ bằng chứng 197 gồm `ch_17577f28817ac82911d0`, `ch_345d2b150c929be62c95`.

Bộ bằng chứng 198 gồm `ch_17577f28817ac82911d0`, `ch_997f6f61e29b2c65fe8c`.

Bộ bằng chứng 199 gồm `ch_17577f28817ac82911d0`, `ch_9d0804084275c26f76ec`.

Bộ bằng chứng 200 gồm `ch_17577f28817ac82911d0`, `ch_3a07a443d8366234dc4d`.

Bộ bằng chứng 201 gồm `ch_17577f28817ac82911d0`, `ch_58139e985678f31c21b7`.

Bộ bằng chứng 202 gồm `ch_17577f28817ac82911d0`, `ch_c0900de9ba703601f865`.

Bộ bằng chứng 203 gồm `ch_17577f28817ac82911d0`, `ch_5cc1ab0f0f24c0f48847`.

Bộ bằng chứng 204 gồm `ch_17577f28817ac82911d0`, `ch_46ccfb6316c88b7ea9d9`.

Bộ bằng chứng 205 gồm `ch_17577f28817ac82911d0`, `note_7d2c759dd8f45de97a45`.

Bộ bằng chứng 206 gồm `ch_17577f28817ac82911d0`, `note_aa44131a8ae4f888f232`.

Bộ bằng chứng 207 gồm `ch_17577f28817ac82911d0`, `note_e05695a6ab14a41cb98e`.

Bộ bằng chứng 208 gồm `ch_17577f28817ac82911d0`, `note_5dc4b26be1ce07f16f4b`.

Bộ bằng chứng 209 gồm `ch_17577f28817ac82911d0`, `note_42b4e0dda42209829f16`.

Bộ bằng chứng 210 gồm `ch_17577f28817ac82911d0`, `note_8cee9e0f00fcd73458b1`.

Bộ bằng chứng 211 gồm `ch_7f46208e01db294c5520`, `ch_218230518eb4c41eddd7`.

Bộ bằng chứng 212 gồm `ch_7f46208e01db294c5520`, `ch_999e1f9a2bfccb86c2cf`.

Bộ bằng chứng 213 gồm `ch_7f46208e01db294c5520`, `ch_65eeb96bf90ad743e2d4`.

Bộ bằng chứng 214 gồm `ch_7f46208e01db294c5520`, `ch_a32d5df9fb3cb95093c4`.

Bộ bằng chứng 215 gồm `ch_7f46208e01db294c5520`, `ch_2a6164edd4f8b6c3f554`.

Bộ bằng chứng 216 gồm `ch_7f46208e01db294c5520`, `ch_f4549463198f82836efa`.

Bộ bằng chứng 217 gồm `ch_7f46208e01db294c5520`, `ch_4a34f12e208ff91b3178`.

Bộ bằng chứng 218 gồm `ch_7f46208e01db294c5520`, `ch_7eb6a8a096a3ed778015`.

Bộ bằng chứng 219 gồm `ch_7f46208e01db294c5520`, `ch_ce6b5d35bf78682f2abf`.

Bộ bằng chứng 220 gồm `ch_7f46208e01db294c5520`, `ch_fae2081dc513c209c668`.

Bộ bằng chứng 221 gồm `ch_7f46208e01db294c5520`, `ch_41da59e91ecb865d5e25`.

Bộ bằng chứng 222 gồm `ch_7f46208e01db294c5520`, `ch_616264220672c132b32e`.

Bộ bằng chứng 223 gồm `ch_7f46208e01db294c5520`, `ch_d578000f74d44aed99e5`.

Bộ bằng chứng 224 gồm `ch_7f46208e01db294c5520`, `ch_d1b36a946b6eeb214b14`.

Bộ bằng chứng 225 gồm `ch_7f46208e01db294c5520`, `ch_ba6ab2c71a22d425d13e`.

Bộ bằng chứng 226 gồm `ch_7f46208e01db294c5520`, `ch_a963e1d544d0632c4bdf`.

Bộ bằng chứng 227 gồm `ch_7f46208e01db294c5520`, `ch_3a10e61dd844f4bd388f`.

Bộ bằng chứng 228 gồm `ch_7f46208e01db294c5520`, `ch_90ab5775902733263c01`.

Bộ bằng chứng 229 gồm `ch_7f46208e01db294c5520`, `ch_eb985abaa21db35a9616`.

Bộ bằng chứng 230 gồm `ch_7f46208e01db294c5520`, `ch_0944aaab2672c29f329b`.

Bộ bằng chứng 231 gồm `ch_7f46208e01db294c5520`, `ch_077f56ac39f8d1887a89`.

Bộ bằng chứng 232 gồm `ch_7f46208e01db294c5520`, `ch_345d2b150c929be62c95`.

Bộ bằng chứng 233 gồm `ch_7f46208e01db294c5520`, `ch_997f6f61e29b2c65fe8c`.

Bộ bằng chứng 234 gồm `ch_7f46208e01db294c5520`, `ch_9d0804084275c26f76ec`.

Bộ bằng chứng 235 gồm `ch_7f46208e01db294c5520`, `ch_3a07a443d8366234dc4d`.

Bộ bằng chứng 236 gồm `ch_7f46208e01db294c5520`, `ch_58139e985678f31c21b7`.

Bộ bằng chứng 237 gồm `ch_7f46208e01db294c5520`, `ch_c0900de9ba703601f865`.

Bộ bằng chứng 238 gồm `ch_7f46208e01db294c5520`, `ch_5cc1ab0f0f24c0f48847`.

Bộ bằng chứng 239 gồm `ch_7f46208e01db294c5520`, `ch_46ccfb6316c88b7ea9d9`.

Bộ bằng chứng 240 gồm `ch_7f46208e01db294c5520`, `note_7d2c759dd8f45de97a45`.

Bộ bằng chứng 241 gồm `ch_7f46208e01db294c5520`, `note_aa44131a8ae4f888f232`.

Bộ bằng chứng 242 gồm `ch_7f46208e01db294c5520`, `note_e05695a6ab14a41cb98e`.

Bộ bằng chứng 243 gồm `ch_7f46208e01db294c5520`, `note_5dc4b26be1ce07f16f4b`.

Bộ bằng chứng 244 gồm `ch_7f46208e01db294c5520`, `note_42b4e0dda42209829f16`.

Bộ bằng chứng 245 gồm `ch_7f46208e01db294c5520`, `note_8cee9e0f00fcd73458b1`.

Bộ bằng chứng 246 gồm `ch_9f77f091b50751728b5f`, `ch_218230518eb4c41eddd7`.

Bộ bằng chứng 247 gồm `ch_9f77f091b50751728b5f`, `ch_999e1f9a2bfccb86c2cf`.

Bộ bằng chứng 248 gồm `ch_9f77f091b50751728b5f`, `ch_65eeb96bf90ad743e2d4`.

Bộ bằng chứng 249 gồm `ch_9f77f091b50751728b5f`, `ch_a32d5df9fb3cb95093c4`.

Bộ bằng chứng 250 gồm `ch_9f77f091b50751728b5f`, `ch_2a6164edd4f8b6c3f554`.

Bộ bằng chứng 251 gồm `ch_9f77f091b50751728b5f`, `ch_f4549463198f82836efa`.

Bộ bằng chứng 252 gồm `ch_9f77f091b50751728b5f`, `ch_4a34f12e208ff91b3178`.

Bộ bằng chứng 253 gồm `ch_9f77f091b50751728b5f`, `ch_7eb6a8a096a3ed778015`.

Bộ bằng chứng 254 gồm `ch_9f77f091b50751728b5f`, `ch_ce6b5d35bf78682f2abf`.

Bộ bằng chứng 255 gồm `ch_9f77f091b50751728b5f`, `ch_fae2081dc513c209c668`.

Bộ bằng chứng 256 gồm `ch_9f77f091b50751728b5f`, `ch_41da59e91ecb865d5e25`.

Bộ bằng chứng 257 gồm `ch_9f77f091b50751728b5f`, `ch_616264220672c132b32e`.

Bộ bằng chứng 258 gồm `ch_9f77f091b50751728b5f`, `ch_d578000f74d44aed99e5`.

Bộ bằng chứng 259 gồm `ch_9f77f091b50751728b5f`, `ch_d1b36a946b6eeb214b14`.

Bộ bằng chứng 260 gồm `ch_9f77f091b50751728b5f`, `ch_ba6ab2c71a22d425d13e`.

Bộ bằng chứng 261 gồm `ch_9f77f091b50751728b5f`, `ch_a963e1d544d0632c4bdf`.

Bộ bằng chứng 262 gồm `ch_9f77f091b50751728b5f`, `ch_3a10e61dd844f4bd388f`.

Bộ bằng chứng 263 gồm `ch_9f77f091b50751728b5f`, `ch_90ab5775902733263c01`.

Bộ bằng chứng 264 gồm `ch_9f77f091b50751728b5f`, `ch_eb985abaa21db35a9616`.

Bộ bằng chứng 265 gồm `ch_9f77f091b50751728b5f`, `ch_0944aaab2672c29f329b`.

Bộ bằng chứng 266 gồm `ch_9f77f091b50751728b5f`, `ch_077f56ac39f8d1887a89`.

Bộ bằng chứng 267 gồm `ch_9f77f091b50751728b5f`, `ch_345d2b150c929be62c95`.

Bộ bằng chứng 268 gồm `ch_9f77f091b50751728b5f`, `ch_997f6f61e29b2c65fe8c`.

Bộ bằng chứng 269 gồm `ch_9f77f091b50751728b5f`, `ch_9d0804084275c26f76ec`.

Bộ bằng chứng 270 gồm `ch_9f77f091b50751728b5f`, `ch_3a07a443d8366234dc4d`.

Bộ bằng chứng 271 gồm `ch_9f77f091b50751728b5f`, `ch_58139e985678f31c21b7`.

Bộ bằng chứng 272 gồm `ch_9f77f091b50751728b5f`, `ch_c0900de9ba703601f865`.

Bộ bằng chứng 273 gồm `ch_9f77f091b50751728b5f`, `ch_5cc1ab0f0f24c0f48847`.

Bộ bằng chứng 274 gồm `ch_9f77f091b50751728b5f`, `ch_46ccfb6316c88b7ea9d9`.

Bộ bằng chứng 275 gồm `ch_9f77f091b50751728b5f`, `note_7d2c759dd8f45de97a45`.

Bộ bằng chứng 276 gồm `ch_9f77f091b50751728b5f`, `note_aa44131a8ae4f888f232`.

Bộ bằng chứng 277 gồm `ch_9f77f091b50751728b5f`, `note_e05695a6ab14a41cb98e`.

Bộ bằng chứng 278 gồm `ch_9f77f091b50751728b5f`, `note_5dc4b26be1ce07f16f4b`.

Bộ bằng chứng 279 gồm `ch_9f77f091b50751728b5f`, `note_42b4e0dda42209829f16`.

Bộ bằng chứng 280 gồm `ch_9f77f091b50751728b5f`, `note_8cee9e0f00fcd73458b1`.

Bộ bằng chứng 281 gồm `ch_63fcb5ec67fb5b94a0bd`, `ch_218230518eb4c41eddd7`.

Bộ bằng chứng 282 gồm `ch_63fcb5ec67fb5b94a0bd`, `ch_999e1f9a2bfccb86c2cf`.

Bộ bằng chứng 283 gồm `ch_63fcb5ec67fb5b94a0bd`, `ch_65eeb96bf90ad743e2d4`.

Bộ bằng chứng 284 gồm `ch_63fcb5ec67fb5b94a0bd`, `ch_a32d5df9fb3cb95093c4`.

Bộ bằng chứng 285 gồm `ch_63fcb5ec67fb5b94a0bd`, `ch_2a6164edd4f8b6c3f554`.

Bộ bằng chứng 286 gồm `ch_63fcb5ec67fb5b94a0bd`, `ch_f4549463198f82836efa`.

Bộ bằng chứng 287 gồm `ch_63fcb5ec67fb5b94a0bd`, `ch_4a34f12e208ff91b3178`.

Bộ bằng chứng 288 gồm `ch_63fcb5ec67fb5b94a0bd`, `ch_7eb6a8a096a3ed778015`.

Bộ bằng chứng 289 gồm `ch_63fcb5ec67fb5b94a0bd`, `ch_ce6b5d35bf78682f2abf`.

Bộ bằng chứng 290 gồm `ch_63fcb5ec67fb5b94a0bd`, `ch_fae2081dc513c209c668`.

Bộ bằng chứng 291 gồm `ch_63fcb5ec67fb5b94a0bd`, `ch_41da59e91ecb865d5e25`.

Bộ bằng chứng 292 gồm `ch_63fcb5ec67fb5b94a0bd`, `ch_616264220672c132b32e`.

Bộ bằng chứng 293 gồm `ch_63fcb5ec67fb5b94a0bd`, `ch_d578000f74d44aed99e5`.

Bộ bằng chứng 294 gồm `ch_63fcb5ec67fb5b94a0bd`, `ch_d1b36a946b6eeb214b14`.

Bộ bằng chứng 295 gồm `ch_63fcb5ec67fb5b94a0bd`, `ch_ba6ab2c71a22d425d13e`.

Bộ bằng chứng 296 gồm `ch_63fcb5ec67fb5b94a0bd`, `ch_a963e1d544d0632c4bdf`.

Bộ bằng chứng 297 gồm `ch_63fcb5ec67fb5b94a0bd`, `ch_3a10e61dd844f4bd388f`.

Bộ bằng chứng 298 gồm `ch_63fcb5ec67fb5b94a0bd`, `ch_90ab5775902733263c01`.

Bộ bằng chứng 299 gồm `ch_63fcb5ec67fb5b94a0bd`, `ch_eb985abaa21db35a9616`.

Bộ bằng chứng 300 gồm `ch_63fcb5ec67fb5b94a0bd`, `ch_0944aaab2672c29f329b`.

Bộ bằng chứng 301 gồm `ch_63fcb5ec67fb5b94a0bd`, `ch_077f56ac39f8d1887a89`.

Bộ bằng chứng 302 gồm `ch_63fcb5ec67fb5b94a0bd`, `ch_345d2b150c929be62c95`.

Bộ bằng chứng 303 gồm `ch_63fcb5ec67fb5b94a0bd`, `ch_997f6f61e29b2c65fe8c`.

Bộ bằng chứng 304 gồm `ch_63fcb5ec67fb5b94a0bd`, `ch_9d0804084275c26f76ec`.

Bộ bằng chứng 305 gồm `ch_63fcb5ec67fb5b94a0bd`, `ch_3a07a443d8366234dc4d`.

Bộ bằng chứng 306 gồm `ch_63fcb5ec67fb5b94a0bd`, `ch_58139e985678f31c21b7`.

Bộ bằng chứng 307 gồm `ch_63fcb5ec67fb5b94a0bd`, `ch_c0900de9ba703601f865`.

Bộ bằng chứng 308 gồm `ch_63fcb5ec67fb5b94a0bd`, `ch_5cc1ab0f0f24c0f48847`.

Bộ bằng chứng 309 gồm `ch_63fcb5ec67fb5b94a0bd`, `ch_46ccfb6316c88b7ea9d9`.

Bộ bằng chứng 310 gồm `ch_63fcb5ec67fb5b94a0bd`, `note_7d2c759dd8f45de97a45`.

Bộ bằng chứng 311 gồm `ch_63fcb5ec67fb5b94a0bd`, `note_aa44131a8ae4f888f232`.

Bộ bằng chứng 312 gồm `ch_63fcb5ec67fb5b94a0bd`, `note_e05695a6ab14a41cb98e`.

Bộ bằng chứng 313 gồm `ch_63fcb5ec67fb5b94a0bd`, `note_5dc4b26be1ce07f16f4b`.

Bộ bằng chứng 314 gồm `ch_63fcb5ec67fb5b94a0bd`, `note_42b4e0dda42209829f16`.

Bộ bằng chứng 315 gồm `ch_63fcb5ec67fb5b94a0bd`, `note_8cee9e0f00fcd73458b1`.

Bộ bằng chứng 316 gồm `ch_fe4ac1e1221f26d67dc1`, `ch_218230518eb4c41eddd7`.

Bộ bằng chứng 317 gồm `ch_fe4ac1e1221f26d67dc1`, `ch_999e1f9a2bfccb86c2cf`.

Bộ bằng chứng 318 gồm `ch_fe4ac1e1221f26d67dc1`, `ch_65eeb96bf90ad743e2d4`.

Bộ bằng chứng 319 gồm `ch_fe4ac1e1221f26d67dc1`, `ch_a32d5df9fb3cb95093c4`.

Bộ bằng chứng 320 gồm `ch_fe4ac1e1221f26d67dc1`, `ch_2a6164edd4f8b6c3f554`.

Bộ bằng chứng 321 gồm `ch_fe4ac1e1221f26d67dc1`, `ch_f4549463198f82836efa`.

Bộ bằng chứng 322 gồm `ch_fe4ac1e1221f26d67dc1`, `ch_4a34f12e208ff91b3178`.

Bộ bằng chứng 323 gồm `ch_fe4ac1e1221f26d67dc1`, `ch_7eb6a8a096a3ed778015`.

Bộ bằng chứng 324 gồm `ch_fe4ac1e1221f26d67dc1`, `ch_ce6b5d35bf78682f2abf`.

Bộ bằng chứng 325 gồm `ch_fe4ac1e1221f26d67dc1`, `ch_fae2081dc513c209c668`.

Bộ bằng chứng 326 gồm `ch_fe4ac1e1221f26d67dc1`, `ch_41da59e91ecb865d5e25`.

Bộ bằng chứng 327 gồm `ch_fe4ac1e1221f26d67dc1`, `ch_616264220672c132b32e`.

Bộ bằng chứng 328 gồm `ch_fe4ac1e1221f26d67dc1`, `ch_d578000f74d44aed99e5`.

Bộ bằng chứng 329 gồm `ch_fe4ac1e1221f26d67dc1`, `ch_d1b36a946b6eeb214b14`.

Bộ bằng chứng 330 gồm `ch_fe4ac1e1221f26d67dc1`, `ch_ba6ab2c71a22d425d13e`.

Bộ bằng chứng 331 gồm `ch_fe4ac1e1221f26d67dc1`, `ch_a963e1d544d0632c4bdf`.

Bộ bằng chứng 332 gồm `ch_fe4ac1e1221f26d67dc1`, `ch_3a10e61dd844f4bd388f`.

Bộ bằng chứng 333 gồm `ch_fe4ac1e1221f26d67dc1`, `ch_90ab5775902733263c01`.

Bộ bằng chứng 334 gồm `ch_fe4ac1e1221f26d67dc1`, `ch_eb985abaa21db35a9616`.

Bộ bằng chứng 335 gồm `ch_fe4ac1e1221f26d67dc1`, `ch_0944aaab2672c29f329b`.

Bộ bằng chứng 336 gồm `ch_fe4ac1e1221f26d67dc1`, `ch_077f56ac39f8d1887a89`.

Bộ bằng chứng 337 gồm `ch_fe4ac1e1221f26d67dc1`, `ch_345d2b150c929be62c95`.

Bộ bằng chứng 338 gồm `ch_fe4ac1e1221f26d67dc1`, `ch_997f6f61e29b2c65fe8c`.

Bộ bằng chứng 339 gồm `ch_fe4ac1e1221f26d67dc1`, `ch_9d0804084275c26f76ec`.

Bộ bằng chứng 340 gồm `ch_fe4ac1e1221f26d67dc1`, `ch_3a07a443d8366234dc4d`.

Bộ bằng chứng 341 gồm `ch_fe4ac1e1221f26d67dc1`, `ch_58139e985678f31c21b7`.

Bộ bằng chứng 342 gồm `ch_fe4ac1e1221f26d67dc1`, `ch_c0900de9ba703601f865`.

Bộ bằng chứng 343 gồm `ch_fe4ac1e1221f26d67dc1`, `ch_5cc1ab0f0f24c0f48847`.

Bộ bằng chứng 344 gồm `ch_fe4ac1e1221f26d67dc1`, `ch_46ccfb6316c88b7ea9d9`.

Bộ bằng chứng 345 gồm `ch_fe4ac1e1221f26d67dc1`, `note_7d2c759dd8f45de97a45`.

Bộ bằng chứng 346 gồm `ch_fe4ac1e1221f26d67dc1`, `note_aa44131a8ae4f888f232`.

Bộ bằng chứng 347 gồm `ch_fe4ac1e1221f26d67dc1`, `note_e05695a6ab14a41cb98e`.

Bộ bằng chứng 348 gồm `ch_fe4ac1e1221f26d67dc1`, `note_5dc4b26be1ce07f16f4b`.

Bộ bằng chứng 349 gồm `ch_fe4ac1e1221f26d67dc1`, `note_42b4e0dda42209829f16`.

Bộ bằng chứng 350 gồm `ch_fe4ac1e1221f26d67dc1`, `note_8cee9e0f00fcd73458b1`.

Bộ bằng chứng 351 gồm `ch_88bcb255cd7682dd9c63`, `ch_218230518eb4c41eddd7`.

Bộ bằng chứng 352 gồm `ch_88bcb255cd7682dd9c63`, `ch_999e1f9a2bfccb86c2cf`.

Bộ bằng chứng 353 gồm `ch_88bcb255cd7682dd9c63`, `ch_65eeb96bf90ad743e2d4`.

Bộ bằng chứng 354 gồm `ch_88bcb255cd7682dd9c63`, `ch_a32d5df9fb3cb95093c4`.

Bộ bằng chứng 355 gồm `ch_88bcb255cd7682dd9c63`, `ch_2a6164edd4f8b6c3f554`.

Bộ bằng chứng 356 gồm `ch_88bcb255cd7682dd9c63`, `ch_f4549463198f82836efa`.

Bộ bằng chứng 357 gồm `ch_88bcb255cd7682dd9c63`, `ch_4a34f12e208ff91b3178`.

Bộ bằng chứng 358 gồm `ch_88bcb255cd7682dd9c63`, `ch_7eb6a8a096a3ed778015`.

Bộ bằng chứng 359 gồm `ch_88bcb255cd7682dd9c63`, `ch_ce6b5d35bf78682f2abf`.

Bộ bằng chứng 360 gồm `ch_88bcb255cd7682dd9c63`, `ch_fae2081dc513c209c668`.

Bộ bằng chứng 361 gồm `ch_88bcb255cd7682dd9c63`, `ch_41da59e91ecb865d5e25`.

Bộ bằng chứng 362 gồm `ch_88bcb255cd7682dd9c63`, `ch_616264220672c132b32e`.

Bộ bằng chứng 363 gồm `ch_88bcb255cd7682dd9c63`, `ch_d578000f74d44aed99e5`.

Bộ bằng chứng 364 gồm `ch_88bcb255cd7682dd9c63`, `ch_d1b36a946b6eeb214b14`.

Bộ bằng chứng 365 gồm `ch_88bcb255cd7682dd9c63`, `ch_ba6ab2c71a22d425d13e`.

Bộ bằng chứng 366 gồm `ch_88bcb255cd7682dd9c63`, `ch_a963e1d544d0632c4bdf`.

Bộ bằng chứng 367 gồm `ch_88bcb255cd7682dd9c63`, `ch_3a10e61dd844f4bd388f`.

Bộ bằng chứng 368 gồm `ch_88bcb255cd7682dd9c63`, `ch_90ab5775902733263c01`.

Bộ bằng chứng 369 gồm `ch_88bcb255cd7682dd9c63`, `ch_eb985abaa21db35a9616`.

Bộ bằng chứng 370 gồm `ch_88bcb255cd7682dd9c63`, `ch_0944aaab2672c29f329b`.

Bộ bằng chứng 371 gồm `ch_88bcb255cd7682dd9c63`, `ch_077f56ac39f8d1887a89`.

Bộ bằng chứng 372 gồm `ch_88bcb255cd7682dd9c63`, `ch_345d2b150c929be62c95`.

Bộ bằng chứng 373 gồm `ch_88bcb255cd7682dd9c63`, `ch_997f6f61e29b2c65fe8c`.

Bộ bằng chứng 374 gồm `ch_88bcb255cd7682dd9c63`, `ch_9d0804084275c26f76ec`.

Bộ bằng chứng 375 gồm `ch_88bcb255cd7682dd9c63`, `ch_3a07a443d8366234dc4d`.

Bộ bằng chứng 376 gồm `ch_88bcb255cd7682dd9c63`, `ch_58139e985678f31c21b7`.

Bộ bằng chứng 377 gồm `ch_88bcb255cd7682dd9c63`, `ch_c0900de9ba703601f865`.

Bộ bằng chứng 378 gồm `ch_88bcb255cd7682dd9c63`, `ch_5cc1ab0f0f24c0f48847`.

Bộ bằng chứng 379 gồm `ch_88bcb255cd7682dd9c63`, `ch_46ccfb6316c88b7ea9d9`.

Bộ bằng chứng 380 gồm `ch_88bcb255cd7682dd9c63`, `note_7d2c759dd8f45de97a45`.

Bộ bằng chứng 381 gồm `ch_88bcb255cd7682dd9c63`, `note_aa44131a8ae4f888f232`.

Bộ bằng chứng 382 gồm `ch_88bcb255cd7682dd9c63`, `note_e05695a6ab14a41cb98e`.

Bộ bằng chứng 383 gồm `ch_88bcb255cd7682dd9c63`, `note_5dc4b26be1ce07f16f4b`.

Bộ bằng chứng 384 gồm `ch_88bcb255cd7682dd9c63`, `note_42b4e0dda42209829f16`.

Bộ bằng chứng 385 gồm `ch_88bcb255cd7682dd9c63`, `note_8cee9e0f00fcd73458b1`.

Bộ bằng chứng 386 gồm `ch_0a30e8b843e5649a20db`, `ch_218230518eb4c41eddd7`.

Bộ bằng chứng 387 gồm `ch_0a30e8b843e5649a20db`, `ch_999e1f9a2bfccb86c2cf`.

Bộ bằng chứng 388 gồm `ch_0a30e8b843e5649a20db`, `ch_65eeb96bf90ad743e2d4`.

Bộ bằng chứng 389 gồm `ch_0a30e8b843e5649a20db`, `ch_a32d5df9fb3cb95093c4`.

Bộ bằng chứng 390 gồm `ch_0a30e8b843e5649a20db`, `ch_2a6164edd4f8b6c3f554`.

Bộ bằng chứng 391 gồm `ch_0a30e8b843e5649a20db`, `ch_f4549463198f82836efa`.

Bộ bằng chứng 392 gồm `ch_0a30e8b843e5649a20db`, `ch_4a34f12e208ff91b3178`.

Bộ bằng chứng 393 gồm `ch_0a30e8b843e5649a20db`, `ch_7eb6a8a096a3ed778015`.

Bộ bằng chứng 394 gồm `ch_0a30e8b843e5649a20db`, `ch_ce6b5d35bf78682f2abf`.

Bộ bằng chứng 395 gồm `ch_0a30e8b843e5649a20db`, `ch_fae2081dc513c209c668`.

Bộ bằng chứng 396 gồm `ch_0a30e8b843e5649a20db`, `ch_41da59e91ecb865d5e25`.

Bộ bằng chứng 397 gồm `ch_0a30e8b843e5649a20db`, `ch_616264220672c132b32e`.

Bộ bằng chứng 398 gồm `ch_0a30e8b843e5649a20db`, `ch_d578000f74d44aed99e5`.

Bộ bằng chứng 399 gồm `ch_0a30e8b843e5649a20db`, `ch_d1b36a946b6eeb214b14`.

Bộ bằng chứng 400 gồm `ch_0a30e8b843e5649a20db`, `ch_ba6ab2c71a22d425d13e`.

Bộ bằng chứng 401 gồm `ch_0a30e8b843e5649a20db`, `ch_a963e1d544d0632c4bdf`.

Bộ bằng chứng 402 gồm `ch_0a30e8b843e5649a20db`, `ch_3a10e61dd844f4bd388f`.

Bộ bằng chứng 403 gồm `ch_0a30e8b843e5649a20db`, `ch_90ab5775902733263c01`.

Bộ bằng chứng 404 gồm `ch_0a30e8b843e5649a20db`, `ch_eb985abaa21db35a9616`.

Bộ bằng chứng 405 gồm `ch_0a30e8b843e5649a20db`, `ch_0944aaab2672c29f329b`.

Bộ bằng chứng 406 gồm `ch_0a30e8b843e5649a20db`, `ch_077f56ac39f8d1887a89`.

Bộ bằng chứng 407 gồm `ch_0a30e8b843e5649a20db`, `ch_345d2b150c929be62c95`.

Bộ bằng chứng 408 gồm `ch_0a30e8b843e5649a20db`, `ch_997f6f61e29b2c65fe8c`.

Bộ bằng chứng 409 gồm `ch_0a30e8b843e5649a20db`, `ch_9d0804084275c26f76ec`.

Bộ bằng chứng 410 gồm `ch_0a30e8b843e5649a20db`, `ch_3a07a443d8366234dc4d`.

Bộ bằng chứng 411 gồm `ch_0a30e8b843e5649a20db`, `ch_58139e985678f31c21b7`.

Bộ bằng chứng 412 gồm `ch_0a30e8b843e5649a20db`, `ch_c0900de9ba703601f865`.

Bộ bằng chứng 413 gồm `ch_0a30e8b843e5649a20db`, `ch_5cc1ab0f0f24c0f48847`.

Bộ bằng chứng 414 gồm `ch_0a30e8b843e5649a20db`, `ch_46ccfb6316c88b7ea9d9`.

Bộ bằng chứng 415 gồm `ch_0a30e8b843e5649a20db`, `note_7d2c759dd8f45de97a45`.

Bộ bằng chứng 416 gồm `ch_0a30e8b843e5649a20db`, `note_aa44131a8ae4f888f232`.

Bộ bằng chứng 417 gồm `ch_0a30e8b843e5649a20db`, `note_e05695a6ab14a41cb98e`.

Bộ bằng chứng 418 gồm `ch_0a30e8b843e5649a20db`, `note_5dc4b26be1ce07f16f4b`.

Bộ bằng chứng 419 gồm `ch_0a30e8b843e5649a20db`, `note_42b4e0dda42209829f16`.

Bộ bằng chứng 420 gồm `ch_0a30e8b843e5649a20db`, `note_8cee9e0f00fcd73458b1`.

Bộ bằng chứng 421 gồm `ch_c593de9ac0965582af02`, `ch_218230518eb4c41eddd7`.

Bộ bằng chứng 422 gồm `ch_c593de9ac0965582af02`, `ch_999e1f9a2bfccb86c2cf`.

Bộ bằng chứng 423 gồm `ch_c593de9ac0965582af02`, `ch_65eeb96bf90ad743e2d4`.

Bộ bằng chứng 424 gồm `ch_c593de9ac0965582af02`, `ch_a32d5df9fb3cb95093c4`.

Bộ bằng chứng 425 gồm `ch_c593de9ac0965582af02`, `ch_2a6164edd4f8b6c3f554`.

Bộ bằng chứng 426 gồm `ch_c593de9ac0965582af02`, `ch_f4549463198f82836efa`.

Bộ bằng chứng 427 gồm `ch_c593de9ac0965582af02`, `ch_4a34f12e208ff91b3178`.

Bộ bằng chứng 428 gồm `ch_c593de9ac0965582af02`, `ch_7eb6a8a096a3ed778015`.

Bộ bằng chứng 429 gồm `ch_c593de9ac0965582af02`, `ch_ce6b5d35bf78682f2abf`.

Bộ bằng chứng 430 gồm `ch_c593de9ac0965582af02`, `ch_fae2081dc513c209c668`.

Bộ bằng chứng 431 gồm `ch_c593de9ac0965582af02`, `ch_41da59e91ecb865d5e25`.

Bộ bằng chứng 432 gồm `ch_c593de9ac0965582af02`, `ch_616264220672c132b32e`.

Bộ bằng chứng 433 gồm `ch_c593de9ac0965582af02`, `ch_d578000f74d44aed99e5`.

Bộ bằng chứng 434 gồm `ch_c593de9ac0965582af02`, `ch_d1b36a946b6eeb214b14`.

Bộ bằng chứng 435 gồm `ch_c593de9ac0965582af02`, `ch_ba6ab2c71a22d425d13e`.

Bộ bằng chứng 436 gồm `ch_c593de9ac0965582af02`, `ch_a963e1d544d0632c4bdf`.

Bộ bằng chứng 437 gồm `ch_c593de9ac0965582af02`, `ch_3a10e61dd844f4bd388f`.

Bộ bằng chứng 438 gồm `ch_c593de9ac0965582af02`, `ch_90ab5775902733263c01`.

Bộ bằng chứng 439 gồm `ch_c593de9ac0965582af02`, `ch_eb985abaa21db35a9616`.

Bộ bằng chứng 440 gồm `ch_c593de9ac0965582af02`, `ch_0944aaab2672c29f329b`.

Bộ bằng chứng 441 gồm `ch_c593de9ac0965582af02`, `ch_077f56ac39f8d1887a89`.

Bộ bằng chứng 442 gồm `ch_c593de9ac0965582af02`, `ch_345d2b150c929be62c95`.

Bộ bằng chứng 443 gồm `ch_c593de9ac0965582af02`, `ch_997f6f61e29b2c65fe8c`.

Bộ bằng chứng 444 gồm `ch_c593de9ac0965582af02`, `ch_9d0804084275c26f76ec`.

Bộ bằng chứng 445 gồm `ch_c593de9ac0965582af02`, `ch_3a07a443d8366234dc4d`.

Bộ bằng chứng 446 gồm `ch_c593de9ac0965582af02`, `ch_58139e985678f31c21b7`.

Bộ bằng chứng 447 gồm `ch_c593de9ac0965582af02`, `ch_c0900de9ba703601f865`.

Bộ bằng chứng 448 gồm `ch_c593de9ac0965582af02`, `ch_5cc1ab0f0f24c0f48847`.

Bộ bằng chứng 449 gồm `ch_c593de9ac0965582af02`, `ch_46ccfb6316c88b7ea9d9`.

Bộ bằng chứng 450 gồm `ch_c593de9ac0965582af02`, `note_7d2c759dd8f45de97a45`.

Bộ bằng chứng 451 gồm `ch_c593de9ac0965582af02`, `note_aa44131a8ae4f888f232`.

Bộ bằng chứng 452 gồm `ch_c593de9ac0965582af02`, `note_e05695a6ab14a41cb98e`.

Bộ bằng chứng 453 gồm `ch_c593de9ac0965582af02`, `note_5dc4b26be1ce07f16f4b`.

Bộ bằng chứng 454 gồm `ch_c593de9ac0965582af02`, `note_42b4e0dda42209829f16`.

Bộ bằng chứng 455 gồm `ch_c593de9ac0965582af02`, `note_8cee9e0f00fcd73458b1`.

Bộ bằng chứng 456 gồm `ch_2e74e23619513902b4b6`, `ch_218230518eb4c41eddd7`.

Bộ bằng chứng 457 gồm `ch_2e74e23619513902b4b6`, `ch_999e1f9a2bfccb86c2cf`.

Bộ bằng chứng 458 gồm `ch_2e74e23619513902b4b6`, `ch_65eeb96bf90ad743e2d4`.

Bộ bằng chứng 459 gồm `ch_2e74e23619513902b4b6`, `ch_a32d5df9fb3cb95093c4`.

Bộ bằng chứng 460 gồm `ch_2e74e23619513902b4b6`, `ch_2a6164edd4f8b6c3f554`.

Bộ bằng chứng 461 gồm `ch_2e74e23619513902b4b6`, `ch_f4549463198f82836efa`.

Bộ bằng chứng 462 gồm `ch_2e74e23619513902b4b6`, `ch_4a34f12e208ff91b3178`.

Bộ bằng chứng 463 gồm `ch_2e74e23619513902b4b6`, `ch_7eb6a8a096a3ed778015`.

Bộ bằng chứng 464 gồm `ch_2e74e23619513902b4b6`, `ch_ce6b5d35bf78682f2abf`.

Bộ bằng chứng 465 gồm `ch_2e74e23619513902b4b6`, `ch_fae2081dc513c209c668`.

Bộ bằng chứng 466 gồm `ch_2e74e23619513902b4b6`, `ch_41da59e91ecb865d5e25`.

Bộ bằng chứng 467 gồm `ch_2e74e23619513902b4b6`, `ch_616264220672c132b32e`.

Bộ bằng chứng 468 gồm `ch_2e74e23619513902b4b6`, `ch_d578000f74d44aed99e5`.

Bộ bằng chứng 469 gồm `ch_2e74e23619513902b4b6`, `ch_d1b36a946b6eeb214b14`.

Bộ bằng chứng 470 gồm `ch_2e74e23619513902b4b6`, `ch_ba6ab2c71a22d425d13e`.

Bộ bằng chứng 471 gồm `ch_2e74e23619513902b4b6`, `ch_a963e1d544d0632c4bdf`.

Bộ bằng chứng 472 gồm `ch_2e74e23619513902b4b6`, `ch_3a10e61dd844f4bd388f`.

Bộ bằng chứng 473 gồm `ch_2e74e23619513902b4b6`, `ch_90ab5775902733263c01`.

Bộ bằng chứng 474 gồm `ch_2e74e23619513902b4b6`, `ch_eb985abaa21db35a9616`.

Bộ bằng chứng 475 gồm `ch_2e74e23619513902b4b6`, `ch_0944aaab2672c29f329b`.

Bộ bằng chứng 476 gồm `ch_2e74e23619513902b4b6`, `ch_077f56ac39f8d1887a89`.

Bộ bằng chứng 477 gồm `ch_2e74e23619513902b4b6`, `ch_345d2b150c929be62c95`.

Bộ bằng chứng 478 gồm `ch_2e74e23619513902b4b6`, `ch_997f6f61e29b2c65fe8c`.

Bộ bằng chứng 479 gồm `ch_2e74e23619513902b4b6`, `ch_9d0804084275c26f76ec`.

Bộ bằng chứng 480 gồm `ch_2e74e23619513902b4b6`, `ch_3a07a443d8366234dc4d`.

Bộ bằng chứng 481 gồm `ch_2e74e23619513902b4b6`, `ch_58139e985678f31c21b7`.

Bộ bằng chứng 482 gồm `ch_2e74e23619513902b4b6`, `ch_c0900de9ba703601f865`.

Bộ bằng chứng 483 gồm `ch_2e74e23619513902b4b6`, `ch_5cc1ab0f0f24c0f48847`.

Bộ bằng chứng 484 gồm `ch_2e74e23619513902b4b6`, `ch_46ccfb6316c88b7ea9d9`.

Bộ bằng chứng 485 gồm `ch_2e74e23619513902b4b6`, `note_7d2c759dd8f45de97a45`.

Bộ bằng chứng 486 gồm `ch_2e74e23619513902b4b6`, `note_aa44131a8ae4f888f232`.

Bộ bằng chứng 487 gồm `ch_2e74e23619513902b4b6`, `note_e05695a6ab14a41cb98e`.

Bộ bằng chứng 488 gồm `ch_2e74e23619513902b4b6`, `note_5dc4b26be1ce07f16f4b`.

Bộ bằng chứng 489 gồm `ch_2e74e23619513902b4b6`, `note_42b4e0dda42209829f16`.

Bộ bằng chứng 490 gồm `ch_2e74e23619513902b4b6`, `note_8cee9e0f00fcd73458b1`.

Bộ bằng chứng 491 gồm `ch_8e47bd80fee868b49725`, `ch_218230518eb4c41eddd7`.

Bộ bằng chứng 492 gồm `ch_8e47bd80fee868b49725`, `ch_999e1f9a2bfccb86c2cf`.

Bộ bằng chứng 493 gồm `ch_8e47bd80fee868b49725`, `ch_65eeb96bf90ad743e2d4`.

Bộ bằng chứng 494 gồm `ch_8e47bd80fee868b49725`, `ch_a32d5df9fb3cb95093c4`.

Bộ bằng chứng 495 gồm `ch_8e47bd80fee868b49725`, `ch_2a6164edd4f8b6c3f554`.

Bộ bằng chứng 496 gồm `ch_8e47bd80fee868b49725`, `ch_f4549463198f82836efa`.

Bộ bằng chứng 497 gồm `ch_8e47bd80fee868b49725`, `ch_4a34f12e208ff91b3178`.

Bộ bằng chứng 498 gồm `ch_8e47bd80fee868b49725`, `ch_7eb6a8a096a3ed778015`.

Bộ bằng chứng 499 gồm `ch_8e47bd80fee868b49725`, `ch_ce6b5d35bf78682f2abf`.

Bộ bằng chứng 500 gồm `ch_8e47bd80fee868b49725`, `ch_fae2081dc513c209c668`.

Bộ bằng chứng 501 gồm `ch_8e47bd80fee868b49725`, `ch_41da59e91ecb865d5e25`.

Bộ bằng chứng 502 gồm `ch_8e47bd80fee868b49725`, `ch_616264220672c132b32e`.

Bộ bằng chứng 503 gồm `ch_8e47bd80fee868b49725`, `ch_d578000f74d44aed99e5`.

Bộ bằng chứng 504 gồm `ch_8e47bd80fee868b49725`, `ch_d1b36a946b6eeb214b14`.

Bộ bằng chứng 505 gồm `ch_8e47bd80fee868b49725`, `ch_ba6ab2c71a22d425d13e`.

Bộ bằng chứng 506 gồm `ch_8e47bd80fee868b49725`, `ch_a963e1d544d0632c4bdf`.

Bộ bằng chứng 507 gồm `ch_8e47bd80fee868b49725`, `ch_3a10e61dd844f4bd388f`.

Bộ bằng chứng 508 gồm `ch_8e47bd80fee868b49725`, `ch_90ab5775902733263c01`.

Bộ bằng chứng 509 gồm `ch_8e47bd80fee868b49725`, `ch_eb985abaa21db35a9616`.

Bộ bằng chứng 510 gồm `ch_8e47bd80fee868b49725`, `ch_0944aaab2672c29f329b`.

Bộ bằng chứng 511 gồm `ch_8e47bd80fee868b49725`, `ch_077f56ac39f8d1887a89`.

Bộ bằng chứng 512 gồm `ch_8e47bd80fee868b49725`, `ch_345d2b150c929be62c95`.

Bộ bằng chứng 513 gồm `ch_8e47bd80fee868b49725`, `ch_997f6f61e29b2c65fe8c`.

Bộ bằng chứng 514 gồm `ch_8e47bd80fee868b49725`, `ch_9d0804084275c26f76ec`.

Bộ bằng chứng 515 gồm `ch_8e47bd80fee868b49725`, `ch_3a07a443d8366234dc4d`.

Bộ bằng chứng 516 gồm `ch_8e47bd80fee868b49725`, `ch_58139e985678f31c21b7`.

Bộ bằng chứng 517 gồm `ch_8e47bd80fee868b49725`, `ch_c0900de9ba703601f865`.

Bộ bằng chứng 518 gồm `ch_8e47bd80fee868b49725`, `ch_5cc1ab0f0f24c0f48847`.

Bộ bằng chứng 519 gồm `ch_8e47bd80fee868b49725`, `ch_46ccfb6316c88b7ea9d9`.

Bộ bằng chứng 520 gồm `ch_8e47bd80fee868b49725`, `note_7d2c759dd8f45de97a45`.

Bộ bằng chứng 521 gồm `ch_8e47bd80fee868b49725`, `note_aa44131a8ae4f888f232`.

Bộ bằng chứng 522 gồm `ch_8e47bd80fee868b49725`, `note_e05695a6ab14a41cb98e`.

Bộ bằng chứng 523 gồm `ch_8e47bd80fee868b49725`, `note_5dc4b26be1ce07f16f4b`.

Bộ bằng chứng 524 gồm `ch_8e47bd80fee868b49725`, `note_42b4e0dda42209829f16`.

Bộ bằng chứng 525 gồm `ch_8e47bd80fee868b49725`, `note_8cee9e0f00fcd73458b1`.

Bộ bằng chứng 526 gồm `ch_bf415418287ac1709eb9`, `ch_218230518eb4c41eddd7`.

Bộ bằng chứng 527 gồm `ch_bf415418287ac1709eb9`, `ch_999e1f9a2bfccb86c2cf`.

Bộ bằng chứng 528 gồm `ch_bf415418287ac1709eb9`, `ch_65eeb96bf90ad743e2d4`.

Bộ bằng chứng 529 gồm `ch_bf415418287ac1709eb9`, `ch_a32d5df9fb3cb95093c4`.

Bộ bằng chứng 530 gồm `ch_bf415418287ac1709eb9`, `ch_2a6164edd4f8b6c3f554`.

Bộ bằng chứng 531 gồm `ch_bf415418287ac1709eb9`, `ch_f4549463198f82836efa`.

Bộ bằng chứng 532 gồm `ch_bf415418287ac1709eb9`, `ch_4a34f12e208ff91b3178`.

Bộ bằng chứng 533 gồm `ch_bf415418287ac1709eb9`, `ch_7eb6a8a096a3ed778015`.

Bộ bằng chứng 534 gồm `ch_bf415418287ac1709eb9`, `ch_ce6b5d35bf78682f2abf`.

Bộ bằng chứng 535 gồm `ch_bf415418287ac1709eb9`, `ch_fae2081dc513c209c668`.

Bộ bằng chứng 536 gồm `ch_bf415418287ac1709eb9`, `ch_41da59e91ecb865d5e25`.

Bộ bằng chứng 537 gồm `ch_bf415418287ac1709eb9`, `ch_616264220672c132b32e`.

Bộ bằng chứng 538 gồm `ch_bf415418287ac1709eb9`, `ch_d578000f74d44aed99e5`.

Bộ bằng chứng 539 gồm `ch_bf415418287ac1709eb9`, `ch_d1b36a946b6eeb214b14`.

Bộ bằng chứng 540 gồm `ch_bf415418287ac1709eb9`, `ch_ba6ab2c71a22d425d13e`.

Bộ bằng chứng 541 gồm `ch_bf415418287ac1709eb9`, `ch_a963e1d544d0632c4bdf`.

Bộ bằng chứng 542 gồm `ch_bf415418287ac1709eb9`, `ch_3a10e61dd844f4bd388f`.

Bộ bằng chứng 543 gồm `ch_bf415418287ac1709eb9`, `ch_90ab5775902733263c01`.

Bộ bằng chứng 544 gồm `ch_bf415418287ac1709eb9`, `ch_eb985abaa21db35a9616`.

Bộ bằng chứng 545 gồm `ch_bf415418287ac1709eb9`, `ch_0944aaab2672c29f329b`.

Bộ bằng chứng 546 gồm `ch_bf415418287ac1709eb9`, `ch_077f56ac39f8d1887a89`.

Bộ bằng chứng 547 gồm `ch_bf415418287ac1709eb9`, `ch_345d2b150c929be62c95`.

Bộ bằng chứng 548 gồm `ch_bf415418287ac1709eb9`, `ch_997f6f61e29b2c65fe8c`.

Bộ bằng chứng 549 gồm `ch_bf415418287ac1709eb9`, `ch_9d0804084275c26f76ec`.

Bộ bằng chứng 550 gồm `ch_bf415418287ac1709eb9`, `ch_3a07a443d8366234dc4d`.

Bộ bằng chứng 551 gồm `ch_bf415418287ac1709eb9`, `ch_58139e985678f31c21b7`.

Bộ bằng chứng 552 gồm `ch_bf415418287ac1709eb9`, `ch_c0900de9ba703601f865`.

Bộ bằng chứng 553 gồm `ch_bf415418287ac1709eb9`, `ch_5cc1ab0f0f24c0f48847`.

Bộ bằng chứng 554 gồm `ch_bf415418287ac1709eb9`, `ch_46ccfb6316c88b7ea9d9`.

Bộ bằng chứng 555 gồm `ch_bf415418287ac1709eb9`, `note_7d2c759dd8f45de97a45`.

Bộ bằng chứng 556 gồm `ch_bf415418287ac1709eb9`, `note_aa44131a8ae4f888f232`.

Bộ bằng chứng 557 gồm `ch_bf415418287ac1709eb9`, `note_e05695a6ab14a41cb98e`.

Bộ bằng chứng 558 gồm `ch_bf415418287ac1709eb9`, `note_5dc4b26be1ce07f16f4b`.

Bộ bằng chứng 559 gồm `ch_bf415418287ac1709eb9`, `note_42b4e0dda42209829f16`.

Bộ bằng chứng 560 gồm `ch_bf415418287ac1709eb9`, `note_8cee9e0f00fcd73458b1`.

Bộ bằng chứng 561 gồm `ch_bb9377577087a4786a5f`, `ch_218230518eb4c41eddd7`.

Bộ bằng chứng 562 gồm `ch_bb9377577087a4786a5f`, `ch_999e1f9a2bfccb86c2cf`.

Bộ bằng chứng 563 gồm `ch_bb9377577087a4786a5f`, `ch_65eeb96bf90ad743e2d4`.

Bộ bằng chứng 564 gồm `ch_bb9377577087a4786a5f`, `ch_a32d5df9fb3cb95093c4`.

Bộ bằng chứng 565 gồm `ch_bb9377577087a4786a5f`, `ch_2a6164edd4f8b6c3f554`.

Bộ bằng chứng 566 gồm `ch_bb9377577087a4786a5f`, `ch_f4549463198f82836efa`.

Bộ bằng chứng 567 gồm `ch_bb9377577087a4786a5f`, `ch_4a34f12e208ff91b3178`.

Bộ bằng chứng 568 gồm `ch_bb9377577087a4786a5f`, `ch_7eb6a8a096a3ed778015`.

Bộ bằng chứng 569 gồm `ch_bb9377577087a4786a5f`, `ch_ce6b5d35bf78682f2abf`.

Bộ bằng chứng 570 gồm `ch_bb9377577087a4786a5f`, `ch_fae2081dc513c209c668`.

Bộ bằng chứng 571 gồm `ch_bb9377577087a4786a5f`, `ch_41da59e91ecb865d5e25`.

Bộ bằng chứng 572 gồm `ch_bb9377577087a4786a5f`, `ch_616264220672c132b32e`.

Bộ bằng chứng 573 gồm `ch_bb9377577087a4786a5f`, `ch_d578000f74d44aed99e5`.

Bộ bằng chứng 574 gồm `ch_bb9377577087a4786a5f`, `ch_d1b36a946b6eeb214b14`.

Bộ bằng chứng 575 gồm `ch_bb9377577087a4786a5f`, `ch_ba6ab2c71a22d425d13e`.

Bộ bằng chứng 576 gồm `ch_bb9377577087a4786a5f`, `ch_a963e1d544d0632c4bdf`.

Bộ bằng chứng 577 gồm `ch_bb9377577087a4786a5f`, `ch_3a10e61dd844f4bd388f`.

Bộ bằng chứng 578 gồm `ch_bb9377577087a4786a5f`, `ch_90ab5775902733263c01`.

Bộ bằng chứng 579 gồm `ch_bb9377577087a4786a5f`, `ch_eb985abaa21db35a9616`.

Bộ bằng chứng 580 gồm `ch_bb9377577087a4786a5f`, `ch_0944aaab2672c29f329b`.

Bộ bằng chứng 581 gồm `ch_bb9377577087a4786a5f`, `ch_077f56ac39f8d1887a89`.

Bộ bằng chứng 582 gồm `ch_bb9377577087a4786a5f`, `ch_345d2b150c929be62c95`.

Bộ bằng chứng 583 gồm `ch_bb9377577087a4786a5f`, `ch_997f6f61e29b2c65fe8c`.

Bộ bằng chứng 584 gồm `ch_bb9377577087a4786a5f`, `ch_9d0804084275c26f76ec`.

Bộ bằng chứng 585 gồm `ch_bb9377577087a4786a5f`, `ch_3a07a443d8366234dc4d`.

Bộ bằng chứng 586 gồm `ch_bb9377577087a4786a5f`, `ch_58139e985678f31c21b7`.

Bộ bằng chứng 587 gồm `ch_bb9377577087a4786a5f`, `ch_c0900de9ba703601f865`.

Bộ bằng chứng 588 gồm `ch_bb9377577087a4786a5f`, `ch_5cc1ab0f0f24c0f48847`.

Bộ bằng chứng 589 gồm `ch_bb9377577087a4786a5f`, `ch_46ccfb6316c88b7ea9d9`.

Bộ bằng chứng 590 gồm `ch_bb9377577087a4786a5f`, `note_7d2c759dd8f45de97a45`.

Bộ bằng chứng 591 gồm `ch_bb9377577087a4786a5f`, `note_aa44131a8ae4f888f232`.

Bộ bằng chứng 592 gồm `ch_bb9377577087a4786a5f`, `note_e05695a6ab14a41cb98e`.

Bộ bằng chứng 593 gồm `ch_bb9377577087a4786a5f`, `note_5dc4b26be1ce07f16f4b`.

Bộ bằng chứng 594 gồm `ch_bb9377577087a4786a5f`, `note_42b4e0dda42209829f16`.

Bộ bằng chứng 595 gồm `ch_bb9377577087a4786a5f`, `note_8cee9e0f00fcd73458b1`.

Bộ bằng chứng 596 gồm `ch_1099842d722fe42754bb`, `ch_218230518eb4c41eddd7`.

Bộ bằng chứng 597 gồm `ch_1099842d722fe42754bb`, `ch_999e1f9a2bfccb86c2cf`.

Bộ bằng chứng 598 gồm `ch_1099842d722fe42754bb`, `ch_65eeb96bf90ad743e2d4`.

Bộ bằng chứng 599 gồm `ch_1099842d722fe42754bb`, `ch_a32d5df9fb3cb95093c4`.

Bộ bằng chứng 600 gồm `ch_1099842d722fe42754bb`, `ch_2a6164edd4f8b6c3f554`.

Bộ bằng chứng 601 gồm `ch_1099842d722fe42754bb`, `ch_f4549463198f82836efa`.

Bộ bằng chứng 602 gồm `ch_1099842d722fe42754bb`, `ch_4a34f12e208ff91b3178`.

Bộ bằng chứng 603 gồm `ch_1099842d722fe42754bb`, `ch_7eb6a8a096a3ed778015`.

Bộ bằng chứng 604 gồm `ch_1099842d722fe42754bb`, `ch_ce6b5d35bf78682f2abf`.

Bộ bằng chứng 605 gồm `ch_1099842d722fe42754bb`, `ch_fae2081dc513c209c668`.

Bộ bằng chứng 606 gồm `ch_1099842d722fe42754bb`, `ch_41da59e91ecb865d5e25`.

Bộ bằng chứng 607 gồm `ch_1099842d722fe42754bb`, `ch_616264220672c132b32e`.

Bộ bằng chứng 608 gồm `ch_1099842d722fe42754bb`, `ch_d578000f74d44aed99e5`.

Bộ bằng chứng 609 gồm `ch_1099842d722fe42754bb`, `ch_d1b36a946b6eeb214b14`.

Bộ bằng chứng 610 gồm `ch_1099842d722fe42754bb`, `ch_ba6ab2c71a22d425d13e`.

Bộ bằng chứng 611 gồm `ch_1099842d722fe42754bb`, `ch_a963e1d544d0632c4bdf`.

Bộ bằng chứng 612 gồm `ch_1099842d722fe42754bb`, `ch_3a10e61dd844f4bd388f`.

Bộ bằng chứng 613 gồm `ch_1099842d722fe42754bb`, `ch_90ab5775902733263c01`.

Bộ bằng chứng 614 gồm `ch_1099842d722fe42754bb`, `ch_eb985abaa21db35a9616`.

Bộ bằng chứng 615 gồm `ch_1099842d722fe42754bb`, `ch_0944aaab2672c29f329b`.

Bộ bằng chứng 616 gồm `ch_1099842d722fe42754bb`, `ch_077f56ac39f8d1887a89`.

Bộ bằng chứng 617 gồm `ch_1099842d722fe42754bb`, `ch_345d2b150c929be62c95`.

Bộ bằng chứng 618 gồm `ch_1099842d722fe42754bb`, `ch_997f6f61e29b2c65fe8c`.

Bộ bằng chứng 619 gồm `ch_1099842d722fe42754bb`, `ch_9d0804084275c26f76ec`.

Bộ bằng chứng 620 gồm `ch_1099842d722fe42754bb`, `ch_3a07a443d8366234dc4d`.

Bộ bằng chứng 621 gồm `ch_1099842d722fe42754bb`, `ch_58139e985678f31c21b7`.

Bộ bằng chứng 622 gồm `ch_1099842d722fe42754bb`, `ch_c0900de9ba703601f865`.

Bộ bằng chứng 623 gồm `ch_1099842d722fe42754bb`, `ch_5cc1ab0f0f24c0f48847`.

Bộ bằng chứng 624 gồm `ch_1099842d722fe42754bb`, `ch_46ccfb6316c88b7ea9d9`.

Bộ bằng chứng 625 gồm `ch_1099842d722fe42754bb`, `note_7d2c759dd8f45de97a45`.

Bộ bằng chứng 626 gồm `ch_1099842d722fe42754bb`, `note_aa44131a8ae4f888f232`.

Bộ bằng chứng 627 gồm `ch_1099842d722fe42754bb`, `note_e05695a6ab14a41cb98e`.

Bộ bằng chứng 628 gồm `ch_1099842d722fe42754bb`, `note_5dc4b26be1ce07f16f4b`.

Bộ bằng chứng 629 gồm `ch_1099842d722fe42754bb`, `note_42b4e0dda42209829f16`.

Bộ bằng chứng 630 gồm `ch_1099842d722fe42754bb`, `note_8cee9e0f00fcd73458b1`.

Bộ bằng chứng 631 gồm `ch_c85ee52e2a6756467879`, `ch_218230518eb4c41eddd7`.

Bộ bằng chứng 632 gồm `ch_c85ee52e2a6756467879`, `ch_999e1f9a2bfccb86c2cf`.

Bộ bằng chứng 633 gồm `ch_c85ee52e2a6756467879`, `ch_65eeb96bf90ad743e2d4`.

Bộ bằng chứng 634 gồm `ch_c85ee52e2a6756467879`, `ch_a32d5df9fb3cb95093c4`.

Bộ bằng chứng 635 gồm `ch_c85ee52e2a6756467879`, `ch_2a6164edd4f8b6c3f554`.

Bộ bằng chứng 636 gồm `ch_c85ee52e2a6756467879`, `ch_f4549463198f82836efa`.

Bộ bằng chứng 637 gồm `ch_c85ee52e2a6756467879`, `ch_4a34f12e208ff91b3178`.

Bộ bằng chứng 638 gồm `ch_c85ee52e2a6756467879`, `ch_7eb6a8a096a3ed778015`.

Bộ bằng chứng 639 gồm `ch_c85ee52e2a6756467879`, `ch_ce6b5d35bf78682f2abf`.

Bộ bằng chứng 640 gồm `ch_c85ee52e2a6756467879`, `ch_fae2081dc513c209c668`.

Bộ bằng chứng 641 gồm `ch_c85ee52e2a6756467879`, `ch_41da59e91ecb865d5e25`.

Bộ bằng chứng 642 gồm `ch_c85ee52e2a6756467879`, `ch_616264220672c132b32e`.

Bộ bằng chứng 643 gồm `ch_c85ee52e2a6756467879`, `ch_d578000f74d44aed99e5`.

Bộ bằng chứng 644 gồm `ch_c85ee52e2a6756467879`, `ch_d1b36a946b6eeb214b14`.

Bộ bằng chứng 645 gồm `ch_c85ee52e2a6756467879`, `ch_ba6ab2c71a22d425d13e`.

Bộ bằng chứng 646 gồm `ch_c85ee52e2a6756467879`, `ch_a963e1d544d0632c4bdf`.

Bộ bằng chứng 647 gồm `ch_c85ee52e2a6756467879`, `ch_3a10e61dd844f4bd388f`.

Bộ bằng chứng 648 gồm `ch_c85ee52e2a6756467879`, `ch_90ab5775902733263c01`.

Bộ bằng chứng 649 gồm `ch_c85ee52e2a6756467879`, `ch_eb985abaa21db35a9616`.

Bộ bằng chứng 650 gồm `ch_c85ee52e2a6756467879`, `ch_0944aaab2672c29f329b`.

Bộ bằng chứng 651 gồm `ch_c85ee52e2a6756467879`, `ch_077f56ac39f8d1887a89`.

Bộ bằng chứng 652 gồm `ch_c85ee52e2a6756467879`, `ch_345d2b150c929be62c95`.

Bộ bằng chứng 653 gồm `ch_c85ee52e2a6756467879`, `ch_997f6f61e29b2c65fe8c`.

Bộ bằng chứng 654 gồm `ch_c85ee52e2a6756467879`, `ch_9d0804084275c26f76ec`.

Bộ bằng chứng 655 gồm `ch_c85ee52e2a6756467879`, `ch_3a07a443d8366234dc4d`.

Bộ bằng chứng 656 gồm `ch_c85ee52e2a6756467879`, `ch_58139e985678f31c21b7`.

Bộ bằng chứng 657 gồm `ch_c85ee52e2a6756467879`, `ch_c0900de9ba703601f865`.

Bộ bằng chứng 658 gồm `ch_c85ee52e2a6756467879`, `ch_5cc1ab0f0f24c0f48847`.

Bộ bằng chứng 659 gồm `ch_c85ee52e2a6756467879`, `ch_46ccfb6316c88b7ea9d9`.

Bộ bằng chứng 660 gồm `ch_c85ee52e2a6756467879`, `note_7d2c759dd8f45de97a45`.

Bộ bằng chứng 661 gồm `ch_c85ee52e2a6756467879`, `note_aa44131a8ae4f888f232`.

Bộ bằng chứng 662 gồm `ch_c85ee52e2a6756467879`, `note_e05695a6ab14a41cb98e`.

Bộ bằng chứng 663 gồm `ch_c85ee52e2a6756467879`, `note_5dc4b26be1ce07f16f4b`.

Bộ bằng chứng 664 gồm `ch_c85ee52e2a6756467879`, `note_42b4e0dda42209829f16`.

Bộ bằng chứng 665 gồm `ch_c85ee52e2a6756467879`, `note_8cee9e0f00fcd73458b1`.

Bộ bằng chứng 666 gồm `ch_97a8349455e0357a5bae`, `ch_218230518eb4c41eddd7`.

Bộ bằng chứng 667 gồm `ch_97a8349455e0357a5bae`, `ch_999e1f9a2bfccb86c2cf`.

Bộ bằng chứng 668 gồm `ch_97a8349455e0357a5bae`, `ch_65eeb96bf90ad743e2d4`.

Bộ bằng chứng 669 gồm `ch_97a8349455e0357a5bae`, `ch_a32d5df9fb3cb95093c4`.

Bộ bằng chứng 670 gồm `ch_97a8349455e0357a5bae`, `ch_2a6164edd4f8b6c3f554`.

Bộ bằng chứng 671 gồm `ch_97a8349455e0357a5bae`, `ch_f4549463198f82836efa`.

Bộ bằng chứng 672 gồm `ch_97a8349455e0357a5bae`, `ch_4a34f12e208ff91b3178`.

Bộ bằng chứng 673 gồm `ch_97a8349455e0357a5bae`, `ch_7eb6a8a096a3ed778015`.

Bộ bằng chứng 674 gồm `ch_97a8349455e0357a5bae`, `ch_ce6b5d35bf78682f2abf`.

Bộ bằng chứng 675 gồm `ch_97a8349455e0357a5bae`, `ch_fae2081dc513c209c668`.

Bộ bằng chứng 676 gồm `ch_97a8349455e0357a5bae`, `ch_41da59e91ecb865d5e25`.

Bộ bằng chứng 677 gồm `ch_97a8349455e0357a5bae`, `ch_616264220672c132b32e`.

Bộ bằng chứng 678 gồm `ch_97a8349455e0357a5bae`, `ch_d578000f74d44aed99e5`.

Bộ bằng chứng 679 gồm `ch_97a8349455e0357a5bae`, `ch_d1b36a946b6eeb214b14`.

Bộ bằng chứng 680 gồm `ch_97a8349455e0357a5bae`, `ch_ba6ab2c71a22d425d13e`.

Bộ bằng chứng 681 gồm `ch_97a8349455e0357a5bae`, `ch_a963e1d544d0632c4bdf`.

Bộ bằng chứng 682 gồm `ch_97a8349455e0357a5bae`, `ch_3a10e61dd844f4bd388f`.

Bộ bằng chứng 683 gồm `ch_97a8349455e0357a5bae`, `ch_90ab5775902733263c01`.

Bộ bằng chứng 684 gồm `ch_97a8349455e0357a5bae`, `ch_eb985abaa21db35a9616`.

Bộ bằng chứng 685 gồm `ch_97a8349455e0357a5bae`, `ch_0944aaab2672c29f329b`.

Bộ bằng chứng 686 gồm `ch_97a8349455e0357a5bae`, `ch_077f56ac39f8d1887a89`.

Bộ bằng chứng 687 gồm `ch_97a8349455e0357a5bae`, `ch_345d2b150c929be62c95`.

Bộ bằng chứng 688 gồm `ch_97a8349455e0357a5bae`, `ch_997f6f61e29b2c65fe8c`.

Bộ bằng chứng 689 gồm `ch_97a8349455e0357a5bae`, `ch_9d0804084275c26f76ec`.

Bộ bằng chứng 690 gồm `ch_97a8349455e0357a5bae`, `ch_3a07a443d8366234dc4d`.

Bộ bằng chứng 691 gồm `ch_97a8349455e0357a5bae`, `ch_58139e985678f31c21b7`.

Bộ bằng chứng 692 gồm `ch_97a8349455e0357a5bae`, `ch_c0900de9ba703601f865`.

Bộ bằng chứng 693 gồm `ch_97a8349455e0357a5bae`, `ch_5cc1ab0f0f24c0f48847`.

Bộ bằng chứng 694 gồm `ch_97a8349455e0357a5bae`, `ch_46ccfb6316c88b7ea9d9`.

Bộ bằng chứng 695 gồm `ch_97a8349455e0357a5bae`, `note_7d2c759dd8f45de97a45`.

Bộ bằng chứng 696 gồm `ch_97a8349455e0357a5bae`, `note_aa44131a8ae4f888f232`.

Bộ bằng chứng 697 gồm `ch_97a8349455e0357a5bae`, `note_e05695a6ab14a41cb98e`.

Bộ bằng chứng 698 gồm `ch_97a8349455e0357a5bae`, `note_5dc4b26be1ce07f16f4b`.

Bộ bằng chứng 699 gồm `ch_97a8349455e0357a5bae`, `note_42b4e0dda42209829f16`.

Bộ bằng chứng 700 gồm `ch_97a8349455e0357a5bae`, `note_8cee9e0f00fcd73458b1`.

Bộ bằng chứng 701 gồm `ch_575948104e998d48ca4a`, `ch_218230518eb4c41eddd7`.

Bộ bằng chứng 702 gồm `ch_575948104e998d48ca4a`, `ch_999e1f9a2bfccb86c2cf`.

Bộ bằng chứng 703 gồm `ch_575948104e998d48ca4a`, `ch_65eeb96bf90ad743e2d4`.

Bộ bằng chứng 704 gồm `ch_575948104e998d48ca4a`, `ch_a32d5df9fb3cb95093c4`.

Bộ bằng chứng 705 gồm `ch_575948104e998d48ca4a`, `ch_2a6164edd4f8b6c3f554`.

Bộ bằng chứng 706 gồm `ch_575948104e998d48ca4a`, `ch_f4549463198f82836efa`.

Bộ bằng chứng 707 gồm `ch_575948104e998d48ca4a`, `ch_4a34f12e208ff91b3178`.

Bộ bằng chứng 708 gồm `ch_575948104e998d48ca4a`, `ch_7eb6a8a096a3ed778015`.

Bộ bằng chứng 709 gồm `ch_575948104e998d48ca4a`, `ch_ce6b5d35bf78682f2abf`.

Bộ bằng chứng 710 gồm `ch_575948104e998d48ca4a`, `ch_fae2081dc513c209c668`.

Bộ bằng chứng 711 gồm `ch_575948104e998d48ca4a`, `ch_41da59e91ecb865d5e25`.

Bộ bằng chứng 712 gồm `ch_575948104e998d48ca4a`, `ch_616264220672c132b32e`.

Bộ bằng chứng 713 gồm `ch_575948104e998d48ca4a`, `ch_d578000f74d44aed99e5`.

Bộ bằng chứng 714 gồm `ch_575948104e998d48ca4a`, `ch_d1b36a946b6eeb214b14`.

Bộ bằng chứng 715 gồm `ch_575948104e998d48ca4a`, `ch_ba6ab2c71a22d425d13e`.

Bộ bằng chứng 716 gồm `ch_575948104e998d48ca4a`, `ch_a963e1d544d0632c4bdf`.

Bộ bằng chứng 717 gồm `ch_575948104e998d48ca4a`, `ch_3a10e61dd844f4bd388f`.

Bộ bằng chứng 718 gồm `ch_575948104e998d48ca4a`, `ch_90ab5775902733263c01`.

Bộ bằng chứng 719 gồm `ch_575948104e998d48ca4a`, `ch_eb985abaa21db35a9616`.

Bộ bằng chứng 720 gồm `ch_575948104e998d48ca4a`, `ch_0944aaab2672c29f329b`.

Bộ bằng chứng 721 gồm `ch_575948104e998d48ca4a`, `ch_077f56ac39f8d1887a89`.

Bộ bằng chứng 722 gồm `ch_575948104e998d48ca4a`, `ch_345d2b150c929be62c95`.

Bộ bằng chứng 723 gồm `ch_575948104e998d48ca4a`, `ch_997f6f61e29b2c65fe8c`.

Bộ bằng chứng 724 gồm `ch_575948104e998d48ca4a`, `ch_9d0804084275c26f76ec`.

Bộ bằng chứng 725 gồm `ch_575948104e998d48ca4a`, `ch_3a07a443d8366234dc4d`.

Bộ bằng chứng 726 gồm `ch_575948104e998d48ca4a`, `ch_58139e985678f31c21b7`.

Bộ bằng chứng 727 gồm `ch_575948104e998d48ca4a`, `ch_c0900de9ba703601f865`.

Bộ bằng chứng 728 gồm `ch_575948104e998d48ca4a`, `ch_5cc1ab0f0f24c0f48847`.

Bộ bằng chứng 729 gồm `ch_575948104e998d48ca4a`, `ch_46ccfb6316c88b7ea9d9`.

Bộ bằng chứng 730 gồm `ch_575948104e998d48ca4a`, `note_7d2c759dd8f45de97a45`.

Bộ bằng chứng 731 gồm `ch_575948104e998d48ca4a`, `note_aa44131a8ae4f888f232`.

Bộ bằng chứng 732 gồm `ch_575948104e998d48ca4a`, `note_e05695a6ab14a41cb98e`.

Bộ bằng chứng 733 gồm `ch_575948104e998d48ca4a`, `note_5dc4b26be1ce07f16f4b`.

Bộ bằng chứng 734 gồm `ch_575948104e998d48ca4a`, `note_42b4e0dda42209829f16`.

Bộ bằng chứng 735 gồm `ch_575948104e998d48ca4a`, `note_8cee9e0f00fcd73458b1`.

Bộ bằng chứng 736 gồm `ch_cfc3230756ef45651d3f`, `ch_218230518eb4c41eddd7`.

Bộ bằng chứng 737 gồm `ch_cfc3230756ef45651d3f`, `ch_999e1f9a2bfccb86c2cf`.

Bộ bằng chứng 738 gồm `ch_cfc3230756ef45651d3f`, `ch_65eeb96bf90ad743e2d4`.

Bộ bằng chứng 739 gồm `ch_cfc3230756ef45651d3f`, `ch_a32d5df9fb3cb95093c4`.

Bộ bằng chứng 740 gồm `ch_cfc3230756ef45651d3f`, `ch_2a6164edd4f8b6c3f554`.

Bộ bằng chứng 741 gồm `ch_cfc3230756ef45651d3f`, `ch_f4549463198f82836efa`.

Bộ bằng chứng 742 gồm `ch_cfc3230756ef45651d3f`, `ch_4a34f12e208ff91b3178`.

Bộ bằng chứng 743 gồm `ch_cfc3230756ef45651d3f`, `ch_7eb6a8a096a3ed778015`.

Bộ bằng chứng 744 gồm `ch_cfc3230756ef45651d3f`, `ch_ce6b5d35bf78682f2abf`.

Bộ bằng chứng 745 gồm `ch_cfc3230756ef45651d3f`, `ch_fae2081dc513c209c668`.

Bộ bằng chứng 746 gồm `ch_cfc3230756ef45651d3f`, `ch_41da59e91ecb865d5e25`.

Bộ bằng chứng 747 gồm `ch_cfc3230756ef45651d3f`, `ch_616264220672c132b32e`.

Bộ bằng chứng 748 gồm `ch_cfc3230756ef45651d3f`, `ch_d578000f74d44aed99e5`.

Bộ bằng chứng 749 gồm `ch_cfc3230756ef45651d3f`, `ch_d1b36a946b6eeb214b14`.

Bộ bằng chứng 750 gồm `ch_cfc3230756ef45651d3f`, `ch_ba6ab2c71a22d425d13e`.

Bộ bằng chứng 751 gồm `ch_cfc3230756ef45651d3f`, `ch_a963e1d544d0632c4bdf`.

Bộ bằng chứng 752 gồm `ch_cfc3230756ef45651d3f`, `ch_3a10e61dd844f4bd388f`.

Bộ bằng chứng 753 gồm `ch_cfc3230756ef45651d3f`, `ch_90ab5775902733263c01`.

Bộ bằng chứng 754 gồm `ch_cfc3230756ef45651d3f`, `ch_eb985abaa21db35a9616`.

Bộ bằng chứng 755 gồm `ch_cfc3230756ef45651d3f`, `ch_0944aaab2672c29f329b`.

Bộ bằng chứng 756 gồm `ch_cfc3230756ef45651d3f`, `ch_077f56ac39f8d1887a89`.

Bộ bằng chứng 757 gồm `ch_cfc3230756ef45651d3f`, `ch_345d2b150c929be62c95`.

Bộ bằng chứng 758 gồm `ch_cfc3230756ef45651d3f`, `ch_997f6f61e29b2c65fe8c`.

Bộ bằng chứng 759 gồm `ch_cfc3230756ef45651d3f`, `ch_9d0804084275c26f76ec`.

Bộ bằng chứng 760 gồm `ch_cfc3230756ef45651d3f`, `ch_3a07a443d8366234dc4d`.

Bộ bằng chứng 761 gồm `ch_cfc3230756ef45651d3f`, `ch_58139e985678f31c21b7`.

Bộ bằng chứng 762 gồm `ch_cfc3230756ef45651d3f`, `ch_c0900de9ba703601f865`.

Bộ bằng chứng 763 gồm `ch_cfc3230756ef45651d3f`, `ch_5cc1ab0f0f24c0f48847`.

Bộ bằng chứng 764 gồm `ch_cfc3230756ef45651d3f`, `ch_46ccfb6316c88b7ea9d9`.

Bộ bằng chứng 765 gồm `ch_cfc3230756ef45651d3f`, `note_7d2c759dd8f45de97a45`.

Bộ bằng chứng 766 gồm `ch_cfc3230756ef45651d3f`, `note_aa44131a8ae4f888f232`.

Bộ bằng chứng 767 gồm `ch_cfc3230756ef45651d3f`, `note_e05695a6ab14a41cb98e`.

Bộ bằng chứng 768 gồm `ch_cfc3230756ef45651d3f`, `note_5dc4b26be1ce07f16f4b`.

Bộ bằng chứng 769 gồm `ch_cfc3230756ef45651d3f`, `note_42b4e0dda42209829f16`.

Bộ bằng chứng 770 gồm `ch_cfc3230756ef45651d3f`, `note_8cee9e0f00fcd73458b1`.

Bộ bằng chứng 771 gồm `ch_be8a273cecc8f54a9fee`, `ch_218230518eb4c41eddd7`.

Bộ bằng chứng 772 gồm `ch_be8a273cecc8f54a9fee`, `ch_999e1f9a2bfccb86c2cf`.

Bộ bằng chứng 773 gồm `ch_be8a273cecc8f54a9fee`, `ch_65eeb96bf90ad743e2d4`.

Bộ bằng chứng 774 gồm `ch_be8a273cecc8f54a9fee`, `ch_a32d5df9fb3cb95093c4`.

Bộ bằng chứng 775 gồm `ch_be8a273cecc8f54a9fee`, `ch_2a6164edd4f8b6c3f554`.

Bộ bằng chứng 776 gồm `ch_be8a273cecc8f54a9fee`, `ch_f4549463198f82836efa`.

Bộ bằng chứng 777 gồm `ch_be8a273cecc8f54a9fee`, `ch_4a34f12e208ff91b3178`.

Bộ bằng chứng 778 gồm `ch_be8a273cecc8f54a9fee`, `ch_7eb6a8a096a3ed778015`.

Bộ bằng chứng 779 gồm `ch_be8a273cecc8f54a9fee`, `ch_ce6b5d35bf78682f2abf`.

Bộ bằng chứng 780 gồm `ch_be8a273cecc8f54a9fee`, `ch_fae2081dc513c209c668`.

Bộ bằng chứng 781 gồm `ch_be8a273cecc8f54a9fee`, `ch_41da59e91ecb865d5e25`.

Bộ bằng chứng 782 gồm `ch_be8a273cecc8f54a9fee`, `ch_616264220672c132b32e`.

Bộ bằng chứng 783 gồm `ch_be8a273cecc8f54a9fee`, `ch_d578000f74d44aed99e5`.

Bộ bằng chứng 784 gồm `ch_be8a273cecc8f54a9fee`, `ch_d1b36a946b6eeb214b14`.

Bộ bằng chứng 785 gồm `ch_be8a273cecc8f54a9fee`, `ch_ba6ab2c71a22d425d13e`.

Bộ bằng chứng 786 gồm `ch_be8a273cecc8f54a9fee`, `ch_a963e1d544d0632c4bdf`.

Bộ bằng chứng 787 gồm `ch_be8a273cecc8f54a9fee`, `ch_3a10e61dd844f4bd388f`.

Bộ bằng chứng 788 gồm `ch_be8a273cecc8f54a9fee`, `ch_90ab5775902733263c01`.

Bộ bằng chứng 789 gồm `ch_be8a273cecc8f54a9fee`, `ch_eb985abaa21db35a9616`.

Bộ bằng chứng 790 gồm `ch_be8a273cecc8f54a9fee`, `ch_0944aaab2672c29f329b`.

Bộ bằng chứng 791 gồm `ch_be8a273cecc8f54a9fee`, `ch_077f56ac39f8d1887a89`.

Bộ bằng chứng 792 gồm `ch_be8a273cecc8f54a9fee`, `ch_345d2b150c929be62c95`.

Bộ bằng chứng 793 gồm `ch_be8a273cecc8f54a9fee`, `ch_997f6f61e29b2c65fe8c`.

Bộ bằng chứng 794 gồm `ch_be8a273cecc8f54a9fee`, `ch_9d0804084275c26f76ec`.

Bộ bằng chứng 795 gồm `ch_be8a273cecc8f54a9fee`, `ch_3a07a443d8366234dc4d`.

Bộ bằng chứng 796 gồm `ch_be8a273cecc8f54a9fee`, `ch_58139e985678f31c21b7`.

Bộ bằng chứng 797 gồm `ch_be8a273cecc8f54a9fee`, `ch_c0900de9ba703601f865`.

Bộ bằng chứng 798 gồm `ch_be8a273cecc8f54a9fee`, `ch_5cc1ab0f0f24c0f48847`.

Bộ bằng chứng 799 gồm `ch_be8a273cecc8f54a9fee`, `ch_46ccfb6316c88b7ea9d9`.

Bộ bằng chứng 800 gồm `ch_be8a273cecc8f54a9fee`, `note_7d2c759dd8f45de97a45`.

Bộ bằng chứng 801 gồm `ch_be8a273cecc8f54a9fee`, `note_aa44131a8ae4f888f232`.

Bộ bằng chứng 802 gồm `ch_be8a273cecc8f54a9fee`, `note_e05695a6ab14a41cb98e`.

Bộ bằng chứng 803 gồm `ch_be8a273cecc8f54a9fee`, `note_5dc4b26be1ce07f16f4b`.

Bộ bằng chứng 804 gồm `ch_be8a273cecc8f54a9fee`, `note_42b4e0dda42209829f16`.

Bộ bằng chứng 805 gồm `ch_be8a273cecc8f54a9fee`, `note_8cee9e0f00fcd73458b1`.

Bộ bằng chứng 806 gồm `ch_9ea52acda8533ef5cdfe`, `ch_218230518eb4c41eddd7`.

Bộ bằng chứng 807 gồm `ch_9ea52acda8533ef5cdfe`, `ch_999e1f9a2bfccb86c2cf`.

Bộ bằng chứng 808 gồm `ch_9ea52acda8533ef5cdfe`, `ch_65eeb96bf90ad743e2d4`.

Bộ bằng chứng 809 gồm `ch_9ea52acda8533ef5cdfe`, `ch_a32d5df9fb3cb95093c4`.

Bộ bằng chứng 810 gồm `ch_9ea52acda8533ef5cdfe`, `ch_2a6164edd4f8b6c3f554`.

Bộ bằng chứng 811 gồm `ch_9ea52acda8533ef5cdfe`, `ch_f4549463198f82836efa`.

Bộ bằng chứng 812 gồm `ch_9ea52acda8533ef5cdfe`, `ch_4a34f12e208ff91b3178`.

Bộ bằng chứng 813 gồm `ch_9ea52acda8533ef5cdfe`, `ch_7eb6a8a096a3ed778015`.

Bộ bằng chứng 814 gồm `ch_9ea52acda8533ef5cdfe`, `ch_ce6b5d35bf78682f2abf`.

Bộ bằng chứng 815 gồm `ch_9ea52acda8533ef5cdfe`, `ch_fae2081dc513c209c668`.

Bộ bằng chứng 816 gồm `ch_9ea52acda8533ef5cdfe`, `ch_41da59e91ecb865d5e25`.

Bộ bằng chứng 817 gồm `ch_9ea52acda8533ef5cdfe`, `ch_616264220672c132b32e`.

Bộ bằng chứng 818 gồm `ch_9ea52acda8533ef5cdfe`, `ch_d578000f74d44aed99e5`.

Bộ bằng chứng 819 gồm `ch_9ea52acda8533ef5cdfe`, `ch_d1b36a946b6eeb214b14`.

Bộ bằng chứng 820 gồm `ch_9ea52acda8533ef5cdfe`, `ch_ba6ab2c71a22d425d13e`.

Bộ bằng chứng 821 gồm `ch_9ea52acda8533ef5cdfe`, `ch_a963e1d544d0632c4bdf`.

Bộ bằng chứng 822 gồm `ch_9ea52acda8533ef5cdfe`, `ch_3a10e61dd844f4bd388f`.

Bộ bằng chứng 823 gồm `ch_9ea52acda8533ef5cdfe`, `ch_90ab5775902733263c01`.

Bộ bằng chứng 824 gồm `ch_9ea52acda8533ef5cdfe`, `ch_eb985abaa21db35a9616`.

Bộ bằng chứng 825 gồm `ch_9ea52acda8533ef5cdfe`, `ch_0944aaab2672c29f329b`.

Bộ bằng chứng 826 gồm `ch_9ea52acda8533ef5cdfe`, `ch_077f56ac39f8d1887a89`.

Bộ bằng chứng 827 gồm `ch_9ea52acda8533ef5cdfe`, `ch_345d2b150c929be62c95`.

Bộ bằng chứng 828 gồm `ch_9ea52acda8533ef5cdfe`, `ch_997f6f61e29b2c65fe8c`.

Bộ bằng chứng 829 gồm `ch_9ea52acda8533ef5cdfe`, `ch_9d0804084275c26f76ec`.

Bộ bằng chứng 830 gồm `ch_9ea52acda8533ef5cdfe`, `ch_3a07a443d8366234dc4d`.

Bộ bằng chứng 831 gồm `ch_9ea52acda8533ef5cdfe`, `ch_58139e985678f31c21b7`.

Bộ bằng chứng 832 gồm `ch_9ea52acda8533ef5cdfe`, `ch_c0900de9ba703601f865`.

Bộ bằng chứng 833 gồm `ch_9ea52acda8533ef5cdfe`, `ch_5cc1ab0f0f24c0f48847`.

Bộ bằng chứng 834 gồm `ch_9ea52acda8533ef5cdfe`, `ch_46ccfb6316c88b7ea9d9`.

Bộ bằng chứng 835 gồm `ch_9ea52acda8533ef5cdfe`, `note_7d2c759dd8f45de97a45`.

Bộ bằng chứng 836 gồm `ch_9ea52acda8533ef5cdfe`, `note_aa44131a8ae4f888f232`.

Bộ bằng chứng 837 gồm `ch_9ea52acda8533ef5cdfe`, `note_e05695a6ab14a41cb98e`.

Bộ bằng chứng 838 gồm `ch_9ea52acda8533ef5cdfe`, `note_5dc4b26be1ce07f16f4b`.

Bộ bằng chứng 839 gồm `ch_9ea52acda8533ef5cdfe`, `note_42b4e0dda42209829f16`.

Bộ bằng chứng 840 gồm `ch_9ea52acda8533ef5cdfe`, `note_8cee9e0f00fcd73458b1`.

Bộ bằng chứng 841 gồm `ch_61e2c81ce1fe62b175b9`, `ch_218230518eb4c41eddd7`.

Bộ bằng chứng 842 gồm `ch_61e2c81ce1fe62b175b9`, `ch_999e1f9a2bfccb86c2cf`.

Bộ bằng chứng 843 gồm `ch_61e2c81ce1fe62b175b9`, `ch_65eeb96bf90ad743e2d4`.

Bộ bằng chứng 844 gồm `ch_61e2c81ce1fe62b175b9`, `ch_a32d5df9fb3cb95093c4`.

Bộ bằng chứng 845 gồm `ch_61e2c81ce1fe62b175b9`, `ch_2a6164edd4f8b6c3f554`.

Bộ bằng chứng 846 gồm `ch_61e2c81ce1fe62b175b9`, `ch_f4549463198f82836efa`.

Bộ bằng chứng 847 gồm `ch_61e2c81ce1fe62b175b9`, `ch_4a34f12e208ff91b3178`.

Bộ bằng chứng 848 gồm `ch_61e2c81ce1fe62b175b9`, `ch_7eb6a8a096a3ed778015`.

Bộ bằng chứng 849 gồm `ch_61e2c81ce1fe62b175b9`, `ch_ce6b5d35bf78682f2abf`.

Bộ bằng chứng 850 gồm `ch_61e2c81ce1fe62b175b9`, `ch_fae2081dc513c209c668`.

Bộ bằng chứng 851 gồm `ch_61e2c81ce1fe62b175b9`, `ch_41da59e91ecb865d5e25`.

Bộ bằng chứng 852 gồm `ch_61e2c81ce1fe62b175b9`, `ch_616264220672c132b32e`.

Bộ bằng chứng 853 gồm `ch_61e2c81ce1fe62b175b9`, `ch_d578000f74d44aed99e5`.

Bộ bằng chứng 854 gồm `ch_61e2c81ce1fe62b175b9`, `ch_d1b36a946b6eeb214b14`.

Bộ bằng chứng 855 gồm `ch_61e2c81ce1fe62b175b9`, `ch_ba6ab2c71a22d425d13e`.

Bộ bằng chứng 856 gồm `ch_61e2c81ce1fe62b175b9`, `ch_a963e1d544d0632c4bdf`.

Bộ bằng chứng 857 gồm `ch_61e2c81ce1fe62b175b9`, `ch_3a10e61dd844f4bd388f`.

Bộ bằng chứng 858 gồm `ch_61e2c81ce1fe62b175b9`, `ch_90ab5775902733263c01`.

Bộ bằng chứng 859 gồm `ch_61e2c81ce1fe62b175b9`, `ch_eb985abaa21db35a9616`.

Bộ bằng chứng 860 gồm `ch_61e2c81ce1fe62b175b9`, `ch_0944aaab2672c29f329b`.

Bộ bằng chứng 861 gồm `ch_61e2c81ce1fe62b175b9`, `ch_077f56ac39f8d1887a89`.

Bộ bằng chứng 862 gồm `ch_61e2c81ce1fe62b175b9`, `ch_345d2b150c929be62c95`.

Bộ bằng chứng 863 gồm `ch_61e2c81ce1fe62b175b9`, `ch_997f6f61e29b2c65fe8c`.

Bộ bằng chứng 864 gồm `ch_61e2c81ce1fe62b175b9`, `ch_9d0804084275c26f76ec`.

Bộ bằng chứng 865 gồm `ch_61e2c81ce1fe62b175b9`, `ch_3a07a443d8366234dc4d`.

Bộ bằng chứng 866 gồm `ch_61e2c81ce1fe62b175b9`, `ch_58139e985678f31c21b7`.

Bộ bằng chứng 867 gồm `ch_61e2c81ce1fe62b175b9`, `ch_c0900de9ba703601f865`.

Bộ bằng chứng 868 gồm `ch_61e2c81ce1fe62b175b9`, `ch_5cc1ab0f0f24c0f48847`.

Bộ bằng chứng 869 gồm `ch_61e2c81ce1fe62b175b9`, `ch_46ccfb6316c88b7ea9d9`.

Bộ bằng chứng 870 gồm `ch_61e2c81ce1fe62b175b9`, `note_7d2c759dd8f45de97a45`.

Bộ bằng chứng 871 gồm `ch_61e2c81ce1fe62b175b9`, `note_aa44131a8ae4f888f232`.

Bộ bằng chứng 872 gồm `ch_61e2c81ce1fe62b175b9`, `note_e05695a6ab14a41cb98e`.

Bộ bằng chứng 873 gồm `ch_61e2c81ce1fe62b175b9`, `note_5dc4b26be1ce07f16f4b`.

Bộ bằng chứng 874 gồm `ch_61e2c81ce1fe62b175b9`, `note_42b4e0dda42209829f16`.

Bộ bằng chứng 875 gồm `ch_61e2c81ce1fe62b175b9`, `note_8cee9e0f00fcd73458b1`.

Bộ bằng chứng 876 gồm `ch_96473f0de67d3cfe922b`, `ch_218230518eb4c41eddd7`.

Bộ bằng chứng 877 gồm `ch_96473f0de67d3cfe922b`, `ch_999e1f9a2bfccb86c2cf`.

Bộ bằng chứng 878 gồm `ch_96473f0de67d3cfe922b`, `ch_65eeb96bf90ad743e2d4`.

Bộ bằng chứng 879 gồm `ch_96473f0de67d3cfe922b`, `ch_a32d5df9fb3cb95093c4`.

Bộ bằng chứng 880 gồm `ch_96473f0de67d3cfe922b`, `ch_2a6164edd4f8b6c3f554`.

Bộ bằng chứng 881 gồm `ch_96473f0de67d3cfe922b`, `ch_f4549463198f82836efa`.

Bộ bằng chứng 882 gồm `ch_96473f0de67d3cfe922b`, `ch_4a34f12e208ff91b3178`.

Bộ bằng chứng 883 gồm `ch_96473f0de67d3cfe922b`, `ch_7eb6a8a096a3ed778015`.

Bộ bằng chứng 884 gồm `ch_96473f0de67d3cfe922b`, `ch_ce6b5d35bf78682f2abf`.

Bộ bằng chứng 885 gồm `ch_96473f0de67d3cfe922b`, `ch_fae2081dc513c209c668`.

Bộ bằng chứng 886 gồm `ch_96473f0de67d3cfe922b`, `ch_41da59e91ecb865d5e25`.

Bộ bằng chứng 887 gồm `ch_96473f0de67d3cfe922b`, `ch_616264220672c132b32e`.

Bộ bằng chứng 888 gồm `ch_96473f0de67d3cfe922b`, `ch_d578000f74d44aed99e5`.

Bộ bằng chứng 889 gồm `ch_96473f0de67d3cfe922b`, `ch_d1b36a946b6eeb214b14`.

Bộ bằng chứng 890 gồm `ch_96473f0de67d3cfe922b`, `ch_ba6ab2c71a22d425d13e`.

Bộ bằng chứng 891 gồm `ch_96473f0de67d3cfe922b`, `ch_a963e1d544d0632c4bdf`.

Bộ bằng chứng 892 gồm `ch_96473f0de67d3cfe922b`, `ch_3a10e61dd844f4bd388f`.

Bộ bằng chứng 893 gồm `ch_96473f0de67d3cfe922b`, `ch_90ab5775902733263c01`.

Bộ bằng chứng 894 gồm `ch_96473f0de67d3cfe922b`, `ch_eb985abaa21db35a9616`.

Bộ bằng chứng 895 gồm `ch_96473f0de67d3cfe922b`, `ch_0944aaab2672c29f329b`.

Bộ bằng chứng 896 gồm `ch_96473f0de67d3cfe922b`, `ch_077f56ac39f8d1887a89`.

Bộ bằng chứng 897 gồm `ch_96473f0de67d3cfe922b`, `ch_345d2b150c929be62c95`.

Bộ bằng chứng 898 gồm `ch_96473f0de67d3cfe922b`, `ch_997f6f61e29b2c65fe8c`.

Bộ bằng chứng 899 gồm `ch_96473f0de67d3cfe922b`, `ch_9d0804084275c26f76ec`.

Bộ bằng chứng 900 gồm `ch_96473f0de67d3cfe922b`, `ch_3a07a443d8366234dc4d`.

Bộ bằng chứng 901 gồm `ch_96473f0de67d3cfe922b`, `ch_58139e985678f31c21b7`.

Bộ bằng chứng 902 gồm `ch_96473f0de67d3cfe922b`, `ch_c0900de9ba703601f865`.

Bộ bằng chứng 903 gồm `ch_96473f0de67d3cfe922b`, `ch_5cc1ab0f0f24c0f48847`.

Bộ bằng chứng 904 gồm `ch_96473f0de67d3cfe922b`, `ch_46ccfb6316c88b7ea9d9`.

Bộ bằng chứng 905 gồm `ch_96473f0de67d3cfe922b`, `note_7d2c759dd8f45de97a45`.

Bộ bằng chứng 906 gồm `ch_96473f0de67d3cfe922b`, `note_aa44131a8ae4f888f232`.

Bộ bằng chứng 907 gồm `ch_96473f0de67d3cfe922b`, `note_e05695a6ab14a41cb98e`.

Bộ bằng chứng 908 gồm `ch_96473f0de67d3cfe922b`, `note_5dc4b26be1ce07f16f4b`.

Bộ bằng chứng 909 gồm `ch_96473f0de67d3cfe922b`, `note_42b4e0dda42209829f16`.

Bộ bằng chứng 910 gồm `ch_96473f0de67d3cfe922b`, `note_8cee9e0f00fcd73458b1`.

Bộ bằng chứng 911 gồm `ch_dd91822ecbf101b9a802`, `ch_218230518eb4c41eddd7`.

Bộ bằng chứng 912 gồm `ch_dd91822ecbf101b9a802`, `ch_999e1f9a2bfccb86c2cf`.

Bộ bằng chứng 913 gồm `ch_dd91822ecbf101b9a802`, `ch_65eeb96bf90ad743e2d4`.

Bộ bằng chứng 914 gồm `ch_dd91822ecbf101b9a802`, `ch_a32d5df9fb3cb95093c4`.

Bộ bằng chứng 915 gồm `ch_dd91822ecbf101b9a802`, `ch_2a6164edd4f8b6c3f554`.

Bộ bằng chứng 916 gồm `ch_dd91822ecbf101b9a802`, `ch_f4549463198f82836efa`.

Bộ bằng chứng 917 gồm `ch_dd91822ecbf101b9a802`, `ch_4a34f12e208ff91b3178`.

Bộ bằng chứng 918 gồm `ch_dd91822ecbf101b9a802`, `ch_7eb6a8a096a3ed778015`.

Bộ bằng chứng 919 gồm `ch_dd91822ecbf101b9a802`, `ch_ce6b5d35bf78682f2abf`.

Bộ bằng chứng 920 gồm `ch_dd91822ecbf101b9a802`, `ch_fae2081dc513c209c668`.

Bộ bằng chứng 921 gồm `ch_dd91822ecbf101b9a802`, `ch_41da59e91ecb865d5e25`.

Bộ bằng chứng 922 gồm `ch_dd91822ecbf101b9a802`, `ch_616264220672c132b32e`.

Bộ bằng chứng 923 gồm `ch_dd91822ecbf101b9a802`, `ch_d578000f74d44aed99e5`.

Bộ bằng chứng 924 gồm `ch_dd91822ecbf101b9a802`, `ch_d1b36a946b6eeb214b14`.

Bộ bằng chứng 925 gồm `ch_dd91822ecbf101b9a802`, `ch_ba6ab2c71a22d425d13e`.

Bộ bằng chứng 926 gồm `ch_dd91822ecbf101b9a802`, `ch_a963e1d544d0632c4bdf`.

Bộ bằng chứng 927 gồm `ch_dd91822ecbf101b9a802`, `ch_3a10e61dd844f4bd388f`.

Bộ bằng chứng 928 gồm `ch_dd91822ecbf101b9a802`, `ch_90ab5775902733263c01`.

Bộ bằng chứng 929 gồm `ch_dd91822ecbf101b9a802`, `ch_eb985abaa21db35a9616`.

Bộ bằng chứng 930 gồm `ch_dd91822ecbf101b9a802`, `ch_0944aaab2672c29f329b`.

Bộ bằng chứng 931 gồm `ch_dd91822ecbf101b9a802`, `ch_077f56ac39f8d1887a89`.

Bộ bằng chứng 932 gồm `ch_dd91822ecbf101b9a802`, `ch_345d2b150c929be62c95`.

Bộ bằng chứng 933 gồm `ch_dd91822ecbf101b9a802`, `ch_997f6f61e29b2c65fe8c`.

Bộ bằng chứng 934 gồm `ch_dd91822ecbf101b9a802`, `ch_9d0804084275c26f76ec`.

Bộ bằng chứng 935 gồm `ch_dd91822ecbf101b9a802`, `ch_3a07a443d8366234dc4d`.

Bộ bằng chứng 936 gồm `ch_dd91822ecbf101b9a802`, `ch_58139e985678f31c21b7`.

Bộ bằng chứng 937 gồm `ch_dd91822ecbf101b9a802`, `ch_c0900de9ba703601f865`.

Bộ bằng chứng 938 gồm `ch_dd91822ecbf101b9a802`, `ch_5cc1ab0f0f24c0f48847`.

Bộ bằng chứng 939 gồm `ch_dd91822ecbf101b9a802`, `ch_46ccfb6316c88b7ea9d9`.

Bộ bằng chứng 940 gồm `ch_dd91822ecbf101b9a802`, `note_7d2c759dd8f45de97a45`.

Bộ bằng chứng 941 gồm `ch_dd91822ecbf101b9a802`, `note_aa44131a8ae4f888f232`.

Bộ bằng chứng 942 gồm `ch_dd91822ecbf101b9a802`, `note_e05695a6ab14a41cb98e`.

Bộ bằng chứng 943 gồm `ch_dd91822ecbf101b9a802`, `note_5dc4b26be1ce07f16f4b`.

Bộ bằng chứng 944 gồm `ch_dd91822ecbf101b9a802`, `note_42b4e0dda42209829f16`.

Bộ bằng chứng 945 gồm `ch_dd91822ecbf101b9a802`, `note_8cee9e0f00fcd73458b1`.

Bộ bằng chứng 946 gồm `ch_6791f19b1a84945b0a29`, `ch_218230518eb4c41eddd7`.

Bộ bằng chứng 947 gồm `ch_6791f19b1a84945b0a29`, `ch_999e1f9a2bfccb86c2cf`.

Bộ bằng chứng 948 gồm `ch_6791f19b1a84945b0a29`, `ch_65eeb96bf90ad743e2d4`.

Bộ bằng chứng 949 gồm `ch_6791f19b1a84945b0a29`, `ch_a32d5df9fb3cb95093c4`.

Bộ bằng chứng 950 gồm `ch_6791f19b1a84945b0a29`, `ch_2a6164edd4f8b6c3f554`.

Bộ bằng chứng 951 gồm `ch_6791f19b1a84945b0a29`, `ch_f4549463198f82836efa`.

Bộ bằng chứng 952 gồm `ch_6791f19b1a84945b0a29`, `ch_4a34f12e208ff91b3178`.

Bộ bằng chứng 953 gồm `ch_6791f19b1a84945b0a29`, `ch_7eb6a8a096a3ed778015`.

Bộ bằng chứng 954 gồm `ch_6791f19b1a84945b0a29`, `ch_ce6b5d35bf78682f2abf`.

Bộ bằng chứng 955 gồm `ch_6791f19b1a84945b0a29`, `ch_fae2081dc513c209c668`.

Bộ bằng chứng 956 gồm `ch_6791f19b1a84945b0a29`, `ch_41da59e91ecb865d5e25`.

Bộ bằng chứng 957 gồm `ch_6791f19b1a84945b0a29`, `ch_616264220672c132b32e`.

Bộ bằng chứng 958 gồm `ch_6791f19b1a84945b0a29`, `ch_d578000f74d44aed99e5`.

Bộ bằng chứng 959 gồm `ch_6791f19b1a84945b0a29`, `ch_d1b36a946b6eeb214b14`.

Bộ bằng chứng 960 gồm `ch_6791f19b1a84945b0a29`, `ch_ba6ab2c71a22d425d13e`.

Bộ bằng chứng 961 gồm `ch_6791f19b1a84945b0a29`, `ch_a963e1d544d0632c4bdf`.

Bộ bằng chứng 962 gồm `ch_6791f19b1a84945b0a29`, `ch_3a10e61dd844f4bd388f`.

Bộ bằng chứng 963 gồm `ch_6791f19b1a84945b0a29`, `ch_90ab5775902733263c01`.

Bộ bằng chứng 964 gồm `ch_6791f19b1a84945b0a29`, `ch_eb985abaa21db35a9616`.

Bộ bằng chứng 965 gồm `ch_6791f19b1a84945b0a29`, `ch_0944aaab2672c29f329b`.

Bộ bằng chứng 966 gồm `ch_6791f19b1a84945b0a29`, `ch_077f56ac39f8d1887a89`.

Bộ bằng chứng 967 gồm `ch_6791f19b1a84945b0a29`, `ch_345d2b150c929be62c95`.

Bộ bằng chứng 968 gồm `ch_6791f19b1a84945b0a29`, `ch_997f6f61e29b2c65fe8c`.

Bộ bằng chứng 969 gồm `ch_6791f19b1a84945b0a29`, `ch_9d0804084275c26f76ec`.

Bộ bằng chứng 970 gồm `ch_6791f19b1a84945b0a29`, `ch_3a07a443d8366234dc4d`.

Bộ bằng chứng 971 gồm `ch_6791f19b1a84945b0a29`, `ch_58139e985678f31c21b7`.

Bộ bằng chứng 972 gồm `ch_6791f19b1a84945b0a29`, `ch_c0900de9ba703601f865`.

Bộ bằng chứng 973 gồm `ch_6791f19b1a84945b0a29`, `ch_5cc1ab0f0f24c0f48847`.

Bộ bằng chứng 974 gồm `ch_6791f19b1a84945b0a29`, `ch_46ccfb6316c88b7ea9d9`.

Bộ bằng chứng 975 gồm `ch_6791f19b1a84945b0a29`, `note_7d2c759dd8f45de97a45`.

Bộ bằng chứng 976 gồm `ch_6791f19b1a84945b0a29`, `note_aa44131a8ae4f888f232`.

Bộ bằng chứng 977 gồm `ch_6791f19b1a84945b0a29`, `note_e05695a6ab14a41cb98e`.

Bộ bằng chứng 978 gồm `ch_6791f19b1a84945b0a29`, `note_5dc4b26be1ce07f16f4b`.

Bộ bằng chứng 979 gồm `ch_6791f19b1a84945b0a29`, `note_42b4e0dda42209829f16`.

Bộ bằng chứng 980 gồm `ch_6791f19b1a84945b0a29`, `note_8cee9e0f00fcd73458b1`.

Bộ bằng chứng 981 gồm `ch_165cfb8618dd1f673b1b`, `ch_218230518eb4c41eddd7`.

Bộ bằng chứng 982 gồm `ch_165cfb8618dd1f673b1b`, `ch_999e1f9a2bfccb86c2cf`.

Bộ bằng chứng 983 gồm `ch_165cfb8618dd1f673b1b`, `ch_65eeb96bf90ad743e2d4`.

Bộ bằng chứng 984 gồm `ch_165cfb8618dd1f673b1b`, `ch_a32d5df9fb3cb95093c4`.

Bộ bằng chứng 985 gồm `ch_165cfb8618dd1f673b1b`, `ch_2a6164edd4f8b6c3f554`.

Bộ bằng chứng 986 gồm `ch_165cfb8618dd1f673b1b`, `ch_f4549463198f82836efa`.

Bộ bằng chứng 987 gồm `ch_165cfb8618dd1f673b1b`, `ch_4a34f12e208ff91b3178`.

Bộ bằng chứng 988 gồm `ch_165cfb8618dd1f673b1b`, `ch_7eb6a8a096a3ed778015`.

Bộ bằng chứng 989 gồm `ch_165cfb8618dd1f673b1b`, `ch_ce6b5d35bf78682f2abf`.

Bộ bằng chứng 990 gồm `ch_165cfb8618dd1f673b1b`, `ch_fae2081dc513c209c668`.

Bộ bằng chứng 991 gồm `ch_165cfb8618dd1f673b1b`, `ch_41da59e91ecb865d5e25`.

Bộ bằng chứng 992 gồm `ch_165cfb8618dd1f673b1b`, `ch_616264220672c132b32e`.

Bộ bằng chứng 993 gồm `ch_165cfb8618dd1f673b1b`, `ch_d578000f74d44aed99e5`.

Bộ bằng chứng 994 gồm `ch_165cfb8618dd1f673b1b`, `ch_d1b36a946b6eeb214b14`.

Bộ bằng chứng 995 gồm `ch_165cfb8618dd1f673b1b`, `ch_ba6ab2c71a22d425d13e`.

Bộ bằng chứng 996 gồm `ch_165cfb8618dd1f673b1b`, `ch_a963e1d544d0632c4bdf`.

Bộ bằng chứng 997 gồm `ch_165cfb8618dd1f673b1b`, `ch_3a10e61dd844f4bd388f`.

Bộ bằng chứng 998 gồm `ch_165cfb8618dd1f673b1b`, `ch_90ab5775902733263c01`.

Bộ bằng chứng 999 gồm `ch_165cfb8618dd1f673b1b`, `ch_eb985abaa21db35a9616`.

Bộ bằng chứng 1000 gồm `ch_165cfb8618dd1f673b1b`, `ch_0944aaab2672c29f329b`.

Bộ bằng chứng 1001 gồm `ch_165cfb8618dd1f673b1b`, `ch_077f56ac39f8d1887a89`.

Bộ bằng chứng 1002 gồm `ch_165cfb8618dd1f673b1b`, `ch_345d2b150c929be62c95`.

Bộ bằng chứng 1003 gồm `ch_165cfb8618dd1f673b1b`, `ch_997f6f61e29b2c65fe8c`.

Bộ bằng chứng 1004 gồm `ch_165cfb8618dd1f673b1b`, `ch_9d0804084275c26f76ec`.

Bộ bằng chứng 1005 gồm `ch_165cfb8618dd1f673b1b`, `ch_3a07a443d8366234dc4d`.

Bộ bằng chứng 1006 gồm `ch_165cfb8618dd1f673b1b`, `ch_58139e985678f31c21b7`.

Bộ bằng chứng 1007 gồm `ch_165cfb8618dd1f673b1b`, `ch_c0900de9ba703601f865`.

Bộ bằng chứng 1008 gồm `ch_165cfb8618dd1f673b1b`, `ch_5cc1ab0f0f24c0f48847`.

Bộ bằng chứng 1009 gồm `ch_165cfb8618dd1f673b1b`, `ch_46ccfb6316c88b7ea9d9`.

Bộ bằng chứng 1010 gồm `ch_165cfb8618dd1f673b1b`, `note_7d2c759dd8f45de97a45`.

Bộ bằng chứng 1011 gồm `ch_165cfb8618dd1f673b1b`, `note_aa44131a8ae4f888f232`.

Bộ bằng chứng 1012 gồm `ch_165cfb8618dd1f673b1b`, `note_e05695a6ab14a41cb98e`.

Bộ bằng chứng 1013 gồm `ch_165cfb8618dd1f673b1b`, `note_5dc4b26be1ce07f16f4b`.

Bộ bằng chứng 1014 gồm `ch_165cfb8618dd1f673b1b`, `note_42b4e0dda42209829f16`.

Bộ bằng chứng 1015 gồm `ch_165cfb8618dd1f673b1b`, `note_8cee9e0f00fcd73458b1`.

Bộ bằng chứng 1016 gồm `ch_1af32ddeec25dd18df79`, `ch_218230518eb4c41eddd7`.

Bộ bằng chứng 1017 gồm `ch_1af32ddeec25dd18df79`, `ch_999e1f9a2bfccb86c2cf`.

Bộ bằng chứng 1018 gồm `ch_1af32ddeec25dd18df79`, `ch_65eeb96bf90ad743e2d4`.

Bộ bằng chứng 1019 gồm `ch_1af32ddeec25dd18df79`, `ch_a32d5df9fb3cb95093c4`.

Bộ bằng chứng 1020 gồm `ch_1af32ddeec25dd18df79`, `ch_2a6164edd4f8b6c3f554`.

Bộ bằng chứng 1021 gồm `ch_1af32ddeec25dd18df79`, `ch_f4549463198f82836efa`.

Bộ bằng chứng 1022 gồm `ch_1af32ddeec25dd18df79`, `ch_4a34f12e208ff91b3178`.

Bộ bằng chứng 1023 gồm `ch_1af32ddeec25dd18df79`, `ch_7eb6a8a096a3ed778015`.

Bộ bằng chứng 1024 gồm `ch_1af32ddeec25dd18df79`, `ch_ce6b5d35bf78682f2abf`.

Bộ bằng chứng 1025 gồm `ch_1af32ddeec25dd18df79`, `ch_fae2081dc513c209c668`.

Bộ bằng chứng 1026 gồm `ch_1af32ddeec25dd18df79`, `ch_41da59e91ecb865d5e25`.

Bộ bằng chứng 1027 gồm `ch_1af32ddeec25dd18df79`, `ch_616264220672c132b32e`.

Bộ bằng chứng 1028 gồm `ch_1af32ddeec25dd18df79`, `ch_d578000f74d44aed99e5`.

Bộ bằng chứng 1029 gồm `ch_1af32ddeec25dd18df79`, `ch_d1b36a946b6eeb214b14`.

Bộ bằng chứng 1030 gồm `ch_1af32ddeec25dd18df79`, `ch_ba6ab2c71a22d425d13e`.

Bộ bằng chứng 1031 gồm `ch_1af32ddeec25dd18df79`, `ch_a963e1d544d0632c4bdf`.

Bộ bằng chứng 1032 gồm `ch_1af32ddeec25dd18df79`, `ch_3a10e61dd844f4bd388f`.

Bộ bằng chứng 1033 gồm `ch_1af32ddeec25dd18df79`, `ch_90ab5775902733263c01`.

Bộ bằng chứng 1034 gồm `ch_1af32ddeec25dd18df79`, `ch_eb985abaa21db35a9616`.

Bộ bằng chứng 1035 gồm `ch_1af32ddeec25dd18df79`, `ch_0944aaab2672c29f329b`.

Bộ bằng chứng 1036 gồm `ch_1af32ddeec25dd18df79`, `ch_077f56ac39f8d1887a89`.

Bộ bằng chứng 1037 gồm `ch_1af32ddeec25dd18df79`, `ch_345d2b150c929be62c95`.

Bộ bằng chứng 1038 gồm `ch_1af32ddeec25dd18df79`, `ch_997f6f61e29b2c65fe8c`.

Bộ bằng chứng 1039 gồm `ch_1af32ddeec25dd18df79`, `ch_9d0804084275c26f76ec`.

Bộ bằng chứng 1040 gồm `ch_1af32ddeec25dd18df79`, `ch_3a07a443d8366234dc4d`.

Bộ bằng chứng 1041 gồm `ch_1af32ddeec25dd18df79`, `ch_58139e985678f31c21b7`.

Bộ bằng chứng 1042 gồm `ch_1af32ddeec25dd18df79`, `ch_c0900de9ba703601f865`.

Bộ bằng chứng 1043 gồm `ch_1af32ddeec25dd18df79`, `ch_5cc1ab0f0f24c0f48847`.

Bộ bằng chứng 1044 gồm `ch_1af32ddeec25dd18df79`, `ch_46ccfb6316c88b7ea9d9`.

Bộ bằng chứng 1045 gồm `ch_1af32ddeec25dd18df79`, `note_7d2c759dd8f45de97a45`.

Bộ bằng chứng 1046 gồm `ch_1af32ddeec25dd18df79`, `note_aa44131a8ae4f888f232`.

Bộ bằng chứng 1047 gồm `ch_1af32ddeec25dd18df79`, `note_e05695a6ab14a41cb98e`.

Bộ bằng chứng 1048 gồm `ch_1af32ddeec25dd18df79`, `note_5dc4b26be1ce07f16f4b`.

Bộ bằng chứng 1049 gồm `ch_1af32ddeec25dd18df79`, `note_42b4e0dda42209829f16`.

Bộ bằng chứng 1050 gồm `ch_1af32ddeec25dd18df79`, `note_8cee9e0f00fcd73458b1`.

Bộ bằng chứng 1051 gồm `ch_f8063b8081eefa1a962b`, `ch_218230518eb4c41eddd7`.

Bộ bằng chứng 1052 gồm `ch_f8063b8081eefa1a962b`, `ch_999e1f9a2bfccb86c2cf`.

Bộ bằng chứng 1053 gồm `ch_f8063b8081eefa1a962b`, `ch_65eeb96bf90ad743e2d4`.

Bộ bằng chứng 1054 gồm `ch_f8063b8081eefa1a962b`, `ch_a32d5df9fb3cb95093c4`.

Bộ bằng chứng 1055 gồm `ch_f8063b8081eefa1a962b`, `ch_2a6164edd4f8b6c3f554`.

Bộ bằng chứng 1056 gồm `ch_f8063b8081eefa1a962b`, `ch_f4549463198f82836efa`.

Bộ bằng chứng 1057 gồm `ch_f8063b8081eefa1a962b`, `ch_4a34f12e208ff91b3178`.

Bộ bằng chứng 1058 gồm `ch_f8063b8081eefa1a962b`, `ch_7eb6a8a096a3ed778015`.

Bộ bằng chứng 1059 gồm `ch_f8063b8081eefa1a962b`, `ch_ce6b5d35bf78682f2abf`.

Bộ bằng chứng 1060 gồm `ch_f8063b8081eefa1a962b`, `ch_fae2081dc513c209c668`.

Bộ bằng chứng 1061 gồm `ch_f8063b8081eefa1a962b`, `ch_41da59e91ecb865d5e25`.

Bộ bằng chứng 1062 gồm `ch_f8063b8081eefa1a962b`, `ch_616264220672c132b32e`.

Bộ bằng chứng 1063 gồm `ch_f8063b8081eefa1a962b`, `ch_d578000f74d44aed99e5`.

Bộ bằng chứng 1064 gồm `ch_f8063b8081eefa1a962b`, `ch_d1b36a946b6eeb214b14`.

Bộ bằng chứng 1065 gồm `ch_f8063b8081eefa1a962b`, `ch_ba6ab2c71a22d425d13e`.

Bộ bằng chứng 1066 gồm `ch_f8063b8081eefa1a962b`, `ch_a963e1d544d0632c4bdf`.

Bộ bằng chứng 1067 gồm `ch_f8063b8081eefa1a962b`, `ch_3a10e61dd844f4bd388f`.

Bộ bằng chứng 1068 gồm `ch_f8063b8081eefa1a962b`, `ch_90ab5775902733263c01`.

Bộ bằng chứng 1069 gồm `ch_f8063b8081eefa1a962b`, `ch_eb985abaa21db35a9616`.

Bộ bằng chứng 1070 gồm `ch_f8063b8081eefa1a962b`, `ch_0944aaab2672c29f329b`.

Bộ bằng chứng 1071 gồm `ch_f8063b8081eefa1a962b`, `ch_077f56ac39f8d1887a89`.

Bộ bằng chứng 1072 gồm `ch_f8063b8081eefa1a962b`, `ch_345d2b150c929be62c95`.

Bộ bằng chứng 1073 gồm `ch_f8063b8081eefa1a962b`, `ch_997f6f61e29b2c65fe8c`.

Bộ bằng chứng 1074 gồm `ch_f8063b8081eefa1a962b`, `ch_9d0804084275c26f76ec`.

Bộ bằng chứng 1075 gồm `ch_f8063b8081eefa1a962b`, `ch_3a07a443d8366234dc4d`.

Bộ bằng chứng 1076 gồm `ch_f8063b8081eefa1a962b`, `ch_58139e985678f31c21b7`.

Bộ bằng chứng 1077 gồm `ch_f8063b8081eefa1a962b`, `ch_c0900de9ba703601f865`.

Bộ bằng chứng 1078 gồm `ch_f8063b8081eefa1a962b`, `ch_5cc1ab0f0f24c0f48847`.

Bộ bằng chứng 1079 gồm `ch_f8063b8081eefa1a962b`, `ch_46ccfb6316c88b7ea9d9`.

Bộ bằng chứng 1080 gồm `ch_f8063b8081eefa1a962b`, `note_7d2c759dd8f45de97a45`.

Bộ bằng chứng 1081 gồm `ch_f8063b8081eefa1a962b`, `note_aa44131a8ae4f888f232`.

Bộ bằng chứng 1082 gồm `ch_f8063b8081eefa1a962b`, `note_e05695a6ab14a41cb98e`.

Bộ bằng chứng 1083 gồm `ch_f8063b8081eefa1a962b`, `note_5dc4b26be1ce07f16f4b`.

Bộ bằng chứng 1084 gồm `ch_f8063b8081eefa1a962b`, `note_42b4e0dda42209829f16`.

Bộ bằng chứng 1085 gồm `ch_f8063b8081eefa1a962b`, `note_8cee9e0f00fcd73458b1`.

Bộ bằng chứng 1086 gồm `ch_e3afb8b773d8d92d0b72`, `ch_218230518eb4c41eddd7`.

Bộ bằng chứng 1087 gồm `ch_e3afb8b773d8d92d0b72`, `ch_999e1f9a2bfccb86c2cf`.

Bộ bằng chứng 1088 gồm `ch_e3afb8b773d8d92d0b72`, `ch_65eeb96bf90ad743e2d4`.

Bộ bằng chứng 1089 gồm `ch_e3afb8b773d8d92d0b72`, `ch_a32d5df9fb3cb95093c4`.

Bộ bằng chứng 1090 gồm `ch_e3afb8b773d8d92d0b72`, `ch_2a6164edd4f8b6c3f554`.

Bộ bằng chứng 1091 gồm `ch_e3afb8b773d8d92d0b72`, `ch_f4549463198f82836efa`.

Bộ bằng chứng 1092 gồm `ch_e3afb8b773d8d92d0b72`, `ch_4a34f12e208ff91b3178`.

Bộ bằng chứng 1093 gồm `ch_e3afb8b773d8d92d0b72`, `ch_7eb6a8a096a3ed778015`.

Bộ bằng chứng 1094 gồm `ch_e3afb8b773d8d92d0b72`, `ch_ce6b5d35bf78682f2abf`.

Bộ bằng chứng 1095 gồm `ch_e3afb8b773d8d92d0b72`, `ch_fae2081dc513c209c668`.

Bộ bằng chứng 1096 gồm `ch_e3afb8b773d8d92d0b72`, `ch_41da59e91ecb865d5e25`.

Bộ bằng chứng 1097 gồm `ch_e3afb8b773d8d92d0b72`, `ch_616264220672c132b32e`.

Bộ bằng chứng 1098 gồm `ch_e3afb8b773d8d92d0b72`, `ch_d578000f74d44aed99e5`.

Bộ bằng chứng 1099 gồm `ch_e3afb8b773d8d92d0b72`, `ch_d1b36a946b6eeb214b14`.

Bộ bằng chứng 1100 gồm `ch_e3afb8b773d8d92d0b72`, `ch_ba6ab2c71a22d425d13e`.

Bộ bằng chứng 1101 gồm `ch_e3afb8b773d8d92d0b72`, `ch_a963e1d544d0632c4bdf`.

Bộ bằng chứng 1102 gồm `ch_e3afb8b773d8d92d0b72`, `ch_3a10e61dd844f4bd388f`.

Bộ bằng chứng 1103 gồm `ch_e3afb8b773d8d92d0b72`, `ch_90ab5775902733263c01`.

Bộ bằng chứng 1104 gồm `ch_e3afb8b773d8d92d0b72`, `ch_eb985abaa21db35a9616`.

Bộ bằng chứng 1105 gồm `ch_e3afb8b773d8d92d0b72`, `ch_0944aaab2672c29f329b`.

Bộ bằng chứng 1106 gồm `ch_e3afb8b773d8d92d0b72`, `ch_077f56ac39f8d1887a89`.

Bộ bằng chứng 1107 gồm `ch_e3afb8b773d8d92d0b72`, `ch_345d2b150c929be62c95`.

Bộ bằng chứng 1108 gồm `ch_e3afb8b773d8d92d0b72`, `ch_997f6f61e29b2c65fe8c`.

Bộ bằng chứng 1109 gồm `ch_e3afb8b773d8d92d0b72`, `ch_9d0804084275c26f76ec`.

Bộ bằng chứng 1110 gồm `ch_e3afb8b773d8d92d0b72`, `ch_3a07a443d8366234dc4d`.

Bộ bằng chứng 1111 gồm `ch_e3afb8b773d8d92d0b72`, `ch_58139e985678f31c21b7`.

Bộ bằng chứng 1112 gồm `ch_e3afb8b773d8d92d0b72`, `ch_c0900de9ba703601f865`.

Bộ bằng chứng 1113 gồm `ch_e3afb8b773d8d92d0b72`, `ch_5cc1ab0f0f24c0f48847`.

Bộ bằng chứng 1114 gồm `ch_e3afb8b773d8d92d0b72`, `ch_46ccfb6316c88b7ea9d9`.

Bộ bằng chứng 1115 gồm `ch_e3afb8b773d8d92d0b72`, `note_7d2c759dd8f45de97a45`.

Bộ bằng chứng 1116 gồm `ch_e3afb8b773d8d92d0b72`, `note_aa44131a8ae4f888f232`.

Bộ bằng chứng 1117 gồm `ch_e3afb8b773d8d92d0b72`, `note_e05695a6ab14a41cb98e`.

Bộ bằng chứng 1118 gồm `ch_e3afb8b773d8d92d0b72`, `note_5dc4b26be1ce07f16f4b`.

Bộ bằng chứng 1119 gồm `ch_e3afb8b773d8d92d0b72`, `note_42b4e0dda42209829f16`.

Bộ bằng chứng 1120 gồm `ch_e3afb8b773d8d92d0b72`, `note_8cee9e0f00fcd73458b1`.

Bộ bằng chứng 1121 gồm `ch_02c1b902caeb610e46c6`, `ch_218230518eb4c41eddd7`.

Bộ bằng chứng 1122 gồm `ch_02c1b902caeb610e46c6`, `ch_999e1f9a2bfccb86c2cf`.

Bộ bằng chứng 1123 gồm `ch_02c1b902caeb610e46c6`, `ch_65eeb96bf90ad743e2d4`.

Bộ bằng chứng 1124 gồm `ch_02c1b902caeb610e46c6`, `ch_a32d5df9fb3cb95093c4`.

Bộ bằng chứng 1125 gồm `ch_02c1b902caeb610e46c6`, `ch_2a6164edd4f8b6c3f554`.

Bộ bằng chứng 1126 gồm `ch_02c1b902caeb610e46c6`, `ch_f4549463198f82836efa`.

Bộ bằng chứng 1127 gồm `ch_02c1b902caeb610e46c6`, `ch_4a34f12e208ff91b3178`.

Bộ bằng chứng 1128 gồm `ch_02c1b902caeb610e46c6`, `ch_7eb6a8a096a3ed778015`.

Bộ bằng chứng 1129 gồm `ch_02c1b902caeb610e46c6`, `ch_ce6b5d35bf78682f2abf`.

Bộ bằng chứng 1130 gồm `ch_02c1b902caeb610e46c6`, `ch_fae2081dc513c209c668`.

Bộ bằng chứng 1131 gồm `ch_02c1b902caeb610e46c6`, `ch_41da59e91ecb865d5e25`.

Bộ bằng chứng 1132 gồm `ch_02c1b902caeb610e46c6`, `ch_616264220672c132b32e`.

Bộ bằng chứng 1133 gồm `ch_02c1b902caeb610e46c6`, `ch_d578000f74d44aed99e5`.

Bộ bằng chứng 1134 gồm `ch_02c1b902caeb610e46c6`, `ch_d1b36a946b6eeb214b14`.

Bộ bằng chứng 1135 gồm `ch_02c1b902caeb610e46c6`, `ch_ba6ab2c71a22d425d13e`.

Bộ bằng chứng 1136 gồm `ch_02c1b902caeb610e46c6`, `ch_a963e1d544d0632c4bdf`.

Bộ bằng chứng 1137 gồm `ch_02c1b902caeb610e46c6`, `ch_3a10e61dd844f4bd388f`.

Bộ bằng chứng 1138 gồm `ch_02c1b902caeb610e46c6`, `ch_90ab5775902733263c01`.

Bộ bằng chứng 1139 gồm `ch_02c1b902caeb610e46c6`, `ch_eb985abaa21db35a9616`.

Bộ bằng chứng 1140 gồm `ch_02c1b902caeb610e46c6`, `ch_0944aaab2672c29f329b`.

Bộ bằng chứng 1141 gồm `ch_02c1b902caeb610e46c6`, `ch_077f56ac39f8d1887a89`.

Bộ bằng chứng 1142 gồm `ch_02c1b902caeb610e46c6`, `ch_345d2b150c929be62c95`.

Bộ bằng chứng 1143 gồm `ch_02c1b902caeb610e46c6`, `ch_997f6f61e29b2c65fe8c`.

Bộ bằng chứng 1144 gồm `ch_02c1b902caeb610e46c6`, `ch_9d0804084275c26f76ec`.

Bộ bằng chứng 1145 gồm `ch_02c1b902caeb610e46c6`, `ch_3a07a443d8366234dc4d`.

Bộ bằng chứng 1146 gồm `ch_02c1b902caeb610e46c6`, `ch_58139e985678f31c21b7`.

Bộ bằng chứng 1147 gồm `ch_02c1b902caeb610e46c6`, `ch_c0900de9ba703601f865`.

Bộ bằng chứng 1148 gồm `ch_02c1b902caeb610e46c6`, `ch_5cc1ab0f0f24c0f48847`.

Bộ bằng chứng 1149 gồm `ch_02c1b902caeb610e46c6`, `ch_46ccfb6316c88b7ea9d9`.

Bộ bằng chứng 1150 gồm `ch_02c1b902caeb610e46c6`, `note_7d2c759dd8f45de97a45`.

Bộ bằng chứng 1151 gồm `ch_02c1b902caeb610e46c6`, `note_aa44131a8ae4f888f232`.

Bộ bằng chứng 1152 gồm `ch_02c1b902caeb610e46c6`, `note_e05695a6ab14a41cb98e`.

Bộ bằng chứng 1153 gồm `ch_02c1b902caeb610e46c6`, `note_5dc4b26be1ce07f16f4b`.

Bộ bằng chứng 1154 gồm `ch_02c1b902caeb610e46c6`, `note_42b4e0dda42209829f16`.

Bộ bằng chứng 1155 gồm `ch_02c1b902caeb610e46c6`, `note_8cee9e0f00fcd73458b1`.

Bộ bằng chứng 1156 gồm `ch_833ccf082faf7ffdca6a`, `ch_218230518eb4c41eddd7`.

Bộ bằng chứng 1157 gồm `ch_833ccf082faf7ffdca6a`, `ch_999e1f9a2bfccb86c2cf`.

Bộ bằng chứng 1158 gồm `ch_833ccf082faf7ffdca6a`, `ch_65eeb96bf90ad743e2d4`.

Bộ bằng chứng 1159 gồm `ch_833ccf082faf7ffdca6a`, `ch_a32d5df9fb3cb95093c4`.

Bộ bằng chứng 1160 gồm `ch_833ccf082faf7ffdca6a`, `ch_2a6164edd4f8b6c3f554`.

Bộ bằng chứng 1161 gồm `ch_833ccf082faf7ffdca6a`, `ch_f4549463198f82836efa`.

Bộ bằng chứng 1162 gồm `ch_833ccf082faf7ffdca6a`, `ch_4a34f12e208ff91b3178`.

Bộ bằng chứng 1163 gồm `ch_833ccf082faf7ffdca6a`, `ch_7eb6a8a096a3ed778015`.

Bộ bằng chứng 1164 gồm `ch_833ccf082faf7ffdca6a`, `ch_ce6b5d35bf78682f2abf`.

Bộ bằng chứng 1165 gồm `ch_833ccf082faf7ffdca6a`, `ch_fae2081dc513c209c668`.

Bộ bằng chứng 1166 gồm `ch_833ccf082faf7ffdca6a`, `ch_41da59e91ecb865d5e25`.

Bộ bằng chứng 1167 gồm `ch_833ccf082faf7ffdca6a`, `ch_616264220672c132b32e`.

Bộ bằng chứng 1168 gồm `ch_833ccf082faf7ffdca6a`, `ch_d578000f74d44aed99e5`.

Bộ bằng chứng 1169 gồm `ch_833ccf082faf7ffdca6a`, `ch_d1b36a946b6eeb214b14`.

Bộ bằng chứng 1170 gồm `ch_833ccf082faf7ffdca6a`, `ch_ba6ab2c71a22d425d13e`.

Bộ bằng chứng 1171 gồm `ch_833ccf082faf7ffdca6a`, `ch_a963e1d544d0632c4bdf`.

Bộ bằng chứng 1172 gồm `ch_833ccf082faf7ffdca6a`, `ch_3a10e61dd844f4bd388f`.

Bộ bằng chứng 1173 gồm `ch_833ccf082faf7ffdca6a`, `ch_90ab5775902733263c01`.

Bộ bằng chứng 1174 gồm `ch_833ccf082faf7ffdca6a`, `ch_eb985abaa21db35a9616`.

Bộ bằng chứng 1175 gồm `ch_833ccf082faf7ffdca6a`, `ch_0944aaab2672c29f329b`.

Bộ bằng chứng 1176 gồm `ch_833ccf082faf7ffdca6a`, `ch_077f56ac39f8d1887a89`.

Bộ bằng chứng 1177 gồm `ch_833ccf082faf7ffdca6a`, `ch_345d2b150c929be62c95`.

Bộ bằng chứng 1178 gồm `ch_833ccf082faf7ffdca6a`, `ch_997f6f61e29b2c65fe8c`.

Bộ bằng chứng 1179 gồm `ch_833ccf082faf7ffdca6a`, `ch_9d0804084275c26f76ec`.

Bộ bằng chứng 1180 gồm `ch_833ccf082faf7ffdca6a`, `ch_3a07a443d8366234dc4d`.

Bộ bằng chứng 1181 gồm `ch_833ccf082faf7ffdca6a`, `ch_58139e985678f31c21b7`.

Bộ bằng chứng 1182 gồm `ch_833ccf082faf7ffdca6a`, `ch_c0900de9ba703601f865`.

Bộ bằng chứng 1183 gồm `ch_833ccf082faf7ffdca6a`, `ch_5cc1ab0f0f24c0f48847`.

Bộ bằng chứng 1184 gồm `ch_833ccf082faf7ffdca6a`, `ch_46ccfb6316c88b7ea9d9`.

Bộ bằng chứng 1185 gồm `ch_833ccf082faf7ffdca6a`, `note_7d2c759dd8f45de97a45`.

Bộ bằng chứng 1186 gồm `ch_833ccf082faf7ffdca6a`, `note_aa44131a8ae4f888f232`.

Bộ bằng chứng 1187 gồm `ch_833ccf082faf7ffdca6a`, `note_e05695a6ab14a41cb98e`.

Bộ bằng chứng 1188 gồm `ch_833ccf082faf7ffdca6a`, `note_5dc4b26be1ce07f16f4b`.

Bộ bằng chứng 1189 gồm `ch_833ccf082faf7ffdca6a`, `note_42b4e0dda42209829f16`.

Bộ bằng chứng 1190 gồm `ch_833ccf082faf7ffdca6a`, `note_8cee9e0f00fcd73458b1`.

Bộ bằng chứng 1191 gồm `ch_c730f32e78914d68ae86`, `ch_218230518eb4c41eddd7`.

Bộ bằng chứng 1192 gồm `ch_c730f32e78914d68ae86`, `ch_999e1f9a2bfccb86c2cf`.

Bộ bằng chứng 1193 gồm `ch_c730f32e78914d68ae86`, `ch_65eeb96bf90ad743e2d4`.

Bộ bằng chứng 1194 gồm `ch_c730f32e78914d68ae86`, `ch_a32d5df9fb3cb95093c4`.

Bộ bằng chứng 1195 gồm `ch_c730f32e78914d68ae86`, `ch_2a6164edd4f8b6c3f554`.

Bộ bằng chứng 1196 gồm `ch_c730f32e78914d68ae86`, `ch_f4549463198f82836efa`.

Bộ bằng chứng 1197 gồm `ch_c730f32e78914d68ae86`, `ch_4a34f12e208ff91b3178`.

Bộ bằng chứng 1198 gồm `ch_c730f32e78914d68ae86`, `ch_7eb6a8a096a3ed778015`.

Bộ bằng chứng 1199 gồm `ch_c730f32e78914d68ae86`, `ch_ce6b5d35bf78682f2abf`.

Bộ bằng chứng 1200 gồm `ch_c730f32e78914d68ae86`, `ch_fae2081dc513c209c668`.

Bộ bằng chứng 1201 gồm `ch_c730f32e78914d68ae86`, `ch_41da59e91ecb865d5e25`.

Bộ bằng chứng 1202 gồm `ch_c730f32e78914d68ae86`, `ch_616264220672c132b32e`.

Bộ bằng chứng 1203 gồm `ch_c730f32e78914d68ae86`, `ch_d578000f74d44aed99e5`.

Bộ bằng chứng 1204 gồm `ch_c730f32e78914d68ae86`, `ch_d1b36a946b6eeb214b14`.

Bộ bằng chứng 1205 gồm `ch_c730f32e78914d68ae86`, `ch_ba6ab2c71a22d425d13e`.

Bộ bằng chứng 1206 gồm `ch_c730f32e78914d68ae86`, `ch_a963e1d544d0632c4bdf`.

Bộ bằng chứng 1207 gồm `ch_c730f32e78914d68ae86`, `ch_3a10e61dd844f4bd388f`.

Bộ bằng chứng 1208 gồm `ch_c730f32e78914d68ae86`, `ch_90ab5775902733263c01`.

Bộ bằng chứng 1209 gồm `ch_c730f32e78914d68ae86`, `ch_eb985abaa21db35a9616`.

Bộ bằng chứng 1210 gồm `ch_c730f32e78914d68ae86`, `ch_0944aaab2672c29f329b`.

Bộ bằng chứng 1211 gồm `ch_c730f32e78914d68ae86`, `ch_077f56ac39f8d1887a89`.

Bộ bằng chứng 1212 gồm `ch_c730f32e78914d68ae86`, `ch_345d2b150c929be62c95`.

Bộ bằng chứng 1213 gồm `ch_c730f32e78914d68ae86`, `ch_997f6f61e29b2c65fe8c`.

Bộ bằng chứng 1214 gồm `ch_c730f32e78914d68ae86`, `ch_9d0804084275c26f76ec`.

Bộ bằng chứng 1215 gồm `ch_c730f32e78914d68ae86`, `ch_3a07a443d8366234dc4d`.

Bộ bằng chứng 1216 gồm `ch_c730f32e78914d68ae86`, `ch_58139e985678f31c21b7`.

Bộ bằng chứng 1217 gồm `ch_c730f32e78914d68ae86`, `ch_c0900de9ba703601f865`.

Bộ bằng chứng 1218 gồm `ch_c730f32e78914d68ae86`, `ch_5cc1ab0f0f24c0f48847`.

Bộ bằng chứng 1219 gồm `ch_c730f32e78914d68ae86`, `ch_46ccfb6316c88b7ea9d9`.

Bộ bằng chứng 1220 gồm `ch_c730f32e78914d68ae86`, `note_7d2c759dd8f45de97a45`.

Bộ bằng chứng 1221 gồm `ch_c730f32e78914d68ae86`, `note_aa44131a8ae4f888f232`.

Bộ bằng chứng 1222 gồm `ch_c730f32e78914d68ae86`, `note_e05695a6ab14a41cb98e`.

Bộ bằng chứng 1223 gồm `ch_c730f32e78914d68ae86`, `note_5dc4b26be1ce07f16f4b`.

Bộ bằng chứng 1224 gồm `ch_c730f32e78914d68ae86`, `note_42b4e0dda42209829f16`.

Bộ bằng chứng 1225 gồm `ch_c730f32e78914d68ae86`, `note_8cee9e0f00fcd73458b1`.

Bộ bằng chứng 1226 gồm `ch_7fa85a607ce2f742d639`, `ch_218230518eb4c41eddd7`.

Bộ bằng chứng 1227 gồm `ch_7fa85a607ce2f742d639`, `ch_999e1f9a2bfccb86c2cf`.

Bộ bằng chứng 1228 gồm `ch_7fa85a607ce2f742d639`, `ch_65eeb96bf90ad743e2d4`.

Bộ bằng chứng 1229 gồm `ch_7fa85a607ce2f742d639`, `ch_a32d5df9fb3cb95093c4`.

Bộ bằng chứng 1230 gồm `ch_7fa85a607ce2f742d639`, `ch_2a6164edd4f8b6c3f554`.

Bộ bằng chứng 1231 gồm `ch_7fa85a607ce2f742d639`, `ch_f4549463198f82836efa`.

Bộ bằng chứng 1232 gồm `ch_7fa85a607ce2f742d639`, `ch_4a34f12e208ff91b3178`.

Bộ bằng chứng 1233 gồm `ch_7fa85a607ce2f742d639`, `ch_7eb6a8a096a3ed778015`.

Bộ bằng chứng 1234 gồm `ch_7fa85a607ce2f742d639`, `ch_ce6b5d35bf78682f2abf`.

Bộ bằng chứng 1235 gồm `ch_7fa85a607ce2f742d639`, `ch_fae2081dc513c209c668`.

Bộ bằng chứng 1236 gồm `ch_7fa85a607ce2f742d639`, `ch_41da59e91ecb865d5e25`.

Bộ bằng chứng 1237 gồm `ch_7fa85a607ce2f742d639`, `ch_616264220672c132b32e`.

Bộ bằng chứng 1238 gồm `ch_7fa85a607ce2f742d639`, `ch_d578000f74d44aed99e5`.

Bộ bằng chứng 1239 gồm `ch_7fa85a607ce2f742d639`, `ch_d1b36a946b6eeb214b14`.

Bộ bằng chứng 1240 gồm `ch_7fa85a607ce2f742d639`, `ch_ba6ab2c71a22d425d13e`.

Bộ bằng chứng 1241 gồm `ch_7fa85a607ce2f742d639`, `ch_a963e1d544d0632c4bdf`.

Bộ bằng chứng 1242 gồm `ch_7fa85a607ce2f742d639`, `ch_3a10e61dd844f4bd388f`.

Bộ bằng chứng 1243 gồm `ch_7fa85a607ce2f742d639`, `ch_90ab5775902733263c01`.

Bộ bằng chứng 1244 gồm `ch_7fa85a607ce2f742d639`, `ch_eb985abaa21db35a9616`.

Bộ bằng chứng 1245 gồm `ch_7fa85a607ce2f742d639`, `ch_0944aaab2672c29f329b`.

Bộ bằng chứng 1246 gồm `ch_7fa85a607ce2f742d639`, `ch_077f56ac39f8d1887a89`.

Bộ bằng chứng 1247 gồm `ch_7fa85a607ce2f742d639`, `ch_345d2b150c929be62c95`.

Bộ bằng chứng 1248 gồm `ch_7fa85a607ce2f742d639`, `ch_997f6f61e29b2c65fe8c`.

Bộ bằng chứng 1249 gồm `ch_7fa85a607ce2f742d639`, `ch_9d0804084275c26f76ec`.

Bộ bằng chứng 1250 gồm `ch_7fa85a607ce2f742d639`, `ch_3a07a443d8366234dc4d`.

Bộ bằng chứng 1251 gồm `ch_7fa85a607ce2f742d639`, `ch_58139e985678f31c21b7`.

Bộ bằng chứng 1252 gồm `ch_7fa85a607ce2f742d639`, `ch_c0900de9ba703601f865`.

Bộ bằng chứng 1253 gồm `ch_7fa85a607ce2f742d639`, `ch_5cc1ab0f0f24c0f48847`.

Bộ bằng chứng 1254 gồm `ch_7fa85a607ce2f742d639`, `ch_46ccfb6316c88b7ea9d9`.

Bộ bằng chứng 1255 gồm `ch_7fa85a607ce2f742d639`, `note_7d2c759dd8f45de97a45`.

Bộ bằng chứng 1256 gồm `ch_7fa85a607ce2f742d639`, `note_aa44131a8ae4f888f232`.

Bộ bằng chứng 1257 gồm `ch_7fa85a607ce2f742d639`, `note_e05695a6ab14a41cb98e`.

Bộ bằng chứng 1258 gồm `ch_7fa85a607ce2f742d639`, `note_5dc4b26be1ce07f16f4b`.

Bộ bằng chứng 1259 gồm `ch_7fa85a607ce2f742d639`, `note_42b4e0dda42209829f16`.

Bộ bằng chứng 1260 gồm `ch_7fa85a607ce2f742d639`, `note_8cee9e0f00fcd73458b1`.

Bộ bằng chứng 1261 gồm `ch_6883d95189f810a2938d`, `ch_218230518eb4c41eddd7`.

Bộ bằng chứng 1262 gồm `ch_6883d95189f810a2938d`, `ch_999e1f9a2bfccb86c2cf`.

Bộ bằng chứng 1263 gồm `ch_6883d95189f810a2938d`, `ch_65eeb96bf90ad743e2d4`.

Bộ bằng chứng 1264 gồm `ch_6883d95189f810a2938d`, `ch_a32d5df9fb3cb95093c4`.

Bộ bằng chứng 1265 gồm `ch_6883d95189f810a2938d`, `ch_2a6164edd4f8b6c3f554`.

Bộ bằng chứng 1266 gồm `ch_6883d95189f810a2938d`, `ch_f4549463198f82836efa`.

Bộ bằng chứng 1267 gồm `ch_6883d95189f810a2938d`, `ch_4a34f12e208ff91b3178`.

Bộ bằng chứng 1268 gồm `ch_6883d95189f810a2938d`, `ch_7eb6a8a096a3ed778015`.

Bộ bằng chứng 1269 gồm `ch_6883d95189f810a2938d`, `ch_ce6b5d35bf78682f2abf`.

Bộ bằng chứng 1270 gồm `ch_6883d95189f810a2938d`, `ch_fae2081dc513c209c668`.

Bộ bằng chứng 1271 gồm `ch_6883d95189f810a2938d`, `ch_41da59e91ecb865d5e25`.

Bộ bằng chứng 1272 gồm `ch_6883d95189f810a2938d`, `ch_616264220672c132b32e`.

Bộ bằng chứng 1273 gồm `ch_6883d95189f810a2938d`, `ch_d578000f74d44aed99e5`.

Bộ bằng chứng 1274 gồm `ch_6883d95189f810a2938d`, `ch_d1b36a946b6eeb214b14`.

Bộ bằng chứng 1275 gồm `ch_6883d95189f810a2938d`, `ch_ba6ab2c71a22d425d13e`.

Bộ bằng chứng 1276 gồm `ch_6883d95189f810a2938d`, `ch_a963e1d544d0632c4bdf`.

Bộ bằng chứng 1277 gồm `ch_6883d95189f810a2938d`, `ch_3a10e61dd844f4bd388f`.

Bộ bằng chứng 1278 gồm `ch_6883d95189f810a2938d`, `ch_90ab5775902733263c01`.

Bộ bằng chứng 1279 gồm `ch_6883d95189f810a2938d`, `ch_eb985abaa21db35a9616`.

Bộ bằng chứng 1280 gồm `ch_6883d95189f810a2938d`, `ch_0944aaab2672c29f329b`.

Bộ bằng chứng 1281 gồm `ch_6883d95189f810a2938d`, `ch_077f56ac39f8d1887a89`.

Bộ bằng chứng 1282 gồm `ch_6883d95189f810a2938d`, `ch_345d2b150c929be62c95`.

Bộ bằng chứng 1283 gồm `ch_6883d95189f810a2938d`, `ch_997f6f61e29b2c65fe8c`.

Bộ bằng chứng 1284 gồm `ch_6883d95189f810a2938d`, `ch_9d0804084275c26f76ec`.

Bộ bằng chứng 1285 gồm `ch_6883d95189f810a2938d`, `ch_3a07a443d8366234dc4d`.

Bộ bằng chứng 1286 gồm `ch_6883d95189f810a2938d`, `ch_58139e985678f31c21b7`.

Bộ bằng chứng 1287 gồm `ch_6883d95189f810a2938d`, `ch_c0900de9ba703601f865`.

Bộ bằng chứng 1288 gồm `ch_6883d95189f810a2938d`, `ch_5cc1ab0f0f24c0f48847`.

Bộ bằng chứng 1289 gồm `ch_6883d95189f810a2938d`, `ch_46ccfb6316c88b7ea9d9`.

Bộ bằng chứng 1290 gồm `ch_6883d95189f810a2938d`, `note_7d2c759dd8f45de97a45`.

Bộ bằng chứng 1291 gồm `ch_6883d95189f810a2938d`, `note_aa44131a8ae4f888f232`.

Bộ bằng chứng 1292 gồm `ch_6883d95189f810a2938d`, `note_e05695a6ab14a41cb98e`.

Bộ bằng chứng 1293 gồm `ch_6883d95189f810a2938d`, `note_5dc4b26be1ce07f16f4b`.

Bộ bằng chứng 1294 gồm `ch_6883d95189f810a2938d`, `note_42b4e0dda42209829f16`.

Bộ bằng chứng 1295 gồm `ch_6883d95189f810a2938d`, `note_8cee9e0f00fcd73458b1`.

Bộ bằng chứng 1296 gồm `note_a6ba81ee82ccefc7039e`, `ch_218230518eb4c41eddd7`.

Bộ bằng chứng 1297 gồm `note_a6ba81ee82ccefc7039e`, `ch_999e1f9a2bfccb86c2cf`.

Bộ bằng chứng 1298 gồm `note_a6ba81ee82ccefc7039e`, `ch_65eeb96bf90ad743e2d4`.

Bộ bằng chứng 1299 gồm `note_a6ba81ee82ccefc7039e`, `ch_a32d5df9fb3cb95093c4`.

Bộ bằng chứng 1300 gồm `note_a6ba81ee82ccefc7039e`, `ch_2a6164edd4f8b6c3f554`.

Bộ bằng chứng 1301 gồm `note_a6ba81ee82ccefc7039e`, `ch_f4549463198f82836efa`.

Bộ bằng chứng 1302 gồm `note_a6ba81ee82ccefc7039e`, `ch_4a34f12e208ff91b3178`.

Bộ bằng chứng 1303 gồm `note_a6ba81ee82ccefc7039e`, `ch_7eb6a8a096a3ed778015`.

Bộ bằng chứng 1304 gồm `note_a6ba81ee82ccefc7039e`, `ch_ce6b5d35bf78682f2abf`.

Bộ bằng chứng 1305 gồm `note_a6ba81ee82ccefc7039e`, `ch_fae2081dc513c209c668`.

Bộ bằng chứng 1306 gồm `note_a6ba81ee82ccefc7039e`, `ch_41da59e91ecb865d5e25`.

Bộ bằng chứng 1307 gồm `note_a6ba81ee82ccefc7039e`, `ch_616264220672c132b32e`.

Bộ bằng chứng 1308 gồm `note_a6ba81ee82ccefc7039e`, `ch_d578000f74d44aed99e5`.

Bộ bằng chứng 1309 gồm `note_a6ba81ee82ccefc7039e`, `ch_d1b36a946b6eeb214b14`.

Bộ bằng chứng 1310 gồm `note_a6ba81ee82ccefc7039e`, `ch_ba6ab2c71a22d425d13e`.

Bộ bằng chứng 1311 gồm `note_a6ba81ee82ccefc7039e`, `ch_a963e1d544d0632c4bdf`.

Bộ bằng chứng 1312 gồm `note_a6ba81ee82ccefc7039e`, `ch_3a10e61dd844f4bd388f`.

Bộ bằng chứng 1313 gồm `note_a6ba81ee82ccefc7039e`, `ch_90ab5775902733263c01`.

Bộ bằng chứng 1314 gồm `note_a6ba81ee82ccefc7039e`, `ch_eb985abaa21db35a9616`.

Bộ bằng chứng 1315 gồm `note_a6ba81ee82ccefc7039e`, `ch_0944aaab2672c29f329b`.

Bộ bằng chứng 1316 gồm `note_a6ba81ee82ccefc7039e`, `ch_077f56ac39f8d1887a89`.

Bộ bằng chứng 1317 gồm `note_a6ba81ee82ccefc7039e`, `ch_345d2b150c929be62c95`.

Bộ bằng chứng 1318 gồm `note_a6ba81ee82ccefc7039e`, `ch_997f6f61e29b2c65fe8c`.

Bộ bằng chứng 1319 gồm `note_a6ba81ee82ccefc7039e`, `ch_9d0804084275c26f76ec`.

Bộ bằng chứng 1320 gồm `note_a6ba81ee82ccefc7039e`, `ch_3a07a443d8366234dc4d`.

Bộ bằng chứng 1321 gồm `note_a6ba81ee82ccefc7039e`, `ch_58139e985678f31c21b7`.

Bộ bằng chứng 1322 gồm `note_a6ba81ee82ccefc7039e`, `ch_c0900de9ba703601f865`.

Bộ bằng chứng 1323 gồm `note_a6ba81ee82ccefc7039e`, `ch_5cc1ab0f0f24c0f48847`.

Bộ bằng chứng 1324 gồm `note_a6ba81ee82ccefc7039e`, `ch_46ccfb6316c88b7ea9d9`.

Bộ bằng chứng 1325 gồm `note_a6ba81ee82ccefc7039e`, `note_7d2c759dd8f45de97a45`.

Bộ bằng chứng 1326 gồm `note_a6ba81ee82ccefc7039e`, `note_aa44131a8ae4f888f232`.

Bộ bằng chứng 1327 gồm `note_a6ba81ee82ccefc7039e`, `note_e05695a6ab14a41cb98e`.

Bộ bằng chứng 1328 gồm `note_a6ba81ee82ccefc7039e`, `note_5dc4b26be1ce07f16f4b`.

Bộ bằng chứng 1329 gồm `note_a6ba81ee82ccefc7039e`, `note_42b4e0dda42209829f16`.

Bộ bằng chứng 1330 gồm `note_a6ba81ee82ccefc7039e`, `note_8cee9e0f00fcd73458b1`.

Bộ bằng chứng 1331 gồm `note_2740c69dec5adc115c63`, `ch_218230518eb4c41eddd7`.

Bộ bằng chứng 1332 gồm `note_2740c69dec5adc115c63`, `ch_999e1f9a2bfccb86c2cf`.

Bộ bằng chứng 1333 gồm `note_2740c69dec5adc115c63`, `ch_65eeb96bf90ad743e2d4`.

Bộ bằng chứng 1334 gồm `note_2740c69dec5adc115c63`, `ch_a32d5df9fb3cb95093c4`.

Bộ bằng chứng 1335 gồm `note_2740c69dec5adc115c63`, `ch_2a6164edd4f8b6c3f554`.

Bộ bằng chứng 1336 gồm `note_2740c69dec5adc115c63`, `ch_f4549463198f82836efa`.

Bộ bằng chứng 1337 gồm `note_2740c69dec5adc115c63`, `ch_4a34f12e208ff91b3178`.

Bộ bằng chứng 1338 gồm `note_2740c69dec5adc115c63`, `ch_7eb6a8a096a3ed778015`.

Bộ bằng chứng 1339 gồm `note_2740c69dec5adc115c63`, `ch_ce6b5d35bf78682f2abf`.

Bộ bằng chứng 1340 gồm `note_2740c69dec5adc115c63`, `ch_fae2081dc513c209c668`.

Bộ bằng chứng 1341 gồm `note_2740c69dec5adc115c63`, `ch_41da59e91ecb865d5e25`.

Bộ bằng chứng 1342 gồm `note_2740c69dec5adc115c63`, `ch_616264220672c132b32e`.

Bộ bằng chứng 1343 gồm `note_2740c69dec5adc115c63`, `ch_d578000f74d44aed99e5`.

Bộ bằng chứng 1344 gồm `note_2740c69dec5adc115c63`, `ch_d1b36a946b6eeb214b14`.

Bộ bằng chứng 1345 gồm `note_2740c69dec5adc115c63`, `ch_ba6ab2c71a22d425d13e`.

Bộ bằng chứng 1346 gồm `note_2740c69dec5adc115c63`, `ch_a963e1d544d0632c4bdf`.

Bộ bằng chứng 1347 gồm `note_2740c69dec5adc115c63`, `ch_3a10e61dd844f4bd388f`.

Bộ bằng chứng 1348 gồm `note_2740c69dec5adc115c63`, `ch_90ab5775902733263c01`.

Bộ bằng chứng 1349 gồm `note_2740c69dec5adc115c63`, `ch_eb985abaa21db35a9616`.

Bộ bằng chứng 1350 gồm `note_2740c69dec5adc115c63`, `ch_0944aaab2672c29f329b`.

Bộ bằng chứng 1351 gồm `note_2740c69dec5adc115c63`, `ch_077f56ac39f8d1887a89`.

Bộ bằng chứng 1352 gồm `note_2740c69dec5adc115c63`, `ch_345d2b150c929be62c95`.

Bộ bằng chứng 1353 gồm `note_2740c69dec5adc115c63`, `ch_997f6f61e29b2c65fe8c`.

Bộ bằng chứng 1354 gồm `note_2740c69dec5adc115c63`, `ch_9d0804084275c26f76ec`.

Bộ bằng chứng 1355 gồm `note_2740c69dec5adc115c63`, `ch_3a07a443d8366234dc4d`.

Bộ bằng chứng 1356 gồm `note_2740c69dec5adc115c63`, `ch_58139e985678f31c21b7`.

Bộ bằng chứng 1357 gồm `note_2740c69dec5adc115c63`, `ch_c0900de9ba703601f865`.

Bộ bằng chứng 1358 gồm `note_2740c69dec5adc115c63`, `ch_5cc1ab0f0f24c0f48847`.

Bộ bằng chứng 1359 gồm `note_2740c69dec5adc115c63`, `ch_46ccfb6316c88b7ea9d9`.

Bộ bằng chứng 1360 gồm `note_2740c69dec5adc115c63`, `note_7d2c759dd8f45de97a45`.

Bộ bằng chứng 1361 gồm `note_2740c69dec5adc115c63`, `note_aa44131a8ae4f888f232`.

Bộ bằng chứng 1362 gồm `note_2740c69dec5adc115c63`, `note_e05695a6ab14a41cb98e`.

Bộ bằng chứng 1363 gồm `note_2740c69dec5adc115c63`, `note_5dc4b26be1ce07f16f4b`.

Bộ bằng chứng 1364 gồm `note_2740c69dec5adc115c63`, `note_42b4e0dda42209829f16`.

Bộ bằng chứng 1365 gồm `note_2740c69dec5adc115c63`, `note_8cee9e0f00fcd73458b1`.

Bộ bằng chứng 1366 gồm `note_b67e462db0656370b706`, `ch_218230518eb4c41eddd7`.

Bộ bằng chứng 1367 gồm `note_b67e462db0656370b706`, `ch_999e1f9a2bfccb86c2cf`.

Bộ bằng chứng 1368 gồm `note_b67e462db0656370b706`, `ch_65eeb96bf90ad743e2d4`.

Bộ bằng chứng 1369 gồm `note_b67e462db0656370b706`, `ch_a32d5df9fb3cb95093c4`.

Bộ bằng chứng 1370 gồm `note_b67e462db0656370b706`, `ch_2a6164edd4f8b6c3f554`.

Bộ bằng chứng 1371 gồm `note_b67e462db0656370b706`, `ch_f4549463198f82836efa`.

Bộ bằng chứng 1372 gồm `note_b67e462db0656370b706`, `ch_4a34f12e208ff91b3178`.

Bộ bằng chứng 1373 gồm `note_b67e462db0656370b706`, `ch_7eb6a8a096a3ed778015`.

Bộ bằng chứng 1374 gồm `note_b67e462db0656370b706`, `ch_ce6b5d35bf78682f2abf`.

Bộ bằng chứng 1375 gồm `note_b67e462db0656370b706`, `ch_fae2081dc513c209c668`.

Bộ bằng chứng 1376 gồm `note_b67e462db0656370b706`, `ch_41da59e91ecb865d5e25`.

Bộ bằng chứng 1377 gồm `note_b67e462db0656370b706`, `ch_616264220672c132b32e`.

Bộ bằng chứng 1378 gồm `note_b67e462db0656370b706`, `ch_d578000f74d44aed99e5`.

Bộ bằng chứng 1379 gồm `note_b67e462db0656370b706`, `ch_d1b36a946b6eeb214b14`.

Bộ bằng chứng 1380 gồm `note_b67e462db0656370b706`, `ch_ba6ab2c71a22d425d13e`.

Bộ bằng chứng 1381 gồm `note_b67e462db0656370b706`, `ch_a963e1d544d0632c4bdf`.

Bộ bằng chứng 1382 gồm `note_b67e462db0656370b706`, `ch_3a10e61dd844f4bd388f`.

Bộ bằng chứng 1383 gồm `note_b67e462db0656370b706`, `ch_90ab5775902733263c01`.

Bộ bằng chứng 1384 gồm `note_b67e462db0656370b706`, `ch_eb985abaa21db35a9616`.

Bộ bằng chứng 1385 gồm `note_b67e462db0656370b706`, `ch_0944aaab2672c29f329b`.

Bộ bằng chứng 1386 gồm `note_b67e462db0656370b706`, `ch_077f56ac39f8d1887a89`.

Bộ bằng chứng 1387 gồm `note_b67e462db0656370b706`, `ch_345d2b150c929be62c95`.

Bộ bằng chứng 1388 gồm `note_b67e462db0656370b706`, `ch_997f6f61e29b2c65fe8c`.

Bộ bằng chứng 1389 gồm `note_b67e462db0656370b706`, `ch_9d0804084275c26f76ec`.

Bộ bằng chứng 1390 gồm `note_b67e462db0656370b706`, `ch_3a07a443d8366234dc4d`.

Bộ bằng chứng 1391 gồm `note_b67e462db0656370b706`, `ch_58139e985678f31c21b7`.

Bộ bằng chứng 1392 gồm `note_b67e462db0656370b706`, `ch_c0900de9ba703601f865`.

Bộ bằng chứng 1393 gồm `note_b67e462db0656370b706`, `ch_5cc1ab0f0f24c0f48847`.

Bộ bằng chứng 1394 gồm `note_b67e462db0656370b706`, `ch_46ccfb6316c88b7ea9d9`.

Bộ bằng chứng 1395 gồm `note_b67e462db0656370b706`, `note_7d2c759dd8f45de97a45`.

Bộ bằng chứng 1396 gồm `note_b67e462db0656370b706`, `note_aa44131a8ae4f888f232`.

Bộ bằng chứng 1397 gồm `note_b67e462db0656370b706`, `note_e05695a6ab14a41cb98e`.

Bộ bằng chứng 1398 gồm `note_b67e462db0656370b706`, `note_5dc4b26be1ce07f16f4b`.

Bộ bằng chứng 1399 gồm `note_b67e462db0656370b706`, `note_42b4e0dda42209829f16`.

Bộ bằng chứng 1400 gồm `note_b67e462db0656370b706`, `note_8cee9e0f00fcd73458b1`.

Bộ bằng chứng 1401 gồm `note_d0661ae5e61305049952`, `ch_218230518eb4c41eddd7`.

Bộ bằng chứng 1402 gồm `note_d0661ae5e61305049952`, `ch_999e1f9a2bfccb86c2cf`.

Bộ bằng chứng 1403 gồm `note_d0661ae5e61305049952`, `ch_65eeb96bf90ad743e2d4`.

Bộ bằng chứng 1404 gồm `note_d0661ae5e61305049952`, `ch_a32d5df9fb3cb95093c4`.

Bộ bằng chứng 1405 gồm `note_d0661ae5e61305049952`, `ch_2a6164edd4f8b6c3f554`.

Bộ bằng chứng 1406 gồm `note_d0661ae5e61305049952`, `ch_f4549463198f82836efa`.

Bộ bằng chứng 1407 gồm `note_d0661ae5e61305049952`, `ch_4a34f12e208ff91b3178`.

Bộ bằng chứng 1408 gồm `note_d0661ae5e61305049952`, `ch_7eb6a8a096a3ed778015`.

Bộ bằng chứng 1409 gồm `note_d0661ae5e61305049952`, `ch_ce6b5d35bf78682f2abf`.

Bộ bằng chứng 1410 gồm `note_d0661ae5e61305049952`, `ch_fae2081dc513c209c668`.

Bộ bằng chứng 1411 gồm `note_d0661ae5e61305049952`, `ch_41da59e91ecb865d5e25`.

Bộ bằng chứng 1412 gồm `note_d0661ae5e61305049952`, `ch_616264220672c132b32e`.

Bộ bằng chứng 1413 gồm `note_d0661ae5e61305049952`, `ch_d578000f74d44aed99e5`.

Bộ bằng chứng 1414 gồm `note_d0661ae5e61305049952`, `ch_d1b36a946b6eeb214b14`.

Bộ bằng chứng 1415 gồm `note_d0661ae5e61305049952`, `ch_ba6ab2c71a22d425d13e`.

Bộ bằng chứng 1416 gồm `note_d0661ae5e61305049952`, `ch_a963e1d544d0632c4bdf`.

Bộ bằng chứng 1417 gồm `note_d0661ae5e61305049952`, `ch_3a10e61dd844f4bd388f`.

Bộ bằng chứng 1418 gồm `note_d0661ae5e61305049952`, `ch_90ab5775902733263c01`.

Bộ bằng chứng 1419 gồm `note_d0661ae5e61305049952`, `ch_eb985abaa21db35a9616`.

Bộ bằng chứng 1420 gồm `note_d0661ae5e61305049952`, `ch_0944aaab2672c29f329b`.

Bộ bằng chứng 1421 gồm `note_d0661ae5e61305049952`, `ch_077f56ac39f8d1887a89`.

Bộ bằng chứng 1422 gồm `note_d0661ae5e61305049952`, `ch_345d2b150c929be62c95`.

Bộ bằng chứng 1423 gồm `note_d0661ae5e61305049952`, `ch_997f6f61e29b2c65fe8c`.

Bộ bằng chứng 1424 gồm `note_d0661ae5e61305049952`, `ch_9d0804084275c26f76ec`.

Bộ bằng chứng 1425 gồm `note_d0661ae5e61305049952`, `ch_3a07a443d8366234dc4d`.

Bộ bằng chứng 1426 gồm `note_d0661ae5e61305049952`, `ch_58139e985678f31c21b7`.

Bộ bằng chứng 1427 gồm `note_d0661ae5e61305049952`, `ch_c0900de9ba703601f865`.

Bộ bằng chứng 1428 gồm `note_d0661ae5e61305049952`, `ch_5cc1ab0f0f24c0f48847`.

Bộ bằng chứng 1429 gồm `note_d0661ae5e61305049952`, `ch_46ccfb6316c88b7ea9d9`.

Bộ bằng chứng 1430 gồm `note_d0661ae5e61305049952`, `note_7d2c759dd8f45de97a45`.

Bộ bằng chứng 1431 gồm `note_d0661ae5e61305049952`, `note_aa44131a8ae4f888f232`.

Bộ bằng chứng 1432 gồm `note_d0661ae5e61305049952`, `note_e05695a6ab14a41cb98e`.

Bộ bằng chứng 1433 gồm `note_d0661ae5e61305049952`, `note_5dc4b26be1ce07f16f4b`.

Bộ bằng chứng 1434 gồm `note_d0661ae5e61305049952`, `note_42b4e0dda42209829f16`.

Bộ bằng chứng 1435 gồm `note_d0661ae5e61305049952`, `note_8cee9e0f00fcd73458b1`.

Bộ bằng chứng 1436 gồm `note_5a22ce92a737eb3d7d1b`, `ch_218230518eb4c41eddd7`.

Bộ bằng chứng 1437 gồm `note_5a22ce92a737eb3d7d1b`, `ch_999e1f9a2bfccb86c2cf`.

Bộ bằng chứng 1438 gồm `note_5a22ce92a737eb3d7d1b`, `ch_65eeb96bf90ad743e2d4`.

Bộ bằng chứng 1439 gồm `note_5a22ce92a737eb3d7d1b`, `ch_a32d5df9fb3cb95093c4`.

Bộ bằng chứng 1440 gồm `note_5a22ce92a737eb3d7d1b`, `ch_2a6164edd4f8b6c3f554`.

Bộ bằng chứng 1441 gồm `note_5a22ce92a737eb3d7d1b`, `ch_f4549463198f82836efa`.

Bộ bằng chứng 1442 gồm `note_5a22ce92a737eb3d7d1b`, `ch_4a34f12e208ff91b3178`.

Bộ bằng chứng 1443 gồm `note_5a22ce92a737eb3d7d1b`, `ch_7eb6a8a096a3ed778015`.

Bộ bằng chứng 1444 gồm `note_5a22ce92a737eb3d7d1b`, `ch_ce6b5d35bf78682f2abf`.

Bộ bằng chứng 1445 gồm `note_5a22ce92a737eb3d7d1b`, `ch_fae2081dc513c209c668`.

Bộ bằng chứng 1446 gồm `note_5a22ce92a737eb3d7d1b`, `ch_41da59e91ecb865d5e25`.

Bộ bằng chứng 1447 gồm `note_5a22ce92a737eb3d7d1b`, `ch_616264220672c132b32e`.

Bộ bằng chứng 1448 gồm `note_5a22ce92a737eb3d7d1b`, `ch_d578000f74d44aed99e5`.

Bộ bằng chứng 1449 gồm `note_5a22ce92a737eb3d7d1b`, `ch_d1b36a946b6eeb214b14`.

Bộ bằng chứng 1450 gồm `note_5a22ce92a737eb3d7d1b`, `ch_ba6ab2c71a22d425d13e`.

Bộ bằng chứng 1451 gồm `note_5a22ce92a737eb3d7d1b`, `ch_a963e1d544d0632c4bdf`.

Bộ bằng chứng 1452 gồm `note_5a22ce92a737eb3d7d1b`, `ch_3a10e61dd844f4bd388f`.

Bộ bằng chứng 1453 gồm `note_5a22ce92a737eb3d7d1b`, `ch_90ab5775902733263c01`.

Bộ bằng chứng 1454 gồm `note_5a22ce92a737eb3d7d1b`, `ch_eb985abaa21db35a9616`.

Bộ bằng chứng 1455 gồm `note_5a22ce92a737eb3d7d1b`, `ch_0944aaab2672c29f329b`.

Bộ bằng chứng 1456 gồm `note_5a22ce92a737eb3d7d1b`, `ch_077f56ac39f8d1887a89`.

Bộ bằng chứng 1457 gồm `note_5a22ce92a737eb3d7d1b`, `ch_345d2b150c929be62c95`.

Bộ bằng chứng 1458 gồm `note_5a22ce92a737eb3d7d1b`, `ch_997f6f61e29b2c65fe8c`.

Bộ bằng chứng 1459 gồm `note_5a22ce92a737eb3d7d1b`, `ch_9d0804084275c26f76ec`.

Bộ bằng chứng 1460 gồm `note_5a22ce92a737eb3d7d1b`, `ch_3a07a443d8366234dc4d`.

Bộ bằng chứng 1461 gồm `note_5a22ce92a737eb3d7d1b`, `ch_58139e985678f31c21b7`.

Bộ bằng chứng 1462 gồm `note_5a22ce92a737eb3d7d1b`, `ch_c0900de9ba703601f865`.

Bộ bằng chứng 1463 gồm `note_5a22ce92a737eb3d7d1b`, `ch_5cc1ab0f0f24c0f48847`.

Bộ bằng chứng 1464 gồm `note_5a22ce92a737eb3d7d1b`, `ch_46ccfb6316c88b7ea9d9`.

Bộ bằng chứng 1465 gồm `note_5a22ce92a737eb3d7d1b`, `note_7d2c759dd8f45de97a45`.

Bộ bằng chứng 1466 gồm `note_5a22ce92a737eb3d7d1b`, `note_aa44131a8ae4f888f232`.

Bộ bằng chứng 1467 gồm `note_5a22ce92a737eb3d7d1b`, `note_e05695a6ab14a41cb98e`.

Bộ bằng chứng 1468 gồm `note_5a22ce92a737eb3d7d1b`, `note_5dc4b26be1ce07f16f4b`.

Bộ bằng chứng 1469 gồm `note_5a22ce92a737eb3d7d1b`, `note_42b4e0dda42209829f16`.

Bộ bằng chứng 1470 gồm `note_5a22ce92a737eb3d7d1b`, `note_8cee9e0f00fcd73458b1`.

Bộ bằng chứng 1471 gồm `note_0edf7b16ce46afd93e31`, `ch_218230518eb4c41eddd7`.

Bộ bằng chứng 1472 gồm `note_0edf7b16ce46afd93e31`, `ch_999e1f9a2bfccb86c2cf`.

Bộ bằng chứng 1473 gồm `note_0edf7b16ce46afd93e31`, `ch_65eeb96bf90ad743e2d4`.

Bộ bằng chứng 1474 gồm `note_0edf7b16ce46afd93e31`, `ch_a32d5df9fb3cb95093c4`.

Bộ bằng chứng 1475 gồm `note_0edf7b16ce46afd93e31`, `ch_2a6164edd4f8b6c3f554`.

Bộ bằng chứng 1476 gồm `note_0edf7b16ce46afd93e31`, `ch_f4549463198f82836efa`.

Bộ bằng chứng 1477 gồm `note_0edf7b16ce46afd93e31`, `ch_4a34f12e208ff91b3178`.

Bộ bằng chứng 1478 gồm `note_0edf7b16ce46afd93e31`, `ch_7eb6a8a096a3ed778015`.

Bộ bằng chứng 1479 gồm `note_0edf7b16ce46afd93e31`, `ch_ce6b5d35bf78682f2abf`.

Bộ bằng chứng 1480 gồm `note_0edf7b16ce46afd93e31`, `ch_fae2081dc513c209c668`.

Bộ bằng chứng 1481 gồm `note_0edf7b16ce46afd93e31`, `ch_41da59e91ecb865d5e25`.

Bộ bằng chứng 1482 gồm `note_0edf7b16ce46afd93e31`, `ch_616264220672c132b32e`.

Bộ bằng chứng 1483 gồm `note_0edf7b16ce46afd93e31`, `ch_d578000f74d44aed99e5`.

Bộ bằng chứng 1484 gồm `note_0edf7b16ce46afd93e31`, `ch_d1b36a946b6eeb214b14`.

Bộ bằng chứng 1485 gồm `note_0edf7b16ce46afd93e31`, `ch_ba6ab2c71a22d425d13e`.

Bộ bằng chứng 1486 gồm `note_0edf7b16ce46afd93e31`, `ch_a963e1d544d0632c4bdf`.

Bộ bằng chứng 1487 gồm `note_0edf7b16ce46afd93e31`, `ch_3a10e61dd844f4bd388f`.

Bộ bằng chứng 1488 gồm `note_0edf7b16ce46afd93e31`, `ch_90ab5775902733263c01`.

Bộ bằng chứng 1489 gồm `note_0edf7b16ce46afd93e31`, `ch_eb985abaa21db35a9616`.

Bộ bằng chứng 1490 gồm `note_0edf7b16ce46afd93e31`, `ch_0944aaab2672c29f329b`.

Bộ bằng chứng 1491 gồm `note_0edf7b16ce46afd93e31`, `ch_077f56ac39f8d1887a89`.

Bộ bằng chứng 1492 gồm `note_0edf7b16ce46afd93e31`, `ch_345d2b150c929be62c95`.

Bộ bằng chứng 1493 gồm `note_0edf7b16ce46afd93e31`, `ch_997f6f61e29b2c65fe8c`.

Bộ bằng chứng 1494 gồm `note_0edf7b16ce46afd93e31`, `ch_9d0804084275c26f76ec`.

Bộ bằng chứng 1495 gồm `note_0edf7b16ce46afd93e31`, `ch_3a07a443d8366234dc4d`.

Bộ bằng chứng 1496 gồm `note_0edf7b16ce46afd93e31`, `ch_58139e985678f31c21b7`.

Bộ bằng chứng 1497 gồm `note_0edf7b16ce46afd93e31`, `ch_c0900de9ba703601f865`.

Bộ bằng chứng 1498 gồm `note_0edf7b16ce46afd93e31`, `ch_5cc1ab0f0f24c0f48847`.

Bộ bằng chứng 1499 gồm `note_0edf7b16ce46afd93e31`, `ch_46ccfb6316c88b7ea9d9`.

Bộ bằng chứng 1500 gồm `note_0edf7b16ce46afd93e31`, `note_7d2c759dd8f45de97a45`.

Bộ bằng chứng 1501 gồm `note_0edf7b16ce46afd93e31`, `note_aa44131a8ae4f888f232`.

Bộ bằng chứng 1502 gồm `note_0edf7b16ce46afd93e31`, `note_e05695a6ab14a41cb98e`.

Bộ bằng chứng 1503 gồm `note_0edf7b16ce46afd93e31`, `note_5dc4b26be1ce07f16f4b`.

Bộ bằng chứng 1504 gồm `note_0edf7b16ce46afd93e31`, `note_42b4e0dda42209829f16`.

Bộ bằng chứng 1505 gồm `note_0edf7b16ce46afd93e31`, `note_8cee9e0f00fcd73458b1`.

Bộ bằng chứng 1506 gồm `note_bd07ef47ff5023a279e2`, `ch_218230518eb4c41eddd7`.

Bộ bằng chứng 1507 gồm `note_bd07ef47ff5023a279e2`, `ch_999e1f9a2bfccb86c2cf`.

Bộ bằng chứng 1508 gồm `note_bd07ef47ff5023a279e2`, `ch_65eeb96bf90ad743e2d4`.

Bộ bằng chứng 1509 gồm `note_bd07ef47ff5023a279e2`, `ch_a32d5df9fb3cb95093c4`.

Bộ bằng chứng 1510 gồm `note_bd07ef47ff5023a279e2`, `ch_2a6164edd4f8b6c3f554`.

Bộ bằng chứng 1511 gồm `note_bd07ef47ff5023a279e2`, `ch_f4549463198f82836efa`.

Bộ bằng chứng 1512 gồm `note_bd07ef47ff5023a279e2`, `ch_4a34f12e208ff91b3178`.

Bộ bằng chứng 1513 gồm `note_bd07ef47ff5023a279e2`, `ch_7eb6a8a096a3ed778015`.

Bộ bằng chứng 1514 gồm `note_bd07ef47ff5023a279e2`, `ch_ce6b5d35bf78682f2abf`.

Bộ bằng chứng 1515 gồm `note_bd07ef47ff5023a279e2`, `ch_fae2081dc513c209c668`.

Bộ bằng chứng 1516 gồm `note_bd07ef47ff5023a279e2`, `ch_41da59e91ecb865d5e25`.

Bộ bằng chứng 1517 gồm `note_bd07ef47ff5023a279e2`, `ch_616264220672c132b32e`.

Bộ bằng chứng 1518 gồm `note_bd07ef47ff5023a279e2`, `ch_d578000f74d44aed99e5`.

Bộ bằng chứng 1519 gồm `note_bd07ef47ff5023a279e2`, `ch_d1b36a946b6eeb214b14`.

Bộ bằng chứng 1520 gồm `note_bd07ef47ff5023a279e2`, `ch_ba6ab2c71a22d425d13e`.

Bộ bằng chứng 1521 gồm `note_bd07ef47ff5023a279e2`, `ch_a963e1d544d0632c4bdf`.

Bộ bằng chứng 1522 gồm `note_bd07ef47ff5023a279e2`, `ch_3a10e61dd844f4bd388f`.

Bộ bằng chứng 1523 gồm `note_bd07ef47ff5023a279e2`, `ch_90ab5775902733263c01`.

Bộ bằng chứng 1524 gồm `note_bd07ef47ff5023a279e2`, `ch_eb985abaa21db35a9616`.

Bộ bằng chứng 1525 gồm `note_bd07ef47ff5023a279e2`, `ch_0944aaab2672c29f329b`.

Bộ bằng chứng 1526 gồm `note_bd07ef47ff5023a279e2`, `ch_077f56ac39f8d1887a89`.

Bộ bằng chứng 1527 gồm `note_bd07ef47ff5023a279e2`, `ch_345d2b150c929be62c95`.

Bộ bằng chứng 1528 gồm `note_bd07ef47ff5023a279e2`, `ch_997f6f61e29b2c65fe8c`.

Bộ bằng chứng 1529 gồm `note_bd07ef47ff5023a279e2`, `ch_9d0804084275c26f76ec`.

Bộ bằng chứng 1530 gồm `note_bd07ef47ff5023a279e2`, `ch_3a07a443d8366234dc4d`.

Bộ bằng chứng 1531 gồm `note_bd07ef47ff5023a279e2`, `ch_58139e985678f31c21b7`.

Bộ bằng chứng 1532 gồm `note_bd07ef47ff5023a279e2`, `ch_c0900de9ba703601f865`.

Bộ bằng chứng 1533 gồm `note_bd07ef47ff5023a279e2`, `ch_5cc1ab0f0f24c0f48847`.

Bộ bằng chứng 1534 gồm `note_bd07ef47ff5023a279e2`, `ch_46ccfb6316c88b7ea9d9`.

Bộ bằng chứng 1535 gồm `note_bd07ef47ff5023a279e2`, `note_7d2c759dd8f45de97a45`.

Bộ bằng chứng 1536 gồm `note_bd07ef47ff5023a279e2`, `note_aa44131a8ae4f888f232`.

Bộ bằng chứng 1537 gồm `note_bd07ef47ff5023a279e2`, `note_e05695a6ab14a41cb98e`.

Bộ bằng chứng 1538 gồm `note_bd07ef47ff5023a279e2`, `note_5dc4b26be1ce07f16f4b`.

Bộ bằng chứng 1539 gồm `note_bd07ef47ff5023a279e2`, `note_42b4e0dda42209829f16`.

Bộ bằng chứng 1540 gồm `note_bd07ef47ff5023a279e2`, `note_8cee9e0f00fcd73458b1`.

Bộ bằng chứng 1541 gồm `note_986c0fe6d176a4da56bc`, `ch_218230518eb4c41eddd7`.

Bộ bằng chứng 1542 gồm `note_986c0fe6d176a4da56bc`, `ch_999e1f9a2bfccb86c2cf`.

Bộ bằng chứng 1543 gồm `note_986c0fe6d176a4da56bc`, `ch_65eeb96bf90ad743e2d4`.

Bộ bằng chứng 1544 gồm `note_986c0fe6d176a4da56bc`, `ch_a32d5df9fb3cb95093c4`.

Bộ bằng chứng 1545 gồm `note_986c0fe6d176a4da56bc`, `ch_2a6164edd4f8b6c3f554`.

Bộ bằng chứng 1546 gồm `note_986c0fe6d176a4da56bc`, `ch_f4549463198f82836efa`.

Bộ bằng chứng 1547 gồm `note_986c0fe6d176a4da56bc`, `ch_4a34f12e208ff91b3178`.

Bộ bằng chứng 1548 gồm `note_986c0fe6d176a4da56bc`, `ch_7eb6a8a096a3ed778015`.

Bộ bằng chứng 1549 gồm `note_986c0fe6d176a4da56bc`, `ch_ce6b5d35bf78682f2abf`.

Bộ bằng chứng 1550 gồm `note_986c0fe6d176a4da56bc`, `ch_fae2081dc513c209c668`.

Bộ bằng chứng 1551 gồm `note_986c0fe6d176a4da56bc`, `ch_41da59e91ecb865d5e25`.

Bộ bằng chứng 1552 gồm `note_986c0fe6d176a4da56bc`, `ch_616264220672c132b32e`.

Bộ bằng chứng 1553 gồm `note_986c0fe6d176a4da56bc`, `ch_d578000f74d44aed99e5`.

Bộ bằng chứng 1554 gồm `note_986c0fe6d176a4da56bc`, `ch_d1b36a946b6eeb214b14`.

Bộ bằng chứng 1555 gồm `note_986c0fe6d176a4da56bc`, `ch_ba6ab2c71a22d425d13e`.

Bộ bằng chứng 1556 gồm `note_986c0fe6d176a4da56bc`, `ch_a963e1d544d0632c4bdf`.

Bộ bằng chứng 1557 gồm `note_986c0fe6d176a4da56bc`, `ch_3a10e61dd844f4bd388f`.

Bộ bằng chứng 1558 gồm `note_986c0fe6d176a4da56bc`, `ch_90ab5775902733263c01`.

Bộ bằng chứng 1559 gồm `note_986c0fe6d176a4da56bc`, `ch_eb985abaa21db35a9616`.

Bộ bằng chứng 1560 gồm `note_986c0fe6d176a4da56bc`, `ch_0944aaab2672c29f329b`.

Bộ bằng chứng 1561 gồm `note_986c0fe6d176a4da56bc`, `ch_077f56ac39f8d1887a89`.

Bộ bằng chứng 1562 gồm `note_986c0fe6d176a4da56bc`, `ch_345d2b150c929be62c95`.

Bộ bằng chứng 1563 gồm `note_986c0fe6d176a4da56bc`, `ch_997f6f61e29b2c65fe8c`.

Bộ bằng chứng 1564 gồm `note_986c0fe6d176a4da56bc`, `ch_9d0804084275c26f76ec`.

Bộ bằng chứng 1565 gồm `note_986c0fe6d176a4da56bc`, `ch_3a07a443d8366234dc4d`.

Bộ bằng chứng 1566 gồm `note_986c0fe6d176a4da56bc`, `ch_58139e985678f31c21b7`.

Bộ bằng chứng 1567 gồm `note_986c0fe6d176a4da56bc`, `ch_c0900de9ba703601f865`.

Bộ bằng chứng 1568 gồm `note_986c0fe6d176a4da56bc`, `ch_5cc1ab0f0f24c0f48847`.

Bộ bằng chứng 1569 gồm `note_986c0fe6d176a4da56bc`, `ch_46ccfb6316c88b7ea9d9`.

Bộ bằng chứng 1570 gồm `note_986c0fe6d176a4da56bc`, `note_7d2c759dd8f45de97a45`.

Bộ bằng chứng 1571 gồm `note_986c0fe6d176a4da56bc`, `note_aa44131a8ae4f888f232`.

Bộ bằng chứng 1572 gồm `note_986c0fe6d176a4da56bc`, `note_e05695a6ab14a41cb98e`.

Bộ bằng chứng 1573 gồm `note_986c0fe6d176a4da56bc`, `note_5dc4b26be1ce07f16f4b`.

Bộ bằng chứng 1574 gồm `note_986c0fe6d176a4da56bc`, `note_42b4e0dda42209829f16`.

Bộ bằng chứng 1575 gồm `note_986c0fe6d176a4da56bc`, `note_8cee9e0f00fcd73458b1`.

Bộ bằng chứng 1576 gồm `note_bc39892719685a0d6cf5`, `ch_218230518eb4c41eddd7`.

Bộ bằng chứng 1577 gồm `note_bc39892719685a0d6cf5`, `ch_999e1f9a2bfccb86c2cf`.

Bộ bằng chứng 1578 gồm `note_bc39892719685a0d6cf5`, `ch_65eeb96bf90ad743e2d4`.

Bộ bằng chứng 1579 gồm `note_bc39892719685a0d6cf5`, `ch_a32d5df9fb3cb95093c4`.

Bộ bằng chứng 1580 gồm `note_bc39892719685a0d6cf5`, `ch_2a6164edd4f8b6c3f554`.

Bộ bằng chứng 1581 gồm `note_bc39892719685a0d6cf5`, `ch_f4549463198f82836efa`.

Bộ bằng chứng 1582 gồm `note_bc39892719685a0d6cf5`, `ch_4a34f12e208ff91b3178`.

Bộ bằng chứng 1583 gồm `note_bc39892719685a0d6cf5`, `ch_7eb6a8a096a3ed778015`.

Bộ bằng chứng 1584 gồm `note_bc39892719685a0d6cf5`, `ch_ce6b5d35bf78682f2abf`.

Bộ bằng chứng 1585 gồm `note_bc39892719685a0d6cf5`, `ch_fae2081dc513c209c668`.

Bộ bằng chứng 1586 gồm `note_bc39892719685a0d6cf5`, `ch_41da59e91ecb865d5e25`.

Bộ bằng chứng 1587 gồm `note_bc39892719685a0d6cf5`, `ch_616264220672c132b32e`.

Bộ bằng chứng 1588 gồm `note_bc39892719685a0d6cf5`, `ch_d578000f74d44aed99e5`.

Bộ bằng chứng 1589 gồm `note_bc39892719685a0d6cf5`, `ch_d1b36a946b6eeb214b14`.

Bộ bằng chứng 1590 gồm `note_bc39892719685a0d6cf5`, `ch_ba6ab2c71a22d425d13e`.

Bộ bằng chứng 1591 gồm `note_bc39892719685a0d6cf5`, `ch_a963e1d544d0632c4bdf`.

Bộ bằng chứng 1592 gồm `note_bc39892719685a0d6cf5`, `ch_3a10e61dd844f4bd388f`.

Bộ bằng chứng 1593 gồm `note_bc39892719685a0d6cf5`, `ch_90ab5775902733263c01`.

Bộ bằng chứng 1594 gồm `note_bc39892719685a0d6cf5`, `ch_eb985abaa21db35a9616`.

Bộ bằng chứng 1595 gồm `note_bc39892719685a0d6cf5`, `ch_0944aaab2672c29f329b`.

Bộ bằng chứng 1596 gồm `note_bc39892719685a0d6cf5`, `ch_077f56ac39f8d1887a89`.

Bộ bằng chứng 1597 gồm `note_bc39892719685a0d6cf5`, `ch_345d2b150c929be62c95`.

Bộ bằng chứng 1598 gồm `note_bc39892719685a0d6cf5`, `ch_997f6f61e29b2c65fe8c`.

Bộ bằng chứng 1599 gồm `note_bc39892719685a0d6cf5`, `ch_9d0804084275c26f76ec`.

Bộ bằng chứng 1600 gồm `note_bc39892719685a0d6cf5`, `ch_3a07a443d8366234dc4d`.

Bộ bằng chứng 1601 gồm `note_bc39892719685a0d6cf5`, `ch_58139e985678f31c21b7`.

Bộ bằng chứng 1602 gồm `note_bc39892719685a0d6cf5`, `ch_c0900de9ba703601f865`.

Bộ bằng chứng 1603 gồm `note_bc39892719685a0d6cf5`, `ch_5cc1ab0f0f24c0f48847`.

Bộ bằng chứng 1604 gồm `note_bc39892719685a0d6cf5`, `ch_46ccfb6316c88b7ea9d9`.

Bộ bằng chứng 1605 gồm `note_bc39892719685a0d6cf5`, `note_7d2c759dd8f45de97a45`.

Bộ bằng chứng 1606 gồm `note_bc39892719685a0d6cf5`, `note_aa44131a8ae4f888f232`.

Bộ bằng chứng 1607 gồm `note_bc39892719685a0d6cf5`, `note_e05695a6ab14a41cb98e`.

Bộ bằng chứng 1608 gồm `note_bc39892719685a0d6cf5`, `note_5dc4b26be1ce07f16f4b`.

Bộ bằng chứng 1609 gồm `note_bc39892719685a0d6cf5`, `note_42b4e0dda42209829f16`.

Bộ bằng chứng 1610 gồm `note_bc39892719685a0d6cf5`, `note_8cee9e0f00fcd73458b1`.

### ch_d07ad51ffe9e10e5f409 · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/ftplib.html#ftplib.FTP_TLS>)

    class ftplib.FTP_TLS(host='', user='', passwd='', acct='', keyfile=None, certfile=None, context=None, timeout=None, source_address=None, *, encoding='utf-8')
    class ftplib.FTP_TLS(host='', user='', passwd='', 

### ch_218230518eb4c41eddd7 · Python 3.12

[Tài liệu Python](<https://docs.python.org/3.12/library/ftplib.html#ftplib.FTP_TLS>)

    class ftplib.FTP_TLS(host='', user='', passwd='', acct='', *, context=None, timeout=None, source_address=None, encoding='utf-8')
    class ftplib.FTP_TLS(host='', user='', passwd='', acct='', *, context=None, 

### ch_999e1f9a2bfccb86c2cf · Python 3.12

[Tài liệu Python](<https://docs.python.org/3.12/library/ftplib.html#ftplib.FTP_TLS>)

    class ftplib.FTP_TLS(host='', user='', passwd='', acct='', *, context=None, timeout=None, source_address=None, encoding='utf-8')
    timeout=None, source_address=None, encoding='utf-8')



### ch_65eeb96bf90ad743e2d4 · Python 3.12

[Tài liệu Python](<https://docs.python.org/3.12/library/ftplib.html#ftplib.FTP_TLS>)

    class ftplib.FTP_TLS(host='', user='', passwd='', acct='', *, context=None, timeout=None, source_address=None, encoding='utf-8')
    An FTP subclass which adds TLS support to FTP as described in RFC 4217 .
    Connect to port 21 implicitly securing the FTP control connection
    before authenticating.



### ch_a32d5df9fb3cb95093c4 · Python 3.12

[Tài liệu Python](<https://docs.python.org/3.12/library/ftplib.html#ftplib.FTP_TLS>)

    class ftplib.FTP_TLS(host='', user='', passwd='', acct='', *, context=None, timeout=None, source_address=None, encoding='utf-8')
    Note

    The user must explicitly secure the data connection
    by calling the prot_p() method.

    Parameters:



### ch_2a6164edd4f8b6c3f554 · Python 3.12

[Tài liệu Python](<https://docs.python.org/3.12/library/ftplib.html#ftplib.FTP_TLS>)

    class ftplib.FTP_TLS(host='', user='', passwd='', acct='', *, context=None, timeout=None, source_address=None, encoding='utf-8')
    host ( str ) – The hostname to connect to.
    If given, connect(host) is implicitly called by the constructor.



### ch_f4549463198f82836efa · Python 3.12

[Tài liệu Python](<https://docs.python.org/3.12/library/ftplib.html#ftplib.FTP_TLS>)

    class ftplib.FTP_TLS(host='', user='', passwd='', acct='', *, context=None, timeout=None, source_address=None, encoding='utf-8')
    user ( str ) – The username to log in with (default: 'anonymous' ).


### ch_4a34f12e208ff91b3178 · Python 3.12

[Tài liệu Python](<https://docs.python.org/3.12/library/ftplib.html#ftplib.FTP_TLS>)

    class ftplib.FTP_TLS(host='', user='', passwd='', acct='', *, context=None, timeout=None, source_address=None, encoding='utf-8')
    If given, login(host, passwd, acct) is implicitly called
    by the constructor.



### ch_7eb6a8a096a3ed778015 · Python 3.12

[Tài liệu Python](<https://docs.python.org/3.12/library/ftplib.html#ftplib.FTP_TLS>)

    class ftplib.FTP_TLS(host='', user='', passwd='', acct='', *, context=None, timeout=None, source_address=None, encoding='utf-8')
    passwd ( str ) – The password to use when logging in.
    If not given, and if passwd is the empty string or "-" ,


### ch_ce6b5d35bf78682f2abf · Python 3.12

[Tài liệu Python](<https://docs.python.org/3.12/library/ftplib.html#ftplib.FTP_TLS>)

    class ftplib.FTP_TLS(host='', user='', passwd='', acct='', *, context=None, timeout=None, source_address=None, encoding='utf-8')
    a password will be automatically generated.

    acct ( str ) – Account information to be used for the ACCT FTP command.
    Few systems implement this.


### ch_fae2081dc513c209c668 · Python 3.12

[Tài liệu Python](<https://docs.python.org/3.12/library/ftplib.html#ftplib.FTP_TLS>)

    class ftplib.FTP_TLS(host='', user='', passwd='', acct='', *, context=None, timeout=None, source_address=None, encoding='utf-8')
    See RFC-959 for more details.

    context ( ssl.SSLContext ) – An SSL context object which allows bundling SSL configuration options,


### ch_41da59e91ecb865d5e25 · Python 3.12

[Tài liệu Python](<https://docs.python.org/3.12/library/ftplib.html#ftplib.FTP_TLS>)

    class ftplib.FTP_TLS(host='', user='', passwd='', acct='', *, context=None, timeout=None, source_address=None, encoding='utf-8')
    certificates and private keys into a single, potentially long-lived,
    structure.
    Please read Security considerations for best practices.



### ch_616264220672c132b32e · Python 3.12

[Tài liệu Python](<https://docs.python.org/3.12/library/ftplib.html#ftplib.FTP_TLS>)

    class ftplib.FTP_TLS(host='', user='', passwd='', acct='', *, context=None, timeout=None, source_address=None, encoding='utf-8')
    timeout ( float | None ) – A timeout in seconds for blocking operations like connect() (default: the global default timeout setting).



### ch_d578000f74d44aed99e5 · Python 3.12

[Tài liệu Python](<https://docs.python.org/3.12/library/ftplib.html#ftplib.FTP_TLS>)

    class ftplib.FTP_TLS(host='', user='', passwd='', acct='', *, context=None, timeout=None, source_address=None, encoding='utf-8')
    source_address ( tuple | None ) – A 2-tuple (host, port) for the socket to bind to as its
    source address before connecting.



### ch_d1b36a946b6eeb214b14 · Python 3.12

[Tài liệu Python](<https://docs.python.org/3.12/library/ftplib.html#ftplib.FTP_TLS>)

    class ftplib.FTP_TLS(host='', user='', passwd='', acct='', *, context=None, timeout=None, source_address=None, encoding='utf-8')
    encoding ( str ) – The encoding for directories and filenames (default: 'utf-8' ).

    Added in version 3.2.



### ch_ba6ab2c71a22d425d13e · Python 3.12

[Tài liệu Python](<https://docs.python.org/3.12/library/ftplib.html#ftplib.FTP_TLS>)

    class ftplib.FTP_TLS(host='', user='', passwd='', acct='', *, context=None, timeout=None, source_address=None, encoding='utf-8')
    Changed in version 3.3: Added the source_address parameter.

    Changed in version 3.4: The class now supports hostname check with 

### ch_a963e1d544d0632c4bdf · Python 3.12

[Tài liệu Python](<https://docs.python.org/3.12/library/ftplib.html#ftplib.FTP_TLS>)

    class ftplib.FTP_TLS(host='', user='', passwd='', acct='', *, context=None, timeout=None, source_address=None, encoding='utf-8')
    ssl.SSLContext.check_hostname and Server Name Indication (see ssl.HAS_SNI ).



### ch_3a10e61dd844f4bd388f · Python 3.12

[Tài liệu Python](<https://docs.python.org/3.12/library/ftplib.html#ftplib.FTP_TLS>)

    class ftplib.FTP_TLS(host='', user='', passwd='', acct='', *, context=None, timeout=None, source_address=None, encoding='utf-8')
    Changed in version 3.9: If the timeout parameter is set to be zero, it will raise a ValueError to prevent the creation of a non-blocking 

### ch_90ab5775902733263c01 · Python 3.12

[Tài liệu Python](<https://docs.python.org/3.12/library/ftplib.html#ftplib.FTP_TLS>)

    class ftplib.FTP_TLS(host='', user='', passwd='', acct='', *, context=None, timeout=None, source_address=None, encoding='utf-8')
    socket.
    The encoding parameter was added, and the default was changed from
    Latin-1 to UTF-8 to follow RFC 2640 .



### ch_eb985abaa21db35a9616 · Python 3.12

[Tài liệu Python](<https://docs.python.org/3.12/library/ftplib.html#ftplib.FTP_TLS>)

    class ftplib.FTP_TLS(host='', user='', passwd='', acct='', *, context=None, timeout=None, source_address=None, encoding='utf-8')
    Changed in version 3.12: The deprecated keyfile and certfile parameters have been removed.

    Here’s a sample session using the FTP_TLS class:



### ch_0944aaab2672c29f329b · Python 3.12

[Tài liệu Python](<https://docs.python.org/3.12/library/ftplib.html#ftplib.FTP_TLS>)

    class ftplib.FTP_TLS(host='', user='', passwd='', acct='', *, context=None, timeout=None, source_address=None, encoding='utf-8')
    ```python
    >>> ftps = FTP_TLS('ftp.pureftpd.org')
    >>> ftps.login()


### ch_077f56ac39f8d1887a89 · Python 3.12

[Tài liệu Python](<https://docs.python.org/3.12/library/ftplib.html#ftplib.FTP_TLS>)

    class ftplib.FTP_TLS(host='', user='', passwd='', acct='', *, context=None, timeout=None, source_address=None, encoding='utf-8')
    '230 Anonymous user logged in'
    >>> ftps.prot_p()
    '200 Data protection level set to "private"'


### ch_345d2b150c929be62c95 · Python 3.12

[Tài liệu Python](<https://docs.python.org/3.12/library/ftplib.html#ftplib.FTP_TLS>)

    class ftplib.FTP_TLS(host='', user='', passwd='', acct='', *, context=None, timeout=None, source_address=None, encoding='utf-8')
    >>> ftps.nlst()
    ['6jack', 'OpenBSD', 'antilink', 'blogbench', 

### ch_997f6f61e29b2c65fe8c · Python 3.12

[Tài liệu Python](<https://docs.python.org/3.12/library/ftplib.html#ftplib.FTP_TLS>)

    class ftplib.FTP_TLS(host='', user='', passwd='', acct='', *, context=None, timeout=None, source_address=None, encoding='utf-8')
    'bsdcam', 'clockspeed', 'djbdns-jedi', 'docs', 'eaccelerator-jedi', 

### ch_9d0804084275c26f76ec · Python 3.12

[Tài liệu Python](<https://docs.python.org/3.12/library/ftplib.html#ftplib.FTP_TLS>)

    class ftplib.FTP_TLS(host='', user='', passwd='', acct='', *, context=None, timeout=None, source_address=None, encoding='utf-8')
    'favicon.ico', 'francotone', 'fugu', 'ignore', 'libpuzzle', 'metalog', 

### ch_3a07a443d8366234dc4d · Python 3.12

[Tài liệu Python](<https://docs.python.org/3.12/library/ftplib.html#ftplib.FTP_TLS>)

    class ftplib.FTP_TLS(host='', user='', passwd='', acct='', *, context=None, timeout=None, source_address=None, encoding='utf-8')
    'minidentd', 'misc', 'mysql-udf-global-user-variables', 'php-jenkins-hash', 

### ch_58139e985678f31c21b7 · Python 3.12

[Tài liệu Python](<https://docs.python.org/3.12/library/ftplib.html#ftplib.FTP_TLS>)

    class ftplib.FTP_TLS(host='', user='', passwd='', acct='', *, context=None, timeout=None, source_address=None, encoding='utf-8')
    'php-skein-hash', 'php-webdav', 'phpaudit', 'phpbench', 'pincaster', 

### ch_c0900de9ba703601f865 · Python 3.12

[Tài liệu Python](<https://docs.python.org/3.12/library/ftplib.html#ftplib.FTP_TLS>)

    class ftplib.FTP_TLS(host='', user='', passwd='', acct='', *, context=None, timeout=None, source_address=None, encoding='utf-8')
    'ping', 'posto', 'pub', 'public', 'public_keys', 'pure-ftpd', 

### ch_5cc1ab0f0f24c0f48847 · Python 3.12

[Tài liệu Python](<https://docs.python.org/3.12/library/ftplib.html#ftplib.FTP_TLS>)

    class ftplib.FTP_TLS(host='', user='', passwd='', acct='', *, context=None, timeout=None, source_address=None, encoding='utf-8')
    'qscan', 'qtc', 'sharedance', 'skycache', 'sound', 'tmp', 

### ch_46ccfb6316c88b7ea9d9 · Python 3.12

[Tài liệu Python](<https://docs.python.org/3.12/library/ftplib.html#ftplib.FTP_TLS>)

    class ftplib.FTP_TLS(host='', user='', passwd='', acct='', *, context=None, timeout=None, source_address=None, encoding='utf-8')
    'ucarp']
    ```

    FTP_TLS class inherits from FTP ,
    defining these additional methods and attributes:

### note_7d2c759dd8f45de97a45 · Python 3.12

[Tài liệu Python](<https://docs.python.org/3.12/library/ftplib.html#ftplib.FTP_TLS>)

    class ftplib.FTP_TLS(host='', user='', passwd='', acct='', *, context=None, timeout=None, source_address=None, encoding='utf-8')
    Added in version 3.2.

### note_aa44131a8ae4f888f232 · Python 3.12

[Tài liệu Python](<https://docs.python.org/3.12/library/ftplib.html#ftplib.FTP_TLS>)

    class ftplib.FTP_TLS(host='', user='', passwd='', acct='', *, context=None, timeout=None, source_address=None, encoding='utf-8')
    Changed in version 3.3: Added the source_address parameter.

### note_e05695a6ab14a41cb98e · Python 3.12

[Tài liệu Python](<https://docs.python.org/3.12/library/ftplib.html#ftplib.FTP_TLS>)

    class ftplib.FTP_TLS(host='', user='', passwd='', acct='', *, context=None, timeout=None, source_address=None, encoding='utf-8')
    Changed in version 3.4: The class now supports hostname check with ssl.SSLContext.check_hostname and Server Name Indication (see ssl.HAS_SNI ).

### note_5dc4b26be1ce07f16f4b · Python 3.12

[Tài liệu Python](<https://docs.python.org/3.12/library/ftplib.html#ftplib.FTP_TLS>)

    class ftplib.FTP_TLS(host='', user='', passwd='', acct='', *, context=None, timeout=None, source_address=None, encoding='utf-8')
    Changed in version 3.9: If the timeout parameter is set to be zero, it will raise a ValueError to prevent the creation of a non-blocking 

### note_42b4e0dda42209829f16 · Python 3.12

[Tài liệu Python](<https://docs.python.org/3.12/library/ftplib.html#ftplib.FTP_TLS>)

    class ftplib.FTP_TLS(host='', user='', passwd='', acct='', *, context=None, timeout=None, source_address=None, encoding='utf-8')
    socket.
    The encoding parameter was added, and the default was changed from
    Latin-1 to UTF-8 to follow RFC 2640 .

### note_8cee9e0f00fcd73458b1 · Python 3.12

[Tài liệu Python](<https://docs.python.org/3.12/library/ftplib.html#ftplib.FTP_TLS>)

    class ftplib.FTP_TLS(host='', user='', passwd='', acct='', *, context=None, timeout=None, source_address=None, encoding='utf-8')
    Changed in version 3.12: The deprecated keyfile and certfile parameters have been removed.

### ch_115f76e4077665982522 · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/ftplib.html#ftplib.FTP_TLS>)

    class ftplib.FTP_TLS(host='', user='', passwd='', acct='', keyfile=None, certfile=None, context=None, timeout=None, source_address=None, *, encoding='utf-8')
    acct='', keyfile=None, certfile=None, context=None, 

### ch_054a940cda7cd316dd8a · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/ftplib.html#ftplib.FTP_TLS>)

    class ftplib.FTP_TLS(host='', user='', passwd='', acct='', keyfile=None, certfile=None, context=None, timeout=None, source_address=None, *, encoding='utf-8')
    timeout=None, source_address=None, *, 

### ch_821c5073d3a613f2a4f7 · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/ftplib.html#ftplib.FTP_TLS>)

    class ftplib.FTP_TLS(host='', user='', passwd='', acct='', keyfile=None, certfile=None, context=None, timeout=None, source_address=None, *, encoding='utf-8')
    encoding='utf-8')

    A FTP subclass which adds TLS support to FTP as described in 

### ch_850c98515ea45959b2f1 · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/ftplib.html#ftplib.FTP_TLS>)

    class ftplib.FTP_TLS(host='', user='', passwd='', acct='', keyfile=None, certfile=None, context=None, timeout=None, source_address=None, *, encoding='utf-8')
    RFC 4217 .
    Connect as usual to port 21 implicitly securing the FTP control connection


### ch_17577f28817ac82911d0 · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/ftplib.html#ftplib.FTP_TLS>)

    class ftplib.FTP_TLS(host='', user='', passwd='', acct='', keyfile=None, certfile=None, context=None, timeout=None, source_address=None, *, encoding='utf-8')
    before authenticating. Securing the data connection requires the user to


### ch_7f46208e01db294c5520 · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/ftplib.html#ftplib.FTP_TLS>)

    class ftplib.FTP_TLS(host='', user='', passwd='', acct='', keyfile=None, certfile=None, context=None, timeout=None, source_address=None, *, encoding='utf-8')
    explicitly ask for it by calling the prot_p() method. 

### ch_9f77f091b50751728b5f · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/ftplib.html#ftplib.FTP_TLS>)

    class ftplib.FTP_TLS(host='', user='', passwd='', acct='', keyfile=None, certfile=None, context=None, timeout=None, source_address=None, *, encoding='utf-8')
    context is a ssl.SSLContext object which allows bundling SSL configuration


### ch_63fcb5ec67fb5b94a0bd · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/ftplib.html#ftplib.FTP_TLS>)

    class ftplib.FTP_TLS(host='', user='', passwd='', acct='', keyfile=None, certfile=None, context=None, timeout=None, source_address=None, *, encoding='utf-8')
    options, certificates and private keys into a single (potentially


### ch_fe4ac1e1221f26d67dc1 · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/ftplib.html#ftplib.FTP_TLS>)

    class ftplib.FTP_TLS(host='', user='', passwd='', acct='', keyfile=None, certfile=None, context=None, timeout=None, source_address=None, *, encoding='utf-8')
    long-lived) structure.  Please read Security considerations for best practices.



### ch_88bcb255cd7682dd9c63 · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/ftplib.html#ftplib.FTP_TLS>)

    class ftplib.FTP_TLS(host='', user='', passwd='', acct='', keyfile=None, certfile=None, context=None, timeout=None, source_address=None, *, encoding='utf-8')
    keyfile and certfile are a legacy alternative to context – they


### ch_0a30e8b843e5649a20db · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/ftplib.html#ftplib.FTP_TLS>)

    class ftplib.FTP_TLS(host='', user='', passwd='', acct='', keyfile=None, certfile=None, context=None, timeout=None, source_address=None, *, encoding='utf-8')
    can point to PEM-formatted private key and certificate chain files
    (respectively) for the SSL connection.



### ch_c593de9ac0965582af02 · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/ftplib.html#ftplib.FTP_TLS>)

    class ftplib.FTP_TLS(host='', user='', passwd='', acct='', keyfile=None, certfile=None, context=None, timeout=None, source_address=None, *, encoding='utf-8')
    New in version 3.2.

    Changed in version 3.3: source_address parameter was added.



### ch_2e74e23619513902b4b6 · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/ftplib.html#ftplib.FTP_TLS>)

    class ftplib.FTP_TLS(host='', user='', passwd='', acct='', keyfile=None, certfile=None, context=None, timeout=None, source_address=None, *, encoding='utf-8')
    Changed in version 3.4: The class now supports hostname check with 

### ch_8e47bd80fee868b49725 · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/ftplib.html#ftplib.FTP_TLS>)

    class ftplib.FTP_TLS(host='', user='', passwd='', acct='', keyfile=None, certfile=None, context=None, timeout=None, source_address=None, *, encoding='utf-8')
    ssl.SSLContext.check_hostname and Server Name Indication (see 

### ch_bf415418287ac1709eb9 · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/ftplib.html#ftplib.FTP_TLS>)

    class ftplib.FTP_TLS(host='', user='', passwd='', acct='', keyfile=None, certfile=None, context=None, timeout=None, source_address=None, *, encoding='utf-8')
    ssl.HAS_SNI ).

    Deprecated since version 3.6: keyfile and certfile are 

### ch_bb9377577087a4786a5f · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/ftplib.html#ftplib.FTP_TLS>)

    class ftplib.FTP_TLS(host='', user='', passwd='', acct='', keyfile=None, certfile=None, context=None, timeout=None, source_address=None, *, encoding='utf-8')
    deprecated in favor of context .
    Please use 

### ch_1099842d722fe42754bb · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/ftplib.html#ftplib.FTP_TLS>)

    class ftplib.FTP_TLS(host='', user='', passwd='', acct='', keyfile=None, certfile=None, context=None, timeout=None, source_address=None, *, encoding='utf-8')
    ssl.SSLContext.load_cert_chain() instead, or let 

### ch_c85ee52e2a6756467879 · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/ftplib.html#ftplib.FTP_TLS>)

    class ftplib.FTP_TLS(host='', user='', passwd='', acct='', keyfile=None, certfile=None, context=None, timeout=None, source_address=None, *, encoding='utf-8')
    ssl.create_default_context() select the system’s trusted CA
    certificates for you.



### ch_97a8349455e0357a5bae · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/ftplib.html#ftplib.FTP_TLS>)

    class ftplib.FTP_TLS(host='', user='', passwd='', acct='', keyfile=None, certfile=None, context=None, timeout=None, source_address=None, *, encoding='utf-8')
    Changed in version 3.9: If the timeout parameter is set to be zero, it will raise a ValueError 

### ch_575948104e998d48ca4a · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/ftplib.html#ftplib.FTP_TLS>)

    class ftplib.FTP_TLS(host='', user='', passwd='', acct='', keyfile=None, certfile=None, context=None, timeout=None, source_address=None, *, encoding='utf-8')
    to prevent the creation of a non-blocking socket.
    The encoding parameter was added, and the default was 

### ch_cfc3230756ef45651d3f · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/ftplib.html#ftplib.FTP_TLS>)

    class ftplib.FTP_TLS(host='', user='', passwd='', acct='', keyfile=None, certfile=None, context=None, timeout=None, source_address=None, *, encoding='utf-8')
    changed from
    Latin-1 to UTF-8 to follow RFC 2640 .



### ch_be8a273cecc8f54a9fee · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/ftplib.html#ftplib.FTP_TLS>)

    class ftplib.FTP_TLS(host='', user='', passwd='', acct='', keyfile=None, certfile=None, context=None, timeout=None, source_address=None, *, encoding='utf-8')
    Here’s a sample session using the FTP_TLS class:



### ch_9ea52acda8533ef5cdfe · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/ftplib.html#ftplib.FTP_TLS>)

    class ftplib.FTP_TLS(host='', user='', passwd='', acct='', keyfile=None, certfile=None, context=None, timeout=None, source_address=None, *, encoding='utf-8')
    ```python
    >>> ftps = FTP_TLS('ftp.pureftpd.org

### ch_61e2c81ce1fe62b175b9 · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/ftplib.html#ftplib.FTP_TLS>)

    class ftplib.FTP_TLS(host='', user='', passwd='', acct='', keyfile=None, certfile=None, context=None, timeout=None, source_address=None, *, encoding='utf-8')
    ')
    >>> ftps.login()
    '230 Anonymous user logged in'


### ch_96473f0de67d3cfe922b · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/ftplib.html#ftplib.FTP_TLS>)

    class ftplib.FTP_TLS(host='', user='', passwd='', acct='', keyfile=None, certfile=None, context=None, timeout=None, source_address=None, *, encoding='utf-8')
    >>> ftps.prot_p()
    '200 Data protection level set to "private"'


### ch_dd91822ecbf101b9a802 · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/ftplib.html#ftplib.FTP_TLS>)

    class ftplib.FTP_TLS(host='', user='', passwd='', acct='', keyfile=None, certfile=None, context=None, timeout=None, source_address=None, *, encoding='utf-8')
    >>> ftps.nlst()
    ['6jack', 'OpenBSD', 

### ch_6791f19b1a84945b0a29 · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/ftplib.html#ftplib.FTP_TLS>)

    class ftplib.FTP_TLS(host='', user='', passwd='', acct='', keyfile=None, certfile=None, context=None, timeout=None, source_address=None, *, encoding='utf-8')
    'antilink', 'blogbench', 'bsdcam', 'clockspeed', 

### ch_165cfb8618dd1f673b1b · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/ftplib.html#ftplib.FTP_TLS>)

    class ftplib.FTP_TLS(host='', user='', passwd='', acct='', keyfile=None, certfile=None, context=None, timeout=None, source_address=None, *, encoding='utf-8')
    'djbdns-jedi', 'docs', 'eaccelerator-jedi', 

### ch_1af32ddeec25dd18df79 · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/ftplib.html#ftplib.FTP_TLS>)

    class ftplib.FTP_TLS(host='', user='', passwd='', acct='', keyfile=None, certfile=None, context=None, timeout=None, source_address=None, *, encoding='utf-8')
    'favicon.ico', 'francotone', 'fugu', 'ignore', 

### ch_f8063b8081eefa1a962b · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/ftplib.html#ftplib.FTP_TLS>)

    class ftplib.FTP_TLS(host='', user='', passwd='', acct='', keyfile=None, certfile=None, context=None, timeout=None, source_address=None, *, encoding='utf-8')
    'libpuzzle', 'metalog', 'minidentd', 'misc', 

### ch_e3afb8b773d8d92d0b72 · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/ftplib.html#ftplib.FTP_TLS>)

    class ftplib.FTP_TLS(host='', user='', passwd='', acct='', keyfile=None, certfile=None, context=None, timeout=None, source_address=None, *, encoding='utf-8')
    'mysql-udf-global-user-variables', 'php-jenkins-hash', 

### ch_02c1b902caeb610e46c6 · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/ftplib.html#ftplib.FTP_TLS>)

    class ftplib.FTP_TLS(host='', user='', passwd='', acct='', keyfile=None, certfile=None, context=None, timeout=None, source_address=None, *, encoding='utf-8')
    'php-skein-hash', 'php-webdav', 'phpaudit', 

### ch_833ccf082faf7ffdca6a · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/ftplib.html#ftplib.FTP_TLS>)

    class ftplib.FTP_TLS(host='', user='', passwd='', acct='', keyfile=None, certfile=None, context=None, timeout=None, source_address=None, *, encoding='utf-8')
    'phpbench', 'pincaster', 'ping', 'posto', 'pub', 

### ch_c730f32e78914d68ae86 · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/ftplib.html#ftplib.FTP_TLS>)

    class ftplib.FTP_TLS(host='', user='', passwd='', acct='', keyfile=None, certfile=None, context=None, timeout=None, source_address=None, *, encoding='utf-8')
    'public', 'public_keys', 'pure-ftpd', 

### ch_7fa85a607ce2f742d639 · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/ftplib.html#ftplib.FTP_TLS>)

    class ftplib.FTP_TLS(host='', user='', passwd='', acct='', keyfile=None, certfile=None, context=None, timeout=None, source_address=None, *, encoding='utf-8')
    'qscan', 'qtc', 'sharedance', 'skycache', 

### ch_6883d95189f810a2938d · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/ftplib.html#ftplib.FTP_TLS>)

    class ftplib.FTP_TLS(host='', user='', passwd='', acct='', keyfile=None, certfile=None, context=None, timeout=None, source_address=None, *, encoding='utf-8')
    'sound', 'tmp', 'ucarp']
    ```

### note_a6ba81ee82ccefc7039e · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/ftplib.html#ftplib.FTP_TLS>)

    class ftplib.FTP_TLS(host='', user='', passwd='', acct='', keyfile=None, certfile=None, context=None, timeout=None, source_address=None, *, encoding='utf-8')
    New in version 3.2.

### note_2740c69dec5adc115c63 · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/ftplib.html#ftplib.FTP_TLS>)

    class ftplib.FTP_TLS(host='', user='', passwd='', acct='', keyfile=None, certfile=None, context=None, timeout=None, source_address=None, *, encoding='utf-8')
    Changed in version 3.3: source_address parameter was added.

### note_b67e462db0656370b706 · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/ftplib.html#ftplib.FTP_TLS>)

    class ftplib.FTP_TLS(host='', user='', passwd='', acct='', keyfile=None, certfile=None, context=None, timeout=None, source_address=None, *, encoding='utf-8')
    Changed in version 3.4: The class now supports hostname check with ssl.SSLContext.check_hostname and Server Name Indication (see ssl.HAS_SNI ).

### note_d0661ae5e61305049952 · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/ftplib.html#ftplib.FTP_TLS>)

    class ftplib.FTP_TLS(host='', user='', passwd='', acct='', keyfile=None, certfile=None, context=None, timeout=None, source_address=None, *, encoding='utf-8')
    Deprecated since version 3.6: keyfile and certfile are deprecated in favor of context .


### note_5a22ce92a737eb3d7d1b · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/ftplib.html#ftplib.FTP_TLS>)

    class ftplib.FTP_TLS(host='', user='', passwd='', acct='', keyfile=None, certfile=None, context=None, timeout=None, source_address=None, *, encoding='utf-8')
    Please use ssl.SSLContext.load_cert_chain() instead, or let 

### note_0edf7b16ce46afd93e31 · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/ftplib.html#ftplib.FTP_TLS>)

    class ftplib.FTP_TLS(host='', user='', passwd='', acct='', keyfile=None, certfile=None, context=None, timeout=None, source_address=None, *, encoding='utf-8')
    ssl.create_default_context() select the system’s trusted CA
    certificates for you.

### note_bd07ef47ff5023a279e2 · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/ftplib.html#ftplib.FTP_TLS>)

    class ftplib.FTP_TLS(host='', user='', passwd='', acct='', keyfile=None, certfile=None, context=None, timeout=None, source_address=None, *, encoding='utf-8')
    Changed in version 3.9: If the timeout parameter is set to be zero, it will raise a ValueError 

### note_986c0fe6d176a4da56bc · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/ftplib.html#ftplib.FTP_TLS>)

    class ftplib.FTP_TLS(host='', user='', passwd='', acct='', keyfile=None, certfile=None, context=None, timeout=None, source_address=None, *, encoding='utf-8')
    to prevent the creation of a non-blocking socket.
    The encoding parameter was added, and the default was 

### note_bc39892719685a0d6cf5 · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/ftplib.html#ftplib.FTP_TLS>)

    class ftplib.FTP_TLS(host='', user='', passwd='', acct='', keyfile=None, certfile=None, context=None, timeout=None, source_address=None, *, encoding='utf-8')
    changed from
    Latin-1 to UTF-8 to follow RFC 2640 .

## 31. p1_31

Python 3.10 và 3.12 — Đối chiếu mailbox.mbox.get_file. Chữ ký nào có from_ và nếu có thì mặc định là gì?

Phiên bản yêu cầu **3.10, 3.12**. Hành động mong đợi `answer`.

- 3.10 — Chữ ký get_file(key) không có from_. — `ch_a15432e5e71bbca625a3`
- 3.12 — Chữ ký có from_=False. — `ch_c5c9b272930f52d5b034` · `ch_d519a2ce24bd0e827d83`

Bộ bằng chứng 1 gồm `ch_a15432e5e71bbca625a3`, `ch_c5c9b272930f52d5b034`.

Bộ bằng chứng 2 gồm `ch_a15432e5e71bbca625a3`, `ch_d519a2ce24bd0e827d83`.

### ch_a15432e5e71bbca625a3 · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/mailbox.html#mailbox.mbox.get_file>)

    get_file(key)
    get_file(key)

    Using the file after calling flush() or close() on the mbox instance may yield unpredictable results or raise an
    exception.

### ch_c5c9b272930f52d5b034 · Python 3.12

[Tài liệu Python](<https://docs.python.org/3.12/library/mailbox.html#mailbox.mbox.get_file>)

    get_file(key, from_=False)
    get_file(key, from_=False)

    Using the file after calling flush() or close() on the mbox instance may yield
    unpredictable results or raise an exception.

    Note: This method has an extra parameter ( from_ ) compared with other classes.
    The first line of an mbox file entry is the Unix “From “ line.


### ch_d519a2ce24bd0e827d83 · Python 3.12

[Tài liệu Python](<https://docs.python.org/3.12/library/mailbox.html#mailbox.mbox.get_file>)

    get_file(key, from_=False)
    If from_ is False, the first line of the file is dropped.

## 32. p1_32

Python 3.10 và 3.12 — Trong chữ ký ctypes.pointer, tài liệu bản nào ghi dấu / sau obj?

Phiên bản yêu cầu **3.10, 3.12**. Hành động mong đợi `answer`.

- 3.10 — Chữ ký pointer(obj) không ghi dấu /. — `ch_fb1c36dd90119d0e7c24`
- 3.12 — Chữ ký pointer(obj, /) có dấu /. — `ch_2bd377304e4f9fff67a9`

Bộ bằng chứng 1 gồm `ch_fb1c36dd90119d0e7c24`, `ch_2bd377304e4f9fff67a9`.

### ch_fb1c36dd90119d0e7c24 · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/ctypes.html#ctypes.pointer>)

    ctypes.pointer(obj)
    ctypes.pointer(obj)

    This function creates a new pointer instance, pointing to obj . The returned
    object is of the type POINTER(type(obj)) .

    Note: If you just want to pass a pointer to an object to a foreign function
    call, you should use byref(obj) which is much faster.

### ch_2bd377304e4f9fff67a9 · Python 3.12

[Tài liệu Python](<https://docs.python.org/3.12/library/ctypes.html#ctypes.pointer>)

    ctypes.pointer(obj, /)
    ctypes.pointer(obj, /)

    Create a new pointer instance, pointing to obj .
    The returned object is of the type POINTER(type(obj)) .

    Note: If you just want to pass a pointer to an object to a foreign function
    call, you should use byref(obj) which is much faster.

## 33. p1_33

Python 3.11 và 3.12 — Trong tkinter.messagebox.askquestion, type được ghi sau dấu * ở bản nào và mặc định là gì?

Phiên bản yêu cầu **3.11, 3.12**. Hành động mong đợi `answer`.

- 3.11 — type đứng sau dấu * và mặc định là YESNO. — `ch_ef8a74ddbfa98a1d2e09`
- 3.12 — type đứng sau dấu * và mặc định là YESNO. — `ch_efdba1504ef3f1bde658`

Bộ bằng chứng 1 gồm `ch_ef8a74ddbfa98a1d2e09`, `ch_efdba1504ef3f1bde658`.

### ch_ef8a74ddbfa98a1d2e09 · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/tkinter.messagebox.html#tkinter.messagebox.askquestion>)

    tkinter.messagebox.askquestion(title=None, message=None, *, type=YESNO, **options)
    tkinter.messagebox.askquestion(title=None, message=None, *, type=YESNO, **options)

    Ask a question. By default shows buttons YES and NO .
    Returns the symbolic name of the selected button.

### ch_efdba1504ef3f1bde658 · Python 3.12

[Tài liệu Python](<https://docs.python.org/3.12/library/tkinter.messagebox.html#tkinter.messagebox.askquestion>)

    tkinter.messagebox.askquestion(title=None, message=None, *, type=YESNO, **options)
    tkinter.messagebox.askquestion(title=None, message=None, *, type=YESNO, **options)

    Ask a question. By default shows buttons YES and NO .
    Returns the symbolic name of the selected button.

## 34. p1_34

Python 3.11 và 3.12 — Đối chiếu chữ ký profile.run. filename và sort có mặc định gì ở mỗi bản?

Phiên bản yêu cầu **3.11, 3.12**. Hành động mong đợi `answer`.

- 3.11 — filename=None và sort=-1. — `ch_5924044d0a219cec3aea` · `ch_882aae8d9506a82d6e74`
- 3.12 — filename=None và sort=-1. — `ch_9f1d7bbc29b6fa650632` · `ch_46ad7662de8ae4cb6fd5`

Bộ bằng chứng 1 gồm `ch_5924044d0a219cec3aea`, `ch_9f1d7bbc29b6fa650632`.

Bộ bằng chứng 2 gồm `ch_5924044d0a219cec3aea`, `ch_46ad7662de8ae4cb6fd5`.

Bộ bằng chứng 3 gồm `ch_882aae8d9506a82d6e74`, `ch_9f1d7bbc29b6fa650632`.

Bộ bằng chứng 4 gồm `ch_882aae8d9506a82d6e74`, `ch_46ad7662de8ae4cb6fd5`.

### ch_5924044d0a219cec3aea · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/profile.html#profile.run>)

    profile.run(command, filename=None, sort=-1)
    profile.run(command, filename=None, sort=-1)

    This function takes a single argument that can be passed to the exec() function, and an optional file name.  In all cases this routine executes:

    ```python
    exec(command, __main__.__dict__, __main__.__dict__)
    ```



### ch_9f1d7bbc29b6fa650632 · Python 3.12

[Tài liệu Python](<https://docs.python.org/3.12/library/profile.html#profile.run>)

    profile.run(command, filename=None, sort=-1)
    profile.run(command, filename=None, sort=-1)

    This function takes a single argument that can be passed to the exec() function, and an optional file name.  In all cases this routine executes:

    ```python
    exec(command, __main__.__dict__, __main__.__dict__)
    ```



### ch_46ad7662de8ae4cb6fd5 · Python 3.12

[Tài liệu Python](<https://docs.python.org/3.12/library/profile.html#profile.run>)

    profile.run(command, filename=None, sort=-1)
    and gathers profiling statistics from the execution. If no file name is
    present, then this function automatically creates a Stats instance and prints a simple profiling report. If the sort value is specified,
    it is passed to this Stats instance to control how the
    results are sorted.

### ch_882aae8d9506a82d6e74 · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/profile.html#profile.run>)

    profile.run(command, filename=None, sort=-1)
    and gathers profiling statistics from the execution. If no file name is
    present, then this function automatically creates a Stats instance and prints a simple profiling report. If the sort value is specified,
    it is passed to this Stats instance to control how the
    results are sorted.

## 35. p1_35

Python 3.11 và 3.12 — Chữ ký http.client.HTTPSConnection liệt kê key_file và cert_file ở bản nào?

Phiên bản yêu cầu **3.11, 3.12**. Hành động mong đợi `answer`.

- 3.11 — Có cả key_file và cert_file. — `ch_dc0762b9fc5372759ad4` · `ch_9a68b4ccdd5bfa616426` · `ch_ecad359835702cc34f0b` · `ch_74272902e0f1f16b204d` · `ch_6979293425fda247471a` · `ch_65589dc7e651d6255b68` · `ch_6b4f2df2f60987dc5219` · `ch_015369e8053a56ef7228` · `ch_24b8e8e2bcec1dffac83` · `ch_d6decf33049a41719fb4` · `ch_ed4c937aa54847515007` · `ch_611f6f70b9bfa0fa26ce` · `ch_88d0048af887aa5268f6` · `ch_65afe115c7203aa851b6` · `ch_0632644f7ffe72a1e1b8` · `ch_b7767a47491da2b422af` · `ch_23b8dbec08c17da79d2a` · `ch_d41522c5ce2fba95159c` · `note_3417736f2f9e50ab8e46` · `note_d68430acd31cc3d820d8` · `note_845dd7c6cb339745d828` · `note_260a3f2ab44e13315364` · `note_31886a2024d984717a22` · `note_e20919177b901f3f518a` · `note_1f4287d0e3a8b378b54a` · `note_34126b4fd39c8da53b01` · `note_7bd003a1a1ca5500c56c`
- 3.12 — Không liệt kê key_file hay cert_file. — `ch_0b8044b3d97653d9ea9b` · `ch_1e43039bbefc00858ba3` · `ch_cffa4ff191ab0a9ec4c0` · `ch_36b4e1170741e2ab956b` · `ch_085a7ba6f0556a89e7ba` · `ch_75734031371c2c84157b` · `ch_26a46efbb624645d9409` · `ch_94ae4536734226ecf13d` · `ch_19c493c3356c102eb989` · `ch_f4cffbb54260b4c32cda` · `note_ea28ba73967fda69db6a` · `note_f7c0a4bcc7e0f28c40b7` · `note_54e3180bdb6f3bf8dd9d` · `note_42266915b0398d779eb1` · `note_33a9643349518d53b5f4` · `note_d623fe41c002aaad847b` · `note_2d3e10d3c2da2d6e97e5`

Bộ bằng chứng 1 gồm `ch_dc0762b9fc5372759ad4`, `ch_0b8044b3d97653d9ea9b`.

Bộ bằng chứng 2 gồm `ch_dc0762b9fc5372759ad4`, `ch_1e43039bbefc00858ba3`.

Bộ bằng chứng 3 gồm `ch_dc0762b9fc5372759ad4`, `ch_cffa4ff191ab0a9ec4c0`.

Bộ bằng chứng 4 gồm `ch_dc0762b9fc5372759ad4`, `ch_36b4e1170741e2ab956b`.

Bộ bằng chứng 5 gồm `ch_dc0762b9fc5372759ad4`, `ch_085a7ba6f0556a89e7ba`.

Bộ bằng chứng 6 gồm `ch_dc0762b9fc5372759ad4`, `ch_75734031371c2c84157b`.

Bộ bằng chứng 7 gồm `ch_dc0762b9fc5372759ad4`, `ch_26a46efbb624645d9409`.

Bộ bằng chứng 8 gồm `ch_dc0762b9fc5372759ad4`, `ch_94ae4536734226ecf13d`.

Bộ bằng chứng 9 gồm `ch_dc0762b9fc5372759ad4`, `ch_19c493c3356c102eb989`.

Bộ bằng chứng 10 gồm `ch_dc0762b9fc5372759ad4`, `ch_f4cffbb54260b4c32cda`.

Bộ bằng chứng 11 gồm `ch_dc0762b9fc5372759ad4`, `note_ea28ba73967fda69db6a`.

Bộ bằng chứng 12 gồm `ch_dc0762b9fc5372759ad4`, `note_f7c0a4bcc7e0f28c40b7`.

Bộ bằng chứng 13 gồm `ch_dc0762b9fc5372759ad4`, `note_54e3180bdb6f3bf8dd9d`.

Bộ bằng chứng 14 gồm `ch_dc0762b9fc5372759ad4`, `note_42266915b0398d779eb1`.

Bộ bằng chứng 15 gồm `ch_dc0762b9fc5372759ad4`, `note_33a9643349518d53b5f4`.

Bộ bằng chứng 16 gồm `ch_dc0762b9fc5372759ad4`, `note_d623fe41c002aaad847b`.

Bộ bằng chứng 17 gồm `ch_dc0762b9fc5372759ad4`, `note_2d3e10d3c2da2d6e97e5`.

Bộ bằng chứng 18 gồm `ch_9a68b4ccdd5bfa616426`, `ch_0b8044b3d97653d9ea9b`.

Bộ bằng chứng 19 gồm `ch_9a68b4ccdd5bfa616426`, `ch_1e43039bbefc00858ba3`.

Bộ bằng chứng 20 gồm `ch_9a68b4ccdd5bfa616426`, `ch_cffa4ff191ab0a9ec4c0`.

Bộ bằng chứng 21 gồm `ch_9a68b4ccdd5bfa616426`, `ch_36b4e1170741e2ab956b`.

Bộ bằng chứng 22 gồm `ch_9a68b4ccdd5bfa616426`, `ch_085a7ba6f0556a89e7ba`.

Bộ bằng chứng 23 gồm `ch_9a68b4ccdd5bfa616426`, `ch_75734031371c2c84157b`.

Bộ bằng chứng 24 gồm `ch_9a68b4ccdd5bfa616426`, `ch_26a46efbb624645d9409`.

Bộ bằng chứng 25 gồm `ch_9a68b4ccdd5bfa616426`, `ch_94ae4536734226ecf13d`.

Bộ bằng chứng 26 gồm `ch_9a68b4ccdd5bfa616426`, `ch_19c493c3356c102eb989`.

Bộ bằng chứng 27 gồm `ch_9a68b4ccdd5bfa616426`, `ch_f4cffbb54260b4c32cda`.

Bộ bằng chứng 28 gồm `ch_9a68b4ccdd5bfa616426`, `note_ea28ba73967fda69db6a`.

Bộ bằng chứng 29 gồm `ch_9a68b4ccdd5bfa616426`, `note_f7c0a4bcc7e0f28c40b7`.

Bộ bằng chứng 30 gồm `ch_9a68b4ccdd5bfa616426`, `note_54e3180bdb6f3bf8dd9d`.

Bộ bằng chứng 31 gồm `ch_9a68b4ccdd5bfa616426`, `note_42266915b0398d779eb1`.

Bộ bằng chứng 32 gồm `ch_9a68b4ccdd5bfa616426`, `note_33a9643349518d53b5f4`.

Bộ bằng chứng 33 gồm `ch_9a68b4ccdd5bfa616426`, `note_d623fe41c002aaad847b`.

Bộ bằng chứng 34 gồm `ch_9a68b4ccdd5bfa616426`, `note_2d3e10d3c2da2d6e97e5`.

Bộ bằng chứng 35 gồm `ch_ecad359835702cc34f0b`, `ch_0b8044b3d97653d9ea9b`.

Bộ bằng chứng 36 gồm `ch_ecad359835702cc34f0b`, `ch_1e43039bbefc00858ba3`.

Bộ bằng chứng 37 gồm `ch_ecad359835702cc34f0b`, `ch_cffa4ff191ab0a9ec4c0`.

Bộ bằng chứng 38 gồm `ch_ecad359835702cc34f0b`, `ch_36b4e1170741e2ab956b`.

Bộ bằng chứng 39 gồm `ch_ecad359835702cc34f0b`, `ch_085a7ba6f0556a89e7ba`.

Bộ bằng chứng 40 gồm `ch_ecad359835702cc34f0b`, `ch_75734031371c2c84157b`.

Bộ bằng chứng 41 gồm `ch_ecad359835702cc34f0b`, `ch_26a46efbb624645d9409`.

Bộ bằng chứng 42 gồm `ch_ecad359835702cc34f0b`, `ch_94ae4536734226ecf13d`.

Bộ bằng chứng 43 gồm `ch_ecad359835702cc34f0b`, `ch_19c493c3356c102eb989`.

Bộ bằng chứng 44 gồm `ch_ecad359835702cc34f0b`, `ch_f4cffbb54260b4c32cda`.

Bộ bằng chứng 45 gồm `ch_ecad359835702cc34f0b`, `note_ea28ba73967fda69db6a`.

Bộ bằng chứng 46 gồm `ch_ecad359835702cc34f0b`, `note_f7c0a4bcc7e0f28c40b7`.

Bộ bằng chứng 47 gồm `ch_ecad359835702cc34f0b`, `note_54e3180bdb6f3bf8dd9d`.

Bộ bằng chứng 48 gồm `ch_ecad359835702cc34f0b`, `note_42266915b0398d779eb1`.

Bộ bằng chứng 49 gồm `ch_ecad359835702cc34f0b`, `note_33a9643349518d53b5f4`.

Bộ bằng chứng 50 gồm `ch_ecad359835702cc34f0b`, `note_d623fe41c002aaad847b`.

Bộ bằng chứng 51 gồm `ch_ecad359835702cc34f0b`, `note_2d3e10d3c2da2d6e97e5`.

Bộ bằng chứng 52 gồm `ch_74272902e0f1f16b204d`, `ch_0b8044b3d97653d9ea9b`.

Bộ bằng chứng 53 gồm `ch_74272902e0f1f16b204d`, `ch_1e43039bbefc00858ba3`.

Bộ bằng chứng 54 gồm `ch_74272902e0f1f16b204d`, `ch_cffa4ff191ab0a9ec4c0`.

Bộ bằng chứng 55 gồm `ch_74272902e0f1f16b204d`, `ch_36b4e1170741e2ab956b`.

Bộ bằng chứng 56 gồm `ch_74272902e0f1f16b204d`, `ch_085a7ba6f0556a89e7ba`.

Bộ bằng chứng 57 gồm `ch_74272902e0f1f16b204d`, `ch_75734031371c2c84157b`.

Bộ bằng chứng 58 gồm `ch_74272902e0f1f16b204d`, `ch_26a46efbb624645d9409`.

Bộ bằng chứng 59 gồm `ch_74272902e0f1f16b204d`, `ch_94ae4536734226ecf13d`.

Bộ bằng chứng 60 gồm `ch_74272902e0f1f16b204d`, `ch_19c493c3356c102eb989`.

Bộ bằng chứng 61 gồm `ch_74272902e0f1f16b204d`, `ch_f4cffbb54260b4c32cda`.

Bộ bằng chứng 62 gồm `ch_74272902e0f1f16b204d`, `note_ea28ba73967fda69db6a`.

Bộ bằng chứng 63 gồm `ch_74272902e0f1f16b204d`, `note_f7c0a4bcc7e0f28c40b7`.

Bộ bằng chứng 64 gồm `ch_74272902e0f1f16b204d`, `note_54e3180bdb6f3bf8dd9d`.

Bộ bằng chứng 65 gồm `ch_74272902e0f1f16b204d`, `note_42266915b0398d779eb1`.

Bộ bằng chứng 66 gồm `ch_74272902e0f1f16b204d`, `note_33a9643349518d53b5f4`.

Bộ bằng chứng 67 gồm `ch_74272902e0f1f16b204d`, `note_d623fe41c002aaad847b`.

Bộ bằng chứng 68 gồm `ch_74272902e0f1f16b204d`, `note_2d3e10d3c2da2d6e97e5`.

Bộ bằng chứng 69 gồm `ch_6979293425fda247471a`, `ch_0b8044b3d97653d9ea9b`.

Bộ bằng chứng 70 gồm `ch_6979293425fda247471a`, `ch_1e43039bbefc00858ba3`.

Bộ bằng chứng 71 gồm `ch_6979293425fda247471a`, `ch_cffa4ff191ab0a9ec4c0`.

Bộ bằng chứng 72 gồm `ch_6979293425fda247471a`, `ch_36b4e1170741e2ab956b`.

Bộ bằng chứng 73 gồm `ch_6979293425fda247471a`, `ch_085a7ba6f0556a89e7ba`.

Bộ bằng chứng 74 gồm `ch_6979293425fda247471a`, `ch_75734031371c2c84157b`.

Bộ bằng chứng 75 gồm `ch_6979293425fda247471a`, `ch_26a46efbb624645d9409`.

Bộ bằng chứng 76 gồm `ch_6979293425fda247471a`, `ch_94ae4536734226ecf13d`.

Bộ bằng chứng 77 gồm `ch_6979293425fda247471a`, `ch_19c493c3356c102eb989`.

Bộ bằng chứng 78 gồm `ch_6979293425fda247471a`, `ch_f4cffbb54260b4c32cda`.

Bộ bằng chứng 79 gồm `ch_6979293425fda247471a`, `note_ea28ba73967fda69db6a`.

Bộ bằng chứng 80 gồm `ch_6979293425fda247471a`, `note_f7c0a4bcc7e0f28c40b7`.

Bộ bằng chứng 81 gồm `ch_6979293425fda247471a`, `note_54e3180bdb6f3bf8dd9d`.

Bộ bằng chứng 82 gồm `ch_6979293425fda247471a`, `note_42266915b0398d779eb1`.

Bộ bằng chứng 83 gồm `ch_6979293425fda247471a`, `note_33a9643349518d53b5f4`.

Bộ bằng chứng 84 gồm `ch_6979293425fda247471a`, `note_d623fe41c002aaad847b`.

Bộ bằng chứng 85 gồm `ch_6979293425fda247471a`, `note_2d3e10d3c2da2d6e97e5`.

Bộ bằng chứng 86 gồm `ch_65589dc7e651d6255b68`, `ch_0b8044b3d97653d9ea9b`.

Bộ bằng chứng 87 gồm `ch_65589dc7e651d6255b68`, `ch_1e43039bbefc00858ba3`.

Bộ bằng chứng 88 gồm `ch_65589dc7e651d6255b68`, `ch_cffa4ff191ab0a9ec4c0`.

Bộ bằng chứng 89 gồm `ch_65589dc7e651d6255b68`, `ch_36b4e1170741e2ab956b`.

Bộ bằng chứng 90 gồm `ch_65589dc7e651d6255b68`, `ch_085a7ba6f0556a89e7ba`.

Bộ bằng chứng 91 gồm `ch_65589dc7e651d6255b68`, `ch_75734031371c2c84157b`.

Bộ bằng chứng 92 gồm `ch_65589dc7e651d6255b68`, `ch_26a46efbb624645d9409`.

Bộ bằng chứng 93 gồm `ch_65589dc7e651d6255b68`, `ch_94ae4536734226ecf13d`.

Bộ bằng chứng 94 gồm `ch_65589dc7e651d6255b68`, `ch_19c493c3356c102eb989`.

Bộ bằng chứng 95 gồm `ch_65589dc7e651d6255b68`, `ch_f4cffbb54260b4c32cda`.

Bộ bằng chứng 96 gồm `ch_65589dc7e651d6255b68`, `note_ea28ba73967fda69db6a`.

Bộ bằng chứng 97 gồm `ch_65589dc7e651d6255b68`, `note_f7c0a4bcc7e0f28c40b7`.

Bộ bằng chứng 98 gồm `ch_65589dc7e651d6255b68`, `note_54e3180bdb6f3bf8dd9d`.

Bộ bằng chứng 99 gồm `ch_65589dc7e651d6255b68`, `note_42266915b0398d779eb1`.

Bộ bằng chứng 100 gồm `ch_65589dc7e651d6255b68`, `note_33a9643349518d53b5f4`.

Bộ bằng chứng 101 gồm `ch_65589dc7e651d6255b68`, `note_d623fe41c002aaad847b`.

Bộ bằng chứng 102 gồm `ch_65589dc7e651d6255b68`, `note_2d3e10d3c2da2d6e97e5`.

Bộ bằng chứng 103 gồm `ch_6b4f2df2f60987dc5219`, `ch_0b8044b3d97653d9ea9b`.

Bộ bằng chứng 104 gồm `ch_6b4f2df2f60987dc5219`, `ch_1e43039bbefc00858ba3`.

Bộ bằng chứng 105 gồm `ch_6b4f2df2f60987dc5219`, `ch_cffa4ff191ab0a9ec4c0`.

Bộ bằng chứng 106 gồm `ch_6b4f2df2f60987dc5219`, `ch_36b4e1170741e2ab956b`.

Bộ bằng chứng 107 gồm `ch_6b4f2df2f60987dc5219`, `ch_085a7ba6f0556a89e7ba`.

Bộ bằng chứng 108 gồm `ch_6b4f2df2f60987dc5219`, `ch_75734031371c2c84157b`.

Bộ bằng chứng 109 gồm `ch_6b4f2df2f60987dc5219`, `ch_26a46efbb624645d9409`.

Bộ bằng chứng 110 gồm `ch_6b4f2df2f60987dc5219`, `ch_94ae4536734226ecf13d`.

Bộ bằng chứng 111 gồm `ch_6b4f2df2f60987dc5219`, `ch_19c493c3356c102eb989`.

Bộ bằng chứng 112 gồm `ch_6b4f2df2f60987dc5219`, `ch_f4cffbb54260b4c32cda`.

Bộ bằng chứng 113 gồm `ch_6b4f2df2f60987dc5219`, `note_ea28ba73967fda69db6a`.

Bộ bằng chứng 114 gồm `ch_6b4f2df2f60987dc5219`, `note_f7c0a4bcc7e0f28c40b7`.

Bộ bằng chứng 115 gồm `ch_6b4f2df2f60987dc5219`, `note_54e3180bdb6f3bf8dd9d`.

Bộ bằng chứng 116 gồm `ch_6b4f2df2f60987dc5219`, `note_42266915b0398d779eb1`.

Bộ bằng chứng 117 gồm `ch_6b4f2df2f60987dc5219`, `note_33a9643349518d53b5f4`.

Bộ bằng chứng 118 gồm `ch_6b4f2df2f60987dc5219`, `note_d623fe41c002aaad847b`.

Bộ bằng chứng 119 gồm `ch_6b4f2df2f60987dc5219`, `note_2d3e10d3c2da2d6e97e5`.

Bộ bằng chứng 120 gồm `ch_015369e8053a56ef7228`, `ch_0b8044b3d97653d9ea9b`.

Bộ bằng chứng 121 gồm `ch_015369e8053a56ef7228`, `ch_1e43039bbefc00858ba3`.

Bộ bằng chứng 122 gồm `ch_015369e8053a56ef7228`, `ch_cffa4ff191ab0a9ec4c0`.

Bộ bằng chứng 123 gồm `ch_015369e8053a56ef7228`, `ch_36b4e1170741e2ab956b`.

Bộ bằng chứng 124 gồm `ch_015369e8053a56ef7228`, `ch_085a7ba6f0556a89e7ba`.

Bộ bằng chứng 125 gồm `ch_015369e8053a56ef7228`, `ch_75734031371c2c84157b`.

Bộ bằng chứng 126 gồm `ch_015369e8053a56ef7228`, `ch_26a46efbb624645d9409`.

Bộ bằng chứng 127 gồm `ch_015369e8053a56ef7228`, `ch_94ae4536734226ecf13d`.

Bộ bằng chứng 128 gồm `ch_015369e8053a56ef7228`, `ch_19c493c3356c102eb989`.

Bộ bằng chứng 129 gồm `ch_015369e8053a56ef7228`, `ch_f4cffbb54260b4c32cda`.

Bộ bằng chứng 130 gồm `ch_015369e8053a56ef7228`, `note_ea28ba73967fda69db6a`.

Bộ bằng chứng 131 gồm `ch_015369e8053a56ef7228`, `note_f7c0a4bcc7e0f28c40b7`.

Bộ bằng chứng 132 gồm `ch_015369e8053a56ef7228`, `note_54e3180bdb6f3bf8dd9d`.

Bộ bằng chứng 133 gồm `ch_015369e8053a56ef7228`, `note_42266915b0398d779eb1`.

Bộ bằng chứng 134 gồm `ch_015369e8053a56ef7228`, `note_33a9643349518d53b5f4`.

Bộ bằng chứng 135 gồm `ch_015369e8053a56ef7228`, `note_d623fe41c002aaad847b`.

Bộ bằng chứng 136 gồm `ch_015369e8053a56ef7228`, `note_2d3e10d3c2da2d6e97e5`.

Bộ bằng chứng 137 gồm `ch_24b8e8e2bcec1dffac83`, `ch_0b8044b3d97653d9ea9b`.

Bộ bằng chứng 138 gồm `ch_24b8e8e2bcec1dffac83`, `ch_1e43039bbefc00858ba3`.

Bộ bằng chứng 139 gồm `ch_24b8e8e2bcec1dffac83`, `ch_cffa4ff191ab0a9ec4c0`.

Bộ bằng chứng 140 gồm `ch_24b8e8e2bcec1dffac83`, `ch_36b4e1170741e2ab956b`.

Bộ bằng chứng 141 gồm `ch_24b8e8e2bcec1dffac83`, `ch_085a7ba6f0556a89e7ba`.

Bộ bằng chứng 142 gồm `ch_24b8e8e2bcec1dffac83`, `ch_75734031371c2c84157b`.

Bộ bằng chứng 143 gồm `ch_24b8e8e2bcec1dffac83`, `ch_26a46efbb624645d9409`.

Bộ bằng chứng 144 gồm `ch_24b8e8e2bcec1dffac83`, `ch_94ae4536734226ecf13d`.

Bộ bằng chứng 145 gồm `ch_24b8e8e2bcec1dffac83`, `ch_19c493c3356c102eb989`.

Bộ bằng chứng 146 gồm `ch_24b8e8e2bcec1dffac83`, `ch_f4cffbb54260b4c32cda`.

Bộ bằng chứng 147 gồm `ch_24b8e8e2bcec1dffac83`, `note_ea28ba73967fda69db6a`.

Bộ bằng chứng 148 gồm `ch_24b8e8e2bcec1dffac83`, `note_f7c0a4bcc7e0f28c40b7`.

Bộ bằng chứng 149 gồm `ch_24b8e8e2bcec1dffac83`, `note_54e3180bdb6f3bf8dd9d`.

Bộ bằng chứng 150 gồm `ch_24b8e8e2bcec1dffac83`, `note_42266915b0398d779eb1`.

Bộ bằng chứng 151 gồm `ch_24b8e8e2bcec1dffac83`, `note_33a9643349518d53b5f4`.

Bộ bằng chứng 152 gồm `ch_24b8e8e2bcec1dffac83`, `note_d623fe41c002aaad847b`.

Bộ bằng chứng 153 gồm `ch_24b8e8e2bcec1dffac83`, `note_2d3e10d3c2da2d6e97e5`.

Bộ bằng chứng 154 gồm `ch_d6decf33049a41719fb4`, `ch_0b8044b3d97653d9ea9b`.

Bộ bằng chứng 155 gồm `ch_d6decf33049a41719fb4`, `ch_1e43039bbefc00858ba3`.

Bộ bằng chứng 156 gồm `ch_d6decf33049a41719fb4`, `ch_cffa4ff191ab0a9ec4c0`.

Bộ bằng chứng 157 gồm `ch_d6decf33049a41719fb4`, `ch_36b4e1170741e2ab956b`.

Bộ bằng chứng 158 gồm `ch_d6decf33049a41719fb4`, `ch_085a7ba6f0556a89e7ba`.

Bộ bằng chứng 159 gồm `ch_d6decf33049a41719fb4`, `ch_75734031371c2c84157b`.

Bộ bằng chứng 160 gồm `ch_d6decf33049a41719fb4`, `ch_26a46efbb624645d9409`.

Bộ bằng chứng 161 gồm `ch_d6decf33049a41719fb4`, `ch_94ae4536734226ecf13d`.

Bộ bằng chứng 162 gồm `ch_d6decf33049a41719fb4`, `ch_19c493c3356c102eb989`.

Bộ bằng chứng 163 gồm `ch_d6decf33049a41719fb4`, `ch_f4cffbb54260b4c32cda`.

Bộ bằng chứng 164 gồm `ch_d6decf33049a41719fb4`, `note_ea28ba73967fda69db6a`.

Bộ bằng chứng 165 gồm `ch_d6decf33049a41719fb4`, `note_f7c0a4bcc7e0f28c40b7`.

Bộ bằng chứng 166 gồm `ch_d6decf33049a41719fb4`, `note_54e3180bdb6f3bf8dd9d`.

Bộ bằng chứng 167 gồm `ch_d6decf33049a41719fb4`, `note_42266915b0398d779eb1`.

Bộ bằng chứng 168 gồm `ch_d6decf33049a41719fb4`, `note_33a9643349518d53b5f4`.

Bộ bằng chứng 169 gồm `ch_d6decf33049a41719fb4`, `note_d623fe41c002aaad847b`.

Bộ bằng chứng 170 gồm `ch_d6decf33049a41719fb4`, `note_2d3e10d3c2da2d6e97e5`.

Bộ bằng chứng 171 gồm `ch_ed4c937aa54847515007`, `ch_0b8044b3d97653d9ea9b`.

Bộ bằng chứng 172 gồm `ch_ed4c937aa54847515007`, `ch_1e43039bbefc00858ba3`.

Bộ bằng chứng 173 gồm `ch_ed4c937aa54847515007`, `ch_cffa4ff191ab0a9ec4c0`.

Bộ bằng chứng 174 gồm `ch_ed4c937aa54847515007`, `ch_36b4e1170741e2ab956b`.

Bộ bằng chứng 175 gồm `ch_ed4c937aa54847515007`, `ch_085a7ba6f0556a89e7ba`.

Bộ bằng chứng 176 gồm `ch_ed4c937aa54847515007`, `ch_75734031371c2c84157b`.

Bộ bằng chứng 177 gồm `ch_ed4c937aa54847515007`, `ch_26a46efbb624645d9409`.

Bộ bằng chứng 178 gồm `ch_ed4c937aa54847515007`, `ch_94ae4536734226ecf13d`.

Bộ bằng chứng 179 gồm `ch_ed4c937aa54847515007`, `ch_19c493c3356c102eb989`.

Bộ bằng chứng 180 gồm `ch_ed4c937aa54847515007`, `ch_f4cffbb54260b4c32cda`.

Bộ bằng chứng 181 gồm `ch_ed4c937aa54847515007`, `note_ea28ba73967fda69db6a`.

Bộ bằng chứng 182 gồm `ch_ed4c937aa54847515007`, `note_f7c0a4bcc7e0f28c40b7`.

Bộ bằng chứng 183 gồm `ch_ed4c937aa54847515007`, `note_54e3180bdb6f3bf8dd9d`.

Bộ bằng chứng 184 gồm `ch_ed4c937aa54847515007`, `note_42266915b0398d779eb1`.

Bộ bằng chứng 185 gồm `ch_ed4c937aa54847515007`, `note_33a9643349518d53b5f4`.

Bộ bằng chứng 186 gồm `ch_ed4c937aa54847515007`, `note_d623fe41c002aaad847b`.

Bộ bằng chứng 187 gồm `ch_ed4c937aa54847515007`, `note_2d3e10d3c2da2d6e97e5`.

Bộ bằng chứng 188 gồm `ch_611f6f70b9bfa0fa26ce`, `ch_0b8044b3d97653d9ea9b`.

Bộ bằng chứng 189 gồm `ch_611f6f70b9bfa0fa26ce`, `ch_1e43039bbefc00858ba3`.

Bộ bằng chứng 190 gồm `ch_611f6f70b9bfa0fa26ce`, `ch_cffa4ff191ab0a9ec4c0`.

Bộ bằng chứng 191 gồm `ch_611f6f70b9bfa0fa26ce`, `ch_36b4e1170741e2ab956b`.

Bộ bằng chứng 192 gồm `ch_611f6f70b9bfa0fa26ce`, `ch_085a7ba6f0556a89e7ba`.

Bộ bằng chứng 193 gồm `ch_611f6f70b9bfa0fa26ce`, `ch_75734031371c2c84157b`.

Bộ bằng chứng 194 gồm `ch_611f6f70b9bfa0fa26ce`, `ch_26a46efbb624645d9409`.

Bộ bằng chứng 195 gồm `ch_611f6f70b9bfa0fa26ce`, `ch_94ae4536734226ecf13d`.

Bộ bằng chứng 196 gồm `ch_611f6f70b9bfa0fa26ce`, `ch_19c493c3356c102eb989`.

Bộ bằng chứng 197 gồm `ch_611f6f70b9bfa0fa26ce`, `ch_f4cffbb54260b4c32cda`.

Bộ bằng chứng 198 gồm `ch_611f6f70b9bfa0fa26ce`, `note_ea28ba73967fda69db6a`.

Bộ bằng chứng 199 gồm `ch_611f6f70b9bfa0fa26ce`, `note_f7c0a4bcc7e0f28c40b7`.

Bộ bằng chứng 200 gồm `ch_611f6f70b9bfa0fa26ce`, `note_54e3180bdb6f3bf8dd9d`.

Bộ bằng chứng 201 gồm `ch_611f6f70b9bfa0fa26ce`, `note_42266915b0398d779eb1`.

Bộ bằng chứng 202 gồm `ch_611f6f70b9bfa0fa26ce`, `note_33a9643349518d53b5f4`.

Bộ bằng chứng 203 gồm `ch_611f6f70b9bfa0fa26ce`, `note_d623fe41c002aaad847b`.

Bộ bằng chứng 204 gồm `ch_611f6f70b9bfa0fa26ce`, `note_2d3e10d3c2da2d6e97e5`.

Bộ bằng chứng 205 gồm `ch_88d0048af887aa5268f6`, `ch_0b8044b3d97653d9ea9b`.

Bộ bằng chứng 206 gồm `ch_88d0048af887aa5268f6`, `ch_1e43039bbefc00858ba3`.

Bộ bằng chứng 207 gồm `ch_88d0048af887aa5268f6`, `ch_cffa4ff191ab0a9ec4c0`.

Bộ bằng chứng 208 gồm `ch_88d0048af887aa5268f6`, `ch_36b4e1170741e2ab956b`.

Bộ bằng chứng 209 gồm `ch_88d0048af887aa5268f6`, `ch_085a7ba6f0556a89e7ba`.

Bộ bằng chứng 210 gồm `ch_88d0048af887aa5268f6`, `ch_75734031371c2c84157b`.

Bộ bằng chứng 211 gồm `ch_88d0048af887aa5268f6`, `ch_26a46efbb624645d9409`.

Bộ bằng chứng 212 gồm `ch_88d0048af887aa5268f6`, `ch_94ae4536734226ecf13d`.

Bộ bằng chứng 213 gồm `ch_88d0048af887aa5268f6`, `ch_19c493c3356c102eb989`.

Bộ bằng chứng 214 gồm `ch_88d0048af887aa5268f6`, `ch_f4cffbb54260b4c32cda`.

Bộ bằng chứng 215 gồm `ch_88d0048af887aa5268f6`, `note_ea28ba73967fda69db6a`.

Bộ bằng chứng 216 gồm `ch_88d0048af887aa5268f6`, `note_f7c0a4bcc7e0f28c40b7`.

Bộ bằng chứng 217 gồm `ch_88d0048af887aa5268f6`, `note_54e3180bdb6f3bf8dd9d`.

Bộ bằng chứng 218 gồm `ch_88d0048af887aa5268f6`, `note_42266915b0398d779eb1`.

Bộ bằng chứng 219 gồm `ch_88d0048af887aa5268f6`, `note_33a9643349518d53b5f4`.

Bộ bằng chứng 220 gồm `ch_88d0048af887aa5268f6`, `note_d623fe41c002aaad847b`.

Bộ bằng chứng 221 gồm `ch_88d0048af887aa5268f6`, `note_2d3e10d3c2da2d6e97e5`.

Bộ bằng chứng 222 gồm `ch_65afe115c7203aa851b6`, `ch_0b8044b3d97653d9ea9b`.

Bộ bằng chứng 223 gồm `ch_65afe115c7203aa851b6`, `ch_1e43039bbefc00858ba3`.

Bộ bằng chứng 224 gồm `ch_65afe115c7203aa851b6`, `ch_cffa4ff191ab0a9ec4c0`.

Bộ bằng chứng 225 gồm `ch_65afe115c7203aa851b6`, `ch_36b4e1170741e2ab956b`.

Bộ bằng chứng 226 gồm `ch_65afe115c7203aa851b6`, `ch_085a7ba6f0556a89e7ba`.

Bộ bằng chứng 227 gồm `ch_65afe115c7203aa851b6`, `ch_75734031371c2c84157b`.

Bộ bằng chứng 228 gồm `ch_65afe115c7203aa851b6`, `ch_26a46efbb624645d9409`.

Bộ bằng chứng 229 gồm `ch_65afe115c7203aa851b6`, `ch_94ae4536734226ecf13d`.

Bộ bằng chứng 230 gồm `ch_65afe115c7203aa851b6`, `ch_19c493c3356c102eb989`.

Bộ bằng chứng 231 gồm `ch_65afe115c7203aa851b6`, `ch_f4cffbb54260b4c32cda`.

Bộ bằng chứng 232 gồm `ch_65afe115c7203aa851b6`, `note_ea28ba73967fda69db6a`.

Bộ bằng chứng 233 gồm `ch_65afe115c7203aa851b6`, `note_f7c0a4bcc7e0f28c40b7`.

Bộ bằng chứng 234 gồm `ch_65afe115c7203aa851b6`, `note_54e3180bdb6f3bf8dd9d`.

Bộ bằng chứng 235 gồm `ch_65afe115c7203aa851b6`, `note_42266915b0398d779eb1`.

Bộ bằng chứng 236 gồm `ch_65afe115c7203aa851b6`, `note_33a9643349518d53b5f4`.

Bộ bằng chứng 237 gồm `ch_65afe115c7203aa851b6`, `note_d623fe41c002aaad847b`.

Bộ bằng chứng 238 gồm `ch_65afe115c7203aa851b6`, `note_2d3e10d3c2da2d6e97e5`.

Bộ bằng chứng 239 gồm `ch_0632644f7ffe72a1e1b8`, `ch_0b8044b3d97653d9ea9b`.

Bộ bằng chứng 240 gồm `ch_0632644f7ffe72a1e1b8`, `ch_1e43039bbefc00858ba3`.

Bộ bằng chứng 241 gồm `ch_0632644f7ffe72a1e1b8`, `ch_cffa4ff191ab0a9ec4c0`.

Bộ bằng chứng 242 gồm `ch_0632644f7ffe72a1e1b8`, `ch_36b4e1170741e2ab956b`.

Bộ bằng chứng 243 gồm `ch_0632644f7ffe72a1e1b8`, `ch_085a7ba6f0556a89e7ba`.

Bộ bằng chứng 244 gồm `ch_0632644f7ffe72a1e1b8`, `ch_75734031371c2c84157b`.

Bộ bằng chứng 245 gồm `ch_0632644f7ffe72a1e1b8`, `ch_26a46efbb624645d9409`.

Bộ bằng chứng 246 gồm `ch_0632644f7ffe72a1e1b8`, `ch_94ae4536734226ecf13d`.

Bộ bằng chứng 247 gồm `ch_0632644f7ffe72a1e1b8`, `ch_19c493c3356c102eb989`.

Bộ bằng chứng 248 gồm `ch_0632644f7ffe72a1e1b8`, `ch_f4cffbb54260b4c32cda`.

Bộ bằng chứng 249 gồm `ch_0632644f7ffe72a1e1b8`, `note_ea28ba73967fda69db6a`.

Bộ bằng chứng 250 gồm `ch_0632644f7ffe72a1e1b8`, `note_f7c0a4bcc7e0f28c40b7`.

Bộ bằng chứng 251 gồm `ch_0632644f7ffe72a1e1b8`, `note_54e3180bdb6f3bf8dd9d`.

Bộ bằng chứng 252 gồm `ch_0632644f7ffe72a1e1b8`, `note_42266915b0398d779eb1`.

Bộ bằng chứng 253 gồm `ch_0632644f7ffe72a1e1b8`, `note_33a9643349518d53b5f4`.

Bộ bằng chứng 254 gồm `ch_0632644f7ffe72a1e1b8`, `note_d623fe41c002aaad847b`.

Bộ bằng chứng 255 gồm `ch_0632644f7ffe72a1e1b8`, `note_2d3e10d3c2da2d6e97e5`.

Bộ bằng chứng 256 gồm `ch_b7767a47491da2b422af`, `ch_0b8044b3d97653d9ea9b`.

Bộ bằng chứng 257 gồm `ch_b7767a47491da2b422af`, `ch_1e43039bbefc00858ba3`.

Bộ bằng chứng 258 gồm `ch_b7767a47491da2b422af`, `ch_cffa4ff191ab0a9ec4c0`.

Bộ bằng chứng 259 gồm `ch_b7767a47491da2b422af`, `ch_36b4e1170741e2ab956b`.

Bộ bằng chứng 260 gồm `ch_b7767a47491da2b422af`, `ch_085a7ba6f0556a89e7ba`.

Bộ bằng chứng 261 gồm `ch_b7767a47491da2b422af`, `ch_75734031371c2c84157b`.

Bộ bằng chứng 262 gồm `ch_b7767a47491da2b422af`, `ch_26a46efbb624645d9409`.

Bộ bằng chứng 263 gồm `ch_b7767a47491da2b422af`, `ch_94ae4536734226ecf13d`.

Bộ bằng chứng 264 gồm `ch_b7767a47491da2b422af`, `ch_19c493c3356c102eb989`.

Bộ bằng chứng 265 gồm `ch_b7767a47491da2b422af`, `ch_f4cffbb54260b4c32cda`.

Bộ bằng chứng 266 gồm `ch_b7767a47491da2b422af`, `note_ea28ba73967fda69db6a`.

Bộ bằng chứng 267 gồm `ch_b7767a47491da2b422af`, `note_f7c0a4bcc7e0f28c40b7`.

Bộ bằng chứng 268 gồm `ch_b7767a47491da2b422af`, `note_54e3180bdb6f3bf8dd9d`.

Bộ bằng chứng 269 gồm `ch_b7767a47491da2b422af`, `note_42266915b0398d779eb1`.

Bộ bằng chứng 270 gồm `ch_b7767a47491da2b422af`, `note_33a9643349518d53b5f4`.

Bộ bằng chứng 271 gồm `ch_b7767a47491da2b422af`, `note_d623fe41c002aaad847b`.

Bộ bằng chứng 272 gồm `ch_b7767a47491da2b422af`, `note_2d3e10d3c2da2d6e97e5`.

Bộ bằng chứng 273 gồm `ch_23b8dbec08c17da79d2a`, `ch_0b8044b3d97653d9ea9b`.

Bộ bằng chứng 274 gồm `ch_23b8dbec08c17da79d2a`, `ch_1e43039bbefc00858ba3`.

Bộ bằng chứng 275 gồm `ch_23b8dbec08c17da79d2a`, `ch_cffa4ff191ab0a9ec4c0`.

Bộ bằng chứng 276 gồm `ch_23b8dbec08c17da79d2a`, `ch_36b4e1170741e2ab956b`.

Bộ bằng chứng 277 gồm `ch_23b8dbec08c17da79d2a`, `ch_085a7ba6f0556a89e7ba`.

Bộ bằng chứng 278 gồm `ch_23b8dbec08c17da79d2a`, `ch_75734031371c2c84157b`.

Bộ bằng chứng 279 gồm `ch_23b8dbec08c17da79d2a`, `ch_26a46efbb624645d9409`.

Bộ bằng chứng 280 gồm `ch_23b8dbec08c17da79d2a`, `ch_94ae4536734226ecf13d`.

Bộ bằng chứng 281 gồm `ch_23b8dbec08c17da79d2a`, `ch_19c493c3356c102eb989`.

Bộ bằng chứng 282 gồm `ch_23b8dbec08c17da79d2a`, `ch_f4cffbb54260b4c32cda`.

Bộ bằng chứng 283 gồm `ch_23b8dbec08c17da79d2a`, `note_ea28ba73967fda69db6a`.

Bộ bằng chứng 284 gồm `ch_23b8dbec08c17da79d2a`, `note_f7c0a4bcc7e0f28c40b7`.

Bộ bằng chứng 285 gồm `ch_23b8dbec08c17da79d2a`, `note_54e3180bdb6f3bf8dd9d`.

Bộ bằng chứng 286 gồm `ch_23b8dbec08c17da79d2a`, `note_42266915b0398d779eb1`.

Bộ bằng chứng 287 gồm `ch_23b8dbec08c17da79d2a`, `note_33a9643349518d53b5f4`.

Bộ bằng chứng 288 gồm `ch_23b8dbec08c17da79d2a`, `note_d623fe41c002aaad847b`.

Bộ bằng chứng 289 gồm `ch_23b8dbec08c17da79d2a`, `note_2d3e10d3c2da2d6e97e5`.

Bộ bằng chứng 290 gồm `ch_d41522c5ce2fba95159c`, `ch_0b8044b3d97653d9ea9b`.

Bộ bằng chứng 291 gồm `ch_d41522c5ce2fba95159c`, `ch_1e43039bbefc00858ba3`.

Bộ bằng chứng 292 gồm `ch_d41522c5ce2fba95159c`, `ch_cffa4ff191ab0a9ec4c0`.

Bộ bằng chứng 293 gồm `ch_d41522c5ce2fba95159c`, `ch_36b4e1170741e2ab956b`.

Bộ bằng chứng 294 gồm `ch_d41522c5ce2fba95159c`, `ch_085a7ba6f0556a89e7ba`.

Bộ bằng chứng 295 gồm `ch_d41522c5ce2fba95159c`, `ch_75734031371c2c84157b`.

Bộ bằng chứng 296 gồm `ch_d41522c5ce2fba95159c`, `ch_26a46efbb624645d9409`.

Bộ bằng chứng 297 gồm `ch_d41522c5ce2fba95159c`, `ch_94ae4536734226ecf13d`.

Bộ bằng chứng 298 gồm `ch_d41522c5ce2fba95159c`, `ch_19c493c3356c102eb989`.

Bộ bằng chứng 299 gồm `ch_d41522c5ce2fba95159c`, `ch_f4cffbb54260b4c32cda`.

Bộ bằng chứng 300 gồm `ch_d41522c5ce2fba95159c`, `note_ea28ba73967fda69db6a`.

Bộ bằng chứng 301 gồm `ch_d41522c5ce2fba95159c`, `note_f7c0a4bcc7e0f28c40b7`.

Bộ bằng chứng 302 gồm `ch_d41522c5ce2fba95159c`, `note_54e3180bdb6f3bf8dd9d`.

Bộ bằng chứng 303 gồm `ch_d41522c5ce2fba95159c`, `note_42266915b0398d779eb1`.

Bộ bằng chứng 304 gồm `ch_d41522c5ce2fba95159c`, `note_33a9643349518d53b5f4`.

Bộ bằng chứng 305 gồm `ch_d41522c5ce2fba95159c`, `note_d623fe41c002aaad847b`.

Bộ bằng chứng 306 gồm `ch_d41522c5ce2fba95159c`, `note_2d3e10d3c2da2d6e97e5`.

Bộ bằng chứng 307 gồm `note_3417736f2f9e50ab8e46`, `ch_0b8044b3d97653d9ea9b`.

Bộ bằng chứng 308 gồm `note_3417736f2f9e50ab8e46`, `ch_1e43039bbefc00858ba3`.

Bộ bằng chứng 309 gồm `note_3417736f2f9e50ab8e46`, `ch_cffa4ff191ab0a9ec4c0`.

Bộ bằng chứng 310 gồm `note_3417736f2f9e50ab8e46`, `ch_36b4e1170741e2ab956b`.

Bộ bằng chứng 311 gồm `note_3417736f2f9e50ab8e46`, `ch_085a7ba6f0556a89e7ba`.

Bộ bằng chứng 312 gồm `note_3417736f2f9e50ab8e46`, `ch_75734031371c2c84157b`.

Bộ bằng chứng 313 gồm `note_3417736f2f9e50ab8e46`, `ch_26a46efbb624645d9409`.

Bộ bằng chứng 314 gồm `note_3417736f2f9e50ab8e46`, `ch_94ae4536734226ecf13d`.

Bộ bằng chứng 315 gồm `note_3417736f2f9e50ab8e46`, `ch_19c493c3356c102eb989`.

Bộ bằng chứng 316 gồm `note_3417736f2f9e50ab8e46`, `ch_f4cffbb54260b4c32cda`.

Bộ bằng chứng 317 gồm `note_3417736f2f9e50ab8e46`, `note_ea28ba73967fda69db6a`.

Bộ bằng chứng 318 gồm `note_3417736f2f9e50ab8e46`, `note_f7c0a4bcc7e0f28c40b7`.

Bộ bằng chứng 319 gồm `note_3417736f2f9e50ab8e46`, `note_54e3180bdb6f3bf8dd9d`.

Bộ bằng chứng 320 gồm `note_3417736f2f9e50ab8e46`, `note_42266915b0398d779eb1`.

Bộ bằng chứng 321 gồm `note_3417736f2f9e50ab8e46`, `note_33a9643349518d53b5f4`.

Bộ bằng chứng 322 gồm `note_3417736f2f9e50ab8e46`, `note_d623fe41c002aaad847b`.

Bộ bằng chứng 323 gồm `note_3417736f2f9e50ab8e46`, `note_2d3e10d3c2da2d6e97e5`.

Bộ bằng chứng 324 gồm `note_d68430acd31cc3d820d8`, `ch_0b8044b3d97653d9ea9b`.

Bộ bằng chứng 325 gồm `note_d68430acd31cc3d820d8`, `ch_1e43039bbefc00858ba3`.

Bộ bằng chứng 326 gồm `note_d68430acd31cc3d820d8`, `ch_cffa4ff191ab0a9ec4c0`.

Bộ bằng chứng 327 gồm `note_d68430acd31cc3d820d8`, `ch_36b4e1170741e2ab956b`.

Bộ bằng chứng 328 gồm `note_d68430acd31cc3d820d8`, `ch_085a7ba6f0556a89e7ba`.

Bộ bằng chứng 329 gồm `note_d68430acd31cc3d820d8`, `ch_75734031371c2c84157b`.

Bộ bằng chứng 330 gồm `note_d68430acd31cc3d820d8`, `ch_26a46efbb624645d9409`.

Bộ bằng chứng 331 gồm `note_d68430acd31cc3d820d8`, `ch_94ae4536734226ecf13d`.

Bộ bằng chứng 332 gồm `note_d68430acd31cc3d820d8`, `ch_19c493c3356c102eb989`.

Bộ bằng chứng 333 gồm `note_d68430acd31cc3d820d8`, `ch_f4cffbb54260b4c32cda`.

Bộ bằng chứng 334 gồm `note_d68430acd31cc3d820d8`, `note_ea28ba73967fda69db6a`.

Bộ bằng chứng 335 gồm `note_d68430acd31cc3d820d8`, `note_f7c0a4bcc7e0f28c40b7`.

Bộ bằng chứng 336 gồm `note_d68430acd31cc3d820d8`, `note_54e3180bdb6f3bf8dd9d`.

Bộ bằng chứng 337 gồm `note_d68430acd31cc3d820d8`, `note_42266915b0398d779eb1`.

Bộ bằng chứng 338 gồm `note_d68430acd31cc3d820d8`, `note_33a9643349518d53b5f4`.

Bộ bằng chứng 339 gồm `note_d68430acd31cc3d820d8`, `note_d623fe41c002aaad847b`.

Bộ bằng chứng 340 gồm `note_d68430acd31cc3d820d8`, `note_2d3e10d3c2da2d6e97e5`.

Bộ bằng chứng 341 gồm `note_845dd7c6cb339745d828`, `ch_0b8044b3d97653d9ea9b`.

Bộ bằng chứng 342 gồm `note_845dd7c6cb339745d828`, `ch_1e43039bbefc00858ba3`.

Bộ bằng chứng 343 gồm `note_845dd7c6cb339745d828`, `ch_cffa4ff191ab0a9ec4c0`.

Bộ bằng chứng 344 gồm `note_845dd7c6cb339745d828`, `ch_36b4e1170741e2ab956b`.

Bộ bằng chứng 345 gồm `note_845dd7c6cb339745d828`, `ch_085a7ba6f0556a89e7ba`.

Bộ bằng chứng 346 gồm `note_845dd7c6cb339745d828`, `ch_75734031371c2c84157b`.

Bộ bằng chứng 347 gồm `note_845dd7c6cb339745d828`, `ch_26a46efbb624645d9409`.

Bộ bằng chứng 348 gồm `note_845dd7c6cb339745d828`, `ch_94ae4536734226ecf13d`.

Bộ bằng chứng 349 gồm `note_845dd7c6cb339745d828`, `ch_19c493c3356c102eb989`.

Bộ bằng chứng 350 gồm `note_845dd7c6cb339745d828`, `ch_f4cffbb54260b4c32cda`.

Bộ bằng chứng 351 gồm `note_845dd7c6cb339745d828`, `note_ea28ba73967fda69db6a`.

Bộ bằng chứng 352 gồm `note_845dd7c6cb339745d828`, `note_f7c0a4bcc7e0f28c40b7`.

Bộ bằng chứng 353 gồm `note_845dd7c6cb339745d828`, `note_54e3180bdb6f3bf8dd9d`.

Bộ bằng chứng 354 gồm `note_845dd7c6cb339745d828`, `note_42266915b0398d779eb1`.

Bộ bằng chứng 355 gồm `note_845dd7c6cb339745d828`, `note_33a9643349518d53b5f4`.

Bộ bằng chứng 356 gồm `note_845dd7c6cb339745d828`, `note_d623fe41c002aaad847b`.

Bộ bằng chứng 357 gồm `note_845dd7c6cb339745d828`, `note_2d3e10d3c2da2d6e97e5`.

Bộ bằng chứng 358 gồm `note_260a3f2ab44e13315364`, `ch_0b8044b3d97653d9ea9b`.

Bộ bằng chứng 359 gồm `note_260a3f2ab44e13315364`, `ch_1e43039bbefc00858ba3`.

Bộ bằng chứng 360 gồm `note_260a3f2ab44e13315364`, `ch_cffa4ff191ab0a9ec4c0`.

Bộ bằng chứng 361 gồm `note_260a3f2ab44e13315364`, `ch_36b4e1170741e2ab956b`.

Bộ bằng chứng 362 gồm `note_260a3f2ab44e13315364`, `ch_085a7ba6f0556a89e7ba`.

Bộ bằng chứng 363 gồm `note_260a3f2ab44e13315364`, `ch_75734031371c2c84157b`.

Bộ bằng chứng 364 gồm `note_260a3f2ab44e13315364`, `ch_26a46efbb624645d9409`.

Bộ bằng chứng 365 gồm `note_260a3f2ab44e13315364`, `ch_94ae4536734226ecf13d`.

Bộ bằng chứng 366 gồm `note_260a3f2ab44e13315364`, `ch_19c493c3356c102eb989`.

Bộ bằng chứng 367 gồm `note_260a3f2ab44e13315364`, `ch_f4cffbb54260b4c32cda`.

Bộ bằng chứng 368 gồm `note_260a3f2ab44e13315364`, `note_ea28ba73967fda69db6a`.

Bộ bằng chứng 369 gồm `note_260a3f2ab44e13315364`, `note_f7c0a4bcc7e0f28c40b7`.

Bộ bằng chứng 370 gồm `note_260a3f2ab44e13315364`, `note_54e3180bdb6f3bf8dd9d`.

Bộ bằng chứng 371 gồm `note_260a3f2ab44e13315364`, `note_42266915b0398d779eb1`.

Bộ bằng chứng 372 gồm `note_260a3f2ab44e13315364`, `note_33a9643349518d53b5f4`.

Bộ bằng chứng 373 gồm `note_260a3f2ab44e13315364`, `note_d623fe41c002aaad847b`.

Bộ bằng chứng 374 gồm `note_260a3f2ab44e13315364`, `note_2d3e10d3c2da2d6e97e5`.

Bộ bằng chứng 375 gồm `note_31886a2024d984717a22`, `ch_0b8044b3d97653d9ea9b`.

Bộ bằng chứng 376 gồm `note_31886a2024d984717a22`, `ch_1e43039bbefc00858ba3`.

Bộ bằng chứng 377 gồm `note_31886a2024d984717a22`, `ch_cffa4ff191ab0a9ec4c0`.

Bộ bằng chứng 378 gồm `note_31886a2024d984717a22`, `ch_36b4e1170741e2ab956b`.

Bộ bằng chứng 379 gồm `note_31886a2024d984717a22`, `ch_085a7ba6f0556a89e7ba`.

Bộ bằng chứng 380 gồm `note_31886a2024d984717a22`, `ch_75734031371c2c84157b`.

Bộ bằng chứng 381 gồm `note_31886a2024d984717a22`, `ch_26a46efbb624645d9409`.

Bộ bằng chứng 382 gồm `note_31886a2024d984717a22`, `ch_94ae4536734226ecf13d`.

Bộ bằng chứng 383 gồm `note_31886a2024d984717a22`, `ch_19c493c3356c102eb989`.

Bộ bằng chứng 384 gồm `note_31886a2024d984717a22`, `ch_f4cffbb54260b4c32cda`.

Bộ bằng chứng 385 gồm `note_31886a2024d984717a22`, `note_ea28ba73967fda69db6a`.

Bộ bằng chứng 386 gồm `note_31886a2024d984717a22`, `note_f7c0a4bcc7e0f28c40b7`.

Bộ bằng chứng 387 gồm `note_31886a2024d984717a22`, `note_54e3180bdb6f3bf8dd9d`.

Bộ bằng chứng 388 gồm `note_31886a2024d984717a22`, `note_42266915b0398d779eb1`.

Bộ bằng chứng 389 gồm `note_31886a2024d984717a22`, `note_33a9643349518d53b5f4`.

Bộ bằng chứng 390 gồm `note_31886a2024d984717a22`, `note_d623fe41c002aaad847b`.

Bộ bằng chứng 391 gồm `note_31886a2024d984717a22`, `note_2d3e10d3c2da2d6e97e5`.

Bộ bằng chứng 392 gồm `note_e20919177b901f3f518a`, `ch_0b8044b3d97653d9ea9b`.

Bộ bằng chứng 393 gồm `note_e20919177b901f3f518a`, `ch_1e43039bbefc00858ba3`.

Bộ bằng chứng 394 gồm `note_e20919177b901f3f518a`, `ch_cffa4ff191ab0a9ec4c0`.

Bộ bằng chứng 395 gồm `note_e20919177b901f3f518a`, `ch_36b4e1170741e2ab956b`.

Bộ bằng chứng 396 gồm `note_e20919177b901f3f518a`, `ch_085a7ba6f0556a89e7ba`.

Bộ bằng chứng 397 gồm `note_e20919177b901f3f518a`, `ch_75734031371c2c84157b`.

Bộ bằng chứng 398 gồm `note_e20919177b901f3f518a`, `ch_26a46efbb624645d9409`.

Bộ bằng chứng 399 gồm `note_e20919177b901f3f518a`, `ch_94ae4536734226ecf13d`.

Bộ bằng chứng 400 gồm `note_e20919177b901f3f518a`, `ch_19c493c3356c102eb989`.

Bộ bằng chứng 401 gồm `note_e20919177b901f3f518a`, `ch_f4cffbb54260b4c32cda`.

Bộ bằng chứng 402 gồm `note_e20919177b901f3f518a`, `note_ea28ba73967fda69db6a`.

Bộ bằng chứng 403 gồm `note_e20919177b901f3f518a`, `note_f7c0a4bcc7e0f28c40b7`.

Bộ bằng chứng 404 gồm `note_e20919177b901f3f518a`, `note_54e3180bdb6f3bf8dd9d`.

Bộ bằng chứng 405 gồm `note_e20919177b901f3f518a`, `note_42266915b0398d779eb1`.

Bộ bằng chứng 406 gồm `note_e20919177b901f3f518a`, `note_33a9643349518d53b5f4`.

Bộ bằng chứng 407 gồm `note_e20919177b901f3f518a`, `note_d623fe41c002aaad847b`.

Bộ bằng chứng 408 gồm `note_e20919177b901f3f518a`, `note_2d3e10d3c2da2d6e97e5`.

Bộ bằng chứng 409 gồm `note_1f4287d0e3a8b378b54a`, `ch_0b8044b3d97653d9ea9b`.

Bộ bằng chứng 410 gồm `note_1f4287d0e3a8b378b54a`, `ch_1e43039bbefc00858ba3`.

Bộ bằng chứng 411 gồm `note_1f4287d0e3a8b378b54a`, `ch_cffa4ff191ab0a9ec4c0`.

Bộ bằng chứng 412 gồm `note_1f4287d0e3a8b378b54a`, `ch_36b4e1170741e2ab956b`.

Bộ bằng chứng 413 gồm `note_1f4287d0e3a8b378b54a`, `ch_085a7ba6f0556a89e7ba`.

Bộ bằng chứng 414 gồm `note_1f4287d0e3a8b378b54a`, `ch_75734031371c2c84157b`.

Bộ bằng chứng 415 gồm `note_1f4287d0e3a8b378b54a`, `ch_26a46efbb624645d9409`.

Bộ bằng chứng 416 gồm `note_1f4287d0e3a8b378b54a`, `ch_94ae4536734226ecf13d`.

Bộ bằng chứng 417 gồm `note_1f4287d0e3a8b378b54a`, `ch_19c493c3356c102eb989`.

Bộ bằng chứng 418 gồm `note_1f4287d0e3a8b378b54a`, `ch_f4cffbb54260b4c32cda`.

Bộ bằng chứng 419 gồm `note_1f4287d0e3a8b378b54a`, `note_ea28ba73967fda69db6a`.

Bộ bằng chứng 420 gồm `note_1f4287d0e3a8b378b54a`, `note_f7c0a4bcc7e0f28c40b7`.

Bộ bằng chứng 421 gồm `note_1f4287d0e3a8b378b54a`, `note_54e3180bdb6f3bf8dd9d`.

Bộ bằng chứng 422 gồm `note_1f4287d0e3a8b378b54a`, `note_42266915b0398d779eb1`.

Bộ bằng chứng 423 gồm `note_1f4287d0e3a8b378b54a`, `note_33a9643349518d53b5f4`.

Bộ bằng chứng 424 gồm `note_1f4287d0e3a8b378b54a`, `note_d623fe41c002aaad847b`.

Bộ bằng chứng 425 gồm `note_1f4287d0e3a8b378b54a`, `note_2d3e10d3c2da2d6e97e5`.

Bộ bằng chứng 426 gồm `note_34126b4fd39c8da53b01`, `ch_0b8044b3d97653d9ea9b`.

Bộ bằng chứng 427 gồm `note_34126b4fd39c8da53b01`, `ch_1e43039bbefc00858ba3`.

Bộ bằng chứng 428 gồm `note_34126b4fd39c8da53b01`, `ch_cffa4ff191ab0a9ec4c0`.

Bộ bằng chứng 429 gồm `note_34126b4fd39c8da53b01`, `ch_36b4e1170741e2ab956b`.

Bộ bằng chứng 430 gồm `note_34126b4fd39c8da53b01`, `ch_085a7ba6f0556a89e7ba`.

Bộ bằng chứng 431 gồm `note_34126b4fd39c8da53b01`, `ch_75734031371c2c84157b`.

Bộ bằng chứng 432 gồm `note_34126b4fd39c8da53b01`, `ch_26a46efbb624645d9409`.

Bộ bằng chứng 433 gồm `note_34126b4fd39c8da53b01`, `ch_94ae4536734226ecf13d`.

Bộ bằng chứng 434 gồm `note_34126b4fd39c8da53b01`, `ch_19c493c3356c102eb989`.

Bộ bằng chứng 435 gồm `note_34126b4fd39c8da53b01`, `ch_f4cffbb54260b4c32cda`.

Bộ bằng chứng 436 gồm `note_34126b4fd39c8da53b01`, `note_ea28ba73967fda69db6a`.

Bộ bằng chứng 437 gồm `note_34126b4fd39c8da53b01`, `note_f7c0a4bcc7e0f28c40b7`.

Bộ bằng chứng 438 gồm `note_34126b4fd39c8da53b01`, `note_54e3180bdb6f3bf8dd9d`.

Bộ bằng chứng 439 gồm `note_34126b4fd39c8da53b01`, `note_42266915b0398d779eb1`.

Bộ bằng chứng 440 gồm `note_34126b4fd39c8da53b01`, `note_33a9643349518d53b5f4`.

Bộ bằng chứng 441 gồm `note_34126b4fd39c8da53b01`, `note_d623fe41c002aaad847b`.

Bộ bằng chứng 442 gồm `note_34126b4fd39c8da53b01`, `note_2d3e10d3c2da2d6e97e5`.

Bộ bằng chứng 443 gồm `note_7bd003a1a1ca5500c56c`, `ch_0b8044b3d97653d9ea9b`.

Bộ bằng chứng 444 gồm `note_7bd003a1a1ca5500c56c`, `ch_1e43039bbefc00858ba3`.

Bộ bằng chứng 445 gồm `note_7bd003a1a1ca5500c56c`, `ch_cffa4ff191ab0a9ec4c0`.

Bộ bằng chứng 446 gồm `note_7bd003a1a1ca5500c56c`, `ch_36b4e1170741e2ab956b`.

Bộ bằng chứng 447 gồm `note_7bd003a1a1ca5500c56c`, `ch_085a7ba6f0556a89e7ba`.

Bộ bằng chứng 448 gồm `note_7bd003a1a1ca5500c56c`, `ch_75734031371c2c84157b`.

Bộ bằng chứng 449 gồm `note_7bd003a1a1ca5500c56c`, `ch_26a46efbb624645d9409`.

Bộ bằng chứng 450 gồm `note_7bd003a1a1ca5500c56c`, `ch_94ae4536734226ecf13d`.

Bộ bằng chứng 451 gồm `note_7bd003a1a1ca5500c56c`, `ch_19c493c3356c102eb989`.

Bộ bằng chứng 452 gồm `note_7bd003a1a1ca5500c56c`, `ch_f4cffbb54260b4c32cda`.

Bộ bằng chứng 453 gồm `note_7bd003a1a1ca5500c56c`, `note_ea28ba73967fda69db6a`.

Bộ bằng chứng 454 gồm `note_7bd003a1a1ca5500c56c`, `note_f7c0a4bcc7e0f28c40b7`.

Bộ bằng chứng 455 gồm `note_7bd003a1a1ca5500c56c`, `note_54e3180bdb6f3bf8dd9d`.

Bộ bằng chứng 456 gồm `note_7bd003a1a1ca5500c56c`, `note_42266915b0398d779eb1`.

Bộ bằng chứng 457 gồm `note_7bd003a1a1ca5500c56c`, `note_33a9643349518d53b5f4`.

Bộ bằng chứng 458 gồm `note_7bd003a1a1ca5500c56c`, `note_d623fe41c002aaad847b`.

Bộ bằng chứng 459 gồm `note_7bd003a1a1ca5500c56c`, `note_2d3e10d3c2da2d6e97e5`.

### ch_dc0762b9fc5372759ad4 · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/http.client.html#http.client.HTTPSConnection>)

    class http.client.HTTPSConnection(host, port=None, key_file=None, cert_file=None, [timeout, ]source_address=None, *, context=None, check_hostname=None, blocksize=8192)
    class http.client.HTTPSConnection(host, port=None, key_file=None, cert_file=None, 

### ch_0b8044b3d97653d9ea9b · Python 3.12

[Tài liệu Python](<https://docs.python.org/3.12/library/http.client.html#http.client.HTTPSConnection>)

    class http.client.HTTPSConnection(host, port=None, *, [timeout, ]source_address=None, context=None, blocksize=8192)
    class http.client.HTTPSConnection(host, port=None, *, [timeout, ]source_address=None, context=None, blocksize=8192)



### ch_1e43039bbefc00858ba3 · Python 3.12

[Tài liệu Python](<https://docs.python.org/3.12/library/http.client.html#http.client.HTTPSConnection>)

    class http.client.HTTPSConnection(host, port=None, *, [timeout, ]source_address=None, context=None, blocksize=8192)
    A subclass of HTTPConnection that uses SSL for communication with
    secure servers.  Default port is 443 .  If context is specified, it
    must be a ssl.SSLContext instance describing the various SSL
    options.



### ch_cffa4ff191ab0a9ec4c0 · Python 3.12

[Tài liệu Python](<https://docs.python.org/3.12/library/http.client.html#http.client.HTTPSConnection>)

    class http.client.HTTPSConnection(host, port=None, *, [timeout, ]source_address=None, context=None, blocksize=8192)
    Please read Security considerations for more information on best practices.

    Changed in version 3.2: source_address , context and check_hostname were added.



### ch_36b4e1170741e2ab956b · Python 3.12

[Tài liệu Python](<https://docs.python.org/3.12/library/http.client.html#http.client.HTTPSConnection>)

    class http.client.HTTPSConnection(host, port=None, *, [timeout, ]source_address=None, context=None, blocksize=8192)
    Changed in version 3.2: This class now supports HTTPS virtual hosts if possible (that is,
    if ssl.HAS_SNI is true).



### ch_085a7ba6f0556a89e7ba · Python 3.12

[Tài liệu Python](<https://docs.python.org/3.12/library/http.client.html#http.client.HTTPSConnection>)

    class http.client.HTTPSConnection(host, port=None, *, [timeout, ]source_address=None, context=None, blocksize=8192)
    Changed in version 3.4: The strict parameter was removed. HTTP 0.9-style “Simple Responses” are
    no longer supported.



### ch_75734031371c2c84157b · Python 3.12

[Tài liệu Python](<https://docs.python.org/3.12/library/http.client.html#http.client.HTTPSConnection>)

    class http.client.HTTPSConnection(host, port=None, *, [timeout, ]source_address=None, context=None, blocksize=8192)
    Changed in version 3.4.3: This class now performs all the necessary certificate and hostname checks
    by default. 

### ch_26a46efbb624645d9409 · Python 3.12

[Tài liệu Python](<https://docs.python.org/3.12/library/http.client.html#http.client.HTTPSConnection>)

    class http.client.HTTPSConnection(host, port=None, *, [timeout, ]source_address=None, context=None, blocksize=8192)
    To revert to the previous, unverified, behavior ssl._create_unverified_context() can be passed to the context parameter.



### ch_94ae4536734226ecf13d · Python 3.12

[Tài liệu Python](<https://docs.python.org/3.12/library/http.client.html#http.client.HTTPSConnection>)

    class http.client.HTTPSConnection(host, port=None, *, [timeout, ]source_address=None, context=None, blocksize=8192)
    Changed in version 3.8: This class now enables TLS 1.3 ssl.SSLContext.post_handshake_auth for the default context or
    when cert_file is passed with a custom context .



### ch_19c493c3356c102eb989 · Python 3.12

[Tài liệu Python](<https://docs.python.org/3.12/library/http.client.html#http.client.HTTPSConnection>)

    class http.client.HTTPSConnection(host, port=None, *, [timeout, ]source_address=None, context=None, blocksize=8192)
    Changed in version 3.10: This class now sends an ALPN extension with protocol indicator http/1.1 when no context is given. Custom context should set
    ALPN protocols with set_alpn_protocols() .



### ch_f4cffbb54260b4c32cda · Python 3.12

[Tài liệu Python](<https://docs.python.org/3.12/library/http.client.html#http.client.HTTPSConnection>)

    class http.client.HTTPSConnection(host, port=None, *, [timeout, ]source_address=None, context=None, blocksize=8192)
    Changed in version 3.12: The deprecated key_file , cert_file and check_hostname parameters
    have been removed.

### note_ea28ba73967fda69db6a · Python 3.12

[Tài liệu Python](<https://docs.python.org/3.12/library/http.client.html#http.client.HTTPSConnection>)

    class http.client.HTTPSConnection(host, port=None, *, [timeout, ]source_address=None, context=None, blocksize=8192)
    Changed in version 3.2: source_address , context and check_hostname were added.

### note_f7c0a4bcc7e0f28c40b7 · Python 3.12

[Tài liệu Python](<https://docs.python.org/3.12/library/http.client.html#http.client.HTTPSConnection>)

    class http.client.HTTPSConnection(host, port=None, *, [timeout, ]source_address=None, context=None, blocksize=8192)
    Changed in version 3.2: This class now supports HTTPS virtual hosts if possible (that is,
    if ssl.HAS_SNI is true).

### note_54e3180bdb6f3bf8dd9d · Python 3.12

[Tài liệu Python](<https://docs.python.org/3.12/library/http.client.html#http.client.HTTPSConnection>)

    class http.client.HTTPSConnection(host, port=None, *, [timeout, ]source_address=None, context=None, blocksize=8192)
    Changed in version 3.4: The strict parameter was removed. HTTP 0.9-style “Simple Responses” are
    no longer supported.

### note_42266915b0398d779eb1 · Python 3.12

[Tài liệu Python](<https://docs.python.org/3.12/library/http.client.html#http.client.HTTPSConnection>)

    class http.client.HTTPSConnection(host, port=None, *, [timeout, ]source_address=None, context=None, blocksize=8192)
    Changed in version 3.4.3: This class now performs all the necessary certificate and hostname checks
    by default. To revert to the previous, unverified, behavior ssl._create_unverified_context() can be passed to the context parameter.

### note_33a9643349518d53b5f4 · Python 3.12

[Tài liệu Python](<https://docs.python.org/3.12/library/http.client.html#http.client.HTTPSConnection>)

    class http.client.HTTPSConnection(host, port=None, *, [timeout, ]source_address=None, context=None, blocksize=8192)
    Changed in version 3.8: This class now enables TLS 1.3 ssl.SSLContext.post_handshake_auth for the default context or
    when cert_file is passed with a custom context .

### note_d623fe41c002aaad847b · Python 3.12

[Tài liệu Python](<https://docs.python.org/3.12/library/http.client.html#http.client.HTTPSConnection>)

    class http.client.HTTPSConnection(host, port=None, *, [timeout, ]source_address=None, context=None, blocksize=8192)
    Changed in version 3.10: This class now sends an ALPN extension with protocol indicator http/1.1 when no context is given. Custom context should set
    ALPN protocols with set_alpn_protocols() .

### note_2d3e10d3c2da2d6e97e5 · Python 3.12

[Tài liệu Python](<https://docs.python.org/3.12/library/http.client.html#http.client.HTTPSConnection>)

    class http.client.HTTPSConnection(host, port=None, *, [timeout, ]source_address=None, context=None, blocksize=8192)
    Changed in version 3.12: The deprecated key_file , cert_file and check_hostname parameters
    have been removed.

### ch_9a68b4ccdd5bfa616426 · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/http.client.html#http.client.HTTPSConnection>)

    class http.client.HTTPSConnection(host, port=None, key_file=None, cert_file=None, [timeout, ]source_address=None, *, context=None, check_hostname=None, blocksize=8192)
    [timeout, ]source_address=None, *, context=None, check_hostname=None, blocksize=8192)



### ch_ecad359835702cc34f0b · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/http.client.html#http.client.HTTPSConnection>)

    class http.client.HTTPSConnection(host, port=None, key_file=None, cert_file=None, [timeout, ]source_address=None, *, context=None, check_hostname=None, blocksize=8192)
    A subclass of HTTPConnection that uses SSL for communication with


### ch_74272902e0f1f16b204d · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/http.client.html#http.client.HTTPSConnection>)

    class http.client.HTTPSConnection(host, port=None, key_file=None, cert_file=None, [timeout, ]source_address=None, *, context=None, check_hostname=None, blocksize=8192)
    secure servers.  Default port is 443 .  If context is specified, it


### ch_6979293425fda247471a · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/http.client.html#http.client.HTTPSConnection>)

    class http.client.HTTPSConnection(host, port=None, key_file=None, cert_file=None, [timeout, ]source_address=None, *, context=None, check_hostname=None, blocksize=8192)
    must be a ssl.SSLContext instance describing the various SSL
    options.

    Please read Security considerations for more information on best practices.



### ch_65589dc7e651d6255b68 · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/http.client.html#http.client.HTTPSConnection>)

    class http.client.HTTPSConnection(host, port=None, key_file=None, cert_file=None, [timeout, ]source_address=None, *, context=None, check_hostname=None, blocksize=8192)
    Changed in version 3.2: source_address , context and check_hostname were added.



### ch_6b4f2df2f60987dc5219 · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/http.client.html#http.client.HTTPSConnection>)

    class http.client.HTTPSConnection(host, port=None, key_file=None, cert_file=None, [timeout, ]source_address=None, *, context=None, check_hostname=None, blocksize=8192)
    Changed in version 3.2: This class now supports HTTPS virtual hosts if possible (that is,
    if ssl.HAS_SNI is true).



### ch_015369e8053a56ef7228 · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/http.client.html#http.client.HTTPSConnection>)

    class http.client.HTTPSConnection(host, port=None, key_file=None, cert_file=None, [timeout, ]source_address=None, *, context=None, check_hostname=None, blocksize=8192)
    Changed in version 3.4: The strict parameter was removed. HTTP 0.9-style “Simple Responses” are
    no longer supported.



### ch_24b8e8e2bcec1dffac83 · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/http.client.html#http.client.HTTPSConnection>)

    class http.client.HTTPSConnection(host, port=None, key_file=None, cert_file=None, [timeout, ]source_address=None, *, context=None, check_hostname=None, blocksize=8192)
    Changed in version 3.4.3: This class now performs all the necessary certificate and hostname checks


### ch_d6decf33049a41719fb4 · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/http.client.html#http.client.HTTPSConnection>)

    class http.client.HTTPSConnection(host, port=None, key_file=None, cert_file=None, [timeout, ]source_address=None, *, context=None, check_hostname=None, blocksize=8192)
    by default. To revert to the previous, unverified, behavior ssl._create_unverified_context() can be passed 

### ch_ed4c937aa54847515007 · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/http.client.html#http.client.HTTPSConnection>)

    class http.client.HTTPSConnection(host, port=None, key_file=None, cert_file=None, [timeout, ]source_address=None, *, context=None, check_hostname=None, blocksize=8192)
    to the context parameter.

    Changed in version 3.8: This class now enables TLS 1.3 

### ch_611f6f70b9bfa0fa26ce · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/http.client.html#http.client.HTTPSConnection>)

    class http.client.HTTPSConnection(host, port=None, key_file=None, cert_file=None, [timeout, ]source_address=None, *, context=None, check_hostname=None, blocksize=8192)
    ssl.SSLContext.post_handshake_auth for the default context or
    when cert_file is passed with a custom context .



### ch_88d0048af887aa5268f6 · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/http.client.html#http.client.HTTPSConnection>)

    class http.client.HTTPSConnection(host, port=None, key_file=None, cert_file=None, [timeout, ]source_address=None, *, context=None, check_hostname=None, blocksize=8192)
    Changed in version 3.10: This class now sends an ALPN extension with protocol indicator http/1.1 when no context is given. Custom context should set


### ch_65afe115c7203aa851b6 · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/http.client.html#http.client.HTTPSConnection>)

    class http.client.HTTPSConnection(host, port=None, key_file=None, cert_file=None, [timeout, ]source_address=None, *, context=None, check_hostname=None, blocksize=8192)
    ALPN protocols with set_alpn_protocols() .

    Deprecated since version 3.6: key_file and 

### ch_0632644f7ffe72a1e1b8 · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/http.client.html#http.client.HTTPSConnection>)

    class http.client.HTTPSConnection(host, port=None, key_file=None, cert_file=None, [timeout, ]source_address=None, *, context=None, check_hostname=None, blocksize=8192)
    cert_file are deprecated in favor of context .
    Please use ssl.SSLContext.load_cert_chain() instead, 

### ch_b7767a47491da2b422af · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/http.client.html#http.client.HTTPSConnection>)

    class http.client.HTTPSConnection(host, port=None, key_file=None, cert_file=None, [timeout, ]source_address=None, *, context=None, check_hostname=None, blocksize=8192)
    or let ssl.create_default_context() select the system’s trusted CA
    certificates for you.



### ch_23b8dbec08c17da79d2a · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/http.client.html#http.client.HTTPSConnection>)

    class http.client.HTTPSConnection(host, port=None, key_file=None, cert_file=None, [timeout, ]source_address=None, *, context=None, check_hostname=None, blocksize=8192)
    The check_hostname parameter is also deprecated; the ssl.SSLContext.check_hostname attribute of context should


### ch_d41522c5ce2fba95159c · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/http.client.html#http.client.HTTPSConnection>)

    class http.client.HTTPSConnection(host, port=None, key_file=None, cert_file=None, [timeout, ]source_address=None, *, context=None, check_hostname=None, blocksize=8192)
    be used instead.

### note_3417736f2f9e50ab8e46 · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/http.client.html#http.client.HTTPSConnection>)

    class http.client.HTTPSConnection(host, port=None, key_file=None, cert_file=None, [timeout, ]source_address=None, *, context=None, check_hostname=None, blocksize=8192)
    Changed in version 3.2: source_address , context and check_hostname were added.

### note_d68430acd31cc3d820d8 · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/http.client.html#http.client.HTTPSConnection>)

    class http.client.HTTPSConnection(host, port=None, key_file=None, cert_file=None, [timeout, ]source_address=None, *, context=None, check_hostname=None, blocksize=8192)
    Changed in version 3.2: This class now supports HTTPS virtual hosts if possible (that is,
    if ssl.HAS_SNI is true).

### note_845dd7c6cb339745d828 · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/http.client.html#http.client.HTTPSConnection>)

    class http.client.HTTPSConnection(host, port=None, key_file=None, cert_file=None, [timeout, ]source_address=None, *, context=None, check_hostname=None, blocksize=8192)
    Changed in version 3.4: The strict parameter was removed. HTTP 0.9-style “Simple Responses” are
    no longer supported.

### note_260a3f2ab44e13315364 · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/http.client.html#http.client.HTTPSConnection>)

    class http.client.HTTPSConnection(host, port=None, key_file=None, cert_file=None, [timeout, ]source_address=None, *, context=None, check_hostname=None, blocksize=8192)
    Changed in version 3.4.3: This class now performs all the necessary certificate and hostname checks
    by default. To revert to the previous, unverified, behavior ssl._create_unverified_context() can be passed to the context parameter.

### note_31886a2024d984717a22 · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/http.client.html#http.client.HTTPSConnection>)

    class http.client.HTTPSConnection(host, port=None, key_file=None, cert_file=None, [timeout, ]source_address=None, *, context=None, check_hostname=None, blocksize=8192)
    Changed in version 3.8: This class now enables TLS 1.3 ssl.SSLContext.post_handshake_auth for the default context or
    when cert_file is passed with a custom context .

### note_e20919177b901f3f518a · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/http.client.html#http.client.HTTPSConnection>)

    class http.client.HTTPSConnection(host, port=None, key_file=None, cert_file=None, [timeout, ]source_address=None, *, context=None, check_hostname=None, blocksize=8192)
    Changed in version 3.10: This class now sends an ALPN extension with protocol indicator http/1.1 when no context is given. Custom context should set
    ALPN protocols with set_alpn_protocols() .

### note_1f4287d0e3a8b378b54a · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/http.client.html#http.client.HTTPSConnection>)

    class http.client.HTTPSConnection(host, port=None, key_file=None, cert_file=None, [timeout, ]source_address=None, *, context=None, check_hostname=None, blocksize=8192)
    Deprecated since version 3.6: key_file and cert_file are deprecated in favor of context .


### note_34126b4fd39c8da53b01 · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/http.client.html#http.client.HTTPSConnection>)

    class http.client.HTTPSConnection(host, port=None, key_file=None, cert_file=None, [timeout, ]source_address=None, *, context=None, check_hostname=None, blocksize=8192)
    Please use ssl.SSLContext.load_cert_chain() instead, or let ssl.create_default_context() 

### note_7bd003a1a1ca5500c56c · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/http.client.html#http.client.HTTPSConnection>)

    class http.client.HTTPSConnection(host, port=None, key_file=None, cert_file=None, [timeout, ]source_address=None, *, context=None, check_hostname=None, blocksize=8192)
    select the system’s trusted CA
    certificates for you.

## 36. p1_36

Python 3.11 và 3.12 — Trong chữ ký imaplib.IMAP4_SSL, ssl_context có đứng sau dấu * không và mặc định là gì?

Phiên bản yêu cầu **3.11, 3.12**. Hành động mong đợi `answer`.

- 3.11 — ssl_context=None và không có dấu * trước nó. — `ch_aeb3dc381236c46980fa` · `ch_7304e5a97350eade4922` · `ch_6a892edd0c2798131a4e` · `ch_008e488f4664aa83c499` · `ch_ea84569d8724ab36ce4e` · `ch_f3130c6379c9668932ea` · `ch_a956462d860091a821f8` · `ch_96760e133a2e6499b53e` · `ch_b85367449f6e450e396b` · `ch_9ffd6164e9cdd477ce57` · `ch_ff228da91fcbe567334c` · `ch_5968b7825ada8a122362` · `ch_ae8a0a1b33f140bfc571` · `note_60119a50d5c7fca13dbf` · `note_7dbb373b6286626f56d2` · `note_e980ebae903a08c0d37d` · `note_05a5e073819d48a0f61e` · `note_574c9e06fb3888d84754` · `note_92a8a53234d99103f508`
- 3.12 — ssl_context=None đứng sau dấu *. — `ch_49cd77276b97f1e9e871` · `ch_6eb5f1530a037907e333` · `ch_e087a204e7855c4143fe` · `ch_ef6c101649f549f5ff71` · `ch_a4267a7b0ebeac4a797f` · `ch_efe48288ae4d8c38257b` · `ch_737787997d5880356989` · `note_27a164da152d28402b29` · `note_cdc385067c696cfcb5fe` · `note_5888d44d25336a8f301c` · `note_295079ef078d215ba305`

Bộ bằng chứng 1 gồm `ch_aeb3dc381236c46980fa`, `ch_49cd77276b97f1e9e871`.

Bộ bằng chứng 2 gồm `ch_aeb3dc381236c46980fa`, `ch_6eb5f1530a037907e333`.

Bộ bằng chứng 3 gồm `ch_aeb3dc381236c46980fa`, `ch_e087a204e7855c4143fe`.

Bộ bằng chứng 4 gồm `ch_aeb3dc381236c46980fa`, `ch_ef6c101649f549f5ff71`.

Bộ bằng chứng 5 gồm `ch_aeb3dc381236c46980fa`, `ch_a4267a7b0ebeac4a797f`.

Bộ bằng chứng 6 gồm `ch_aeb3dc381236c46980fa`, `ch_efe48288ae4d8c38257b`.

Bộ bằng chứng 7 gồm `ch_aeb3dc381236c46980fa`, `ch_737787997d5880356989`.

Bộ bằng chứng 8 gồm `ch_aeb3dc381236c46980fa`, `note_27a164da152d28402b29`.

Bộ bằng chứng 9 gồm `ch_aeb3dc381236c46980fa`, `note_cdc385067c696cfcb5fe`.

Bộ bằng chứng 10 gồm `ch_aeb3dc381236c46980fa`, `note_5888d44d25336a8f301c`.

Bộ bằng chứng 11 gồm `ch_aeb3dc381236c46980fa`, `note_295079ef078d215ba305`.

Bộ bằng chứng 12 gồm `ch_7304e5a97350eade4922`, `ch_49cd77276b97f1e9e871`.

Bộ bằng chứng 13 gồm `ch_7304e5a97350eade4922`, `ch_6eb5f1530a037907e333`.

Bộ bằng chứng 14 gồm `ch_7304e5a97350eade4922`, `ch_e087a204e7855c4143fe`.

Bộ bằng chứng 15 gồm `ch_7304e5a97350eade4922`, `ch_ef6c101649f549f5ff71`.

Bộ bằng chứng 16 gồm `ch_7304e5a97350eade4922`, `ch_a4267a7b0ebeac4a797f`.

Bộ bằng chứng 17 gồm `ch_7304e5a97350eade4922`, `ch_efe48288ae4d8c38257b`.

Bộ bằng chứng 18 gồm `ch_7304e5a97350eade4922`, `ch_737787997d5880356989`.

Bộ bằng chứng 19 gồm `ch_7304e5a97350eade4922`, `note_27a164da152d28402b29`.

Bộ bằng chứng 20 gồm `ch_7304e5a97350eade4922`, `note_cdc385067c696cfcb5fe`.

Bộ bằng chứng 21 gồm `ch_7304e5a97350eade4922`, `note_5888d44d25336a8f301c`.

Bộ bằng chứng 22 gồm `ch_7304e5a97350eade4922`, `note_295079ef078d215ba305`.

Bộ bằng chứng 23 gồm `ch_6a892edd0c2798131a4e`, `ch_49cd77276b97f1e9e871`.

Bộ bằng chứng 24 gồm `ch_6a892edd0c2798131a4e`, `ch_6eb5f1530a037907e333`.

Bộ bằng chứng 25 gồm `ch_6a892edd0c2798131a4e`, `ch_e087a204e7855c4143fe`.

Bộ bằng chứng 26 gồm `ch_6a892edd0c2798131a4e`, `ch_ef6c101649f549f5ff71`.

Bộ bằng chứng 27 gồm `ch_6a892edd0c2798131a4e`, `ch_a4267a7b0ebeac4a797f`.

Bộ bằng chứng 28 gồm `ch_6a892edd0c2798131a4e`, `ch_efe48288ae4d8c38257b`.

Bộ bằng chứng 29 gồm `ch_6a892edd0c2798131a4e`, `ch_737787997d5880356989`.

Bộ bằng chứng 30 gồm `ch_6a892edd0c2798131a4e`, `note_27a164da152d28402b29`.

Bộ bằng chứng 31 gồm `ch_6a892edd0c2798131a4e`, `note_cdc385067c696cfcb5fe`.

Bộ bằng chứng 32 gồm `ch_6a892edd0c2798131a4e`, `note_5888d44d25336a8f301c`.

Bộ bằng chứng 33 gồm `ch_6a892edd0c2798131a4e`, `note_295079ef078d215ba305`.

Bộ bằng chứng 34 gồm `ch_008e488f4664aa83c499`, `ch_49cd77276b97f1e9e871`.

Bộ bằng chứng 35 gồm `ch_008e488f4664aa83c499`, `ch_6eb5f1530a037907e333`.

Bộ bằng chứng 36 gồm `ch_008e488f4664aa83c499`, `ch_e087a204e7855c4143fe`.

Bộ bằng chứng 37 gồm `ch_008e488f4664aa83c499`, `ch_ef6c101649f549f5ff71`.

Bộ bằng chứng 38 gồm `ch_008e488f4664aa83c499`, `ch_a4267a7b0ebeac4a797f`.

Bộ bằng chứng 39 gồm `ch_008e488f4664aa83c499`, `ch_efe48288ae4d8c38257b`.

Bộ bằng chứng 40 gồm `ch_008e488f4664aa83c499`, `ch_737787997d5880356989`.

Bộ bằng chứng 41 gồm `ch_008e488f4664aa83c499`, `note_27a164da152d28402b29`.

Bộ bằng chứng 42 gồm `ch_008e488f4664aa83c499`, `note_cdc385067c696cfcb5fe`.

Bộ bằng chứng 43 gồm `ch_008e488f4664aa83c499`, `note_5888d44d25336a8f301c`.

Bộ bằng chứng 44 gồm `ch_008e488f4664aa83c499`, `note_295079ef078d215ba305`.

Bộ bằng chứng 45 gồm `ch_ea84569d8724ab36ce4e`, `ch_49cd77276b97f1e9e871`.

Bộ bằng chứng 46 gồm `ch_ea84569d8724ab36ce4e`, `ch_6eb5f1530a037907e333`.

Bộ bằng chứng 47 gồm `ch_ea84569d8724ab36ce4e`, `ch_e087a204e7855c4143fe`.

Bộ bằng chứng 48 gồm `ch_ea84569d8724ab36ce4e`, `ch_ef6c101649f549f5ff71`.

Bộ bằng chứng 49 gồm `ch_ea84569d8724ab36ce4e`, `ch_a4267a7b0ebeac4a797f`.

Bộ bằng chứng 50 gồm `ch_ea84569d8724ab36ce4e`, `ch_efe48288ae4d8c38257b`.

Bộ bằng chứng 51 gồm `ch_ea84569d8724ab36ce4e`, `ch_737787997d5880356989`.

Bộ bằng chứng 52 gồm `ch_ea84569d8724ab36ce4e`, `note_27a164da152d28402b29`.

Bộ bằng chứng 53 gồm `ch_ea84569d8724ab36ce4e`, `note_cdc385067c696cfcb5fe`.

Bộ bằng chứng 54 gồm `ch_ea84569d8724ab36ce4e`, `note_5888d44d25336a8f301c`.

Bộ bằng chứng 55 gồm `ch_ea84569d8724ab36ce4e`, `note_295079ef078d215ba305`.

Bộ bằng chứng 56 gồm `ch_f3130c6379c9668932ea`, `ch_49cd77276b97f1e9e871`.

Bộ bằng chứng 57 gồm `ch_f3130c6379c9668932ea`, `ch_6eb5f1530a037907e333`.

Bộ bằng chứng 58 gồm `ch_f3130c6379c9668932ea`, `ch_e087a204e7855c4143fe`.

Bộ bằng chứng 59 gồm `ch_f3130c6379c9668932ea`, `ch_ef6c101649f549f5ff71`.

Bộ bằng chứng 60 gồm `ch_f3130c6379c9668932ea`, `ch_a4267a7b0ebeac4a797f`.

Bộ bằng chứng 61 gồm `ch_f3130c6379c9668932ea`, `ch_efe48288ae4d8c38257b`.

Bộ bằng chứng 62 gồm `ch_f3130c6379c9668932ea`, `ch_737787997d5880356989`.

Bộ bằng chứng 63 gồm `ch_f3130c6379c9668932ea`, `note_27a164da152d28402b29`.

Bộ bằng chứng 64 gồm `ch_f3130c6379c9668932ea`, `note_cdc385067c696cfcb5fe`.

Bộ bằng chứng 65 gồm `ch_f3130c6379c9668932ea`, `note_5888d44d25336a8f301c`.

Bộ bằng chứng 66 gồm `ch_f3130c6379c9668932ea`, `note_295079ef078d215ba305`.

Bộ bằng chứng 67 gồm `ch_a956462d860091a821f8`, `ch_49cd77276b97f1e9e871`.

Bộ bằng chứng 68 gồm `ch_a956462d860091a821f8`, `ch_6eb5f1530a037907e333`.

Bộ bằng chứng 69 gồm `ch_a956462d860091a821f8`, `ch_e087a204e7855c4143fe`.

Bộ bằng chứng 70 gồm `ch_a956462d860091a821f8`, `ch_ef6c101649f549f5ff71`.

Bộ bằng chứng 71 gồm `ch_a956462d860091a821f8`, `ch_a4267a7b0ebeac4a797f`.

Bộ bằng chứng 72 gồm `ch_a956462d860091a821f8`, `ch_efe48288ae4d8c38257b`.

Bộ bằng chứng 73 gồm `ch_a956462d860091a821f8`, `ch_737787997d5880356989`.

Bộ bằng chứng 74 gồm `ch_a956462d860091a821f8`, `note_27a164da152d28402b29`.

Bộ bằng chứng 75 gồm `ch_a956462d860091a821f8`, `note_cdc385067c696cfcb5fe`.

Bộ bằng chứng 76 gồm `ch_a956462d860091a821f8`, `note_5888d44d25336a8f301c`.

Bộ bằng chứng 77 gồm `ch_a956462d860091a821f8`, `note_295079ef078d215ba305`.

Bộ bằng chứng 78 gồm `ch_96760e133a2e6499b53e`, `ch_49cd77276b97f1e9e871`.

Bộ bằng chứng 79 gồm `ch_96760e133a2e6499b53e`, `ch_6eb5f1530a037907e333`.

Bộ bằng chứng 80 gồm `ch_96760e133a2e6499b53e`, `ch_e087a204e7855c4143fe`.

Bộ bằng chứng 81 gồm `ch_96760e133a2e6499b53e`, `ch_ef6c101649f549f5ff71`.

Bộ bằng chứng 82 gồm `ch_96760e133a2e6499b53e`, `ch_a4267a7b0ebeac4a797f`.

Bộ bằng chứng 83 gồm `ch_96760e133a2e6499b53e`, `ch_efe48288ae4d8c38257b`.

Bộ bằng chứng 84 gồm `ch_96760e133a2e6499b53e`, `ch_737787997d5880356989`.

Bộ bằng chứng 85 gồm `ch_96760e133a2e6499b53e`, `note_27a164da152d28402b29`.

Bộ bằng chứng 86 gồm `ch_96760e133a2e6499b53e`, `note_cdc385067c696cfcb5fe`.

Bộ bằng chứng 87 gồm `ch_96760e133a2e6499b53e`, `note_5888d44d25336a8f301c`.

Bộ bằng chứng 88 gồm `ch_96760e133a2e6499b53e`, `note_295079ef078d215ba305`.

Bộ bằng chứng 89 gồm `ch_b85367449f6e450e396b`, `ch_49cd77276b97f1e9e871`.

Bộ bằng chứng 90 gồm `ch_b85367449f6e450e396b`, `ch_6eb5f1530a037907e333`.

Bộ bằng chứng 91 gồm `ch_b85367449f6e450e396b`, `ch_e087a204e7855c4143fe`.

Bộ bằng chứng 92 gồm `ch_b85367449f6e450e396b`, `ch_ef6c101649f549f5ff71`.

Bộ bằng chứng 93 gồm `ch_b85367449f6e450e396b`, `ch_a4267a7b0ebeac4a797f`.

Bộ bằng chứng 94 gồm `ch_b85367449f6e450e396b`, `ch_efe48288ae4d8c38257b`.

Bộ bằng chứng 95 gồm `ch_b85367449f6e450e396b`, `ch_737787997d5880356989`.

Bộ bằng chứng 96 gồm `ch_b85367449f6e450e396b`, `note_27a164da152d28402b29`.

Bộ bằng chứng 97 gồm `ch_b85367449f6e450e396b`, `note_cdc385067c696cfcb5fe`.

Bộ bằng chứng 98 gồm `ch_b85367449f6e450e396b`, `note_5888d44d25336a8f301c`.

Bộ bằng chứng 99 gồm `ch_b85367449f6e450e396b`, `note_295079ef078d215ba305`.

Bộ bằng chứng 100 gồm `ch_9ffd6164e9cdd477ce57`, `ch_49cd77276b97f1e9e871`.

Bộ bằng chứng 101 gồm `ch_9ffd6164e9cdd477ce57`, `ch_6eb5f1530a037907e333`.

Bộ bằng chứng 102 gồm `ch_9ffd6164e9cdd477ce57`, `ch_e087a204e7855c4143fe`.

Bộ bằng chứng 103 gồm `ch_9ffd6164e9cdd477ce57`, `ch_ef6c101649f549f5ff71`.

Bộ bằng chứng 104 gồm `ch_9ffd6164e9cdd477ce57`, `ch_a4267a7b0ebeac4a797f`.

Bộ bằng chứng 105 gồm `ch_9ffd6164e9cdd477ce57`, `ch_efe48288ae4d8c38257b`.

Bộ bằng chứng 106 gồm `ch_9ffd6164e9cdd477ce57`, `ch_737787997d5880356989`.

Bộ bằng chứng 107 gồm `ch_9ffd6164e9cdd477ce57`, `note_27a164da152d28402b29`.

Bộ bằng chứng 108 gồm `ch_9ffd6164e9cdd477ce57`, `note_cdc385067c696cfcb5fe`.

Bộ bằng chứng 109 gồm `ch_9ffd6164e9cdd477ce57`, `note_5888d44d25336a8f301c`.

Bộ bằng chứng 110 gồm `ch_9ffd6164e9cdd477ce57`, `note_295079ef078d215ba305`.

Bộ bằng chứng 111 gồm `ch_ff228da91fcbe567334c`, `ch_49cd77276b97f1e9e871`.

Bộ bằng chứng 112 gồm `ch_ff228da91fcbe567334c`, `ch_6eb5f1530a037907e333`.

Bộ bằng chứng 113 gồm `ch_ff228da91fcbe567334c`, `ch_e087a204e7855c4143fe`.

Bộ bằng chứng 114 gồm `ch_ff228da91fcbe567334c`, `ch_ef6c101649f549f5ff71`.

Bộ bằng chứng 115 gồm `ch_ff228da91fcbe567334c`, `ch_a4267a7b0ebeac4a797f`.

Bộ bằng chứng 116 gồm `ch_ff228da91fcbe567334c`, `ch_efe48288ae4d8c38257b`.

Bộ bằng chứng 117 gồm `ch_ff228da91fcbe567334c`, `ch_737787997d5880356989`.

Bộ bằng chứng 118 gồm `ch_ff228da91fcbe567334c`, `note_27a164da152d28402b29`.

Bộ bằng chứng 119 gồm `ch_ff228da91fcbe567334c`, `note_cdc385067c696cfcb5fe`.

Bộ bằng chứng 120 gồm `ch_ff228da91fcbe567334c`, `note_5888d44d25336a8f301c`.

Bộ bằng chứng 121 gồm `ch_ff228da91fcbe567334c`, `note_295079ef078d215ba305`.

Bộ bằng chứng 122 gồm `ch_5968b7825ada8a122362`, `ch_49cd77276b97f1e9e871`.

Bộ bằng chứng 123 gồm `ch_5968b7825ada8a122362`, `ch_6eb5f1530a037907e333`.

Bộ bằng chứng 124 gồm `ch_5968b7825ada8a122362`, `ch_e087a204e7855c4143fe`.

Bộ bằng chứng 125 gồm `ch_5968b7825ada8a122362`, `ch_ef6c101649f549f5ff71`.

Bộ bằng chứng 126 gồm `ch_5968b7825ada8a122362`, `ch_a4267a7b0ebeac4a797f`.

Bộ bằng chứng 127 gồm `ch_5968b7825ada8a122362`, `ch_efe48288ae4d8c38257b`.

Bộ bằng chứng 128 gồm `ch_5968b7825ada8a122362`, `ch_737787997d5880356989`.

Bộ bằng chứng 129 gồm `ch_5968b7825ada8a122362`, `note_27a164da152d28402b29`.

Bộ bằng chứng 130 gồm `ch_5968b7825ada8a122362`, `note_cdc385067c696cfcb5fe`.

Bộ bằng chứng 131 gồm `ch_5968b7825ada8a122362`, `note_5888d44d25336a8f301c`.

Bộ bằng chứng 132 gồm `ch_5968b7825ada8a122362`, `note_295079ef078d215ba305`.

Bộ bằng chứng 133 gồm `ch_ae8a0a1b33f140bfc571`, `ch_49cd77276b97f1e9e871`.

Bộ bằng chứng 134 gồm `ch_ae8a0a1b33f140bfc571`, `ch_6eb5f1530a037907e333`.

Bộ bằng chứng 135 gồm `ch_ae8a0a1b33f140bfc571`, `ch_e087a204e7855c4143fe`.

Bộ bằng chứng 136 gồm `ch_ae8a0a1b33f140bfc571`, `ch_ef6c101649f549f5ff71`.

Bộ bằng chứng 137 gồm `ch_ae8a0a1b33f140bfc571`, `ch_a4267a7b0ebeac4a797f`.

Bộ bằng chứng 138 gồm `ch_ae8a0a1b33f140bfc571`, `ch_efe48288ae4d8c38257b`.

Bộ bằng chứng 139 gồm `ch_ae8a0a1b33f140bfc571`, `ch_737787997d5880356989`.

Bộ bằng chứng 140 gồm `ch_ae8a0a1b33f140bfc571`, `note_27a164da152d28402b29`.

Bộ bằng chứng 141 gồm `ch_ae8a0a1b33f140bfc571`, `note_cdc385067c696cfcb5fe`.

Bộ bằng chứng 142 gồm `ch_ae8a0a1b33f140bfc571`, `note_5888d44d25336a8f301c`.

Bộ bằng chứng 143 gồm `ch_ae8a0a1b33f140bfc571`, `note_295079ef078d215ba305`.

Bộ bằng chứng 144 gồm `note_60119a50d5c7fca13dbf`, `ch_49cd77276b97f1e9e871`.

Bộ bằng chứng 145 gồm `note_60119a50d5c7fca13dbf`, `ch_6eb5f1530a037907e333`.

Bộ bằng chứng 146 gồm `note_60119a50d5c7fca13dbf`, `ch_e087a204e7855c4143fe`.

Bộ bằng chứng 147 gồm `note_60119a50d5c7fca13dbf`, `ch_ef6c101649f549f5ff71`.

Bộ bằng chứng 148 gồm `note_60119a50d5c7fca13dbf`, `ch_a4267a7b0ebeac4a797f`.

Bộ bằng chứng 149 gồm `note_60119a50d5c7fca13dbf`, `ch_efe48288ae4d8c38257b`.

Bộ bằng chứng 150 gồm `note_60119a50d5c7fca13dbf`, `ch_737787997d5880356989`.

Bộ bằng chứng 151 gồm `note_60119a50d5c7fca13dbf`, `note_27a164da152d28402b29`.

Bộ bằng chứng 152 gồm `note_60119a50d5c7fca13dbf`, `note_cdc385067c696cfcb5fe`.

Bộ bằng chứng 153 gồm `note_60119a50d5c7fca13dbf`, `note_5888d44d25336a8f301c`.

Bộ bằng chứng 154 gồm `note_60119a50d5c7fca13dbf`, `note_295079ef078d215ba305`.

Bộ bằng chứng 155 gồm `note_7dbb373b6286626f56d2`, `ch_49cd77276b97f1e9e871`.

Bộ bằng chứng 156 gồm `note_7dbb373b6286626f56d2`, `ch_6eb5f1530a037907e333`.

Bộ bằng chứng 157 gồm `note_7dbb373b6286626f56d2`, `ch_e087a204e7855c4143fe`.

Bộ bằng chứng 158 gồm `note_7dbb373b6286626f56d2`, `ch_ef6c101649f549f5ff71`.

Bộ bằng chứng 159 gồm `note_7dbb373b6286626f56d2`, `ch_a4267a7b0ebeac4a797f`.

Bộ bằng chứng 160 gồm `note_7dbb373b6286626f56d2`, `ch_efe48288ae4d8c38257b`.

Bộ bằng chứng 161 gồm `note_7dbb373b6286626f56d2`, `ch_737787997d5880356989`.

Bộ bằng chứng 162 gồm `note_7dbb373b6286626f56d2`, `note_27a164da152d28402b29`.

Bộ bằng chứng 163 gồm `note_7dbb373b6286626f56d2`, `note_cdc385067c696cfcb5fe`.

Bộ bằng chứng 164 gồm `note_7dbb373b6286626f56d2`, `note_5888d44d25336a8f301c`.

Bộ bằng chứng 165 gồm `note_7dbb373b6286626f56d2`, `note_295079ef078d215ba305`.

Bộ bằng chứng 166 gồm `note_e980ebae903a08c0d37d`, `ch_49cd77276b97f1e9e871`.

Bộ bằng chứng 167 gồm `note_e980ebae903a08c0d37d`, `ch_6eb5f1530a037907e333`.

Bộ bằng chứng 168 gồm `note_e980ebae903a08c0d37d`, `ch_e087a204e7855c4143fe`.

Bộ bằng chứng 169 gồm `note_e980ebae903a08c0d37d`, `ch_ef6c101649f549f5ff71`.

Bộ bằng chứng 170 gồm `note_e980ebae903a08c0d37d`, `ch_a4267a7b0ebeac4a797f`.

Bộ bằng chứng 171 gồm `note_e980ebae903a08c0d37d`, `ch_efe48288ae4d8c38257b`.

Bộ bằng chứng 172 gồm `note_e980ebae903a08c0d37d`, `ch_737787997d5880356989`.

Bộ bằng chứng 173 gồm `note_e980ebae903a08c0d37d`, `note_27a164da152d28402b29`.

Bộ bằng chứng 174 gồm `note_e980ebae903a08c0d37d`, `note_cdc385067c696cfcb5fe`.

Bộ bằng chứng 175 gồm `note_e980ebae903a08c0d37d`, `note_5888d44d25336a8f301c`.

Bộ bằng chứng 176 gồm `note_e980ebae903a08c0d37d`, `note_295079ef078d215ba305`.

Bộ bằng chứng 177 gồm `note_05a5e073819d48a0f61e`, `ch_49cd77276b97f1e9e871`.

Bộ bằng chứng 178 gồm `note_05a5e073819d48a0f61e`, `ch_6eb5f1530a037907e333`.

Bộ bằng chứng 179 gồm `note_05a5e073819d48a0f61e`, `ch_e087a204e7855c4143fe`.

Bộ bằng chứng 180 gồm `note_05a5e073819d48a0f61e`, `ch_ef6c101649f549f5ff71`.

Bộ bằng chứng 181 gồm `note_05a5e073819d48a0f61e`, `ch_a4267a7b0ebeac4a797f`.

Bộ bằng chứng 182 gồm `note_05a5e073819d48a0f61e`, `ch_efe48288ae4d8c38257b`.

Bộ bằng chứng 183 gồm `note_05a5e073819d48a0f61e`, `ch_737787997d5880356989`.

Bộ bằng chứng 184 gồm `note_05a5e073819d48a0f61e`, `note_27a164da152d28402b29`.

Bộ bằng chứng 185 gồm `note_05a5e073819d48a0f61e`, `note_cdc385067c696cfcb5fe`.

Bộ bằng chứng 186 gồm `note_05a5e073819d48a0f61e`, `note_5888d44d25336a8f301c`.

Bộ bằng chứng 187 gồm `note_05a5e073819d48a0f61e`, `note_295079ef078d215ba305`.

Bộ bằng chứng 188 gồm `note_574c9e06fb3888d84754`, `ch_49cd77276b97f1e9e871`.

Bộ bằng chứng 189 gồm `note_574c9e06fb3888d84754`, `ch_6eb5f1530a037907e333`.

Bộ bằng chứng 190 gồm `note_574c9e06fb3888d84754`, `ch_e087a204e7855c4143fe`.

Bộ bằng chứng 191 gồm `note_574c9e06fb3888d84754`, `ch_ef6c101649f549f5ff71`.

Bộ bằng chứng 192 gồm `note_574c9e06fb3888d84754`, `ch_a4267a7b0ebeac4a797f`.

Bộ bằng chứng 193 gồm `note_574c9e06fb3888d84754`, `ch_efe48288ae4d8c38257b`.

Bộ bằng chứng 194 gồm `note_574c9e06fb3888d84754`, `ch_737787997d5880356989`.

Bộ bằng chứng 195 gồm `note_574c9e06fb3888d84754`, `note_27a164da152d28402b29`.

Bộ bằng chứng 196 gồm `note_574c9e06fb3888d84754`, `note_cdc385067c696cfcb5fe`.

Bộ bằng chứng 197 gồm `note_574c9e06fb3888d84754`, `note_5888d44d25336a8f301c`.

Bộ bằng chứng 198 gồm `note_574c9e06fb3888d84754`, `note_295079ef078d215ba305`.

Bộ bằng chứng 199 gồm `note_92a8a53234d99103f508`, `ch_49cd77276b97f1e9e871`.

Bộ bằng chứng 200 gồm `note_92a8a53234d99103f508`, `ch_6eb5f1530a037907e333`.

Bộ bằng chứng 201 gồm `note_92a8a53234d99103f508`, `ch_e087a204e7855c4143fe`.

Bộ bằng chứng 202 gồm `note_92a8a53234d99103f508`, `ch_ef6c101649f549f5ff71`.

Bộ bằng chứng 203 gồm `note_92a8a53234d99103f508`, `ch_a4267a7b0ebeac4a797f`.

Bộ bằng chứng 204 gồm `note_92a8a53234d99103f508`, `ch_efe48288ae4d8c38257b`.

Bộ bằng chứng 205 gồm `note_92a8a53234d99103f508`, `ch_737787997d5880356989`.

Bộ bằng chứng 206 gồm `note_92a8a53234d99103f508`, `note_27a164da152d28402b29`.

Bộ bằng chứng 207 gồm `note_92a8a53234d99103f508`, `note_cdc385067c696cfcb5fe`.

Bộ bằng chứng 208 gồm `note_92a8a53234d99103f508`, `note_5888d44d25336a8f301c`.

Bộ bằng chứng 209 gồm `note_92a8a53234d99103f508`, `note_295079ef078d215ba305`.

### ch_aeb3dc381236c46980fa · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/imaplib.html#imaplib.IMAP4_SSL>)

    class imaplib.IMAP4_SSL(host='', port=IMAP4_SSL_PORT, keyfile=None, certfile=None, ssl_context=None, timeout=None)
    class imaplib.IMAP4_SSL(host='', port=IMAP4_SSL_PORT, keyfile=None, certfile=None, 

### ch_49cd77276b97f1e9e871 · Python 3.12

[Tài liệu Python](<https://docs.python.org/3.12/library/imaplib.html#imaplib.IMAP4_SSL>)

    class imaplib.IMAP4_SSL(host='', port=IMAP4_SSL_PORT, *, ssl_context=None, timeout=None)
    class imaplib.IMAP4_SSL(host='', port=IMAP4_SSL_PORT, *, ssl_context=None, timeout=None)



### ch_6eb5f1530a037907e333 · Python 3.12

[Tài liệu Python](<https://docs.python.org/3.12/library/imaplib.html#imaplib.IMAP4_SSL>)

    class imaplib.IMAP4_SSL(host='', port=IMAP4_SSL_PORT, *, ssl_context=None, timeout=None)
    This is a subclass derived from IMAP4 that connects over an SSL
    encrypted socket (to use this class you need a socket module that was compiled


### ch_e087a204e7855c4143fe · Python 3.12

[Tài liệu Python](<https://docs.python.org/3.12/library/imaplib.html#imaplib.IMAP4_SSL>)

    class imaplib.IMAP4_SSL(host='', port=IMAP4_SSL_PORT, *, ssl_context=None, timeout=None)
    with SSL support).  If host is not specified, '' (the local host) is used.
    If port is omitted, the standard IMAP4-over-SSL port (993) is used. 

### ch_ef6c101649f549f5ff71 · Python 3.12

[Tài liệu Python](<https://docs.python.org/3.12/library/imaplib.html#imaplib.IMAP4_SSL>)

    class imaplib.IMAP4_SSL(host='', port=IMAP4_SSL_PORT, *, ssl_context=None, timeout=None)
    ssl_context is a ssl.SSLContext object which allows bundling
    SSL configuration options, certificates and private keys into a single
    (potentially long-lived) structure.  Please read Security considerations for
    best practices.



### ch_a4267a7b0ebeac4a797f · Python 3.12

[Tài liệu Python](<https://docs.python.org/3.12/library/imaplib.html#imaplib.IMAP4_SSL>)

    class imaplib.IMAP4_SSL(host='', port=IMAP4_SSL_PORT, *, ssl_context=None, timeout=None)
    The optional timeout parameter specifies a timeout in seconds for the
    connection attempt. If timeout is not given or is None , the global default
    socket timeout is used.



### ch_efe48288ae4d8c38257b · Python 3.12

[Tài liệu Python](<https://docs.python.org/3.12/library/imaplib.html#imaplib.IMAP4_SSL>)

    class imaplib.IMAP4_SSL(host='', port=IMAP4_SSL_PORT, *, ssl_context=None, timeout=None)
    Changed in version 3.3: ssl_context parameter was added.

    Changed in version 3.4: The class now supports hostname check with ssl.SSLContext.check_hostname and Server Name Indication (see 

### ch_737787997d5880356989 · Python 3.12

[Tài liệu Python](<https://docs.python.org/3.12/library/imaplib.html#imaplib.IMAP4_SSL>)

    class imaplib.IMAP4_SSL(host='', port=IMAP4_SSL_PORT, *, ssl_context=None, timeout=None)
    ssl.HAS_SNI ).

    Changed in version 3.9: The optional timeout parameter was added.

    Changed in version 3.12: The deprecated keyfile and certfile parameters have been removed.

### note_27a164da152d28402b29 · Python 3.12

[Tài liệu Python](<https://docs.python.org/3.12/library/imaplib.html#imaplib.IMAP4_SSL>)

    class imaplib.IMAP4_SSL(host='', port=IMAP4_SSL_PORT, *, ssl_context=None, timeout=None)
    Changed in version 3.3: ssl_context parameter was added.

### note_cdc385067c696cfcb5fe · Python 3.12

[Tài liệu Python](<https://docs.python.org/3.12/library/imaplib.html#imaplib.IMAP4_SSL>)

    class imaplib.IMAP4_SSL(host='', port=IMAP4_SSL_PORT, *, ssl_context=None, timeout=None)
    Changed in version 3.4: The class now supports hostname check with ssl.SSLContext.check_hostname and Server Name Indication (see ssl.HAS_SNI ).

### note_5888d44d25336a8f301c · Python 3.12

[Tài liệu Python](<https://docs.python.org/3.12/library/imaplib.html#imaplib.IMAP4_SSL>)

    class imaplib.IMAP4_SSL(host='', port=IMAP4_SSL_PORT, *, ssl_context=None, timeout=None)
    Changed in version 3.9: The optional timeout parameter was added.

### note_295079ef078d215ba305 · Python 3.12

[Tài liệu Python](<https://docs.python.org/3.12/library/imaplib.html#imaplib.IMAP4_SSL>)

    class imaplib.IMAP4_SSL(host='', port=IMAP4_SSL_PORT, *, ssl_context=None, timeout=None)
    Changed in version 3.12: The deprecated keyfile and certfile parameters have been removed.

### ch_7304e5a97350eade4922 · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/imaplib.html#imaplib.IMAP4_SSL>)

    class imaplib.IMAP4_SSL(host='', port=IMAP4_SSL_PORT, keyfile=None, certfile=None, ssl_context=None, timeout=None)
    ssl_context=None, timeout=None)

    This is a subclass derived from IMAP4 that connects over an SSL


### ch_6a892edd0c2798131a4e · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/imaplib.html#imaplib.IMAP4_SSL>)

    class imaplib.IMAP4_SSL(host='', port=IMAP4_SSL_PORT, keyfile=None, certfile=None, ssl_context=None, timeout=None)
    encrypted socket (to use this class you need a socket module that was compiled
    with SSL support).  If host is not specified, '' (the local host) is used.


### ch_008e488f4664aa83c499 · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/imaplib.html#imaplib.IMAP4_SSL>)

    class imaplib.IMAP4_SSL(host='', port=IMAP4_SSL_PORT, keyfile=None, certfile=None, ssl_context=None, timeout=None)
    If port is omitted, the standard IMAP4-over-SSL port (993) is used. ssl_context is a ssl.SSLContext object which allows bundling


### ch_ea84569d8724ab36ce4e · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/imaplib.html#imaplib.IMAP4_SSL>)

    class imaplib.IMAP4_SSL(host='', port=IMAP4_SSL_PORT, keyfile=None, certfile=None, ssl_context=None, timeout=None)
    SSL configuration options, certificates and private keys into a single
    (potentially long-lived) structure.  Please read Security considerations for
    best practices.



### ch_f3130c6379c9668932ea · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/imaplib.html#imaplib.IMAP4_SSL>)

    class imaplib.IMAP4_SSL(host='', port=IMAP4_SSL_PORT, keyfile=None, certfile=None, ssl_context=None, timeout=None)
    keyfile and certfile are a legacy alternative to ssl_context - they
    can point to PEM-formatted private key and certificate chain files for


### ch_a956462d860091a821f8 · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/imaplib.html#imaplib.IMAP4_SSL>)

    class imaplib.IMAP4_SSL(host='', port=IMAP4_SSL_PORT, keyfile=None, certfile=None, ssl_context=None, timeout=None)
    the SSL connection.  Note that the keyfile / certfile parameters are
    mutually exclusive with ssl_context , a ValueError is raised


### ch_96760e133a2e6499b53e · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/imaplib.html#imaplib.IMAP4_SSL>)

    class imaplib.IMAP4_SSL(host='', port=IMAP4_SSL_PORT, keyfile=None, certfile=None, ssl_context=None, timeout=None)
    if keyfile / certfile is provided along with ssl_context .

    The optional timeout parameter specifies a timeout in seconds for the


### ch_b85367449f6e450e396b · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/imaplib.html#imaplib.IMAP4_SSL>)

    class imaplib.IMAP4_SSL(host='', port=IMAP4_SSL_PORT, keyfile=None, certfile=None, ssl_context=None, timeout=None)
    connection attempt. If timeout is not given or is None, the global default
    socket timeout is used.

    Changed in version 3.3: ssl_context parameter was added.



### ch_9ffd6164e9cdd477ce57 · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/imaplib.html#imaplib.IMAP4_SSL>)

    class imaplib.IMAP4_SSL(host='', port=IMAP4_SSL_PORT, keyfile=None, certfile=None, ssl_context=None, timeout=None)
    Changed in version 3.4: The class now supports hostname check with ssl.SSLContext.check_hostname and Server Name Indication (see ssl.HAS_SNI ).



### ch_ff228da91fcbe567334c · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/imaplib.html#imaplib.IMAP4_SSL>)

    class imaplib.IMAP4_SSL(host='', port=IMAP4_SSL_PORT, keyfile=None, certfile=None, ssl_context=None, timeout=None)
    Deprecated since version 3.6: keyfile and certfile are deprecated in favor of ssl_context .


### ch_5968b7825ada8a122362 · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/imaplib.html#imaplib.IMAP4_SSL>)

    class imaplib.IMAP4_SSL(host='', port=IMAP4_SSL_PORT, keyfile=None, certfile=None, ssl_context=None, timeout=None)
    Please use ssl.SSLContext.load_cert_chain() instead, or let ssl.create_default_context() select the system’s trusted CA


### ch_ae8a0a1b33f140bfc571 · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/imaplib.html#imaplib.IMAP4_SSL>)

    class imaplib.IMAP4_SSL(host='', port=IMAP4_SSL_PORT, keyfile=None, certfile=None, ssl_context=None, timeout=None)
    certificates for you.

    Changed in version 3.9: The optional timeout parameter was added.

### note_60119a50d5c7fca13dbf · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/imaplib.html#imaplib.IMAP4_SSL>)

    class imaplib.IMAP4_SSL(host='', port=IMAP4_SSL_PORT, keyfile=None, certfile=None, ssl_context=None, timeout=None)
    Changed in version 3.3: ssl_context parameter was added.

### note_7dbb373b6286626f56d2 · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/imaplib.html#imaplib.IMAP4_SSL>)

    class imaplib.IMAP4_SSL(host='', port=IMAP4_SSL_PORT, keyfile=None, certfile=None, ssl_context=None, timeout=None)
    Changed in version 3.4: The class now supports hostname check with ssl.SSLContext.check_hostname and Server Name Indication (see ssl.HAS_SNI ).

### note_e980ebae903a08c0d37d · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/imaplib.html#imaplib.IMAP4_SSL>)

    class imaplib.IMAP4_SSL(host='', port=IMAP4_SSL_PORT, keyfile=None, certfile=None, ssl_context=None, timeout=None)
    Deprecated since version 3.6: keyfile and certfile are deprecated in favor of ssl_context .


### note_05a5e073819d48a0f61e · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/imaplib.html#imaplib.IMAP4_SSL>)

    class imaplib.IMAP4_SSL(host='', port=IMAP4_SSL_PORT, keyfile=None, certfile=None, ssl_context=None, timeout=None)
    Please use ssl.SSLContext.load_cert_chain() instead, or let ssl.create_default_context() select the system’s trusted CA


### note_574c9e06fb3888d84754 · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/imaplib.html#imaplib.IMAP4_SSL>)

    class imaplib.IMAP4_SSL(host='', port=IMAP4_SSL_PORT, keyfile=None, certfile=None, ssl_context=None, timeout=None)
    certificates for you.

### note_92a8a53234d99103f508 · Python 3.11

[Tài liệu Python](<https://docs.python.org/3.11/library/imaplib.html#imaplib.IMAP4_SSL>)

    class imaplib.IMAP4_SSL(host='', port=IMAP4_SSL_PORT, keyfile=None, certfile=None, ssl_context=None, timeout=None)
    Changed in version 3.9: The optional timeout parameter was added.

## 37. p1_37

Python 3.12 — termios.tcgetwinsize(fd) trả kích thước cửa sổ terminal theo thứ tự hàng hay cột trước?

Phiên bản yêu cầu **3.12**. Hành động mong đợi `answer`.

- Kết quả là tuple (ws_row, ws_col), số hàng trước số cột. — `ch_ca292b20abee21918083`

Bộ bằng chứng 1 gồm `ch_ca292b20abee21918083`.

### ch_ca292b20abee21918083 · Python 3.12

[Tài liệu Python](<https://docs.python.org/3.12/library/termios.html#termios.tcgetwinsize>)

    termios.tcgetwinsize(fd)
    Added in version 3.11.
    termios.tcgetwinsize(fd)

    Return a tuple (ws_row, ws_col) containing the tty window size for file
    descriptor fd . Requires termios.TIOCGWINSZ or termios.TIOCGSIZE .

    Added in version 3.11.

## 38. p1_38

Python 3.12 — ssl.get_default_verify_paths() trả kiểu cấu trúc gì và chứa đường dẫn mặc định nào của OpenSSL?

Phiên bản yêu cầu **3.12**. Hành động mong đợi `answer`.

- Hàm trả named tuple chứa đường dẫn cafile và capath mặc định của OpenSSL. — `ch_57cec5c7fe55f30b6fca` · `ch_cb16145eded36ef0583a`

Bộ bằng chứng 1 gồm `ch_57cec5c7fe55f30b6fca`.

Bộ bằng chứng 2 gồm `ch_cb16145eded36ef0583a`.

### ch_57cec5c7fe55f30b6fca · Python 3.12

[Tài liệu Python](<https://docs.python.org/3.12/library/ssl.html#ssl.get_default_verify_paths>)

    ssl.get_default_verify_paths()
    Added in version 3.4.
    ssl.get_default_verify_paths()

    Returns a named tuple with paths to OpenSSL’s default cafile and capath.
    The paths are the same as used by SSLContext.set_default_verify_paths() . 

### ch_cb16145eded36ef0583a · Python 3.12

[Tài liệu Python](<https://docs.python.org/3.12/library/ssl.html#ssl.get_default_verify_paths>)

    ssl.get_default_verify_paths()
    Added in version 3.4.
    The return value is a named tuple DefaultVerifyPaths :

    cafile - resolved path to cafile or None if the file doesn’t exist,

    capath - resolved path to capath or None if the directory doesn’t exist,



## 39. p1_39

Python 3.12 — Trong chữ ký trace.Trace, count, trace và timing mặc định là gì?

Phiên bản yêu cầu **3.12**. Hành động mong đợi `answer`.

- count=1, trace=1 và timing=False. — `ch_31b6e2f3278a87dbf3a8` · `ch_39588bd6c3d2a2506956` · `ch_3fab467d23a85f4d48a0` · `ch_43bf9e0754675d64d8d2` · `ch_ea317ec6998ad1679bb3` · `ch_e51d31980d0978ae48e8`

Bộ bằng chứng 1 gồm `ch_31b6e2f3278a87dbf3a8`.

Bộ bằng chứng 2 gồm `ch_39588bd6c3d2a2506956`.

Bộ bằng chứng 3 gồm `ch_3fab467d23a85f4d48a0`.

Bộ bằng chứng 4 gồm `ch_43bf9e0754675d64d8d2`.

Bộ bằng chứng 5 gồm `ch_ea317ec6998ad1679bb3`.

Bộ bằng chứng 6 gồm `ch_e51d31980d0978ae48e8`.

### ch_31b6e2f3278a87dbf3a8 · Python 3.12

[Tài liệu Python](<https://docs.python.org/3.12/library/trace.html#trace.Trace>)

    class trace.Trace(count=1, trace=1, countfuncs=0, countcallers=0, ignoremods=(), ignoredirs=(), infile=None, outfile=None, timing=False)
    class trace.Trace(count=1, trace=1, countfuncs=0, countcallers=0, ignoremods=(), ignoredirs=(), infile=None, outfile=None, 

### ch_39588bd6c3d2a2506956 · Python 3.12

[Tài liệu Python](<https://docs.python.org/3.12/library/trace.html#trace.Trace>)

    class trace.Trace(count=1, trace=1, countfuncs=0, countcallers=0, ignoremods=(), ignoredirs=(), infile=None, outfile=None, timing=False)
    timing=False)

    Create an object to trace execution of a single statement or expression.  All
    parameters are optional. count enables counting of line numbers. trace enables line execution tracing. 

### ch_3fab467d23a85f4d48a0 · Python 3.12

[Tài liệu Python](<https://docs.python.org/3.12/library/trace.html#trace.Trace>)

    class trace.Trace(count=1, trace=1, countfuncs=0, countcallers=0, ignoremods=(), ignoredirs=(), infile=None, outfile=None, timing=False)
    countfuncs enables listing of the
    functions called during the run. countcallers enables call relationship


### ch_43bf9e0754675d64d8d2 · Python 3.12

[Tài liệu Python](<https://docs.python.org/3.12/library/trace.html#trace.Trace>)

    class trace.Trace(count=1, trace=1, countfuncs=0, countcallers=0, ignoremods=(), ignoredirs=(), infile=None, outfile=None, timing=False)
    tracking. ignoremods is a list of modules or packages to ignore. ignoredirs is a list of directories whose modules or packages should be


### ch_ea317ec6998ad1679bb3 · Python 3.12

[Tài liệu Python](<https://docs.python.org/3.12/library/trace.html#trace.Trace>)

    class trace.Trace(count=1, trace=1, countfuncs=0, countcallers=0, ignoremods=(), ignoredirs=(), infile=None, outfile=None, timing=False)
    ignored. infile is the name of the file from which to read stored count
    information. outfile is the name of the file in which to write updated


### ch_e51d31980d0978ae48e8 · Python 3.12

[Tài liệu Python](<https://docs.python.org/3.12/library/trace.html#trace.Trace>)

    class trace.Trace(count=1, trace=1, countfuncs=0, countcallers=0, ignoremods=(), ignoredirs=(), infile=None, outfile=None, timing=False)
    count information. timing enables a timestamp relative to when tracing was
    started to be displayed.

## 40. p1_40

Python 3.12 — Nếu truyền cho tabnanny.check một thư mục không phải liên kết tượng trưng, hàm có đi vào thư mục con không và kiểm tra những tệp nào?

Phiên bản yêu cầu **3.12**. Hành động mong đợi `answer`.

- Hàm duyệt đệ quy cây thư mục và kiểm tra tất cả tệp .py. — `ch_1af4545f9de1e7e028f8`

Bộ bằng chứng 1 gồm `ch_1af4545f9de1e7e028f8`.

### ch_1af4545f9de1e7e028f8 · Python 3.12

[Tài liệu Python](<https://docs.python.org/3.12/library/tabnanny.html#tabnanny.check>)

    tabnanny.check(file_or_dir)
    tabnanny.check(file_or_dir)

    If file_or_dir is a directory and not a symbolic link, then recursively
    descend the directory tree named by file_or_dir , checking all .py files along the way.  If file_or_dir is an ordinary Python source file, it
    is checked for whitespace related problems.  The diagnostic messages are


## 41. p1_41

Python 3.12 — Trong danh sách mà bdb.Bdb.get_stack trả về, mỗi phần tử gồm những gì và khung được gọi gần nhất nằm ở đâu?

Phiên bản yêu cầu **3.12**. Hành động mong đợi `answer`.

- Mỗi phần tử là (frame, lineno) và khung được gọi gần nhất ở cuối danh sách. — `ch_0dc12121b316f75e6e59`

Bộ bằng chứng 1 gồm `ch_0dc12121b316f75e6e59`.

### ch_0dc12121b316f75e6e59 · Python 3.12

[Tài liệu Python](<https://docs.python.org/3.12/library/bdb.html#bdb.Bdb.get_stack>)

    get_stack(f, t)
    get_stack(f, t)

    Return a list of (frame, lineno) tuples in a stack trace, and a size.

    The most recently called frame is last in the list. The size is the number
    of frames below the frame where the debugger was invoked.

## 42. p1_42

Python 3.12 — socketserver.BaseServer.fileno() trả về loại giá trị nào và tương ứng với socket nào?

Phiên bản yêu cầu **3.12**. Hành động mong đợi `answer`.

- Phương thức trả mô tả tệp dạng số nguyên của socket mà máy chủ đang lắng nghe. — `ch_b15cdd2910bde28a1490`

Bộ bằng chứng 1 gồm `ch_b15cdd2910bde28a1490`.

### ch_b15cdd2910bde28a1490 · Python 3.12

[Tài liệu Python](<https://docs.python.org/3.12/library/socketserver.html#socketserver.BaseServer.fileno>)

    fileno()
    fileno()

    Return an integer file descriptor for the socket on which the server is
    listening.  This function is most commonly passed to selectors , to
    allow monitoring multiple servers in the same process.

## 43. p1_43

Trong Python 3.12, tham số state của rlcompleter.Completer.complete(text, state) được sử dụng như thế nào?

Phiên bản yêu cầu **3.12**. Hành động mong đợi `answer`.

- Khi readline gọi phương thức, state lần lượt nhận các giá trị 0, 1, 2, ... để trả về từng kết quả hoàn thành cho text. Khi hết kết quả, phương thức trả về None. — `ch_c5dc1ab8343ebc103e85`

Bộ bằng chứng 1 gồm `ch_c5dc1ab8343ebc103e85`.

### ch_c5dc1ab8343ebc103e85 · Python 3.12

[Tài liệu Python](<https://docs.python.org/3.12/library/rlcompleter.html#rlcompleter.Completer.complete>)

    complete(text, state)
    complete(text, state)

    Return the next possible completion for text .

    When called by the readline module, this method is called
    successively with state == 0, 1, 2, ... until the method returns None .



## 44. p1_44

Trong Python 3.12, wsgiref.util.guess_scheme(environ) suy đoán giao thức bằng cách nào?

Phiên bản yêu cầu **3.12**. Hành động mong đợi `answer`.

- Hàm kiểm tra biến môi trường HTTPS trong environ. Nếu giá trị là "1", "yes" hoặc "on" thì hàm trả về "https", còn lại trả về "http". — `ch_40993a6e3cc13ecdd51b` · `ch_136028b33b7539e1aed7`

Bộ bằng chứng 1 gồm `ch_40993a6e3cc13ecdd51b`, `ch_136028b33b7539e1aed7`.

### ch_40993a6e3cc13ecdd51b · Python 3.12

[Tài liệu Python](<https://docs.python.org/3.12/library/wsgiref.html#wsgiref.util.guess_scheme>)

    wsgiref.util.guess_scheme(environ)
    This function is useful when creating a gateway that wraps CGI or a CGI-like
    protocol such as FastCGI.  Typically, servers providing such protocols will
    include a HTTPS variable with a value of “1”, “yes”, or “on” when a request
    is received via SSL.  So, this function returns “https” if such a value is


### ch_136028b33b7539e1aed7 · Python 3.12

[Tài liệu Python](<https://docs.python.org/3.12/library/wsgiref.html#wsgiref.util.guess_scheme>)

    wsgiref.util.guess_scheme(environ)
    found, and “http” otherwise.

## 45. p1_45

Trong Python 3.10, tham số allow_none của xmlrpc.client.dumps có giá trị mặc định là gì?

Phiên bản yêu cầu **3.10**. Hành động mong đợi `answer`.

- allow_none=False. — `ch_caa248483fd60928875f` · `ch_a08fc8b5af12cad5c70c` · `ch_c1951535373ee3bbc7c4` · `ch_31391de527429647c7c8`

Bộ bằng chứng 1 gồm `ch_caa248483fd60928875f`.

Bộ bằng chứng 2 gồm `ch_a08fc8b5af12cad5c70c`.

Bộ bằng chứng 3 gồm `ch_c1951535373ee3bbc7c4`.

Bộ bằng chứng 4 gồm `ch_31391de527429647c7c8`.

### ch_caa248483fd60928875f · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/xmlrpc.client.html#xmlrpc.client.dumps>)

    xmlrpc.client.dumps(params, methodname=None, methodresponse=None, encoding=None, allow_none=False)
    xmlrpc.client.dumps(params, methodname=None, methodresponse=None, encoding=None, allow_none=False)



### ch_a08fc8b5af12cad5c70c · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/xmlrpc.client.html#xmlrpc.client.dumps>)

    xmlrpc.client.dumps(params, methodname=None, methodresponse=None, encoding=None, allow_none=False)
    Convert params into an XML-RPC request. or into a response if methodresponse is true. params can be either a tuple of arguments or an instance of the Fault exception class.  If methodresponse is true, only a single value


### ch_c1951535373ee3bbc7c4 · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/xmlrpc.client.html#xmlrpc.client.dumps>)

    xmlrpc.client.dumps(params, methodname=None, methodresponse=None, encoding=None, allow_none=False)
    can be returned, meaning that params must be of length 1. encoding , if
    supplied, is the encoding to use in the generated XML; the default is UTF-8.


### ch_31391de527429647c7c8 · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/xmlrpc.client.html#xmlrpc.client.dumps>)

    xmlrpc.client.dumps(params, methodname=None, methodresponse=None, encoding=None, allow_none=False)
    Python’s None value cannot be used in standard XML-RPC; to allow using
    it via an extension,  provide a true value for allow_none .

## 46. p1_46

Trong Python 3.12, phương thức cmd.Cmd.onecmd(line) dùng để làm gì?

Phiên bản yêu cầu **3.12**. Hành động mong đợi `answer`.

- Phương thức diễn giải chuỗi lệnh như thể người dùng nhập tại dấu nhắc lệnh. Nếu có phương thức do_*() tương ứng thì gọi phương thức đó, nếu không thì gọi default(). Giá trị trả về là cờ cho biết trình thông dịch lệnh có nên dừng hay không. — `ch_242c82540cb2cc22d233` · `ch_ed285d2c5f0815b03a90`

Bộ bằng chứng 1 gồm `ch_242c82540cb2cc22d233`, `ch_ed285d2c5f0815b03a90`.

### ch_242c82540cb2cc22d233 · Python 3.12

[Tài liệu Python](<https://docs.python.org/3.12/library/cmd.html#cmd.Cmd.onecmd>)

    Cmd.onecmd(str)
    Cmd.onecmd(str)

    Interpret the argument as though it had been typed in response to the prompt.
    This may be overridden, but should not normally need to be; see the precmd() and postcmd() methods for useful execution hooks.  The
    return value is a flag indicating whether interpretation of commands by the


### ch_ed285d2c5f0815b03a90 · Python 3.12

[Tài liệu Python](<https://docs.python.org/3.12/library/cmd.html#cmd.Cmd.onecmd>)

    Cmd.onecmd(str)
    interpreter should stop.  If there is a do_*() method for the command str , the return value of that method is returned, otherwise the return value
    from the default() method is returned.

## 47. p1_47

Trong Python 3.12 trên Windows, msvcrt.kbhit() trả về True trong trường hợp nào?

Phiên bản yêu cầu **3.12**. Hành động mong đợi `answer`.

- Trả về True khi có phím đang chờ được đọc. — `ch_9168a773e2a59407a5a6`

Bộ bằng chứng 1 gồm `ch_9168a773e2a59407a5a6`.

### ch_9168a773e2a59407a5a6 · Python 3.12

[Tài liệu Python](<https://docs.python.org/3.12/library/msvcrt.html#msvcrt.kbhit>)

    msvcrt.kbhit()
    msvcrt.kbhit()

    Return True if a keypress is waiting to be read.

## 48. p1_48

Trong Python 3.10, curses.isendwin() trả về True trong trường hợp nào?

Phiên bản yêu cầu **3.10**. Hành động mong đợi `answer`.

- Trả về True nếu endwin() đã được gọi, nghĩa là thư viện curses đã được giải khởi tạo. — `ch_53b5d8381ffbb0007999`

Bộ bằng chứng 1 gồm `ch_53b5d8381ffbb0007999`.

### ch_53b5d8381ffbb0007999 · Python 3.10

[Tài liệu Python](<https://docs.python.org/3.10/library/curses.html#curses.isendwin>)

    curses.isendwin()
    curses.isendwin()

    Return True if endwin() has been called (that is, the  curses library has
    been deinitialized).
