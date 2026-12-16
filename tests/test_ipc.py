import unittest
from boxcar import IPCNamespaceSpec, parse_shm_size


class TestIPCNamespace(unittest.TestCase):
    def test_parse_shm_size(self):
        self.assertEqual(parse_shm_size("64m"), 64 * 1024 * 1024)
        self.assertEqual(parse_shm_size("512KiB"), 512 * 1024)
        self.assertEqual(parse_shm_size("1G"), 1024**3)
        self.assertEqual(parse_shm_size(16384), 16384)
        with self.assertRaises(ValueError):
            parse_shm_size("-5m")
        with self.assertRaises(ValueError):
            parse_shm_size("10x")

    def test_private_ipc_oci_export_and_sysctls(self):
        ipc = IPCNamespaceSpec(
            mode="private",
            shm_size="128m",
            msg_max=20,
            msgsize_max=16384,
            queues_max=128,
        )
        oci = ipc.to_oci()
        self.assertEqual(oci["namespace"], {"type": "ipc"})
        self.assertEqual(oci["shm_mount"]["destination"], "/dev/shm")
        self.assertIn(f"size={128 * 1024 * 1024}", oci["shm_mount"]["options"])
        self.assertEqual(
            oci["sysctls"],
            {
                "fs.mqueue.msg_max": "20",
                "fs.mqueue.msgsize_max": "16384",
                "fs.mqueue.queues_max": "128",
            },
        )

    def test_host_and_path_modes_and_validation(self):
        host_ipc = IPCNamespaceSpec(mode="host")
        self.assertIsNone(host_ipc.to_oci()["namespace"])
        self.assertIsNone(host_ipc.to_shm_mount())

        path_ipc = IPCNamespaceSpec(mode="path", namespace_path="/proc/1234/ns/ipc")
        self.assertEqual(path_ipc.to_oci()["namespace"], {"type": "ipc", "path": "/proc/1234/ns/ipc"})

        with self.assertRaises(ValueError):
            IPCNamespaceSpec(mode="invalid")
        with self.assertRaises(ValueError):
            IPCNamespaceSpec(mode="path")
        with self.assertRaises(ValueError):
            IPCNamespaceSpec(msg_max=0)


if __name__ == "__main__":
    unittest.main()
