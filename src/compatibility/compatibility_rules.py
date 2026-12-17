"""Version rules backed by official Python change notes; no network needed."""
from dataclasses import dataclass


TARGETS = ("3.10", "3.11", "3.12")


@dataclass(frozen=True)
class CompatibilityRule:
    rule_id: str
    symbol: str
    minimum_version: str | None
    documentation_url: str
    suggestion: str
    keyword: str | None = None
    removed_in: str | None = None
    positional_number: int | None = None
    parameters: tuple[str, ...] = ()
    rejected_types: tuple[type, ...] = ()
    category: str = "api"

    def applies_to(self, target):
        if self.removed_in:
            return TARGETS.index(target) >= TARGETS.index(self.removed_in)
        return TARGETS.index(target) < TARGETS.index(self.minimum_version)

    def message(self, target):
        if self.category == "syntax":
            return f"Cú pháp {self.symbol} cần Python {self.minimum_version} trở lên. Đích đã chọn là Python {target}."
        if self.removed_in:
            if self.rejected_types:
                types = " hoặc ".join(kind.__name__ for kind in self.rejected_types)
                parameters = ", ".join(self.parameters)
                return (f"Từ Python {self.removed_in}, {self.symbol}() gây TypeError "
                        f"khi tham số {parameters} nhận kiểu {types}.")
            if self.keyword:
                return f"Tham số {self.keyword} của {self.symbol} đã bị gỡ từ Python {self.removed_in}."
            return f"{self.symbol} đã bị gỡ khỏi thư viện chuẩn từ Python {self.removed_in}."
        subject = f"{self.symbol} nhận tham số {self.keyword}" if self.keyword else self.symbol
        return f"{subject} từ Python {self.minimum_version}; chưa có trong Python {target}."


