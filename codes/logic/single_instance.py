"""同一用户下只允许一个 Tagdox 主程序操作配置和文件。"""
import errno
import msvcrt
from pathlib import Path
from tempfile import gettempdir


def acquire_instance_lock():
    """成功时返回需保留至进程退出的文件对象，已有实例持锁时返回 None。"""
    lock_file = (Path(gettempdir()) / 'tagdox.lock').open('a+b')
    try:
        lock_file.seek(0)
        # Windows 允许锁定位于文件末尾之外的字节，无需写入或删除锁文件。
        msvcrt.locking(lock_file.fileno(), msvcrt.LK_NBLCK, 1)
    except OSError as exc:
        lock_file.close()
        if exc.errno == errno.EACCES:
            return None
        raise
    return lock_file
