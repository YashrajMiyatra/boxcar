import unittest
from boxcar import CpusetCgroupSpec, parse_cpu_range, format_cpu_range


class TestCpusetCgroupSpec(unittest.TestCase):
    def test_range_parsing_and_formatting(self):
        self.assertEqual(parse_cpu_range("0-3,6,8-9"), [0, 1, 2, 3, 6, 8, 9])
        self.assertEqual(format_cpu_range([0, 1, 2, 3, 6, 8, 9]), "0-3,6,8-9")

    def test_cgroup_v2_and_oci_output(self):
        spec = CpusetCgroupSpec(cpus="2,3,0,1", mems="0-1")
        self.assertEqual(spec.cpu_ids, [0, 1, 2, 3])
        self.assertEqual(
            spec.to_cgroup_v2_files(),
            {"cpuset.cpus": "0-3", "cpuset.mems": "0-1"},
        )
        self.assertEqual(spec.to_oci(), {"cpus": "0-3", "mems": "0-1"})

    def test_validation_errors(self):
        with self.assertRaises(ValueError):
            parse_cpu_range("")
        with self.assertRaises(ValueError):
            parse_cpu_range("4-2")
        with self.assertRaises(ValueError):
            parse_cpu_range("-1")


if __name__ == "__main__":
    unittest.main()
