import unittest
from unittest.mock import Mock

from canopen.sync import SyncProducer


class TestPeriod(unittest.TestCase):
    def test_invalid_override_preserves_period(self):
        network = Mock()
        producer = SyncProducer(network)
        producer.period = 0.1
        for period in (-1, float("nan"), float("inf"), 0):
            with self.assertRaises(ValueError):
                producer.start(period)
            self.assertEqual(producer.period, 0.1)
        network.send_periodic.assert_not_called()
        producer.start()
        network.send_periodic.assert_called_once_with(0x80, b"", 0.1)
