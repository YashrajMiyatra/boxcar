import unittest
from boxcar import HugetlbCgroupSpec, HugepageLimitEntry


class TestHugetlbCgroupSpec(unittest.TestCase):
    def test_set_get_and_cgroup_files(self):
        spec = HugetlbCgroupSpec()
        spec.set_limit("2mb", 64 * 1024 * 1024)
        spec.set_limit("1GB", 2 * 1024 * 1024 * 1024)

        self.assertEqual(spec.get_limit("2MB"), 64 * 1024 * 1024)
        files = spec.to_cgroup_v2_files()
        self.assertEqual(
            files,
            {
                "hugetlb.1GB.max": str(2 * 1024 * 1024 * 1024),
                "hugetlb.2MB.max": str(64 * 1024 * 1024),
            },
        )

    def test_oci_roundtrip_and_remove(self):
        spec = HugetlbCgroupSpec()
        spec.set_limit("2MB", 33554432)
        oci = spec.to_oci()
        self.assertEqual(oci, [{"pageSize": "2MB", "limit": 33554432}])

        restored = HugetlbCgroupSpec.from_oci(oci)
        self.assertEqual(restored.get_limit("2MB"), 33554432)
        self.assertTrue(restored.remove_limit("2MB"))
        self.assertIsNone(restored.get_limit("2MB"))
        self.assertFalse(restored.remove_limit("2MB"))

    def test_validation_errors(self):
        with self.assertRaises(ValueError):
            HugepageLimitEntry("4KB", 1024)
        with self.assertRaises(ValueError):
            HugepageLimitEntry("2MB", -100)


if __name__ == "__main__":
    unittest.main()
