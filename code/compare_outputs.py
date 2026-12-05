# -*- coding: utf-8 -*-
"""Compares the outputs in this repository with a reference copy of them (for example the committed files, kept
before running run_all.py). Tables, number files, summaries and the gap map must be byte-identical; a figure file that
differs in bytes passes only if it is identical after decoding (PNG: same mode, size and pixels; PDF: same objects
with every stream decompressed, ignoring stream lengths and cross-reference offsets, which depend on the zlib build).
Usage: python code/compare_outputs.py <reference_dir>   (reference_dir holds results/, figures/, results_revision/
and figures_revision/). Exit code 0 only if no file is missing, extra or different."""
import hashlib, os, re, sys, zlib

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIRS = ('results', 'figures', 'results_revision', 'figures_revision')


def files(root):
    out = set()
    for d in DIRS:
        for dp, _, fs in os.walk(os.path.join(root, d)):
            for f in fs:
                out.add(os.path.relpath(os.path.join(dp, f), root).replace(os.sep, '/'))
    return out


def png_key(path):
    from PIL import Image
    im = Image.open(path)
    im.load()
    return hashlib.sha256(('%s %s' % (im.mode, im.size)).encode() + im.tobytes()).hexdigest()


def pdf_key(path):
    b = open(path, 'rb').read()
    lengths = set(re.findall(rb'/Length (\d+) 0 R', b))
    parts = []
    for m in re.finditer(rb'(?s)(\d+) (\d+) obj\s(.*?)endobj', b):
        num, body = m.group(1), m.group(3)
        if num in lengths and re.fullmatch(rb'\s*\d+\s*', body):
            continue  # indirect stream length
        s = re.search(rb'(?s)stream\r?\n(.*)endstream', body)
        if s:
            head, data = body[:s.start()], s.group(1)
            if b'/FlateDecode' in head:
                data = zlib.decompressobj().decompress(data)
            head = re.sub(rb'/Length \d+( 0 R)?', b'', head)
            parts.append(num + b' ' + head + data.rstrip(b'\r\n'))
        else:
            parts.append(num + b' ' + body)
    return hashlib.sha256(b'\x00'.join(parts)).hexdigest()


def main(ref):
    a, b = files(PKG), files(ref)
    sha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
    n = {'byte-identical': 0, 'identical after decoding': 0, 'different': 0}
    bad = ['missing after regeneration: ' + f for f in sorted(b - a)] + ['not in the reference: ' + f for f in sorted(a - b)]
    for f in sorted(a & b):
        p, q = os.path.join(PKG, f), os.path.join(ref, f)
        if sha(p) == sha(q):
            st = 'byte-identical'
        elif (f.endswith('.png') and png_key(p) == png_key(q)) or (f.endswith('.pdf') and pdf_key(p) == pdf_key(q)):
            st = 'identical after decoding'
        else:
            st = 'different'
            bad.append('different: ' + f)
        n[st] += 1
        print('%-25s %s' % (st, f))
    print('files: %d; byte-identical %d; identical after decoding %d; different %d' % (
        len(a & b), n['byte-identical'], n['identical after decoding'], n['different']))
    for x in bad:
        print('FAIL', x)
    print('RESULT:', 'PASS' if not bad else 'FAIL')
    return 0 if not bad else 1


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    sys.exit(main(sys.argv[1]))
