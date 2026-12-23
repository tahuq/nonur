# nonur

nonur checks CSV contact lists for malformed email addresses; this checker is one Python file with no dependencies.

Checks every column whose header contains 'mail' for empty, malformed or repeated addresses.

## Install

```sh
git clone https://github.com/tahuq/nonur
cd nonur
```

It needs Python 3.10 or newer and nothing else: the whole tool is `main.py`.

## Usage

```sh
python3 main.py sample.csv
```

Pass several files at once, or `-` to read standard input. From your own code:

```python
from main import check

with open("sample.csv", encoding="utf-8") as f:
    for line, message in check(f.read()):
        print(line, message)
```

## What it checks

- An empty value in an email column.
- An address that does not have the basic `local@domain.tld` shape, or has `..` or a dot at either end of the local part.
- The same address (ignoring case) appearing on two rows.

## Options

| Option | Effect |
|---|---|
| `--json` | print one JSON object per finding |
| `--quiet` | print nothing; only set the exit status |
| `--max N` | stop after N findings |

## Example

Running it on the `sample.csv` file in this repository prints:

```text
sample.csv:3: malformed address 'ben..k@example.com'
sample.csv:4: empty email
sample.csv:5: malformed address 'dev@example'
sample.csv:6: ANA@example.com already on line 2
```

## Exit status

`0` when nothing is found, `1` when there are findings, `2` when a file cannot be read.

## Use in CI

Run `python3 main.py <files>` as a build step. The job fails when nonur finds malformed email addresses in your CSV contact lists, and the log shows each file and line. Add `--json` if another tool reads the output.

## Design

- Findings are sorted by line, so two runs over the same input print the same report.
- Findings go to standard output and errors to standard error.
- No network access, no configuration file and no dependencies; flags only.

## FAQ

**Does it change my files?**
No. nonur only reads its input and never writes to it.

**Can it check many files at once?**
Yes. Pass them all on the command line; the exit status covers the whole run.

## Background

Mailing tools bounce or drop malformed rows, often without saying which ones. The domain part of an address is case-insensitive, and most providers treat the local part that way too. Two consecutive dots are not allowed in an unquoted local part. Duplicate contacts mean duplicate sends, which raises spam complaints.

## Limitations

It checks the shape of an address, not whether the mailbox exists.

## License

MIT. See [LICENSE](LICENSE).
