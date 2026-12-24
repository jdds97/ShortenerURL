from concurrent.futures import ThreadPoolExecutor
from unittest import mock

from django.db import connection
from django.test import Client, TestCase, TransactionTestCase

from api.models import URL

LONG_URL = "https://example.com/a/very/long/path?with=query"


class ShortenApiTests(TestCase):
    def create(self, url=LONG_URL):
        return self.client.post(
            "/api/shorten/", {"url": url}, content_type="application/json"
        )

    def test_create_stores_exactly_one_url(self):
        response = self.create()

        self.assertEqual(response.status_code, 201)
        self.assertEqual(URL.objects.count(), 1)
        saved = URL.objects.get()
        self.assertEqual(response.json()["shortCode"], saved.shortCode)
        self.assertEqual(saved.url, LONG_URL)
        self.assertEqual(saved.accessCount, 0)

    def test_create_accepts_a_url_longer_than_200_characters(self):
        url = "https://example.com/" + "a" * 500

        self.assertEqual(self.create(url).status_code, 201)
        self.assertEqual(URL.objects.get().url, url)

    def test_create_rejects_bad_input_and_stores_nothing(self):
        for url in ("", "not a url", "ftp://example.com/file", None):
            with self.subTest(url=url):
                response = self.create(url)
                self.assertEqual(response.status_code, 400)
                self.assertIn("url", response.json())
        self.assertEqual(URL.objects.count(), 0)

    def test_create_tries_another_code_when_the_first_is_taken(self):
        URL.objects.create(url=LONG_URL, shortCode="taken1")

        with mock.patch("api.models.new_code", side_effect=["taken1", "free01"]):
            response = self.create()

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["shortCode"], "free01")

    def test_reading_the_details_does_not_count_as_a_visit(self):
        code = self.create().json()["shortCode"]

        response = self.client.get(f"/api/shorten/{code}/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["accessCount"], 0)

    def test_update_and_delete_use_the_short_code(self):
        code = self.create().json()["shortCode"]

        updated = self.client.put(
            f"/api/shorten/{code}/",
            {"url": "https://example.org/new"},
            content_type="application/json",
        )
        self.assertEqual(updated.status_code, 200)
        self.assertEqual(updated.json()["url"], "https://example.org/new")
        self.assertEqual(updated.json()["shortCode"], code)

        self.assertEqual(self.client.delete(f"/api/shorten/{code}/").status_code, 204)
        self.assertEqual(self.client.get(f"/api/shorten/{code}/").status_code, 404)


class RedirectTests(TestCase):
    def test_redirects_and_counts_the_visit(self):
        URL.objects.create(url=LONG_URL, shortCode="abc123")

        response = self.client.get("/abc123/")

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response["Location"], LONG_URL)
        self.assertEqual(URL.objects.get().accessCount, 1)

    def test_unknown_code_is_404(self):
        self.assertEqual(self.client.get("/nope00/").status_code, 404)


class ConcurrentVisitsTests(TransactionTestCase):
    def test_no_visit_is_lost(self):
        URL.objects.create(url=LONG_URL, shortCode="abc123")

        def visit(_):
            try:
                return Client().get("/abc123/").status_code
            finally:
                connection.close()

        with ThreadPoolExecutor(max_workers=10) as pool:
            statuses = list(pool.map(visit, range(100)))

        self.assertEqual(statuses, [302] * 100)
        self.assertEqual(URL.objects.get().accessCount, 100)
