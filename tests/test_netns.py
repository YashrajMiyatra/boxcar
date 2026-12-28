import unittest
from boxcar import NetworkNamespaceSpec


class TestNetworkNamespace(unittest.TestCase):
    def test_isolated_shared_and_host_network(self):
        isolated = NetworkNamespaceSpec(enable_loopback=True, mtu=9000)
        self.assertEqual(isolated.to_oci(), {"type": "network"})
        self.assertEqual(isolated.render_unshare_flags(), ["--net"])
        self.assertEqual(isolated.mtu, 9000)

        shared = NetworkNamespaceSpec(namespace_path="/var/run/netns/cni-boxcar")
        self.assertEqual(shared.to_oci(), {"type": "network", "path": "/var/run/netns/cni-boxcar"})
        self.assertEqual(shared.render_unshare_flags(), [])

        host = NetworkNamespaceSpec(host_net=True)
        self.assertIsNone(host.to_oci())
        self.assertEqual(host.render_unshare_flags(), [])

    def test_validation_guards(self):
        with self.assertRaises(ValueError):
            NetworkNamespaceSpec(host_net=True, namespace_path="/var/run/netns/test")
        with self.assertRaises(ValueError):
            NetworkNamespaceSpec(namespace_path="netns/relative")
        with self.assertRaises(ValueError):
            NetworkNamespaceSpec(mtu=0)


if __name__ == "__main__":
    unittest.main()
