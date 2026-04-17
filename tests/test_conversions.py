import unittest

from menubar_tool.conversions import (
    clean_markdown,
    extract_title_from_html,
    extract_urls,
    html_to_markdown,
    markdown_link_from_text,
    normalize_whitespace,
    strip_html_noise,
)


class ConversionTests(unittest.TestCase):
    def test_strip_html_noise_removes_scripts_and_styles(self):
        html = "<style>.x{}</style><p>Keep</p><script>alert(1)</script>"

        cleaned = strip_html_noise(html)

        self.assertIn("<p>Keep</p>", cleaned)
        self.assertNotIn("style", cleaned)
        self.assertNotIn("script", cleaned)
        self.assertNotIn("alert", cleaned)

    def test_html_to_markdown_strips_noise_and_images(self):
        markdown = html_to_markdown(
            "<h1>Hello</h1><img src='x.png'><style>.x{}</style><p>World</p>"
        )

        self.assertIn("# Hello", markdown)
        self.assertIn("World", markdown)
        self.assertNotIn("img", markdown)

    def test_normalize_whitespace_trims_lines_and_collapses_blanks(self):
        text = " one  \r\n\r\n\r\n two\t \n"

        self.assertEqual("one\n\n two", normalize_whitespace(text))

    def test_clean_markdown_normalizes_unicode_bullets(self):
        text = "• one\n‣ two\n◦ three"

        self.assertEqual("- one\n- two\n- three", clean_markdown(text))

    def test_extract_urls_deduplicates_and_trims_punctuation(self):
        urls = extract_urls("See https://example.com/a. Then https://example.com/a")

        self.assertEqual(["https://example.com/a"], urls)

    def test_markdown_link_from_url_uses_neighboring_label(self):
        link = markdown_link_from_text("Nice Article\nhttps://example.com/a")

        self.assertEqual("[Nice Article](https://example.com/a)", link)

    def test_markdown_link_from_url_falls_back_to_host_and_path(self):
        link = markdown_link_from_text("https://www.example.com/a/b")

        self.assertEqual("[example.com/a/b](https://www.example.com/a/b)", link)

    def test_extract_title_from_html_prefers_title(self):
        title = extract_title_from_html("<title>Doc &amp; Notes</title><h1>Heading</h1>")

        self.assertEqual("Doc & Notes", title)


if __name__ == "__main__":
    unittest.main()
