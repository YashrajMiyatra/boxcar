import unittest
from boxcar import RootfsPropagationSpec, VALID_PROPAGATION_MODES


class TestRootfsPropagation(unittest.TestCase):
    def test_valid_modes_and_oci_export(self):
        spec = RootfsPropagationSpec("rslave")
        self.assertEqual(spec.mode, "rslave")
        self.assertEqual(spec.render_mount_flag(), "--make-rslave")
        self.assertEqual(spec.to_oci(), {"linux": {"rootfsPropagation": "rslave"}})
        self.assertIn("rprivate", VALID_PROPAGATION_MODES)

    def test_invalid_mode_raises(self):
        with self.assertRaises(ValueError):
            RootfsPropagationSpec("shared-invalid")


if __name__ == "__main__":
    unittest.main()
