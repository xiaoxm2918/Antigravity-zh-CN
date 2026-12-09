"""Windows 独立桌面版 Antigravity 的离线简中资源包管理器。"""
import argparse
from contextlib import contextmanager
import ctypes
from ctypes import wintypes
import hashlib
import io
import json
import mmap
import msvcrt
import os
from pathlib import Path
import re
import struct
import subprocess
import sys
import tempfile
import zipfile


HERE = Path(__file__).resolve().parent
MARK = b'/* antigravity-local-zh-CN */'
PRELOAD = 'dist/preload.js'
FUSE = b'dL7pKGdnNz796PbbjQWNKmHXBZaB9tsX'


def require(condition, explanation):
    if not condition:
        raise ValueError(explanation)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def unique_pairs(pairs):
    obj = dict(pairs)
    require(len(obj) == len(pairs), 'JSON 中有重复键。')
    return obj


def read_json(path):
    return json.loads(path.read_text(encoding='utf-8-sig'), object_pairs_hook=unique_pairs)


def json_bytes(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(',', ':')).encode('utf-8')


class Asar:
    def __init__(self, raw):
        first, size, inner, text = struct.unpack_from('<4I', raw)
        require(first == 4 and size == inner + 4 and inner == 4 + (text + 3) // 4 * 4
                and len(raw) >= 8 + size, '无法识别应用资源包头。')
        self.header = json.loads(raw[16:16 + text], object_pairs_hook=unique_pairs)
        self.body = raw[8 + size:]

    def entry(self, name):
        node = self.header
        for part in name.split('/'):
            node = node['files'][part]
        return node

    def get(self, name):
        node = self.entry(name)
        offset, size = int(node['offset']), node['size']
        require(offset >= 0 and 0 <= size <= len(self.body) - offset, f'无效的文件范围 {name}')
        data = self.body[offset:offset + size]
        integ = node['integrity']
        require(integ['algorithm'] == 'SHA256' and sha(data) == integ['hash'],
                f'文件校验失败 {name}')
        return data

    def with_changes(self, changes):
        # Preserve the entire original payload, all external file records and their attributes.
        body = bytearray(self.body)
        for name, data in changes.items():
            node = self.entry(name)
            block_size = node['integrity']['blockSize']
            require(block_size > 0, '无法识别分块大小。')
            node.update(size=len(data), offset=str(len(body)))
            node['integrity'].update(hash=sha(data), blocks=[
                sha(data[i:i + block_size]) for i in range(0, len(data), block_size)
            ])
            body.extend(data)
        header = json_bytes(self.header)
        padded = (len(header) + 3) // 4 * 4
        prefix = struct.pack('<4I', 4, padded + 8, padded + 4, len(header))
        raw = prefix + header.ljust(padded, b'\0') + body
        checked = Asar(raw)
        require(all(checked.get(k) == v for k, v in changes.items()), '生成后的中文资源校验失败。')
        return raw


def frontend_hash(path):
    # Read the embedded web asset ZIP without running the language server.
    with path.open('rb') as stream, mmap.mmap(stream.fileno(), 0, access=mmap.ACCESS_READ) as buf:
        end = len(buf)
        while (end := buf.rfind(b'PK\x05\x06', 0, end)) >= 0:
            if end + 22 > len(buf):
                continue
            _, disk, directory_disk, count, total, size, offset, comment = struct.unpack_from('<4s4H2IH', buf, end)
            start = end - size - offset
            if (disk or directory_disk or count != total or start < 0 or
                    buf[start:start + 4] != b'PK\x03\x04' or end + 22 + comment > len(buf)):
                continue
            with zipfile.ZipFile(io.BytesIO(buf[start:end + 22 + comment])) as archive:
                if 'main.js' in archive.namelist():
                    return sha(archive.read('main.js'))
    raise ValueError('未识别新版界面资源布局。')


def verify_exe(exe, version):
    lib = ctypes.windll.version
    length = lib.GetFileVersionInfoSizeW(str(exe), None)
    data = ctypes.create_string_buffer(length)
    require(length and lib.GetFileVersionInfoW(str(exe), 0, length, data), '读不到应用版本。')
    ptr, count = ctypes.c_void_p(), ctypes.c_uint()
    require(lib.VerQueryValueW(data, '\\', ctypes.byref(ptr), ctypes.byref(count)), '缺少应用版本信息。')
    info = ctypes.cast(ptr, ctypes.POINTER(ctypes.c_uint32))
    exe_version = f'{info[2] >> 16}.{info[2] & 65535}.{info[3] >> 16}'
    require(exe_version == version, f'程序版本 {exe_version} 与资源版本 {version} 不一致，请等待官方更新完成。')


def verify_format(exe):
    with exe.open('rb') as stream, mmap.mmap(stream.fileno(), 0, access=mmap.ACCESS_READ) as buf:
        pos = buf.find(FUSE)
        i = pos + len(FUSE)
        require(pos >= 0 and buf[i] == 1 and buf[i + 1] >= 5 and buf[i + 6] == ord('0'),
                '新版程序未使用已验证的语言资源加载方式。')


