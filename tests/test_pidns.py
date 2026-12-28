import unittest
from boxcar import PIDNamespaceSpec


class TestPIDNamespace(unittest.TestCase):
    def test_isolated_and_shared_oci_serialization(self):
        isolated = PIDNamespaceSpec(reap_children=True, init_command=["/sbin/tini", "--"])
        self.assertEqual(isolated.to_oci(), {"type": "pid"})
        self.assertEqual(isolated.render_unshare_flags(), ["--pid", "--fork", "--mount-proc"])

        shared = PIDNamespaceSpec(namespace_path="/proc/1234/ns/pid")
        self.assertEqual(shared.to_oci(), {"type": "pid", "path": "/proc/1234/ns/pid"})
        self.assertEqual(shared.render_unshare_flags(), [])

        host = PIDNamespaceSpec(host_pid=True)
        self.assertIsNone(host.to_oci())
        self.assertEqual(host.render_unshare_flags(), [])

    def test_validation_guards(self):
        with self.assertRaises(ValueError):
            PIDNamespaceSpec(host_pid=True, namespace_path="/proc/1/ns/pid")
        with self.assertRaises(ValueError):
            PIDNamespaceSpec(namespace_path="relative/pid")
        with self.assertRaises(ValueError):
            PIDNamespaceSpec(init_command=[])


if __name__ == "__main__":
    unittest.main()
