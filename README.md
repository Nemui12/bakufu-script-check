# Bakufu Script Check

A read-only structural checker for CK3 mod scripts. Extracted and revised from the
bookmark map tooling for *Shogunate: Fall of the Bakufu*. No game installation,
game assets or third-party packages are required. Python 3.10+.

## Quick start

~~~sh
python clausewitz_v05.py examples
python clausewitz_v05.py path/to/mod/events
python -m unittest -v
~~~

Pass files or directories. Directories are searched recursively for UTF-8 .txt files.
Exit 0 means the structural checks passed. Exit 1 reports an input or parsing
problem. For example, an unmatched opening brace in "event = {" produces
"1:9: unclosed block". Run before packaging a mod or in CI.

The parse function returns ordered Node objects. Use descendants for depth-first
traversal. Repeated keys are retained in the tree. The fields helper keeps only
the last value per key. Quotes are retained. Comments are ignored.

This checks a subset of Clausewitz syntax. Bare list items are allowed.
It does not validate event IDs, game semantics, scripted expressions or
localization YAML. Unsupported syntax may give false positives or pass unchecked.
Use the game logs for final validation.

## 日本語

幕末MODのブックマーク地図生成ツールで使っていた解析部分を独立させ、
エラー位置の表示とフォルダの一括検査を追加しました。Python 3.10以上で動作します。
上のコマンド例で動作確認後、events などの対象フォルダを指定してください。
元ファイルは変更しません。エラー位置は行番号と列番号です。
ゲーム固有の効果や参照先の正しさ、特殊な式、翻訳用YAMLは検証対象外です。

## Contributing / 不具合の報告

Please include the Python version, expected result and a minimal synthetic
example. 不具合の報告にはゲーム本体のファイルを添付せず、再現用の短い例をお使いください。

MIT license. Unofficial community tool. No game or parent mod files are included.
