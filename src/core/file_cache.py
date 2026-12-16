"""Cache content hashes while the filesystem reports the same file revision."""
import hashlib
import os
from collections import OrderedDict
from pathlib import Path
from threading import Lock


if os.name == "nt":
    import ctypes
    import msvcrt

    class _FileBasicInfo(ctypes.Structure):
        _fields_ = [(name, ctypes.c_longlong) for name in
                    ("creation", "access", "write", "change")] + [("attributes", ctypes.c_ulong)]

    _get_info = ctypes.WinDLL("kernel32", use_last_error=True).GetFileInformationByHandleEx
    _get_info.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_void_p, ctypes.c_ulong]
    _get_info.restype = ctypes.c_int
    _device_control = ctypes.WinDLL("kernel32", use_last_error=True).DeviceIoControl
    _device_control.argtypes = [ctypes.c_void_p, ctypes.c_ulong, ctypes.c_void_p, ctypes.c_ulong,
                               ctypes.c_void_p, ctypes.c_ulong, ctypes.c_void_p, ctypes.c_void_p]
    _device_control.restype = ctypes.c_int


def _signature(stream):
    # POSIX timestamps can stay equal across same-tick edits, and stat
    # does not expose a portable change sequence for the opened file.
    if os.name != "nt":
        return None

    stat = os.fstat(stream.fileno())
    handle = msvcrt.get_osfhandle(stream.fileno())
    info = _FileBasicInfo()
    if not _get_info(handle, 0, ctypes.byref(info), ctypes.sizeof(info)) or info.change <= 0:
        return None

    # The NTFS journal sequence detects same-tick writes even if the mtime
    # is restored. Filesystems without a recorded sequence rehash.
    data = ctypes.create_string_buffer(4096)
    returned = ctypes.c_ulong()
    if not _device_control(handle, 0x900EB, None, 0, data, len(data), ctypes.byref(returned), None):
        return None
    if returned.value < 32 or int.from_bytes(data.raw[4:6], "little") != 2:
        return None
    usn = int.from_bytes(data.raw[24:32], "little", signed=True)
    if usn <= 0:
        return None
    return stat.st_dev, stat.st_ino, stat.st_size, stat.st_mtime_ns, (info.change, usn)


_hashes = OrderedDict()
_lock = Lock()


def cached_file_hash(path):
    """Read no content on a hit; fall back to hashing if revision is unavailable."""
    path = Path(path).resolve()
    with _lock, path.open("rb") as stream:
        before = _signature(stream)
        previous = _hashes.get(path)
        if before is not None and previous is not None and previous[0] == before:
            _hashes.move_to_end(path)
            return previous[1]
        value = hashlib.file_digest(stream, "sha256").hexdigest()
        if before is not None and before == _signature(stream):
            _hashes[path] = (before, value)
            _hashes.move_to_end(path)
            if len(_hashes) > 16:
                _hashes.popitem(last=False)
        else:
            _hashes.pop(path, None)
        return value
