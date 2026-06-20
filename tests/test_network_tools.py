import unittest
from unittest.mock import MagicMock, patch

from scapy.all import ICMP, IP, TCP, UDP

import network_capture
import port_scanner


class PacketDescriptionTests(unittest.TestCase):
    def test_tcp_packet(self):
        row = network_capture.describe_packet(IP(src="10.0.0.1", dst="10.0.0.2") / TCP(sport=12345, dport=443, flags="S"), 7)
        self.assertEqual(row[0], 7)
        self.assertEqual(row[2:5], ("10.0.0.1", "10.0.0.2", "TCP"))
        self.assertIn("12345 → 443", row[6])

    def test_udp_and_icmp_packets(self):
        udp = network_capture.describe_packet(IP() / UDP(sport=53, dport=50000), 1)
        icmp = network_capture.describe_packet(IP() / ICMP(type=8, code=0), 2)
        self.assertEqual(udp[4], "UDP")
        self.assertEqual(icmp[4], "ICMP")


class PortScannerTests(unittest.TestCase):
    @patch("port_scanner.socket.socket")
    def test_open_port_is_returned(self, socket_factory):
        sock = MagicMock()
        sock.__enter__.return_value = sock
        sock.connect_ex.return_value = 0
        socket_factory.return_value = sock
        result = port_scanner.scan_port("127.0.0.1", 80)
        self.assertEqual(result[0], 80)

    @patch("port_scanner.socket.socket")
    def test_closed_port_is_ignored(self, socket_factory):
        sock = MagicMock()
        sock.__enter__.return_value = sock
        sock.connect_ex.return_value = 111
        socket_factory.return_value = sock
        self.assertIsNone(port_scanner.scan_port("127.0.0.1", 81))


if __name__ == "__main__":
    unittest.main()