def version_of(archive):
    pkg = json.loads(archive.get('package.json'))
    require(pkg['name'] == 'antigravity' and pkg['main'] == 'dist/main.js'
            and re.fullmatch(r'\d+\.\d+\.\d+', pkg['version']), '目标不是支持的 Antigravity 桌面版。')
    return pkg['version']


def profile_data(archive, app, native):
    names = sorted(set(native) | {PRELOAD, 'dist/utils.js', 'dist/main.js', 'dist/constants.js'})
    return dict(shell={n: sha(archive.get(n)) for n in names},
                frontend=frontend_hash(app / 'resources/bin/language_server.exe'))


def load_dictionary():
    words = {}
    for fname in ('dictionary.json', 'supplement.json', 'custom.json'):
        values = read_json(HERE / fname)
        require(isinstance(values, dict) and all(isinstance(k, str) and k.strip()
                and isinstance(v, str) and v.strip() for k, v in values.items()), f'{fname} 需要英文到中文的键值对。')
        words.update(values)
    return words


def build(original, app):
    archive = Asar(original)
    version = version_of(archive)
    verify_format(app / 'Antigravity.exe')
    require(MARK not in archive.get(PRELOAD), '发现已有本地补丁，请使用与之配套的还原记录。')
    rules = read_json(HERE / 'native.json')
    profiles = read_json(HERE / 'compatibility.json')
    observed = profile_data(archive, app, rules)
    compatible = any(version.split('.')[0] == p['version'].split('.')[0] and
                     observed['frontend'] == p['frontend'] and observed['shell'] == p['shell']
                     for p in profiles)
    require(compatible, '此版本的界面或程序模块已变化。请保留当前版本，待维护包适配后再安装。')
    words = load_dictionary()
    runtime = (HERE / 'ui.js').read_text(encoding='utf-8-sig')
    token = '__ANTIGRAVITY_DICTIONARY_JSON__'
    require(runtime.count(token) == 1, '界面翻译模板不完整。')
    # JSON.parse avoids object-literal prototype semantics, even for a custom key.
    literal = 'JSON.parse(' + json.dumps(json_bytes(words).decode(), ensure_ascii=True) + ')'
    changes = {PRELOAD: archive.get(PRELOAD) + b'\n;' + MARK + b'\n' +
               runtime.replace(token, literal).encode() + b'\n'}
    for name, pairs in rules.items():
        data = archive.get(name).decode()
        for old, new in pairs:
            candidates = old if isinstance(old, list) else [old]
            matched = [c for c in candidates if data.count(c) == 1]
            require(len(matched) == 1, f'原生菜单文字已变化 {name} / {candidates[0][:55]}')
            data = data.replace(matched[0], new, 1)
        changes[name] = data.encode()
    return archive.with_changes(changes), len(words)


@contextmanager
def temporary_file(directory, data):
    with tempfile.NamedTemporaryFile(prefix='.agy-zh-', dir=directory, delete=False) as stream:
        tmp = Path(stream.name)
        try:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        except BaseException:
            stream.close()
            tmp.unlink(missing_ok=True)
            raise
    try:
        yield tmp
    finally:
        tmp.unlink(missing_ok=True)


def save_once(path, data):
    if not path.exists():
        with temporary_file(path.parent, data) as tmp:
            os.rename(tmp, path)
    require(path.read_bytes() == data, f'已有记录和预期不一致 {path.name}')


@contextmanager
def locked(directory):
    directory.mkdir(parents=True, exist_ok=True)
    with (directory / 'operation.lock').open('a+b') as lock:
        lock.seek(0)
        msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        try:
            yield
        finally:
            lock.seek(0)
            msvcrt.locking(lock.fileno(), msvcrt.LK_UNLCK, 1)


def ensure_closed():
    class ProcessEntry(ctypes.Structure):
        _fields_ = [('size', wintypes.DWORD), ('usage', wintypes.DWORD),
                    ('pid', wintypes.DWORD), ('heap', ctypes.c_size_t),
                    ('module', wintypes.DWORD), ('threads', wintypes.DWORD),
                    ('parent', wintypes.DWORD), ('priority', wintypes.LONG),
                    ('flags', wintypes.DWORD), ('name', wintypes.WCHAR * 260)]
    api = ctypes.WinDLL('kernel32', use_last_error=True)
    api.CreateToolhelp32Snapshot.restype = wintypes.HANDLE
    snapshot = api.CreateToolhelp32Snapshot(2, 0)
    require(snapshot != wintypes.HANDLE(-1).value, '无法确认应用是否已退出。')
    handle = wintypes.HANDLE(snapshot)
    entry = ProcessEntry()
    entry.size = ctypes.sizeof(entry)
    try:
        found = api.Process32FirstW(handle, ctypes.byref(entry))
        require(found, '无法读取当前运行状态。')
        while found:
            require(entry.name.lower() != 'antigravity.exe',
                    '请先通过托盘完全退出 Antigravity，再执行此操作。')
            found = api.Process32NextW(handle, ctypes.byref(entry))
        require(ctypes.get_last_error() == 18, '读取运行状态时遇到错误。')
    finally:
        api.CloseHandle(handle)


