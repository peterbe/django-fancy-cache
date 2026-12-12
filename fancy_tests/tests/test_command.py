import time

from django.test import TestCase
from django.core.cache import cache
from django.core.management import call_command
from io import StringIO
from fancy_cache.constants import REMEMBERED_URLS_KEY
from fancy_cache.utils import md5


class TestBaseCommand(TestCase):
    def setUp(self):
        expiration_time = int(time.time()) + 5
        self.urls = {
            "/page1.html": (
                "key1",
                expiration_time,
            ),
            "/page2.html": (
                "key2",
                expiration_time,
            ),
            "/page3.html?foo=bar": (
                "key3",
                expiration_time,
            ),
            "/page3.html?foo=else": (
                "key4",
                expiration_time,
            ),
        }
        for key, value in self.urls.items():
            cache.set(value[0], key)
        cache.set(REMEMBERED_URLS_KEY, self.urls, 5)

    def tearDown(self):
        cache.clear()

    def test_fancyurls_command(self):
        out = StringIO()
        call_command("fancy-urls", verbosity=3, stdout=out)
        self.assertIn("4 URLs cached", out.getvalue())

    def test_purge_command(self):
        out = StringIO()
        # Note: first call will show 4 URLs, so call again to confirm deletion
        call_command("fancy-urls", "--purge")
        call_command("fancy-urls", verbosity=3, stdout=out)
        self.assertIn("0 URLs cached", out.getvalue())

    def test_url_patterns_filter_the_listed_urls(self):
        out = StringIO()
        call_command("fancy-urls", "/page3.html*", verbosity=3, stdout=out)
        self.assertIn("/page3.html?foo=bar", out.getvalue())
        self.assertIn("/page3.html?foo=else", out.getvalue())
        self.assertNotIn("/page1.html", out.getvalue())
        self.assertIn("2 URLs cached", out.getvalue())

    def test_stats_are_shown_on_the_url_line(self):
        cache.set(md5("/page1.html__hits"), 3)
        cache.set(md5("/page1.html__misses"), 1)
        out = StringIO()
        call_command("fancy-urls", stdout=out)
        self.assertIn(
            ["/page1.html", "HITS", "3", "MISSES", "1"],
            [line.split() for line in out.getvalue().splitlines()],
        )
