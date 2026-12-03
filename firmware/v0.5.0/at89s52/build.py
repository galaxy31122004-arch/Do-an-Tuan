"""Build the AT89S52 assembly firmware with open-source SDCC tools (sdas8051 + sdld).

main.asm is plain ASM51 syntax (opens as-is in MCU 8051 IDE, Keil A51, ASEM-51).
sdas8051 uses ASxxxx directives, so this script rewrites only the syntax that
differs (ORG/DB/EQU/DATA/BIT/END, 0FFh numbers, 'c' characters, $) into
build/main_sdas.asm. Instructions and SFR/bit names (P3.2, TR0...) pass through.
"""
import argparse
import hashlib
import json
import re
import shutil
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CODE_SIZE = 8192


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def split_comment(line):
    quote = False
    for i, ch in enumerate(line):
        if ch == "'":
            quote = not quote
        elif ch == ';' and not quote:
            return line[:i], line[i:]
    return line, ''


def expr(text):
    """ASM51 operand expression -> ASxxxx."""
    out, i = [], 0
    while i < len(text):
        m = re.match(r"'(.)'", text[i:])
        if m:  # single character constant
            out.append(f'0x{ord(m[1]):02X}'); i += 3; continue
        m = re.match(r'\b([0-9][0-9A-Fa-f]*)[hH]\b', text[i:])
        if m and (i == 0 or not (text[i - 1].isalnum() or text[i - 1] == '_')):
            out.append(f'0x{int(m[1], 16):X}'); i += len(m[0]); continue
        if text[i] == '$':
            out.append('.'); i += 1; continue
        out.append(text[i]); i += 1
    return ''.join(out)


def db_items(text):
    """DB operands: numbers and quoted strings -> list of ASxxxx byte expressions."""
    items, i = [], 0
    for part in re.findall(r"'[^']*'|[^,]+", text):
        part = part.strip()
        if not part:
            continue
        if part.startswith("'") and len(part) > 3:
            items += [f'0x{ord(c):02X}' for c in part[1:-1]]
        else:
            items.append(expr(part))
    return items


def translate(source):
    out = ['\t.area CSEG (ABS,CODE)']
    for n, raw in enumerate(source.splitlines(), 1):
        code, comment = split_comment(raw)
        m = re.match(r'^\s*([A-Za-z_]\w*)\s+(EQU|DATA|BIT|IDATA|CODE|SET)\s+(.+?)\s*$', code, re.I)
        if m:
            out.append(f'{m[1]} = {expr(m[3])}'); continue
        m = re.match(r'^(\s*(?:[A-Za-z_]\w*:)?\s*)(ORG|DB|DW|END)\b\s*(.*?)\s*$', code, re.I)
        if m:
            label, directive, args = m[1], m[2].upper(), m[3]
            if directive == 'END':
                out.append(label.rstrip()); continue
            if directive == 'DB':
                out.append(f'{label}\t.db {", ".join(db_items(args))}'); continue
            out.append(f'{label}\t.{directive.lower()} {expr(args)}'); continue
        out.append(expr(code))
    return '\n'.join(out) + '\n'


def tool(compiler, name):
    path = compiler.with_name(name + compiler.suffix)
    if not path.exists():
        raise FileNotFoundError(path)
    return path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--sdcc', default='sdcc', help='sdcc executable; sdas8051/sdld/packihx are found next to it')
    args = parser.parse_args()
    compiler = Path(shutil.which(args.sdcc) or args.sdcc).resolve()
    asm, link, pack = tool(compiler, 'sdas8051'), tool(compiler, 'sdld'), tool(compiler, 'packihx')
    build = HERE / 'build'
    release = HERE / 'release'
    build.mkdir(exist_ok=True)
    release.mkdir(exist_ok=True)
    for old in build.glob('main*'):
        old.unlink()  # a failed build must never package a previous image
    src = build / 'main_sdas.asm'
    src.write_text(translate((HERE / 'main.asm').read_text(encoding='utf-8')), encoding='ascii')
    subprocess.run([str(asm), '-plosgff', str(src)], check=True, cwd=build)
    subprocess.run([str(link), '-i', '-m', '-u', 'main', 'main_sdas.rel'], check=True, cwd=build)
    image = build / 'main.ihx'
    if not image.exists():
        raise RuntimeError('Link failed: no main.ihx')
    lst = (build / 'main_sdas.lst').read_text(errors='replace')
    if re.search(r'^\?ASxxxx-Error', lst, re.M):
        raise RuntimeError('Assembler errors, see build/main_sdas.lst')
    used = 0
    for line in image.read_text().splitlines():
        rec = bytes.fromhex(line[1:])
        if rec[3] == 0:
            used = max(used, ((rec[1] << 8) | rec[2]) + rec[0])
    if used > CODE_SIZE:
        raise RuntimeError(f'Image {used} bytes exceeds {CODE_SIZE}')
    packed = subprocess.run([str(pack), str(image)], check=True, capture_output=True)
    hexfile = release / 'environment-monitor.hex'
    hexfile.write_bytes(packed.stdout.replace(b'\r\n', b'\n'))
    sources = [HERE / 'main.asm', HERE / 'build.py']
    info = {
        'target': 'AT89S52 DIP40, 11.0592 MHz, classic 12T, no external RAM',
        'language': '8051 assembly (ASM51 syntax)',
        'assembler': next((l.strip() for l in subprocess.run([str(asm)], capture_output=True, text=True).stdout.splitlines() if l.strip()), 'sdas8051'),
        'assembler_sha256': sha(asm), 'linker_sha256': sha(link),
        'code_end': used, 'code_size': CODE_SIZE,
        'source_hash_format': 'UTF-8 file bytes, CRLF normalized to LF',
        'source_sha256': {p.relative_to(ROOT).as_posix():
                          hashlib.sha256(p.read_bytes().replace(b'\r\n', b'\n')).hexdigest()
                          for p in sources},
        'hex_sha256': sha(hexfile),
        'hardware_verify': 'Not performed; user will Verify with Burn-E',
    }
    (release / 'build-info.json').write_text(json.dumps(info, indent=2) + '\n', encoding='utf-8')
    print(f'{hexfile} ({used}/{CODE_SIZE} bytes)')


if __name__ == '__main__':
    main()
