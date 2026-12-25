from pathlib import Path
import sys
import hashlib, os, shutil, tempfile, urllib.request, zipfile

NAME='bb-recomp-0.1.0-alpha.1-windows-x64'
URL='https://github.com/RealAmethyst/BakuganBB-recomp/releases/download/v0.1.0-alpha.1/'+NAME+'.zip'
SHA='020d1291fb5744b5c24c9d256eb0ed35f4587ebf664ebdddd95004eebb11d3ea'
def install(home,package):
    home.mkdir(exist_ok=True,parents=True)
    target=home/NAME
    with tempfile.TemporaryDirectory(dir=home) as tmp:
        tmp=Path(tmp)
        local=package/(NAME+'.zip')
        if getattr(sys,'frozen',False):
            archive=Path(sys._MEIPASS)/'bb.zip'
        elif local.is_file():
            archive=local
        else:
            archive=tmp/'download'
            with urllib.request.urlopen(URL,timeout=45) as src,archive.open('wb') as out:
                shutil.copyfileobj(src,out)
        if hashlib.sha256(archive.read_bytes()).hexdigest()!=SHA:
            raise ValueError('BB Recomp ZIP SHA-256 mismatch')
        with zipfile.ZipFile(archive) as z:
            z.extractall(tmp)
        folder=tmp/NAME
        if (folder/'user-data').exists() or (folder/'game-data.json').exists():
            raise ValueError('Unexpected profile')
        plugin=(Path(sys._MEIPASS) if getattr(sys,'frozen',False) else package)/'rexgpu-xenos.dll'
        shutil.copyfile(plugin,folder/'bin/rexgpu-xenos.dll')
        folder.rename(target)
        import importlib
        importlib.invalidate_caches()
    return target