API_RULES = (
    CompatibilityRule("PY-MATH-SUMPROD", "math.sumprod", "3.12",
                      "https://docs.python.org/3.12/library/math.html#math.sumprod",
                      "Nếu dùng sum và zip(strict=True), hãy kiểm tra sai số và kiểu dữ liệu."),
    CompatibilityRule("PY-ITERTOOLS-BATCHED", "itertools.batched", "3.12",
                      "https://docs.python.org/3.12/library/itertools.html#itertools.batched",
                      "Có thể chia nhóm bằng itertools.islice và giữ nhóm cuối ngắn hơn."),
    CompatibilityRule("PY-PATH-WALK", "pathlib.Path.walk", "3.12",
                      "https://docs.python.org/3.12/library/pathlib.html#pathlib.Path.walk",
                      "Có thể dùng os.walk và chuyển đường dẫn về Path khi cần."),
    CompatibilityRule("PY-PATH-IS-JUNCTION", "pathlib.Path.is_junction", "3.12",
                      "https://docs.python.org/3.12/library/pathlib.html#pathlib.Path.is_junction",
                      "Dùng Python 3.12 trở lên hoặc kiểm tra API bằng hasattr trước khi dùng."),
    CompatibilityRule("PY-TYPING-OVERRIDE", "typing.override", "3.12",
                      "https://docs.python.org/3.12/library/typing.html#typing.override",
                      "Có thể dùng typing_extensions.override nếu đã cài phiên bản phù hợp."),
    CompatibilityRule("PY-TYPES-ORIGINAL-BASES", "types.get_original_bases", "3.12",
                      "https://docs.python.org/3.12/library/types.html#types.get_original_bases",
                      "Dùng Python 3.12 trở lên hoặc kiểm tra API bằng hasattr trước khi dùng."),
    CompatibilityRule("PY-ASYNCIO-EAGER-FACTORY", "asyncio.eager_task_factory", "3.12",
                      "https://docs.python.org/3.12/library/asyncio-task.html#asyncio.eager_task_factory",
                      "Dùng Python 3.12 trở lên hoặc kiểm tra API bằng hasattr trước khi dùng."),
    CompatibilityRule("PY-ASYNCIO-CREATE-EAGER-FACTORY", "asyncio.create_eager_task_factory", "3.12",
                      "https://docs.python.org/3.12/library/asyncio-task.html#asyncio.create_eager_task_factory",
                      "Dùng Python 3.12 trở lên hoặc kiểm tra API bằng hasattr trước khi dùng."),
    CompatibilityRule("PY-SYS-EXCEPTION", "sys.exception", "3.11",
                      "https://docs.python.org/3.11/library/sys.html#sys.exception",
                      "Trong khối except có thể dùng sys.exc_info()[1]."),
    CompatibilityRule("PY-TYPING-SELF", "typing.Self", "3.11",
                      "https://docs.python.org/3.11/library/typing.html#typing.Self",
                      "Có thể dùng typing_extensions.Self nếu đã cài phiên bản phù hợp."),
    CompatibilityRule("PY-ENUM-STRENUM", "enum.StrEnum", "3.11",
                      "https://docs.python.org/3.11/library/enum.html#enum.StrEnum",
                      "Dùng Python 3.11 trở lên hoặc kiểm tra API bằng hasattr trước khi dùng."),
    CompatibilityRule("PY-DATETIME-UTC", "datetime.UTC", "3.11",
                      "https://docs.python.org/3.11/library/datetime.html#datetime.UTC",
                      "Dùng datetime.timezone.utc cho phiên bản cũ."),
    CompatibilityRule("PY-PATH-RGLOB-CASE", "pathlib.Path.rglob", "3.12",
                      "https://docs.python.org/3.12/library/pathlib.html#pathlib.Path.rglob",
                      "Dùng Python 3.12 trở lên hoặc tự lọc kết quả theo yêu cầu phân biệt hoa/thường.",
                      "case_sensitive"),
    CompatibilityRule("PY-PATH-GLOB-CASE", "pathlib.Path.glob", "3.12",
                      "https://docs.python.org/3.12/library/pathlib.html#pathlib.Path.glob",
                      "Dùng Python 3.12 trở lên hoặc tự lọc kết quả theo yêu cầu phân biệt hoa/thường.",
                      "case_sensitive"),
    CompatibilityRule("PY-TOMLLIB", "tomllib", "3.11",
                      "https://docs.python.org/3.11/library/tomllib.html",
                      "Dùng Python 3.11 trở lên hoặc cấu hình thư viện TOML thay thế cho Python 3.10."),
    CompatibilityRule("PY-ASYNCIO-TASKGROUP", "asyncio.TaskGroup", "3.11",
                      "https://docs.python.org/3.11/library/asyncio-task.html#asyncio.TaskGroup",
                      "Dùng Python 3.11 trở lên hoặc thiết kế lại việc quản lý và hủy nhóm task."),
    CompatibilityRule("PY-ASYNCIO-TIMEOUT", "asyncio.timeout", "3.11",
                      "https://docs.python.org/3.11/library/asyncio-task.html#asyncio.timeout",
                      "Dùng Python 3.11 trở lên; nếu chuyển sang wait_for, cần xét lại phạm vi hủy task."),
    CompatibilityRule("PY-ASYNCIO-TIMEOUT-AT", "asyncio.timeout_at", "3.11",
                      "https://docs.python.org/3.11/library/asyncio-task.html#asyncio.timeout_at",
                      "Dùng Python 3.11 trở lên hoặc xử lý deadline và hủy task bằng API phù hợp."),
    CompatibilityRule("PY-ASYNCIO-RUNNER", "asyncio.Runner", "3.11",
                      "https://docs.python.org/3.11/library/asyncio-runner.html#asyncio.Runner",
                      "Dùng Python 3.11 trở lên hoặc quản lý vòng đời event loop bằng API cũ."),
    CompatibilityRule("PY-CONTEXTLIB-CHDIR", "contextlib.chdir", "3.11",
                      "https://docs.python.org/3.11/library/contextlib.html#contextlib.chdir",
                      "Dùng Python 3.11 trở lên hoặc tự quản lý đổi và khôi phục thư mục làm việc."),
    CompatibilityRule("PY-MATH-CBRT", "math.cbrt", "3.11",
                      "https://docs.python.org/3.11/library/math.html#math.cbrt",
                      "Dùng Python 3.11 trở lên hoặc chọn cách tính căn bậc ba có xử lý số âm và sai số."),
    CompatibilityRule("PY-MATH-EXP2", "math.exp2", "3.11",
                      "https://docs.python.org/3.11/library/math.html#math.exp2",
                      "Dùng Python 3.11 trở lên hoặc đối chiếu yêu cầu số học khi thay bằng lũy thừa cơ số 2."),
    CompatibilityRule("PY-INSPECT-GETARGSPEC", "inspect.getargspec", None,
                      "https://docs.python.org/3.11/whatsnew/3.11.html#removed",
                      "Dùng inspect.signature hoặc chuyển sang cấu trúc kết quả của inspect.getfullargspec.",
                      removed_in="3.11"),
    CompatibilityRule("PY-INSPECT-FORMATARGSPEC", "inspect.formatargspec", None,
                      "https://docs.python.org/3.11/whatsnew/3.11.html#removed",
                      "Dùng str(inspect.signature(func)) để hiển thị chữ ký của hàm.",
                      removed_in="3.11"),
    CompatibilityRule("PY-CONFIGPARSER-SAFE", "configparser.SafeConfigParser", None,
                      "https://docs.python.org/3.12/whatsnew/3.12.html#configparser",
                      "Dùng configparser.ConfigParser.", removed_in="3.12"),
    CompatibilityRule("PY-ASYNCHAT-REMOVED", "asynchat", None,
                      "https://docs.python.org/3.12/whatsnew/3.12.html#asynchat-and-asyncore",
                      "Chuyển phần xử lý kết nối sang asyncio.", removed_in="3.12"),
    CompatibilityRule("PY-ASYNCORE-REMOVED", "asyncore", None,
                      "https://docs.python.org/3.12/whatsnew/3.12.html#asynchat-and-asyncore",
                      "Chuyển phần xử lý kết nối sang asyncio.", removed_in="3.12"),
    CompatibilityRule("PY-RANDOM-SHUFFLE-RANDOM", "random.shuffle", None,
                      "https://docs.python.org/3.11/library/random.html#random.shuffle",
                      "Bỏ tham số nếu dùng bộ sinh mặc định. Với callback tùy chỉnh, dùng thuật toán "
                      "trộn hỗ trợ callback và kiểm tra lại kết quả.",
                      keyword="random", removed_in="3.11", positional_number=2),
    CompatibilityRule("PY-IMP-REMOVED", "imp", None,
                      "https://docs.python.org/3.12/whatsnew/3.12.html#imp",
                      "Đối chiếu bảng chuyển đổi để chọn API tương ứng trong importlib hoặc types.",
                      removed_in="3.12"),
    CompatibilityRule("PY-IMPORTLIB-FINDER", "importlib.abc.Finder", None,
                      "https://docs.python.org/3.12/whatsnew/3.12.html#importlib",
                      "Chọn importlib.abc.MetaPathFinder hoặc PathEntryFinder theo vị trí đăng ký finder.",
                      removed_in="3.12"),
    CompatibilityRule("PY-PKGUTIL-IMPIMPORTER", "pkgutil.ImpImporter", None,
                      "https://docs.python.org/3.12/whatsnew/3.12.html#importlib",
                      "Xem importlib.machinery.FileFinder và chuyển phần tìm module sang find_spec().",
                      removed_in="3.12"),
    CompatibilityRule("PY-PKGUTIL-IMPLOADER", "pkgutil.ImpLoader", None,
                      "https://docs.python.org/3.12/whatsnew/3.12.html#importlib",
                      "Chọn loader trong importlib.machinery phù hợp với loại module cần nạp.",
                      removed_in="3.12"),
    CompatibilityRule("PY-RANDOM-SAMPLE-SET", "random.sample", None,
                      "https://docs.python.org/3.11/library/random.html#random.sample",
                      "Chuyển tập hợp thành list hoặc tuple trước khi lấy mẫu. Nếu cần thứ tự ổn định, "
                      "có thể dùng sorted() khi các phần tử so sánh được.",
                      removed_in="3.11", parameters=("population",), rejected_types=(set, frozenset)),
    CompatibilityRule("PY-RANDOM-SEED-TYPE", "random.seed", None,
                      "https://docs.python.org/3.11/library/random.html#random.seed",
                      "Dùng seed kiểu int, float, str, bytes, bytearray hoặc None. Nếu cần tái lập kết quả, "
                      "chọn cách biểu diễn seed ổn định và kiểm tra lại chuỗi sinh ra.",
                      removed_in="3.11", parameters=("a",), rejected_types=(tuple, frozenset)),
    CompatibilityRule("PY-RANDOM-RANDRANGE-FLOAT", "random.randrange", None,
                      "https://docs.python.org/3.12/library/random.html#random.randrange",
                      "Dùng số nguyên, như 10 thay cho 10.0. Với số có phần lẻ, "
                      "chọn quy tắc làm tròn phù hợp với khoảng muốn lấy mẫu.",
                      removed_in="3.12", parameters=("start", "stop", "step"), rejected_types=(float,)),
)

