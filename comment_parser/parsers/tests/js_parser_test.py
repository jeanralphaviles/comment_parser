#!/usr/bin/python
"""Tests for comment_parser.parsers.js_parser.py"""

import unittest
from comment_parser.parsers import common
from comment_parser.parsers import js_parser


class JsParserTest(unittest.TestCase):

    def testSingleLineComment(self):
        code = '// single line comment'
        comments = js_parser.extract_comments(code)
        expected = [common.Comment(code[2:], 1, multiline=False)]
        self.assertEqual(comments, expected)

    def testLineCommentInSingleQuotedLiteral(self):
        code = "msg = '// this is not a comment'"
        comments = js_parser.extract_comments(code)
        self.assertEqual(comments, [])

    def testLineCommentInDoubleQuotedLiteral(self):
        code = 'msg = "// this is not a comment"'
        comments = js_parser.extract_comments(code)
        self.assertEqual(comments, [])

    def testMultiLineComment(self):
        code = '/* multiline\ncomment */'
        comments = js_parser.extract_comments(code)
        expected = [common.Comment(code[2:-2], 1, multiline=True)]
        self.assertEqual(comments, expected)

    def testMultiLineCommentWithStars(self):
        code = "/***************/"
        comments = js_parser.extract_comments(code)
        expected = [common.Comment(code[2:-2], 1, multiline=True)]
        self.assertEqual(comments, expected)

    def testMultiLineCommentInSingleLiteral(self):
        code = "msg = '/* This is not a\\nmultiline comment */'"
        comments = js_parser.extract_comments(code)
        self.assertEqual(comments, [])

    def testMultiLineCommentInDoubleLiteral(self):
        code = 'msg = "/* This is not a\\nmultiline comment */"'
        comments = js_parser.extract_comments(code)
        self.assertEqual(comments, [])

    def testWildcardPathInTemplateLiteral(self):
        code = 'resources: [`arn:aws:logs:${region}:${account}:log-group/*`]'
        self.assertEqual(js_parser.extract_comments(code), [])

    def testEscapedBacktickInMultilineTemplate(self):
        code = 'const msg = `first\\` // ignored\n/* ignored */`; // kept'
        self.assertEqual(js_parser.extract_comments(code),
                         [common.Comment(' kept', 2)])

    def testTemplateLiteralAfterDivision(self):
        code = 'const ratio = n/`/*`.length; // kept'
        self.assertEqual(js_parser.extract_comments(code),
                         [common.Comment(' kept', 1)])

    def testQuotedDivisorInTemplateExpression(self):
        code = 'const ratio = `${n/"2"}`; // kept'
        self.assertEqual(js_parser.extract_comments(code),
                         [common.Comment(' kept', 1)])

    def testCommentsInTemplateExpressions(self):
        code = ('const msg = `${format({key: "}"}, /* kept */ '
                '`${value /* nested */}/*`)}/*`; // end')
        expected = [
            common.Comment(' kept ', 1, multiline=True),
            common.Comment(' nested ', 1, multiline=True),
            common.Comment(' end', 1)
        ]
        self.assertEqual(js_parser.extract_comments(code), expected)

    def testMultiLineCommentUnterminated(self):
        code = 'a = 1 /* Unterminated\\n comment'
        self.assertRaises(common.UnterminatedCommentError,
                          js_parser.extract_comments, code)
