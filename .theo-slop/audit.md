# Stage 1 audit

All nine Python files under src/html_lisfy and both test modules. Locations are relative to src/html_lisfy. Stage 1 findings require independent review before changes.

No unconditional passes, code-restating comments or fixed sleeps. The depth sweep checks exact output or a specific error. The CLI timeout bounds a subprocess and does not delay successful tests.

## 1. Redundant wrapper (`rep.py:16`)

rep.eval returns its input unchanged. rep.rep is its only internal caller. Preserve the public name pending compatibility review.

## 2. Duplicate logic (`rep.py:8,43`)

read and convert_all each build a peekable, allocate a ValueElement EOF sentinel and call reader.read with identical EOF options. Preserve identity checks and the different trailing-input policies.

## 3. Unused helper (`subr/reader.py:16`)

skip_whitespace_and_ensure has no repository callers and overlaps ensure_char for one character. On mismatch only ensure_char consumes the token, so substitution requires a stream-position test.

## 4. Unused helper (`subr/subr.py:7`)

trap has no repository callers. The subr package re-exports its module, so external usage is unknown.

## 5. Inactive parameter (`subr/reader.py:55`)

reader.read and ensure_char forward recursive_p to peek_char, which never reads it. Check external keyword callers before changing signatures.

## 6. Inactive parameter (`types.py:29`)

ValueElement.lisfy passes minify to children but never changes its own rendering. Custom Value implementations may observe the flag.

## 7. Malformed input (`reader.py:44,81 and subr/reader.py:37`)

Whitespace skipping after tag delimiters accepts invalid markup. rep.convert_all('< p></ p><br/ >') returns ['(p nil)', '(br nil)'] despite the batch error contract. Test whitespace after <, </ and / separately while preserving <br />.

## 8. Encoding inconsistency (`__main__.py:38`)

On UTF-8 stdin with surrogateescape, batch input b'<p>\xff</p>' succeeds and emits b'(p nil \xff)\n'. File input rejects the same bytes. Confirm whether stdin should require strict UTF-8 like files.
