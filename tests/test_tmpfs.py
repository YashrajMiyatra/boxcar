import unittest
from boxcar import TmpfsMountSpec


class TestTmpfsMountSpec(unittest.TestCase):
    def test_tmpfs_options_and_oci_export(self):
        spec = TmpfsMountSpec(destination="/run", size_limit="128M", mode="0755", noexec=True)
        oci = spec.to_oci()
        self.assertEqual(oci["type"], "tmpfs")
        self.assertEqual(oci["destination"], "/run")
        self.assertEqual(oci["options"], ["rw", "nodev", "nosuid", "noexec", "size=128m", "mode=0755"])

    def test_validation_guards(self):
        with self.assertRaises(ValueError):
            TmpfsMountSpec(destination="relative/tmp")
        with self.assertRaises(ValueError):
            TmpfsMountSpec(size_limit="badsize")
        with self.assertRaises(ValueError):
            TmpfsMountSpec(mode="999")


if __name__ == "__main__":
    unittest.main()
