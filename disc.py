"""Read the game partition of a local Xbox 360 XDVDFS image."""
import hashlib, shutil, struct, tempfile
from pathlib import Path, PureWindowsPath

MAGIC = b"MICROSOFT*XBOX*MEDIA"
SECTOR = 2048

def index(stream, size):
    def read(offset, length):
        if offset < 0 or offset + length > size:
            raise ValueError("iso")
        stream.seek(offset)
        data = stream.read(length)
        if len(data) != length:
            raise ValueError("iso")
        return data

    for base in (0, 0xFD90000, 0x2080000, 0x18300000, 0x30600):
        pos = base + 32 * SECTOR
        if pos + 28 <= size and read(pos, 20) == MAGIC:
            break
    else:
        raise ValueError("iso")
    files, visited, names = [], set(), set()
    budget = 64 << 20
    def directory(sector, length, parent):
        nonlocal budget
        budget -= length
        if sector in visited or budget < 0 or len(parent.parts)>24 or length>16<<20:
            raise ValueError("iso")
        visited.add(sector)
        data = read(base + sector * SECTOR, length)
        todo, seen = [0], set()
        while todo:
            i = todo.pop()
            if i in seen or i+14 > length or len(names)>=60000:
                raise ValueError("iso")
            seen.add(i)
            left,right,start,n,attr,k = struct.unpack_from("<HHIIBB", data,i)
            todo.extend(x*4 for x in (left,right) if x)
            if not k or i+14+k > length:
                raise ValueError("iso")
            name=data[i+14:i+14+k].decode("ascii")
            if (name.rstrip(" .")!=name or PureWindowsPath(name).is_reserved()
                or any(ord(c)<32 or c in '<>:"/\\|?*' for c in name)):
                raise ValueError("iso")
            path = parent/name
            key = str(path).lower()
            if key in names:
                raise ValueError("iso")
            names.add(key)
            if path.parts[0].lower() not in ("media","default.xex"):
                continue
            offset=base+start*SECTOR
            if n and offset+n>size:
                raise ValueError("iso")
            if attr & 16:
                if n:
                    directory(start,n,path)
            else:
                files.append((offset,n,path))
    directory(*struct.unpack("<II",read(pos+20,8)),Path())
    if not any(len(p.parts)>1 and p.parts[0].lower()=="media" for _,_,p in files):
        raise ValueError("missing")
    return sorted(files)

def extract(image, root, verifier, progress):
    stat=image.stat()
    key=hashlib.sha256(str((str(image),stat.st_size,stat.st_mtime_ns)).encode()).hexdigest()[:24]
    dest=root/"Images"/key
    if dest.exists():
        if verifier.inspect(dest)!="ok":
            raise ValueError("cache")
        return dest
    with image.open("rb") as src:
        files=index(src,stat.st_size)
        exe=next(((o,n) for o,n,p in files if str(p).lower()=="default.xex"),None)
        if not exe:
            raise ValueError("missing")
        src.seek(exe[0])
        if exe[1]!=verifier.EXECUTABLE_SIZE or hashlib.sha256(src.read(exe[1])).hexdigest()!=verifier.EXECUTABLE_SHA256:
            raise ValueError("unsupported")
        total=sum(n for _,n,_ in files)
        if total>stat.st_size:
            raise ValueError("iso")
        dest.parent.mkdir(parents=True,exist_ok=True)
        if shutil.disk_usage(dest.parent).free<total+(128<<20):
            raise ValueError("space")
        with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
            stage=Path(tmp)/"data"
            done=0
            for offset,n,path in files:
                out=stage/path
                out.parent.mkdir(parents=True,exist_ok=True)
                src.seek(offset)
                with out.open("xb") as dst:
                    while n:
                        block=src.read(min(n,4<<20))
                        if not block:
                            raise ValueError("iso")
                        dst.write(block)
                        n-=len(block)
                        done+=len(block)
                        progress(done*100//total)
            if verifier.inspect(stage)!="ok":
                raise ValueError("unsupported")
            stage.rename(dest)
    return dest
