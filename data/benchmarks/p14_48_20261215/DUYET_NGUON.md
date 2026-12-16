# P1.4 · Duyệt 48 câu hỏi

Bản nháp chờ duyệt. Kiểm tra từng câu, đáp án và đoạn tiếng Anh đi kèm. Nếu cần sửa, ghi số câu và nội dung cần thay.

01–16 mô tả · 17–24 nêu API · 25–36 so sánh · 37–42 Python 3.12 · 43–48 câu đã sửa.

Cả 48 câu đều có đáp án. [Phiếu đầy đủ](review/REVIEW.md) liệt kê mọi bộ bằng chứng. Với câu so sánh, cần ít nhất một đoạn phù hợp cho mỗi phiên bản.

Mã đối chiếu `55c09a5db0ee2855fd23d3013066e1283c06c952bd9aef6a648ce12d0375659d`.

## 01 · token.ISTERMINAL

Python 3.10 — Mình có một mã token. Trong mô đun token, hàm nào kiểm tra mã này có phải ký hiệu kết thúc (terminal) và trả gì nếu đúng?

token.ISTERMINAL(x) trả True nếu x là mã token terminal.

[Python 3.10](<https://docs.python.org/3.10/library/token.html#token.ISTERMINAL>) · `ch_ff56544382d21529a2c3`

````text
token.ISTERMINAL(x)
token.ISTERMINAL(x)

Return True for terminal token values.
````

## 02 · symtable.symtable

Python 3.11 — Muốn lấy bảng ký hiệu cấp cao nhất của một đoạn mã nguồn bằng mô đun symtable thì gọi hàm nào, với những đối số nào?

symtable.symtable(code, filename, compile_type) trả về SymbolTable cấp cao nhất của mã nguồn.

[Python 3.11](<https://docs.python.org/3.11/library/symtable.html#symtable.symtable>) · `ch_b6489e4b5d241e4b860c`

````text
symtable.symtable(code, filename, compile_type)
symtable.symtable(code, filename, compile_type)

Return the toplevel SymbolTable for the Python source code . filename is the name of the file containing the code. compile_type is
like the mode argument to compile() .
````

## 03 · pwd.getpwnam

Python 3.10 — Trên Unix, mình biết tên đăng nhập và muốn lấy bản ghi người dùng trong cơ sở dữ liệu mật khẩu. Mô đun pwd có hàm nào nhận tên đó?

pwd.getpwnam(name) trả bản ghi ứng với tên người dùng đã cho.

[Python 3.10](<https://docs.python.org/3.10/library/pwd.html#pwd.getpwnam>) · `ch_d8db2169f005c7695bd0`

````text
pwd.getpwnam(name)
pwd.getpwnam(name)

Return the password database entry for the given user name.
````

## 04 · grp.getgrgid

Python 3.11 — Trong grp, hàm nào tra nhóm theo GID dạng số? Nếu không có bản ghi thì phát sinh ngoại lệ gì?

grp.getgrgid(id) tra nhóm theo GID và ném KeyError nếu không tìm thấy.

[Python 3.11](<https://docs.python.org/3.11/library/grp.html#grp.getgrgid>) · `ch_ecead8bdcb77ddeb718e`

````text
grp.getgrgid(id)
Changed in version 3.10: TypeError is raised for non-integer arguments like floats or strings.
grp.getgrgid(id)

Return the group database entry for the given numeric group ID. KeyError is raised if the entry asked for cannot be found.

Changed in version 3.10: TypeError is raised for non-integer arguments like floats or strings.
````

## 05 · readline.get_current_history_length

Python 3.10 — Mình muốn đếm số mục hiện có trong lịch sử nhập lệnh của readline. Gọi hàm nào để lấy con số hiện tại?

readline.get_current_history_length() trả số mục hiện có trong lịch sử.

[Python 3.10](<https://docs.python.org/3.10/library/readline.html#readline.get_current_history_length>) · `ch_b58e306d23eac030dba5`

````text
readline.get_current_history_length()
readline.get_current_history_length()

Return the number of items currently in the history.  (This is different from get_history_length() , which returns the maximum number of lines that will
be written to a history file.)
````

## 06 · resource.getpagesize

Python 3.11 — Trong resource, hàm nào cho biết một trang bộ nhớ hệ thống có bao nhiêu byte? Con số đó có nhất thiết trùng kích thước trang phần cứng không?

resource.getpagesize() trả số byte của một trang hệ thống, có thể khác kích thước trang phần cứng.

[Python 3.11](<https://docs.python.org/3.11/library/resource.html#resource.getpagesize>) · `ch_f1fcf4224506d5599fb3`

````text
resource.getpagesize()
resource.getpagesize()

Returns the number of bytes in a system page. (This need not be the same as the
hardware page size.)
````

## 07 · quopri.decodestring

Python 3.10 — Mình có dữ liệu quoted-printable dạng bytes trong bộ nhớ. Dùng hàm nào của quopri để giải mã trực tiếp và kết quả thuộc kiểu gì?

quopri.decodestring(s) nhận bytes và trả bytes đã giải mã.

[Python 3.10](<https://docs.python.org/3.10/library/quopri.html#quopri.decodestring>) · `ch_1ea571de81c641698bde`

````text
quopri.decodestring(s, header=False)
quopri.decodestring(s, header=False)

Like decode() , except that it accepts a source bytes and
returns the corresponding decoded bytes .
````

## 08 · tty.setraw

Python 3.11 — Với mô đun tty, mình cần chuyển một mô tả tệp sang chế độ raw. Hàm nào làm việc đó và mặc định dùng giá trị when nào?

tty.setraw(fd) chuyển sang raw, mặc định when là termios.TCSAFLUSH.

[Python 3.11](<https://docs.python.org/3.11/library/tty.html#tty.setraw>) · `ch_fd7799134972d70b8555`

````text
tty.setraw(fd, when=termios.TCSAFLUSH)
tty.setraw(fd, when=termios.TCSAFLUSH)

Change the mode of the file descriptor fd to raw. If when is omitted, it
defaults to termios.TCSAFLUSH , and is passed to termios.tcsetattr() .
````

## 09 · codeop.compile_command

Python 3.10 — Mình muốn thử biên dịch một lệnh tương tác bằng codeop. Hàm nào mặc định dùng symbol là 'single' và trả gì khi mã hợp lệ, hoàn chỉnh?

codeop.compile_command mặc định dùng symbol='single' và trả đối tượng mã khi mã hợp lệ, hoàn chỉnh.

[Python 3.10](<https://docs.python.org/3.10/library/codeop.html#codeop.compile_command>) · `ch_f33e0ba3e8668bb161d3`

````text
codeop.compile_command(source, filename='<input>', symbol='single')
codeop.compile_command(source, filename='<input>', symbol='single')

Tries to compile source , which should be a string of Python code and return a
code object if source is valid Python code.  In that case, the filename
````

## 10 · poplib.POP3.stat

Python 3.11 — Mình đang dùng một đối tượng POP3 của poplib. Phương thức nào cho biết tình trạng hộp thư và hai số trong kết quả có thứ tự thế nào?

POP3.stat() trả tuple gồm số thư rồi đến kích thước hộp thư.

[Python 3.11](<https://docs.python.org/3.11/library/poplib.html#poplib.POP3.stat>) · `ch_d894e2dfd869e0952e1d`

````text
POP3.stat()
POP3.stat()

Get mailbox status.  The result is a tuple of 2 integers: (message count, mailbox size) .
````

## 11 · selectors.BaseSelector.get_map

Python 3.10 — Với một selector của mô đun selectors, mình muốn xem ánh xạ từ đối tượng tệp đã đăng ký sang khóa selector. Gọi phương thức nào?

selectors.BaseSelector.get_map() trả ánh xạ từ đối tượng tệp sang khóa selector.

[Python 3.10](<https://docs.python.org/3.10/library/selectors.html#selectors.BaseSelector.get_map>) · `ch_34f32a65506630773bee`

````text
abstractmethod get_map()
abstractmethod get_map()

Return a mapping of file objects to selector keys.

This returns a Mapping instance mapping
registered file objects to their associated SelectorKey instance.
````

## 12 · turtle.distance

Python 3.11 — Trong turtle, muốn đo khoảng cách từ rùa hiện tại đến một con rùa khác thì dùng hàm nào và đơn vị tính là gì?

turtle.distance nhận một con rùa khác và trả khoảng cách theo đơn vị bước rùa.

[Python 3.11](<https://docs.python.org/3.11/library/turtle.html#turtle.distance>) · `ch_a69ee595acc18a8544b9`

````text
turtle.distance(x, y=None)
turtle.distance(x, y=None)

Parameters:

x – a number or a pair/vector of numbers or a turtle instance

y – a number if x is a number, else None

Return the distance from the turtle to (x,y), the given vector, or the given
other turtle, in turtle step units.
````

## 13 · winreg.DeleteValue

Python 3.10 — Trên Windows, mình cần xóa một giá trị có tên trong khóa Registry đang mở. Hàm nào của winreg làm việc này và thứ tự hai đối số ra sao?

winreg.DeleteValue(key, value) nhận khóa trước, tên giá trị sau.

[Python 3.10](<https://docs.python.org/3.10/library/winreg.html#winreg.DeleteValue>) · `ch_195e9d6e489eda08ab19`

````text
winreg.DeleteValue(key, value)
winreg.DeleteValue(key, value)

Removes a named value from a registry key.

key is an already open key, or one of the predefined HKEY_* constants .

value is a string that identifies the value to remove.

Raises an auditing event winreg.DeleteValue with arguments key , value .
````

## 14 · winsound.Beep

Python 3.11 — Trên Windows, hàm nào trong winsound cho loa máy tính phát âm với tần số và thời lượng tùy chọn? Hai đại lượng dùng đơn vị nào?

winsound.Beep(frequency, duration) nhận tần số tính bằng hertz và thời lượng tính bằng mili giây.

[Python 3.11](<https://docs.python.org/3.11/library/winsound.html#winsound.Beep>) · `ch_160ea996fd5fab06cb07`

````text
winsound.Beep(frequency, duration)
winsound.Beep(frequency, duration)

Beep the PC’s speaker. The frequency parameter specifies frequency, in hertz,
of the sound, and must be in the range 37 through 32,767. The duration parameter specifies the number of milliseconds the sound should last.  If the
````

## 15 · marshal.loads

Python 3.10 — Trong marshal, hàm nào chuyển dữ liệu dạng bytes trong bộ nhớ thành một giá trị? Nếu còn byte thừa sau giá trị hợp lệ thì sao?

marshal.loads(bytes) đọc giá trị và bỏ qua các byte thừa.

[Python 3.10](<https://docs.python.org/3.10/library/marshal.html#marshal.loads>) · `ch_f90ae89997ed8f0d8d21`

````text
marshal.loads(bytes)
marshal.loads(bytes)

Convert the bytes-like object to a value.  If no valid value is found, raise EOFError , ValueError or TypeError .  Extra bytes in the input are ignored.

Raises an auditing event marshal.loads with argument bytes .
````

## 16 · pty.openpty

Python 3.11 — Trên Unix, hàm nào của pty mở một cặp thiết bị đầu cuối giả và trả hai mô tả tệp theo thứ tự nào?

pty.openpty() trả cặp mô tả tệp theo thứ tự (master, slave).

[Python 3.11](<https://docs.python.org/3.11/library/pty.html#pty.openpty>) · `ch_b439510094265c13259a`

````text
pty.openpty()
pty.openpty()

Open a new pseudo-terminal pair, using os.openpty() if possible, or
emulation code for generic Unix systems. Return a pair of file descriptors (master, slave) , for the master and the slave end, respectively.
````

## 17 · sched.scheduler.empty

Python 3.10 — Khi nào sched.scheduler.empty() trả True?

Hàm trả True khi hàng đợi sự kiện rỗng.

[Python 3.10](<https://docs.python.org/3.10/library/sched.html#sched.scheduler.empty>) · `ch_a1c05a3d230a7ff584d6`

````text
scheduler.empty()
scheduler.empty()

Return True if the event queue is empty.
````

## 18 · py_compile.compile

Python 3.11 — Trong chữ ký py_compile.compile, doraise và quiet mặc định bằng bao nhiêu?

doraise mặc định là False và quiet mặc định là 0.

[Python 3.11](<https://docs.python.org/3.11/library/py_compile.html#py_compile.compile>) · `ch_5d8c2fd8495bc27abf3c`

````text
py_compile.compile(file, cfile=None, dfile=None, doraise=False, optimize=-1, invalidation_mode=PycInvalidationMode.TIMESTAMP, quiet=0)
py_compile.compile(file, cfile=None, dfile=None, doraise=False, optimize=-1,
````

## 19 · argparse.ArgumentParser.parse_known_args

Python 3.10 — Trong chữ ký argparse.ArgumentParser.parse_known_args, nếu bỏ qua args và namespace thì mỗi tham số có giá trị mặc định nào?

Cả args và namespace đều mặc định là None.

[Python 3.10](<https://docs.python.org/3.10/library/argparse.html#argparse.ArgumentParser.parse_known_args>) · `ch_ab9b4ae83ad805f087e3`

````text
ArgumentParser.parse_known_args(args=None, namespace=None)
ArgumentParser.parse_known_args(args=None, namespace=None)
````

## 20 · faulthandler.is_enabled

Python 3.11 — faulthandler.is_enabled() kiểm tra điều gì?

Hàm kiểm tra bộ xử lý lỗi của faulthandler có đang bật hay không.

[Python 3.11](<https://docs.python.org/3.11/library/faulthandler.html#faulthandler.is_enabled>) · `ch_82f538c8aa9739d8fffd`

````text
faulthandler.is_enabled()
faulthandler.is_enabled()

Check if the fault handler is enabled.
````

## 21 · shelve.Shelf.sync

Python 3.10 — Khi mở shelf với writeback=True, shelve.Shelf.sync() làm gì với các mục đang lưu trong bộ nhớ đệm? Sau đó bộ đệm còn giữ chúng không?

Phương thức ghi lại toàn bộ mục trong bộ đệm rồi làm trống bộ đệm.

[Python 3.10](<https://docs.python.org/3.10/library/shelve.html#shelve.Shelf.sync>) · `ch_e7e07d927dd3f3185739`

````text
Shelf.sync()
Shelf.sync()

Write back all entries in the cache if the shelf was opened with writeback set to True .  Also empty the cache and synchronize the persistent
dictionary on disk, if feasible.  This is called automatically when the shelf
is closed with close() .
````

## 22 · hmac.HMAC.hexdigest

Python 3.11 — hmac.HMAC.hexdigest() trả dạng dữ liệu nào và độ dài bằng bao nhiêu lần kết quả digest()?

Kết quả là chuỗi chữ số thập lục phân có độ dài gấp đôi kết quả digest().

[Python 3.11](<https://docs.python.org/3.11/library/hmac.html#hmac.HMAC.hexdigest>) · `ch_eacd55f0b9061abff75c`

````text
HMAC.hexdigest()
HMAC.hexdigest()

Like digest() except the digest is returned as a string twice the
length containing only hexadecimal digits.  This may be used to exchange the
value safely in email or other non-binary environments.

Warning
````

## 23 · pdb.set_trace

Python 3.10 — Tham số header của pdb.set_trace có thể truyền theo vị trí không và mặc định là gì?

header chỉ truyền theo tên và mặc định là None.

[Python 3.10](<https://docs.python.org/3.10/library/pdb.html#pdb.set_trace>) · `ch_819600adb04345c7e51f`

````text
pdb.set_trace(*, header=None)
Changed in version 3.7: The keyword-only argument header .
pdb.set_trace(*, header=None)

Enter the debugger at the calling stack frame.  This is useful to hard-code
a breakpoint at a given point in a program, even if the code is not
````

## 24 · code.InteractiveConsole.push

Python 3.11 — Khi gọi code.InteractiveConsole.push(line), tài liệu hướng dẫn thế nào về dấu xuống dòng ở cuối và ở giữa line?

Không nên có dấu xuống dòng ở cuối line, nhưng có thể có dấu xuống dòng bên trong.

[Python 3.11](<https://docs.python.org/3.11/library/code.html#code.InteractiveConsole.push>) · `ch_454ffd80d4f197a607e2`

````text
InteractiveConsole.push(line)
InteractiveConsole.push(line)

Push a line of source text to the interpreter. The line should not have a
trailing newline; it may have internal newlines.  The line is appended to a
buffer and the interpreter’s runsource() method is called with the
concatenated contents of the buffer as source.  If this indicates that the
````

## 25 · compileall.compile_dir

Python 3.10 và 3.11 — Trong chữ ký compileall.compile_dir, force và quiet mặc định là gì ở từng bản?

3.10 — force=False và quiet=0.

[Python 3.10](<https://docs.python.org/3.10/library/compileall.html#compileall.compile_dir>) · `ch_f278a73fafb42d54335d`

````text
compileall.compile_dir
compileall.compile_dir(dir, maxlevels=sys.getrecursionlimit(), ddir=None, force=False, rx=None, quiet=0, legacy=False, optimize=- 1, workers=1, invalidation_mode=None, *, stripdir=None, prependdir=None,
````

3.11 — force=False và quiet=0.

[Python 3.11](<https://docs.python.org/3.11/library/compileall.html#compileall.compile_dir>) · `ch_33d23518f2b0052df8ca`

````text
compileall.compile_dir
compileall.compile_dir(dir, maxlevels=sys.getrecursionlimit(), ddir=None, force=False, rx=None, quiet=0, legacy=False, optimize=-1, workers=1, invalidation_mode=None, *, stripdir=None, prependdir=None,
````

## 26 · venv.EnvBuilder

Python 3.10 và 3.11 — Với venv.EnvBuilder, system_site_packages và with_pip mặc định bật hay tắt ở mỗi bản?

3.10 — system_site_packages=False và with_pip=False.

[Python 3.10](<https://docs.python.org/3.10/library/venv.html#venv.EnvBuilder>) · `ch_2572d7e184455d2e8165`

````text
class venv.EnvBuilder(system_site_packages=False, clear=False, symlinks=False, upgrade=False, with_pip=False, prompt=None, upgrade_deps=False)
class venv.EnvBuilder(system_site_packages=False, clear=False, symlinks=False, upgrade=False,
````

3.11 — system_site_packages=False và with_pip=False.

[Python 3.11](<https://docs.python.org/3.11/library/venv.html#venv.EnvBuilder>) · `ch_11f82e45b931d02f2d0d`

````text
class venv.EnvBuilder(system_site_packages=False, clear=False, symlinks=False, upgrade=False, with_pip=False, prompt=None, upgrade_deps=False)
class venv.EnvBuilder(system_site_packages=False, clear=False, symlinks=False, upgrade=False,
````

## 27 · pyclbr.readmodule

Python 3.10 và 3.11 — Tham số path trong pyclbr.readmodule có giá trị mặc định nào ở mỗi bản?

3.10 — path=None.

[Python 3.10](<https://docs.python.org/3.10/library/pyclbr.html#pyclbr.readmodule>) · `ch_48e2a24005ad72df42ad`

````text
pyclbr.readmodule(module, path=None)
pyclbr.readmodule(module, path=None)

Return a dictionary mapping module-level class names to class
descriptors.  If possible, descriptors for imported base classes are
included.  Parameter module is a string with the name of the module
````

3.11 — path=None.

[Python 3.11](<https://docs.python.org/3.11/library/pyclbr.html#pyclbr.readmodule>) · `ch_6654b9e212696254f910`

````text
pyclbr.readmodule(module, path=None)
pyclbr.readmodule(module, path=None)

Return a dictionary mapping module-level class names to class
descriptors.  If possible, descriptors for imported base classes are
included.  Parameter module is a string with the name of the module
````

## 28 · select.select

Python 3.10 và 3.11 — Chữ ký select.select liệt kê ba danh sách nào theo thứ tự nào và timeout có bắt buộc không?

3.10 — Thứ tự là rlist, wlist, xlist và timeout là tùy chọn.

[Python 3.10](<https://docs.python.org/3.10/library/select.html#select.select>) · `ch_ec4aee58feeae2434dd9`

````text
select.select(rlist, wlist, xlist[, timeout])
select.select(rlist, wlist, xlist[, timeout])

This is a straightforward interface to the Unix select() system call.
The first three arguments are iterables of ‘waitable objects’: either
integers representing file descriptors or objects with a parameterless method
````

3.11 — Thứ tự là rlist, wlist, xlist và timeout là tùy chọn.

[Python 3.11](<https://docs.python.org/3.11/library/select.html#select.select>) · `ch_a09843c426ef988ac091`

````text
select.select(rlist, wlist, xlist[, timeout])
select.select(rlist, wlist, xlist[, timeout])

This is a straightforward interface to the Unix select() system call.
The first three arguments are iterables of ‘waitable objects’: either
integers representing file descriptors or objects with a parameterless method
````

## 29 · smtplib.SMTP.starttls

Python 3.10 và 3.12 — Chữ ký smtplib.SMTP.starttls có keyfile và certfile ở bản nào? context có mặc định gì và có dấu * trước nó ở bản nào?

3.10 — Có keyfile và certfile, context=None và không có dấu * trước context.

[Python 3.10](<https://docs.python.org/3.10/library/smtplib.html#smtplib.SMTP.starttls>) · `ch_37a48e683dc590f3717b`

````text
SMTP.starttls(keyfile=None, certfile=None, context=None)
SMTP.starttls(keyfile=None, certfile=None, context=None)

Put the SMTP connection in TLS (Transport Layer Security) mode.  All SMTP
commands that follow will be encrypted.  You should then call ehlo() again.
````

3.12 — Không còn keyfile và certfile, context=None đứng sau dấu *.

[Python 3.12](<https://docs.python.org/3.12/library/smtplib.html#smtplib.SMTP.starttls>) · `ch_1ed14c01726e9144c77f`

````text
SMTP.starttls(*, context=None)
SMTP.starttls(*, context=None)

Put the SMTP connection in TLS (Transport Layer Security) mode.  All SMTP
commands that follow will be encrypted.  You should then call ehlo() again.

If keyfile and certfile are provided, they are used to create an ssl.SSLContext .
````

**Ghi chú thay đổi** · [Python 3.12](<https://docs.python.org/3.12/library/smtplib.html#smtplib.SMTP.starttls>) · `note_5298af2712c2c4a8f1ba`

> Changed in version 3.12: The deprecated keyfile and certfile parameters have been removed.

## 30 · ftplib.FTP_TLS

Python 3.10 và 3.12 — Trong chữ ký ftplib.FTP_TLS, context có đứng sau dấu * không và giá trị mặc định có đổi không?

3.10 — context=None và không có dấu * trước context.

[Python 3.10](<https://docs.python.org/3.10/library/ftplib.html#ftplib.FTP_TLS>) · `ch_d07ad51ffe9e10e5f409`

````text
class ftplib.FTP_TLS(host='', user='', passwd='', acct='', keyfile=None, certfile=None, context=None, timeout=None, source_address=None, *, encoding='utf-8')
class ftplib.FTP_TLS(host='', user='', passwd='',
````

3.12 — context=None đứng sau dấu *, mặc định giữ nguyên.

[Python 3.12](<https://docs.python.org/3.12/library/ftplib.html#ftplib.FTP_TLS>) · `ch_218230518eb4c41eddd7`

````text
class ftplib.FTP_TLS(host='', user='', passwd='', acct='', *, context=None, timeout=None, source_address=None, encoding='utf-8')
class ftplib.FTP_TLS(host='', user='', passwd='', acct='', *, context=None,
````

**Ghi chú thay đổi** · [Python 3.12](<https://docs.python.org/3.12/library/ftplib.html#ftplib.FTP_TLS>) · `note_8cee9e0f00fcd73458b1`

> Changed in version 3.12: The deprecated keyfile and certfile parameters have been removed.

## 31 · mailbox.mbox.get_file

Python 3.10 và 3.12 — Đối chiếu mailbox.mbox.get_file. Chữ ký nào có from_ và nếu có thì mặc định là gì?

3.10 — Chữ ký get_file(key) không có from_.

[Python 3.10](<https://docs.python.org/3.10/library/mailbox.html#mailbox.mbox.get_file>) · `ch_a15432e5e71bbca625a3`

````text
get_file(key)
get_file(key)

Using the file after calling flush() or close() on the mbox instance may yield unpredictable results or raise an
exception.
````

3.12 — Chữ ký có from_=False.

[Python 3.12](<https://docs.python.org/3.12/library/mailbox.html#mailbox.mbox.get_file>) · `ch_c5c9b272930f52d5b034`

````text
get_file(key, from_=False)
get_file(key, from_=False)

Using the file after calling flush() or close() on the mbox instance may yield
unpredictable results or raise an exception.

Note: This method has an extra parameter ( from_ ) compared with other classes.
The first line of an mbox file entry is the Unix “From “ line.
````

## 32 · ctypes.pointer

Python 3.10 và 3.12 — Trong chữ ký ctypes.pointer, tài liệu bản nào ghi dấu / sau obj?

3.10 — Chữ ký pointer(obj) không ghi dấu /.

[Python 3.10](<https://docs.python.org/3.10/library/ctypes.html#ctypes.pointer>) · `ch_fb1c36dd90119d0e7c24`

````text
ctypes.pointer(obj)
ctypes.pointer(obj)

This function creates a new pointer instance, pointing to obj . The returned
object is of the type POINTER(type(obj)) .

Note: If you just want to pass a pointer to an object to a foreign function
call, you should use byref(obj) which is much faster.
````

3.12 — Chữ ký pointer(obj, /) có dấu /.

[Python 3.12](<https://docs.python.org/3.12/library/ctypes.html#ctypes.pointer>) · `ch_2bd377304e4f9fff67a9`

````text
ctypes.pointer(obj, /)
ctypes.pointer(obj, /)

Create a new pointer instance, pointing to obj .
The returned object is of the type POINTER(type(obj)) .

Note: If you just want to pass a pointer to an object to a foreign function
call, you should use byref(obj) which is much faster.
````

## 33 · tkinter.messagebox.askquestion

Python 3.11 và 3.12 — Trong tkinter.messagebox.askquestion, type được ghi sau dấu * ở bản nào và mặc định là gì?

3.11 — type đứng sau dấu * và mặc định là YESNO.

[Python 3.11](<https://docs.python.org/3.11/library/tkinter.messagebox.html#tkinter.messagebox.askquestion>) · `ch_ef8a74ddbfa98a1d2e09`

````text
tkinter.messagebox.askquestion(title=None, message=None, *, type=YESNO, **options)
tkinter.messagebox.askquestion(title=None, message=None, *, type=YESNO, **options)

Ask a question. By default shows buttons YES and NO .
Returns the symbolic name of the selected button.
````

3.12 — type đứng sau dấu * và mặc định là YESNO.

[Python 3.12](<https://docs.python.org/3.12/library/tkinter.messagebox.html#tkinter.messagebox.askquestion>) · `ch_efdba1504ef3f1bde658`

````text
tkinter.messagebox.askquestion(title=None, message=None, *, type=YESNO, **options)
tkinter.messagebox.askquestion(title=None, message=None, *, type=YESNO, **options)

Ask a question. By default shows buttons YES and NO .
Returns the symbolic name of the selected button.
````

## 34 · profile.run

Python 3.11 và 3.12 — Đối chiếu chữ ký profile.run. filename và sort có mặc định gì ở mỗi bản?

3.11 — filename=None và sort=-1.

[Python 3.11](<https://docs.python.org/3.11/library/profile.html#profile.run>) · `ch_5924044d0a219cec3aea`

````text
profile.run(command, filename=None, sort=-1)
profile.run(command, filename=None, sort=-1)

This function takes a single argument that can be passed to the exec() function, and an optional file name.  In all cases this routine executes:

```python
exec(command, __main__.__dict__, __main__.__dict__)
```
````

3.12 — filename=None và sort=-1.

[Python 3.12](<https://docs.python.org/3.12/library/profile.html#profile.run>) · `ch_9f1d7bbc29b6fa650632`

````text
profile.run(command, filename=None, sort=-1)
profile.run(command, filename=None, sort=-1)

This function takes a single argument that can be passed to the exec() function, and an optional file name.  In all cases this routine executes:

```python
exec(command, __main__.__dict__, __main__.__dict__)
```
````

## 35 · http.client.HTTPSConnection

Python 3.11 và 3.12 — Chữ ký http.client.HTTPSConnection liệt kê key_file và cert_file ở bản nào?

3.11 — Có cả key_file và cert_file.

[Python 3.11](<https://docs.python.org/3.11/library/http.client.html#http.client.HTTPSConnection>) · `ch_dc0762b9fc5372759ad4`

````text
class http.client.HTTPSConnection(host, port=None, key_file=None, cert_file=None, [timeout, ]source_address=None, *, context=None, check_hostname=None, blocksize=8192)
class http.client.HTTPSConnection(host, port=None, key_file=None, cert_file=None,
````

3.12 — Không liệt kê key_file hay cert_file.

[Python 3.12](<https://docs.python.org/3.12/library/http.client.html#http.client.HTTPSConnection>) · `ch_0b8044b3d97653d9ea9b`

````text
class http.client.HTTPSConnection(host, port=None, *, [timeout, ]source_address=None, context=None, blocksize=8192)
class http.client.HTTPSConnection(host, port=None, *, [timeout, ]source_address=None, context=None, blocksize=8192)
````

**Ghi chú thay đổi** · [Python 3.12](<https://docs.python.org/3.12/library/http.client.html#http.client.HTTPSConnection>) · `note_2d3e10d3c2da2d6e97e5`

> Changed in version 3.12: The deprecated key_file, cert_file and check_hostname parameters have been removed.

## 36 · imaplib.IMAP4_SSL

Python 3.11 và 3.12 — Trong chữ ký imaplib.IMAP4_SSL, ssl_context có đứng sau dấu * không và mặc định là gì?

3.11 — ssl_context=None và không có dấu * trước nó.

[Python 3.11](<https://docs.python.org/3.11/library/imaplib.html#imaplib.IMAP4_SSL>) · `ch_aeb3dc381236c46980fa`

````text
class imaplib.IMAP4_SSL(host='', port=IMAP4_SSL_PORT, keyfile=None, certfile=None, ssl_context=None, timeout=None)
class imaplib.IMAP4_SSL(host='', port=IMAP4_SSL_PORT, keyfile=None, certfile=None,
````

3.12 — ssl_context=None đứng sau dấu *.

[Python 3.12](<https://docs.python.org/3.12/library/imaplib.html#imaplib.IMAP4_SSL>) · `ch_49cd77276b97f1e9e871`

````text
class imaplib.IMAP4_SSL(host='', port=IMAP4_SSL_PORT, *, ssl_context=None, timeout=None)
class imaplib.IMAP4_SSL(host='', port=IMAP4_SSL_PORT, *, ssl_context=None, timeout=None)
````

## 37 · termios.tcgetwinsize

Python 3.12 — termios.tcgetwinsize(fd) trả kích thước cửa sổ terminal theo thứ tự hàng hay cột trước?

Kết quả là tuple (ws_row, ws_col), số hàng trước số cột.

[Python 3.12](<https://docs.python.org/3.12/library/termios.html#termios.tcgetwinsize>) · `ch_ca292b20abee21918083`

````text
termios.tcgetwinsize(fd)
Added in version 3.11.
termios.tcgetwinsize(fd)

Return a tuple (ws_row, ws_col) containing the tty window size for file
descriptor fd . Requires termios.TIOCGWINSZ or termios.TIOCGSIZE .

Added in version 3.11.
````

## 38 · ssl.get_default_verify_paths

Python 3.12 — ssl.get_default_verify_paths() trả kiểu cấu trúc gì và chứa đường dẫn mặc định nào của OpenSSL?

Hàm trả named tuple chứa đường dẫn cafile và capath mặc định của OpenSSL.

[Python 3.12](<https://docs.python.org/3.12/library/ssl.html#ssl.get_default_verify_paths>) · `ch_57cec5c7fe55f30b6fca`

````text
ssl.get_default_verify_paths()
Added in version 3.4.
ssl.get_default_verify_paths()

Returns a named tuple with paths to OpenSSL’s default cafile and capath.
The paths are the same as used by SSLContext.set_default_verify_paths() .
````

## 39 · trace.Trace

Python 3.12 — Trong chữ ký trace.Trace, count, trace và timing mặc định là gì?

count=1, trace=1 và timing=False.

[Python 3.12](<https://docs.python.org/3.12/library/trace.html#trace.Trace>) · `ch_31b6e2f3278a87dbf3a8`

````text
class trace.Trace(count=1, trace=1, countfuncs=0, countcallers=0, ignoremods=(), ignoredirs=(), infile=None, outfile=None, timing=False)
class trace.Trace(count=1, trace=1, countfuncs=0, countcallers=0, ignoremods=(), ignoredirs=(), infile=None, outfile=None,
````

## 40 · tabnanny.check

Python 3.12 — Nếu truyền cho tabnanny.check một thư mục không phải liên kết tượng trưng, hàm có đi vào thư mục con không và kiểm tra những tệp nào?

Hàm duyệt đệ quy cây thư mục và kiểm tra tất cả tệp .py.

[Python 3.12](<https://docs.python.org/3.12/library/tabnanny.html#tabnanny.check>) · `ch_1af4545f9de1e7e028f8`

````text
tabnanny.check(file_or_dir)
tabnanny.check(file_or_dir)

If file_or_dir is a directory and not a symbolic link, then recursively
descend the directory tree named by file_or_dir , checking all .py files along the way.  If file_or_dir is an ordinary Python source file, it
is checked for whitespace related problems.  The diagnostic messages are
````

## 41 · bdb.Bdb.get_stack

Python 3.12 — Trong danh sách mà bdb.Bdb.get_stack trả về, mỗi phần tử gồm những gì và khung được gọi gần nhất nằm ở đâu?

Mỗi phần tử là (frame, lineno) và khung được gọi gần nhất ở cuối danh sách.

[Python 3.12](<https://docs.python.org/3.12/library/bdb.html#bdb.Bdb.get_stack>) · `ch_0dc12121b316f75e6e59`

````text
get_stack(f, t)
get_stack(f, t)

Return a list of (frame, lineno) tuples in a stack trace, and a size.

The most recently called frame is last in the list. The size is the number
of frames below the frame where the debugger was invoked.
````

## 42 · socketserver.BaseServer.fileno

Python 3.12 — socketserver.BaseServer.fileno() trả về loại giá trị nào và tương ứng với socket nào?

Phương thức trả mô tả tệp dạng số nguyên của socket mà máy chủ đang lắng nghe.

[Python 3.12](<https://docs.python.org/3.12/library/socketserver.html#socketserver.BaseServer.fileno>) · `ch_b15cdd2910bde28a1490`

````text
fileno()
fileno()

Return an integer file descriptor for the socket on which the server is
listening.  This function is most commonly passed to selectors , to
allow monitoring multiple servers in the same process.
````

## 43 · rlcompleter.Completer.complete

Trong Python 3.12, tham số state của rlcompleter.Completer.complete(text, state) được sử dụng như thế nào?

Khi readline gọi phương thức, state lần lượt nhận các giá trị 0, 1, 2, ... để trả về từng kết quả hoàn thành cho text. Khi hết kết quả, phương thức trả về None.

[Python 3.12](<https://docs.python.org/3.12/library/rlcompleter.html#rlcompleter.Completer.complete>) · `ch_c5dc1ab8343ebc103e85`

````text
complete(text, state)
complete(text, state)

Return the next possible completion for text .

When called by the readline module, this method is called
successively with state == 0, 1, 2, ... until the method returns None .
````

## 44 · wsgiref.util.guess_scheme

Trong Python 3.12, wsgiref.util.guess_scheme(environ) suy đoán giao thức bằng cách nào?

Hàm kiểm tra biến môi trường HTTPS trong environ. Nếu giá trị là "1", "yes" hoặc "on" thì hàm trả về "https", còn lại trả về "http".

[Python 3.12](<https://docs.python.org/3.12/library/wsgiref.html#wsgiref.util.guess_scheme>) · `ch_40993a6e3cc13ecdd51b`

````text
wsgiref.util.guess_scheme(environ)
This function is useful when creating a gateway that wraps CGI or a CGI-like
protocol such as FastCGI.  Typically, servers providing such protocols will
include a HTTPS variable with a value of “1”, “yes”, or “on” when a request
is received via SSL.  So, this function returns “https” if such a value is
````

[Python 3.12](<https://docs.python.org/3.12/library/wsgiref.html#wsgiref.util.guess_scheme>) · `ch_136028b33b7539e1aed7`

````text
wsgiref.util.guess_scheme(environ)
found, and “http” otherwise.
````

## 45 · xmlrpc.client.dumps

Trong Python 3.10, tham số allow_none của xmlrpc.client.dumps có giá trị mặc định là gì?

allow_none=False.

[Python 3.10](<https://docs.python.org/3.10/library/xmlrpc.client.html#xmlrpc.client.dumps>) · `ch_caa248483fd60928875f`

````text
xmlrpc.client.dumps(params, methodname=None, methodresponse=None, encoding=None, allow_none=False)
xmlrpc.client.dumps(params, methodname=None, methodresponse=None, encoding=None, allow_none=False)
````

## 46 · cmd.Cmd.onecmd

Trong Python 3.12, phương thức cmd.Cmd.onecmd(line) dùng để làm gì?

Phương thức diễn giải chuỗi lệnh như thể người dùng nhập tại dấu nhắc lệnh. Nếu có phương thức do_*() tương ứng thì gọi phương thức đó, nếu không thì gọi default(). Giá trị trả về là cờ cho biết trình thông dịch lệnh có nên dừng hay không.

[Python 3.12](<https://docs.python.org/3.12/library/cmd.html#cmd.Cmd.onecmd>) · `ch_242c82540cb2cc22d233`

````text
Cmd.onecmd(str)
Cmd.onecmd(str)

Interpret the argument as though it had been typed in response to the prompt.
This may be overridden, but should not normally need to be; see the precmd() and postcmd() methods for useful execution hooks.  The
return value is a flag indicating whether interpretation of commands by the
````

[Python 3.12](<https://docs.python.org/3.12/library/cmd.html#cmd.Cmd.onecmd>) · `ch_ed285d2c5f0815b03a90`

````text
Cmd.onecmd(str)
interpreter should stop.  If there is a do_*() method for the command str , the return value of that method is returned, otherwise the return value
from the default() method is returned.
````

Trong câu hỏi, `line` là chuỗi lệnh truyền theo vị trí. Tài liệu ghi chữ ký `Cmd.onecmd(str)`.

## 47 · msvcrt.kbhit

Trong Python 3.12 trên Windows, msvcrt.kbhit() trả về True trong trường hợp nào?

Trả về True khi có phím đang chờ được đọc.

[Python 3.12](<https://docs.python.org/3.12/library/msvcrt.html#msvcrt.kbhit>) · `ch_9168a773e2a59407a5a6`

````text
msvcrt.kbhit()
msvcrt.kbhit()

Return True if a keypress is waiting to be read.
````

## 48 · curses.isendwin

Trong Python 3.10, curses.isendwin() trả về True trong trường hợp nào?

Trả về True nếu endwin() đã được gọi, nghĩa là thư viện curses đã được giải khởi tạo.

[Python 3.10](<https://docs.python.org/3.10/library/curses.html#curses.isendwin>) · `ch_53b5d8381ffbb0007999`

````text
curses.isendwin()
curses.isendwin()

Return True if endwin() has been called (that is, the  curses library has
been deinitialized).
````
