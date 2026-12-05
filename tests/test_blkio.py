import unittest
from boxcar import BlkioCgroupSpec, BlkioThrottleDevice


class TestBlkioCgroupSpec(unittest.TestCase):
    def test_cgroup_v2_io_max_formatting(self):
        spec = BlkioCgroupSpec(weight=500)
        spec.add_read_bps_limit(8, 0, 10485760)
        spec.add_write_bps_limit(8, 0, 5242880)
        spec.add_read_iops_limit(259, 0, 1000)

        lines = spec.to_cgroup_v2_io_max()
        self.assertEqual(lines, ["259:0 riops=1000", "8:0 rbps=10485760 wbps=5242880"])

    def test_to_oci_serialization(self):
        spec = BlkioCgroupSpec(weight=250)
        spec.add_write_iops_limit(8, 16, 2000)
        oci = spec.to_oci()
        self.assertEqual(oci["weight"], 250)
        self.assertEqual(
            oci["throttleWriteIOPSDevice"],
            [{"major": 8, "minor": 16, "rate": 2000}],
        )
        self.assertNotIn("throttleReadBpsDevice", oci)

    def test_validation_errors(self):
        with self.assertRaises(ValueError):
            BlkioCgroupSpec(weight=5)  # < 10
        with self.assertRaises(ValueError):
            BlkioCgroupSpec(weight=1500)  # > 1000
        with self.assertRaises(ValueError):
            BlkioThrottleDevice(-1, 0, 1024)
        with self.assertRaises(ValueError):
            BlkioThrottleDevice(8, 0, 0)


if __name__ == "__main__":
    unittest.main()
