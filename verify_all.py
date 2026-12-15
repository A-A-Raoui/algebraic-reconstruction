import argparse
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent


def check(file, result=None, arguments=(), prefix=False):
    print(f'\nChecking {file} ...', flush=True)
    cmd = [sys.executable, '-B', '-u', str(ROOT/file), *arguments]
    with subprocess.Popen(cmd, stdout=subprocess.PIPE, text=True) as child:
        output = []
        for line in child.stdout:
            print(line, end='', flush=True)
            output.append(line)
        if child.wait():
            raise SystemExit(f'FAILED: {file}')
    if result:
        expected = (ROOT/'results'/result).read_text(encoding='utf-8')
        text = ''.join(output)
        if not text or not (expected.startswith(text) if prefix else text == expected):
            raise SystemExit(f'FAILED: {file} differs from results/{result}')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('part', nargs='?', default='all',
                        choices=['all','first','trees','spider','bounds','appendix','certificate'])
    parser.add_argument('--python-only', action='store_true', help='skip optional C++ accelerator')
    parser.add_argument('--tf12', type=Path, help='also compare a local TF12.tar.gz archive')
    args = parser.parse_args()
    part = args.part
    with tempfile.TemporaryDirectory() as tmp:
        solver = []
        if part in ('all','trees','spider') and not args.python_only:
            compiler = shutil.which('g++') or shutil.which('clang++')
            if compiler:
                exe = str(Path(tmp)/('reduce.exe' if sys.platform == 'win32' else 'reduce'))
                subprocess.run([compiler,'-std=c++17','-O3',str(ROOT/'src/reduce.cpp'),'-o',exe],
                               check=True)
                solver = ['--solver',exe]
            else:
                print('No C++ compiler found. Using slower Python elimination.', flush=True)
        if part in ('all','first','certificate'):
            check('tests/order12.py','order12.txt')
        if part in ('all','first','trees'):
            options = ['--through','12'] if part == 'first' else ['--through','15','--full']
            check('src/verify.py','verification.txt',options+solver,prefix=part=='first')
        if part in ('all','spider'):
            check('src/spider.py','spider-check.txt',solver)
        if part in ('all','bounds'):
            check('src/orders.py','orders-check.txt')
        if part in ('all','appendix'):
            check('src/packings.py','packings.txt')
        if args.tf12:
            check('src/check_archive.py',arguments=[str(args.tf12)])
    print('\nAll requested checks passed.')


if __name__ == '__main__':
    main()
