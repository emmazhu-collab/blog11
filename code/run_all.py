"""Run the complete local analysis; never download data or render the website."""
from pathlib import Path
import importlib.metadata
import json
import os
import platform
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
def main():
    rscript = shutil.which('Rscript')
    if not rscript:
        raise SystemExit('Rscript is missing. Install R and add Rscript to PATH.')
    for package in ['numpy', 'pandas', 'scipy', 'matplotlib']:
        importlib.metadata.version(package)
    subprocess.run([rscript, '-e', "if (!requireNamespace('coda', quietly=TRUE)) stop('Install coda with install.packages(\"coda\")')"], check=True, cwd=ROOT)
    subprocess.run([sys.executable, str(ROOT/'code/analysis.py')], check=True, cwd=ROOT)
    subprocess.run([rscript, str(ROOT/'code/diagnostics.R')], check=True, cwd=ROOT)
    info = {'python': sys.version, 'platform': platform.platform(),
            'packages': {x: importlib.metadata.version(x) for x in ['numpy','pandas','scipy','matplotlib']}}
    (ROOT/'results/python_environment.json').write_text(json.dumps(info, indent=2)+'\n')
    print('Complete. Results saved in', ROOT/'results')
if __name__ == '__main__':
    main()
