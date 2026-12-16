import unittest
from boxcar import UTSNamespaceSpec, validate_hostname


class TestUTSNamespaceSpec(unittest.TestCase):
    def test_valid_hostname_and_etc_hosts(self):
        spec = UTSNamespaceSpec(hostname="worker-01", domainname="cluster.local")
        hosts = spec.render_etc_hosts()
        self.assertIn("127.0.0.1\tlocalhost", hosts)
        self.assertIn("127.0.1.1\tworker-01.cluster.local worker-01", hosts)

        oci = spec.to_oci()
        self.assertEqual(oci["hostname"], "worker-01")
        self.assertEqual(oci["domainname"], "cluster.local")
        self.assertEqual(oci["namespace"], {"type": "uts"})

    def test_validation_errors(self):
        with self.assertRaises(ValueError):
            validate_hostname("")
        with self.assertRaises(ValueError):
            validate_hostname("-bad-host")
        with self.assertRaises(ValueError):
            validate_hostname("bad..host")
        with self.assertRaises(ValueError):
            validate_hostname("a" * 65)


if __name__ == "__main__":
    unittest.main()
