"""Clean-room execution in a disposable copy, using an independent uv environment."""
from hashlib import sha256
import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
from zipfile import ZipFile
from common import ROOT, R, save

docs=["analysis_log.md","decision_log.md","sources.md","run_metadata.md","model_call_log.md","initial_prompt.txt"]
rows=[]
with TemporaryDirectory(prefix="lego-reproduction-") as temp:
    isolated=Path(temp)
    for folder in ["src","data/raw","data/derived","results"]:
        (isolated/folder).mkdir(parents=True,exist_ok=True)
    for path in [*ROOT.glob("src/*.py"),*ROOT.glob("data/raw/*.csv"),ROOT/"uv.lock",ROOT/"pyproject.toml",
                 *(R/name for name in docs)]:
        shutil.copyfile(path,isolated/path.relative_to(ROOT))
    env={**os.environ,"OPENBLAS_NUM_THREADS":"1","MPLCONFIGDIR":str(isolated/".mpl-cache")}
    env.pop("VIRTUAL_ENV",None);env.pop("UV_PROJECT_ENVIRONMENT",None)
    for script in sorted((isolated/"src").glob("0[1-6]_*.py")):
        with (isolated/(script.stem+".log")).open("w+",encoding="utf8") as log:
            run=subprocess.run(["uv","run","python",str(script.relative_to(isolated))],cwd=isolated,
                               env=env,stdout=log,stderr=subprocess.STDOUT)
            if run.returncode:
                log.seek(0)
                raise RuntimeError(f"{script.name} failed\n"+log.read()[-5000:])
        print("Clean environment executed",script.name,flush=True)
    for p in [isolated/"data/derived/sets.csv",*sorted((isolated/"results").iterdir())]:
        if p.name in docs:continue
        original=ROOT/p.relative_to(isolated)
        if p.suffix==".pptx":
            with ZipFile(p) as x, ZipFile(original) as y:
                parts=[n for n in x.namelist() if n.startswith("ppt/")]
                assert set(parts)=={n for n in y.namelist() if n.startswith("ppt/")}
                assert all(x.read(n)==y.read(n) for n in parts)
            method="all presentation parts, excluding ZIP timestamps"
        else:
            assert sha256(p.read_bytes()).digest()==sha256(original.read_bytes()).digest(),p.name
            method="byte-identical SHA-256"
        rows.append(dict(file=str(p.relative_to(isolated)),check=method,passed=True))
save("clean_build",rows)
print("Clean-build comparisons passed",len(rows))
