import unittest
from boxcar import TimeNamespaceSpec, ClockOffset


class TestTimeNamespace(unittest.TestCase):
    def test_oci_serialization_and_proc_rendering(self):
        spec = TimeNamespaceSpec(
            monotonic=ClockOffset(secs=3600, nanosecs=500),
            boottime=ClockOffset(secs=-120, nanosecs=0),
        )
        oci = spec.to_oci()
        self.assertEqual(oci["namespace"], {"type": "time"})
        self.assertEqual(oci["timeOffsets"]["monotonic"], {"secs": 3600, "nanosecs": 500})
        self.assertEqual(oci["timeOffsets"]["boottime"], {"secs": -120, "nanosecs": 0})
        self.assertEqual(
            spec.render_timens_offsets(),
            "monotonic 3600 500\nboottime -120 0\n",
        )

    def test_shared_namespace_path_and_validation(self):
        spec = TimeNamespaceSpec(namespace_path="/proc/42/ns/time")
        self.assertEqual(spec.to_oci()["namespace"], {"type": "time", "path": "/proc/42/ns/time"})

        with self.assertRaises(ValueError):
            ClockOffset(secs=1, nanosecs=1_000_000_000)


if __name__ == "__main__":
    unittest.main()
