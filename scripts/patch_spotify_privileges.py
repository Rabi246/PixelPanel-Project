#!/usr/bin/env python3
"""Apply a guarded local workaround for rgbmatrix's root-to-daemon switch."""
import argparse
import ast
from pathlib import Path
import re


def patched(source):
    # Match indentation so the insertion stays inside MatrixDisplay initialization.
    matches = list(re.finditer(r'(?m)^(?P<indent>[ \t]*)options = RGBMatrixOptions\(\)[ \t]*$', source))
    if len(matches) != 1:
        raise ValueError('Expected exactly one options = RGBMatrixOptions() line; review upstream changes.')
    match = matches[0]
    ast.parse(source)
    # Respect a deliberate existing setting rather than silently overriding it.
    assignments = list(re.finditer(r'(?m)^\s*options\.drop_privileges\s*=\s*(True|False)\s*$', source))
    if assignments:
        if len(assignments) == 1 and assignments[0].group(1) == 'False':
            return source
        raise ValueError('Existing privilege setting needs manual review.')
    result = source[:match.end()] + '\n' + match['indent'] + 'options.drop_privileges = False' + source[match.end():]
    ast.parse(result)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    args = parser.parse_args()
    source = args.source.read_text()
    try:
        result = patched(source)
    except (ValueError, SyntaxError) as error:
        parser.error(str(error))
    if result == source:
        print('Already patched; no changes.')
        return
    backup = args.source.with_suffix(args.source.suffix + '.before-privilege-patch')
    if backup.exists():
        parser.error(f'Backup already exists: {backup}; review it before patching again.')
    backup.write_text(source)
    args.source.write_text(result)
    print('Patch applied. The sudo-launched display process will retain root privileges.')
    print(f'Backup: {backup}')


if __name__ == '__main__':
    main()
