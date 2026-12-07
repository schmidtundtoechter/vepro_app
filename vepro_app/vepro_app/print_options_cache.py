from contextlib import contextmanager
from contextvars import ContextVar
from functools import lru_cache, wraps
from typing import NamedTuple

from bs4 import BeautifulSoup
from frappe.utils import pdf
from frappe.utils.data import cstr

_cache_enabled = ContextVar("vepro_print_options_cache", default=False)
_original_get_print_format_styles = pdf.get_print_format_styles


class _PrintStyle(NamedTuple):
	name: str
	value: str
	priority: str


@lru_cache(maxsize=16)
def _styles_from_css(stylesheet):
	soup = BeautifulSoup("", "html.parser")
	style = soup.new_tag("style")
	style.string = stylesheet
	soup.append(style)
	return tuple(
		_PrintStyle(prop.name, prop.value, prop.priority)
		for prop in _original_get_print_format_styles(soup)
	)


@wraps(_original_get_print_format_styles)
def _get_print_format_styles(soup):
	if not _cache_enabled.get():
		return _original_get_print_format_styles(soup)

	# Use the same concatenation as Frappe, including the order of the style blocks.
	stylesheet = "".join(cstr(tag.string) for tag in soup.find_all("style"))
	if len(stylesheet) > 1024 * 1024:
		return _original_get_print_format_styles(soup)

	return list(_styles_from_css(stylesheet))


# Frappe v15 has no hook for this step. Install one wrapper so concurrent
# renders can opt in independently and keep the standard PDF pipeline.
pdf.get_print_format_styles = _get_print_format_styles


@contextmanager
def cache_print_options():
	token = _cache_enabled.set(True)
	try:
		yield
	finally:
		_cache_enabled.reset(token)
