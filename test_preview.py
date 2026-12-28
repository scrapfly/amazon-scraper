import json
import unittest

from preview import Example


class ProductPreviewTest(unittest.TestCase):
    def test_product(self):
        rows = json.loads(Example.PATH.read_text(encoding="utf-8"))
        self.assertIsInstance(rows, list)
        self.assertEqual(
            Example.fields(rows),
            ["asin", "description", "features", "images", "info_table", "name", "rating_count", "stars", "style"],
        )

    def test_missing_asin(self):
        with self.assertRaisesRegex(ValueError, "Missing field asin"):
            Example.fields([{"name": "Mug"}])

    def test_empty(self):
        for payload in (None, {}, [], [None]):
            with self.subTest(payload=payload), self.assertRaises(ValueError):
                Example.fields(payload)


if __name__ == "__main__":
    unittest.main()
