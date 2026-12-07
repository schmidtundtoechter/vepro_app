from concurrent.futures import ThreadPoolExecutor
from unittest import TestCase

from bs4 import BeautifulSoup
from frappe.utils import pdf

from vepro_app.vepro_app.print_options_cache import _styles_from_css, cache_print_options


def _styles(html):
	soup = BeautifulSoup(html, "html.parser")
	return [(style.name, style.value, style.priority) for style in pdf.get_print_format_styles(soup)]


class TestPrintOptionsCache(TestCase):
	def setUp(self):
		_styles_from_css.cache_clear()
		self.addCleanup(_styles_from_css.cache_clear)

	def test_identical_css_reuses_options_and_changed_css_is_reparsed(self):
		html = (
			"<style>.print-format, p { margin-top: 21mm !important; }"
			".print-format p { margin-left: 99mm; }</style>"
			"<style>.print-format { page-size: A4; margin-top: 12mm; }</style>"
		)
		changed = html.replace("21mm", "24mm")
		expected = _styles(html)
		expected_changed = _styles(changed)
		self.assertNotEqual(expected, expected_changed)
		with cache_print_options():
			self.assertEqual(_styles(html + "<p>Other invoice</p>"), expected)
			self.assertEqual(_styles(html), expected)
			self.assertEqual(_styles(changed), expected_changed)
		info = _styles_from_css.cache_info()
		self.assertEqual((info.hits, info.misses), (1, 2))

	def test_cache_is_local_to_render_and_reset_after_an_error(self):
		html = "<style>.print-format { margin-top: 21mm; }</style>"
		with self.assertRaises(RuntimeError), cache_print_options():
			with ThreadPoolExecutor(max_workers=1) as executor:
				executor.submit(_styles, html).result()
			self.assertEqual(_styles_from_css.cache_info().misses, 0)
			_styles(html)
			raise RuntimeError("simulate a PDF error")

		_styles(html)
		info = _styles_from_css.cache_info()
		self.assertEqual((info.hits, info.misses), (0, 1))
