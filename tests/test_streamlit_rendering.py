"""Ensure model answers are rendered as Markdown without enabling raw HTML."""

import ast
import unittest
from pathlib import Path


class StreamlitRenderingTests(unittest.TestCase):
    def test_answer_markdown_does_not_enable_untrusted_html(self):
        tree = ast.parse(Path("streamlit_app.py").read_text(encoding="utf-8"))
        answer_calls = [
            node for node in ast.walk(tree)
            if isinstance(node, ast.Call)
            and isinstance(node.func, ast.Attribute)
            and isinstance(node.func.value, ast.Name)
            and node.func.value.id == "st"
            and node.func.attr == "markdown"
            and node.args
            and isinstance(node.args[0], ast.Name)
            and node.args[0].id == "answer"
        ]

        self.assertEqual(len(answer_calls), 1)
        self.assertTrue(any(
            keyword.arg == "unsafe_allow_html"
            and isinstance(keyword.value, ast.Constant)
            and keyword.value.value is False
            for keyword in answer_calls[0].keywords
        ))


if __name__ == "__main__":
    unittest.main()
