import ast
import inspect
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

from run import AmazonExample


class AmazonExampleTest(unittest.IsolatedAsyncioTestCase):
    @patch.object(AmazonExample, "STORES", {"web-scraping.dev"})
    def test_normalize(self):
        base = "https://web-scraping.dev"
        self.assertEqual(AmazonExample.normalize("product", base + "/mug/dp/SAMPLE0001?ref=item"), base + "/dp/SAMPLE0001")
        self.assertEqual(AmazonExample.normalize("reviews", base + "/dp/SAMPLE0001/"), base + "/dp/SAMPLE0001")
        self.assertEqual(AmazonExample.normalize("search", base + "/s?k=mug&page=2#top"), base + "/s?k=mug&page=2")
        for mode, url in [
            ("product", base + "/s?k=mug"),
            ("product", "https://httpbin.dev/dp/SAMPLE0001"),
            ("reviews", base + "/dp/short"),
            ("search", base + "/dp/SAMPLE0001"),
            ("search", base + "/s?k="),
        ]:
            with self.subTest(url=url), self.assertRaises(ValueError):
                AmazonExample.normalize(mode, url)

    async def test_contract(self):
        # Read signatures without importing the network client or executing the downloaded module.
        tree = ast.parse(Path(__file__).with_name("amazon.py").read_text(encoding="utf-8"))
        methods = {node.name: node for node in tree.body if isinstance(node, ast.AsyncFunctionDef)}
        url = "https://web-scraping.dev/product/1"
        for mode, kwargs in [("product", {}), ("reviews", {}), ("search", {"max_pages": 1})]:
            with self.subTest(mode=mode):
                name = f"scrape_{mode}"
                args = methods[name].args
                params = []
                positional = args.posonlyargs + args.args
                for index, arg in enumerate(positional):
                    kind = inspect.Parameter.POSITIONAL_ONLY if index < len(args.posonlyargs) else inspect.Parameter.POSITIONAL_OR_KEYWORD
                    default = inspect.Parameter.empty if index < len(positional) - len(args.defaults) else None
                    params.append(inspect.Parameter(arg.arg, kind, default=default))
                for arg, value in zip(args.kwonlyargs, args.kw_defaults):
                    default = inspect.Parameter.empty if value is None else None
                    params.append(inspect.Parameter(arg.arg, inspect.Parameter.KEYWORD_ONLY, default=default))
                inspect.Signature(params).bind(url, **kwargs)
                scrape = AsyncMock(return_value=[])
                module = SimpleNamespace(BASE_CONFIG={}, **{name: scrape})
                with patch.dict("sys.modules", {"amazon": module}):
                    self.assertEqual(await AmazonExample.run(mode, url), [])
                scrape.assert_awaited_once_with(url, **kwargs)
                self.assertIn("correlation_id", module.BASE_CONFIG)
