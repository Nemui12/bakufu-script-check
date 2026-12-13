"""Read a structural subset of Clausewitz script without modifying source files."""
import argparse
from dataclasses import dataclass
from pathlib import Path
import re
import sys


@dataclass
class Node:
    key: str
    op: str | None
    value: object


TOKEN = re.compile(r'\s+|#[^\n]*|"(?:\\.|[^"\\])*"|>=|<=|!=|\?=|==|[{}=<>]|[^\s{}=<>!?"#]+|[!?]', re.S)
OPS = {'=', '>', '<', '>=', '<=', '!=', '?=', '=='}


def parse(text):
    """Preserve repeated keys, list items, quoted tokens and operator spelling."""
    text = text.removeprefix('\ufeff')

    def fail(message, offset):
        line = text.count('\n', 0, offset) + 1
        column = offset - text.rfind('\n', 0, offset)
        raise ValueError(f'{line}:{column}: {message}')

    stack = [[]]
    openings = []
    key = op = None
    offset = 0
    while offset < len(text):
        match = TOKEN.match(text, offset)
        if not match:
            fail('unterminated string', offset)
        token = match.group()
        pos, offset = offset, match.end()
        if token.isspace() or token.startswith('#'):
            continue
        if token in OPS:
            if key is None or op is not None:
                fail('unexpected operator ' + token, pos)
            op = token
            continue
        if key is not None and op is None:
            stack[-1].append(Node(key, None, None))
            key = None
        if token == '{':
            child = []
            stack[-1].append(Node(key or '__anonymous__', op, child))
            stack.append(child)
            openings.append(pos)
        elif token == '}':
            if op:
                fail('missing value for ' + key, pos)
            if len(stack) == 1:
                fail('unexpected closing brace', pos)
            stack.pop()
            openings.pop()
        elif op:
            stack[-1].append(Node(key, op, token))
        else:
            key = token
            continue
        key = op = None
    if op:
        fail('missing value for ' + key, offset)
    if openings:
        fail('unclosed block', openings[-1])
    if key is not None:
        stack[-1].append(Node(key, None, None))
    return stack[0]


def fields(nodes):
    """Return the last value per key."""
    return {node.key: node.value for node in nodes}


def descendants(nodes):
    pending = list(reversed(nodes))
    while pending:
        node = pending.pop()
        yield node
        if isinstance(node.value, list):
            pending.extend(reversed(node.value))


def main(paths):
    checked = errors = 0
    for path in paths:
        try:
            files = sorted(path.rglob('*.txt')) if path.is_dir() else [path]
            if not files:
                raise ValueError('no .txt files found')
        except (OSError, ValueError) as exc:
            print(f'{path}: {exc}', file=sys.stderr)
            errors += 1
            continue
        for file in files:
            checked += 1
            try:
                parse(file.read_text(encoding='utf-8-sig'))
            except (OSError, ValueError) as exc:
                print(f'{file}:{exc}', file=sys.stderr)
                errors += 1
    print(f'Files checked: {checked}, errors: {errors}')
    return int(errors > 0)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('paths', nargs='+', type=Path)
    sys.exit(main(parser.parse_args().paths))
