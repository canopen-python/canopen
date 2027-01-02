import unittest
from unittest.mock import Mock

from canopen.timestamp import OFFSET, ONE_DAY, TimeProducer


class TestTimeRange(unittest.TestCase):
    def test_day_counter_bounds(self):
        network = Mock()
        producer = TimeProducer(network)
        for value in (0, OFFSET - 1, OFFSET + ONE_DAY * 65536):
            with self.assertRaises(ValueError):
                producer.transmit(value)
        network.send_message.assert_not_called()
        producer.transmit(OFFSET)
        network.send_message.assert_called_once_with(0x100, bytes(6))
