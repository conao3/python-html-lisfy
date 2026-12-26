import unittest

import more_itertools

from html_lisfy import reader, rep
from html_lisfy.types import ReaderError, ValueElement


class ConversionTests(unittest.TestCase):
    def test_documented_output_unchanged(self):
        examples = {
            "<h1>Title</h1>": "(h1 nil Title)",
            "<body><div>content</div></body>": "(body nil (div nil content))",
            "<p>Line 1<br />Line 2</p>": "(p nil Line 1 (br nil) Line 2)",
            '<div class="container" id="main">content</div>': (
                '(div ((class . "container") (id . "main")) content)'
            ),
        }
        for html, expected in examples.items():
            with self.subTest(html=html):
                self.assertEqual(rep.rep(html), expected)

    def test_empty_input_and_real_eof_tag(self):
        self.assertIsNone(rep.rep(" \n\t "))
        self.assertEqual(rep.rep("<EOF/>"), "(EOF nil)")
        self.assertEqual(
            rep.convert_all("<EOF/> <EOF></eof>"), ["(EOF nil)", "(EOF nil)"]
        )

    def test_original_api_still_reads_only_first_element(self):
        html = "<section>First</section><p>Second</p>"
        node = rep.read(html)
        self.assertIsInstance(node, ValueElement)
        self.assertEqual(node.value, ["First"])
        self.assertEqual(rep.rep(html), "(section nil First)")
        self.assertEqual(rep.rep("<p/>trailing text"), "(p nil)")

    def test_low_level_reader_consumes_one_element_at_a_time(self):
        eof = ValueElement(tag="EOF")
        stream = more_itertools.peekable("<p/>\n<hr />")
        self.assertEqual(reader.read(stream).lisfy(), "(p nil)")
        self.assertEqual(reader.read(stream).lisfy(), "(hr nil)")
        self.assertIs(reader.read(stream, eof_error_p=False, eof_value=eof), eof)

    def test_mixed_content_preserves_order_and_whitespace(self):
        root = rep.read(" <Main>\n  before <br />  café &amp; tea \n</mAIN>")
        self.assertEqual(root.tag, "Main")
        self.assertEqual(root.value[0], "\n  before ")
        self.assertEqual(root.value[1].lisfy(), "(br nil)")
        self.assertEqual(root.value[2], "  café &amp; tea \n")

    def test_quoted_unquoted_and_boolean_attributes(self):
        root = rep.read(
            """<my-widget data-x='two words' path=/asset/v1 open id = "a>b" />"""
        )
        self.assertEqual(
            root.attr,
            {"data-x": "two words", "path": "/asset/v1", "open": "", "id": "a>b"},
        )
        self.assertEqual(
            root.lisfy(),
            '(my-widget ((data-x . "two words") (path . "/asset/v1") (open . "") (id . "a>b")))',
        )

    def test_unquoted_slash_belongs_to_value_before_end_of_opening_tag(self):
        self.assertEqual(
            rep.rep("<a href=/foo/>link</a>"), '(a ((href . "/foo/")) link)'
        )
        self.assertEqual(rep.rep("<img src=/foo />"), '(img ((src . "/foo")))')

    def test_attribute_quotes_and_backslashes_are_escaped(self):
        self.assertEqual(
            rep.rep(r"""<p data-x='He said "hi" in C:\docs' />"""),
            r'(p ((data-x . "He said \"hi\" in C:\\docs")))',
        )

    def test_empty_quotes_and_duplicate_attributes_keep_legacy_behavior(self):
        self.assertEqual(
            rep.rep('<span id="a" class="" id="b"/>'),
            '(span ((id . "b") (class . "")))',
        )

    def test_multiple_elements_and_multiline_markup(self):
        self.assertEqual(
            rep.convert_all("<p>\nhello\n</p>\n\t<aside id=x />"),
            ["(p nil \nhello\n)", '(aside ((id . "x")))'],
        )
        self.assertEqual(rep.convert_all("\n\t"), [])

    def test_invalid_or_truncated_markup_reports_reader_error(self):
        fixtures = [
            ("plain text", "Unexpected token"),
            ("<", "Unexpected EOF"),
            ("<>", "Expected element name"),
            ("<p></div>", "Expected closing tag </p>, but got </div>"),
            ("<hello>text", "missing closing tag </hello>"),
            ("<p><em/></p", "Unexpected EOF"),
            ("<p id=>", "Expected attribute value"),
            ("<p id='unfinished", "Unterminated quoted attribute value"),
            ("<p id=a=b>", "Invalid character in unquoted attribute value"),
            ("<!-- unsupported -->", "Only elements are supported"),
        ]
        for html, message in fixtures:
            with self.subTest(html=html), self.assertRaises(ReaderError) as error:
                rep.rep(html)
            self.assertIn(message, str(error.exception))

    def test_whitespace_inside_tag_delimiters_is_rejected(self):
        fixtures = [
            ("< p/>", "Expected element name"),
            ("<p></ p>", "Expected closing tag name"),
            ("<p>< /p>", "Expected element name"),
            ("<p>< br/></p>", "Expected element name"),
            ("<br/ >", "Expected >, but got:  "),
            ("<br/", "Unexpected EOF"),
        ]
        for html, message in fixtures:
            for convert in (rep.rep, rep.convert_all):
                with (
                    self.subTest(html=html, convert=convert),
                    self.assertRaises(ReaderError) as error,
                ):
                    convert(html)
                self.assertIn(message, str(error.exception))
        self.assertEqual(
            rep.convert_all("<p >x</p\n><br />"), ["(p nil x)", "(br nil)"]
        )

    def test_batch_text_scan_matches_character_reader(self):
        fixtures = [
            "<p>" + "long &amp; text > " * 100 + "</p>",
            "<p>x</p><p> </p><p></p>",
            "<p>\n日本語 🎉 e\u0301<b>é</b>🎉<br/>tail\n</p>\n<i>last</i>",
            "<p>unterminated",
            "<p>x",
            "<p>",
            "<p>text<",
            "<p>text</q>",
            "<p>text</p> trailing",
        ]

        def read_all(html):
            stream = more_itertools.peekable(html)
            eof = ValueElement(tag="EOF")
            results = []
            while (
                node := reader.read(stream, eof_error_p=False, eof_value=eof)
            ) is not eof:
                results.append(node.lisfy())
            return results

        def outcome(convert, html):
            try:
                return convert(html)
            except ReaderError as error:
                return str(error)

        for html in fixtures:
            with self.subTest(html=html):
                self.assertEqual(
                    outcome(rep.convert_all, html), outcome(read_all, html)
                )

    def test_batch_does_not_ignore_trailing_errors(self):
        for html in ("<p/> not an element", "<p/> <aside>", "<p/> </p>"):
            with self.subTest(html=html), self.assertRaises(ReaderError):
                rep.convert_all(html)

    def test_deep_nesting_raises_reader_error(self):
        with self.assertRaisesRegex(ReaderError, "Element nesting is too deep"):
            rep.rep("<p>" * 1500 + "</p>" * 1500)

    def test_every_nesting_depth_converts_or_raises_reader_error(self):
        for depth in range(100, 1501, 100):
            html = "<p>" * depth + "</p>" * depth
            expected = "(p nil " * (depth - 1) + "(p nil" + ")" * depth
            for convert in (rep.rep, lambda text: rep.convert_all(text)[0]):
                with self.subTest(depth=depth, convert=convert):
                    try:
                        result = convert(html)
                    except ReaderError as error:
                        self.assertIn("Element nesting is too deep", str(error))
                    else:
                        self.assertEqual(result, expected)

    def test_value_element_defaults_are_independent(self):
        first, second = ValueElement(tag="p"), ValueElement(tag="p")
        first.attr["id"] = "first"
        first.value.append("text")
        self.assertEqual(second.lisfy(), "(p nil)")
