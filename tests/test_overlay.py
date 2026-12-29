import unittest
from boxcar import OverlayMountSpec


class TestOverlayMountSpec(unittest.TestCase):
    def test_writable_and_readonly_overlay_oci(self):
        rw = OverlayMountSpec(
            lowerdirs=["/layers/base", "/layers/app"],
            upperdir="/var/lib/boxcar/upper",
            workdir="/var/lib/boxcar/work",
            target="/merged",
        )
        oci = rw.to_oci()
        self.assertEqual(oci["type"], "overlay")
        self.assertEqual(
            oci["options"],
            [
                "lowerdir=/layers/base:/layers/app",
                "upperdir=/var/lib/boxcar/upper",
                "workdir=/var/lib/boxcar/work",
            ],
        )

        ro = OverlayMountSpec(lowerdirs=["/layers/base"], target="/ro", read_only=True)
        self.assertEqual(ro.render_options(), ["lowerdir=/layers/base", "ro"])

    def test_validation_guards(self):
        with self.assertRaises(ValueError):
            OverlayMountSpec(lowerdirs=[], read_only=True)
        with self.assertRaises(ValueError):
            OverlayMountSpec(lowerdirs=["relative/layer"], read_only=True)
        with self.assertRaises(ValueError):
            OverlayMountSpec(lowerdirs=["/layers/base"], upperdir="/u", workdir=None, read_only=False)


if __name__ == "__main__":
    unittest.main()
