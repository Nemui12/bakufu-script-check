import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from contextlib import redirect_stdout, redirect_stderr
from io import StringIO
from clausewitz_v05 import parse, fields, descendants, main, OPS


class ScriptTests(unittest.TestCase):
    def test_operators(self):
        for op in OPS:
            self.assertEqual(parse('age' + op + '18')[0].op, op)

    def test_comments(self):
        self.assertEqual(fields(parse('\ufeffa = "#{}" # }'))['a'], '"#{}"')

    def test_lists(self):
        nodes = parse('a = { 1 2 { b = 3 } } a = 4')
        self.assertEqual([n.key for n in descendants(nodes)],
                         ['a', '1', '2', '__anonymous__', 'b', 'a'])
        self.assertEqual(fields(nodes)['a'], '4')

    def test_errors(self):
        for bad in ['{', '}', 'a =', 'a = }', 'a = !=', '==', 'a = "']:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                parse(bad)

    def test_location(self):
        with self.assertRaisesRegex(ValueError, '2:3:'):
            parse('# example\n  }')

    def test_deep(self):
        self.assertEqual(len(list(descendants(parse('{' * 1200 + '}' * 1200)))), 1200)

    def test_directory(self):
        with TemporaryDirectory() as folder, redirect_stdout(StringIO()), redirect_stderr(StringIO()):
            root = Path(folder)
            self.assertEqual(main([root]), 1)
            file = root / 'test.txt'
            file.write_bytes(b'a = 1')
            self.assertEqual(main([root]), 0)
            file.write_bytes(b'a = {')
            self.assertEqual(main([root]), 1)
            self.assertEqual(file.read_bytes(), b'a = {')