def manage(action, app, directory):
    target = app / 'resources/app.asar'
    exe = app / 'Antigravity.exe'
    raw = target.read_bytes()
    current = sha(raw)
    archive = Asar(raw)
    version = version_of(archive)
    verify_exe(exe, version)
    receipt = directory / (current + '.json')
    original = raw
    patched = MARK in archive.get(PRELOAD)
    print(f'Antigravity {version}  |  {app}')
    if patched:
        require(receipt.is_file(), '发现汉化，但未找到对应的备份记录。请找回备份目录。')
        rec = read_json(receipt)
        require(rec['patched'] == current and rec['version'] == version and
                re.fullmatch(r'[a-f0-9]{64}', rec['original']), '汉化记录损坏。')
        original = (directory / (rec['original'] + '.asar')).read_bytes()
        require(sha(original) == rec['original'] and version_of(Asar(original)) == version,
                '备份与当前版本不匹配。')
    if action == 'inspect':
        print(json.dumps(dict(version=version, **profile_data(Asar(original), app, read_json(HERE / 'native.json'))),
                         indent=2))
        return
    if action == 'restore':
        if not patched:
            print('当前资源没有本汉化包标记，无需还原。')
            return
        desired = original
    else:
        desired, size = build(original, app)
        print(f'词库 {size} 条。' + ('当前为本包汉化版本。' if patched else '当前为未应用本包的版本。'))
        if action == 'status':
            print('兼容性检查通过。' + ('词库有改动，可重新应用。' if patched and desired != raw else ''))
            return
        if raw == desired:
            print('已是当前词库，无需再次写入。')
            return
    ensure_closed()
    with temporary_file(target.parent, desired) as tmp:
        require(tmp.read_bytes() == desired, '安装暂存文件校验失败。')
        if action == 'install':
            base, new = sha(original), sha(desired)
            save_once(directory / (base + '.asar'), original)
            save_once(directory / (new + '.json'), json_bytes(dict(version=version, original=base, patched=new)))
        verify_exe(exe, version)
        ensure_closed()
        require(sha(target.read_bytes()) == current, '安装文件刚刚发生变化，请稍后重试。')
        os.replace(tmp, target)
    require(sha(target.read_bytes()) == sha(desired), '写入后资源再次发生变化，请检查官方更新状态。')
    print('已还原安装前的同版本资源。' if action == 'restore' else '已应用汉化，下次启动即可使用。')
    print(f'备份目录  {directory}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', nargs='?', default='menu', choices=['menu', 'status', 'install', 'restore', 'inspect', 'launch'])
    parser.add_argument('--app-dir', type=Path)
    parser.add_argument('--state-dir', type=Path)
    args = parser.parse_args()
    local = Path(os.environ['LOCALAPPDATA'])
    candidates = [local / 'Programs/antigravity', Path.home() / 'AppData/Local/Programs/antigravity',
                  Path(os.environ.get('ProgramFiles', 'C:/Program Files')) / 'Antigravity']
    app = (args.app_dir or next((p for p in candidates if (p / 'Antigravity.exe').is_file()), candidates[0])).resolve()
    root = args.state_dir or local / 'Antigravity-zh-CN/backups'
    directory = root / sha(str(app).casefold().encode())[:16]
    action = args.action
    if action == 'launch':
        try:
            with locked(directory):
                manage('install', app, directory)
        except (OSError, KeyError, ValueError, struct.error, zipfile.BadZipFile, subprocess.SubprocessError) as error:
            print(f'此次跳过汉化，直接打开已安装的 Antigravity。\n{error}', flush=True)
        subprocess.Popen([str(app / 'Antigravity.exe')], cwd=app, close_fds=True)
        return
    if action == 'menu':
        print('Antigravity 简体中文维护工具\n1  安装或更新汉化\n2  检查版本和汉化状态\n3  还原当前版本\n0  退出')
        choice = input('请选择 [0–3]  ').strip()
        if choice in ('', '0'):
            return
        require(choice in ('1','2','3'), '请选择菜单中的数字。')
        action = {'1':'install', '2':'status', '3':'restore'}[choice]
    if action in ('status', 'inspect'):
        manage(action, app, directory)
    else:
        with locked(directory):
            manage(action, app, directory)


if __name__ == '__main__':
    try:
        main()
    except (OSError, KeyError, ValueError, struct.error, zipfile.BadZipFile, subprocess.SubprocessError) as error:
        print(f'操作未完成  {error}', file=sys.stderr)
        sys.exit(1)
