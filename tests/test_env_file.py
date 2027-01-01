import tempfile
import unittest
from pathlib import Path

from boxcar import EnvFileLoader


class TestEnvFileLoader(unittest.TestCase):
    def test_parse_merge_and_render(self):
        loader = EnvFileLoader()
        raw = """
        # Database configuration
        APP_ENV=production
        export PORT="8080"
        GREETING='hello world'
        EMPTY=
        """
        parsed = loader.parse(raw)
        self.assertEqual(
            parsed,
            {
                "APP_ENV": "production",
                "PORT": "8080",
                "GREETING": "hello world",
                "EMPTY": "",
            },
        )
        merged = loader.merge(parsed, {"PORT": "9090", "DEBUG": "false"})
        self.assertEqual(
            loader.render_env_list(merged),
            ["APP_ENV=production", "PORT=9090", "GREETING=hello world", "EMPTY=", "DEBUG=false"],
        )

    def test_load_from_disk_and_errors(self):
        loader = EnvFileLoader()
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "test.env"
            p.write_text("KEY=val\n", encoding="utf-8")
            self.assertEqual(loader.load(p), {"KEY": "val"})

        with self.assertRaises(ValueError):
            loader.parse("NO_EQUALS_LINE")
        with self.assertRaises(ValueError):
            loader.parse("1BAD_KEY=val")


if __name__ == "__main__":
    unittest.main()
