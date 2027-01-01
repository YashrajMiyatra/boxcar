import unittest

from boxcar import SwapCgroupSpec
from boxcar.swap import parse_swap_limit


class TestSwapCgroupSpec(unittest.TestCase):
    def test_swap_limit_parsing_and_oci_export(self):
        spec = SwapCgroupSpec(swap_limit="128m", swappiness=10, disable_oom_killer=True)
        self.assertEqual(spec.swap_bytes, 128 * 1024 * 1024)
        self.assertEqual(
            spec.render_cgroup_files(),
            {
                "memory.swap.max": str(128 * 1024 * 1024),
                "memory.swappiness": "10",
                "memory.oom_control": "1",
            },
        )
        self.assertEqual(
            spec.to_oci(),
            {
                "linux": {
                    "resources": {
                        "memory": {
                            "swap": 128 * 1024 * 1024,
                            "swappiness": 10,
                            "disableOOMKiller": True,
                        }
                    }
                }
            },
        )

    def test_unlimited_and_zero_swap(self):
        self.assertIsNone(parse_swap_limit("max"))
        self.assertIsNone(parse_swap_limit("-1"))
        self.assertEqual(parse_swap_limit("0"), 0)

        spec = SwapCgroupSpec(swap_limit="max", swappiness=0)
        self.assertEqual(spec.render_cgroup_files()["memory.swap.max"], "max")
        self.assertEqual(spec.to_oci()["linux"]["resources"]["memory"]["swap"], -1)

    def test_validation_errors(self):
        with self.assertRaises(ValueError):
            SwapCgroupSpec(swap_limit="invalid")
        with self.assertRaises(ValueError):
            SwapCgroupSpec(swappiness=-1)
        with self.assertRaises(ValueError):
            SwapCgroupSpec(swappiness=101)


if __name__ == "__main__":
    unittest.main()
