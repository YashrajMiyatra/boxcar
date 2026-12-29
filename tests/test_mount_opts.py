import unittest
from boxcar import MountOptionsSpec


class TestMountOptionsSpec(unittest.TestCase):
    def test_valid_normalization_and_oci(self):
        spec = MountOptionsSpec(["RO", "nosuid", "nodev", "nosuid", "relatime"])
        self.assertEqual(spec.to_oci(), ["ro", "nosuid", "nodev", "relatime"])

    def test_conflict_and_unknown_guards(self):
        with self.assertRaises(ValueError):
            MountOptionsSpec(["ro", "rw"])
        with self.assertRaises(ValueError):
            MountOptionsSpec(["noatime", "relatime"])
        with self.assertRaises(ValueError):
            MountOptionsSpec(["nosuid", "suid"])
        with self.assertRaises(ValueError):
            MountOptionsSpec(["unknown_opt"])


if __name__ == "__main__":
    unittest.main()
