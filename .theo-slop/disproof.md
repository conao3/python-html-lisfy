# Independent disproof

Reviewed commit 29d9eb1a42740a24030ecc13019e95ce66859b4e.

Python 3.12.14 with poetry.lock dependency versions passed all 21 tests via unittest discovery. Reviewed all nine source files, both test modules, exports, API snapshot, README, CLI entry point, workflow and action lock. No sleep or cancellation victim exists. Keep the 10-second subprocess guard and the depth sweep. External usage is unknown. Preserve all public symbols.

The eight audit findings yielded one survivor, three disprovals and four vetoes. Including the two supplemental leads gives two survivors, four disprovals and four vetoes. No workflow or action lock changes are needed.

## Audit findings

### 1. Redundant wrapper (vetoed)

rep.py:16

rep.rep calls the public rep.eval on every conversion, including empty input. Its identity behavior does not make it unreachable. Removing or bypassing it breaks imports or replacements of the evaluation step.

### 2. Duplicate logic (disproved)

rep.py:8,43

rep.read stops after one element while convert_all loops and rejects trailing text. Tests cover both policies and a real &lt;EOF/> tag. The fresh sentinel is compared by identity. Sharing two setup lines offers no demonstrated fix or speedup.

### 3. Unused helper (vetoed)

subr/reader.py:16

subr.__init__ exports reader. With input " x!" and expected ">", skip_whitespace_and_ensure left x after ReaderError while ensure_char left !. The latter also consumes multi-character tokens. No internal calls establish that external consumers can lose this distinct helper.

### 4. Unused helper (vetoed)

subr/subr.py:7

subr.__init__ explicitly exports subr. Its public trap returned (5, None) for a successful callback and (None, ZeroDivisionError(...)) for division by zero. No in-tree callers were found, but downstream imports remain valid.

### 5. Inactive parameter (vetoed)

subr/reader.py:55

reader.read and subr.reader.ensure_char pass recursive_p by keyword to peek_char. Removing it there breaks both calls. Removing it throughout breaks public positional and keyword signatures even though peek_char ignores its value.

### 6. Inactive parameter (disproved)

types.py:29

ValueElement.value accepts Value subclasses. A child returning str(minify) rendered (p nil True) with minify=True. Forwarding has observable behavior even though built-in formatting stays the same.

### 7. Malformed input (survived)

reader.py:44,81 and subr/reader.py:37

reader.read_element skips whitespace after &lt; and &lt;/ via peek_char(True). ensure_char also skips it after the self-closing slash. Each of &lt; p/>, &lt;p>&lt;/ p>, &lt;p>&lt; /p> and &lt;br/ > converted successfully. Batch stdin &lt;ok/>&lt; p/> exited 0 and printed both expressions despite the README malformed-fragment guarantee. Require adjacent delimiters and names at these positions. Preserve &lt;br />, &lt;a href=/foo/>link&lt;/a>, body whitespace and shared helper semantics. Check for ReaderError and batch exit 1 with empty stdout.

### 8. Encoding inconsistency (disproved)

__main__.py:38

With PYTHONIOENCODING=utf-8:surrogateescape, byte ff inside a p body passed through stdin (-) with exit 0. Reading identical bytes via the file path /dev/stdin exited 1 with empty stdout. README and CLI help specify UTF-8 for files only. The invalid UTF-8 test also targets files. Forcing strict UTF-8 on sys.stdin would override caller-selected text decoding without an established requirement.

## Supplemental leads

### 10wh.md (survived)

Long text only. Repeated the in-memory prototype on 16 siblings with 64 KiB text each. Ten warmed AB pairs matched outputs and gave a geometric mean of 544.17x with a two-sided 95% lower endpoint of 519.04x using paired log ratios. Twelve additional fragments matched results or exception types and messages, including EOF, missing and mismatched tags, mixed Unicode content and trailing text. On 1000 &lt;p>x&lt;/p> siblings the median ratio was 0.92x over ten pairs. Reject a blanket cursor replacement. Keep the public peekable reader and first-element API intact. Require short-input regression checks and parity before adopting a long-run fast path.

### ci-wins.md (disproved)

The five reported Poetry/direct wall-time ratios have a median near 1.36x. They exclude installation, use an activated 3.12 environment and do not verify interpreter selection on CI 3.11 or 3.14. Cache gains are unmeasured. Keep both matrix entries and the matching actions.lock unchanged.