SYNTAX_RULES = (
    CompatibilityRule("PY-SYNTAX-EXCEPT-STAR", "except*", "3.11",
                      "https://docs.python.org/3.11/whatsnew/3.11.html#pep-654-exception-groups-and-except",
                      "Dùng Python 3.11 trở lên hoặc thiết kế lại cách xử lý nhóm ngoại lệ.",
                      category="syntax"),
    CompatibilityRule("PY-SYNTAX-SUBSCRIPT-UNPACK", "giải nén * trong chỉ mục", "3.11",
                      "https://peps.python.org/pep-0646/#change-1-star-expressions-in-indexes",
                      "Với chỉ mục gồm các giá trị, tạo tuple tường minh như obj[(*items,)]. "
                      "Với chú thích kiểu, xem Unpack trong typing_extensions.",
                      category="syntax"),
    CompatibilityRule("PY-SYNTAX-VARARG-UNPACK", "*args: *Ts", "3.11",
                      "https://peps.python.org/pep-0646/#change-2-args-as-a-typevartuple",
                      "Dùng cú pháp Unpack[Ts] với typing_extensions nếu cần hỗ trợ Python 3.10.",
                      category="syntax"),
    CompatibilityRule("PY-SYNTAX-TYPE-ALIAS", "câu lệnh type", "3.12",
                      "https://docs.python.org/3.12/whatsnew/3.12.html#pep-695-type-parameter-syntax",
                      "Dùng Python 3.12 trở lên hoặc chuyển alias sang khai báo với typing.TypeAlias. "
                      "Kiểm tra biểu thức tham chiếu về sau khi chuyển.",
                      category="syntax"),
    CompatibilityRule("PY-SYNTAX-TYPE-PARAMETERS", "danh sách tham số kiểu trên hàm hoặc lớp", "3.12",
                      "https://docs.python.org/3.12/whatsnew/3.12.html#pep-695-type-parameter-syntax",
                      "Dùng Python 3.12 trở lên hoặc khai báo TypeVar riêng và dùng Generic cho lớp.",
                      category="syntax"),
)

RULES = API_RULES + SYNTAX_RULES
RGLOB_DOC = API_RULES[0].documentation_url
