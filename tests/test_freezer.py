import unittest

from boxcar import CgroupFreezerSpec


class TestCgroupFreezerSpec(unittest.TestCase):
    def test_default_thawed_and_transitions(self):
        spec = CgroupFreezerSpec()
        self.assertFalse(spec.frozen)
        self.assertEqual(spec.render_value(), "0")
        self.assertEqual(spec.render_cgroup_path(), "/sys/fs/cgroup/boxcar/cgroup.freeze")

        spec.freeze()
        self.assertTrue(spec.frozen)
        self.assertEqual(spec.render_value(), "1")

        self.assertFalse(spec.toggle())
        self.assertEqual(spec.render_value(), "0")

        spec.freeze()
        spec.thaw()
        self.assertFalse(spec.frozen)

    def test_to_oci_serialization(self):
        spec = CgroupFreezerSpec(frozen=True, cgroup_name="containers/worker-1")
        self.assertEqual(
            spec.render_cgroup_path(base="/sys/fs/cgroup/"),
            "/sys/fs/cgroup/containers/worker-1/cgroup.freeze",
        )
        self.assertEqual(
            spec.to_oci(),
            {
                "linux": {
                    "cgroupsPath": "/containers/worker-1",
                    "freezer": {
                        "frozen": True,
                        "cgroupFreezeValue": "1",
                    },
                }
            },
        )

    def test_invalid_cgroup_name(self):
        for bad in ("", "bad name", "/leading", "trailing/", "a/../b", "a//b"):
            with self.assertRaises(ValueError):
                CgroupFreezerSpec(cgroup_name=bad)


if __name__ == "__main__":
    unittest.main()
