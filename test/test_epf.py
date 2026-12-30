import io
import unittest
import xml.etree.ElementTree as etree

import canopen
from canopen import objectdictionary as od


def import_group(group):
    xml = f"<EPF><Dictionary><Parameters>{group}</Parameters></Dictionary></EPF>"
    return canopen.import_od(etree.fromstring(xml))


class TestEPF(unittest.TestCase):
    def test_bitrate_from_stream(self):
        for config, expected in [
            ('<CANopen BitRate="500U"/>', 500000),
            ('<CANopen/>', 250000),
            ('', None),
        ]:
            with self.subTest(config=config):
                source = io.StringIO(f"<EPF><Configuration>{config}</Configuration></EPF>")
                source.name = "device.epf"
                self.assertEqual(canopen.import_od(source).bitrate, expected)

    def test_variable_uses_group_name(self):
        dictionary = import_group("""
            <Group SymbolName="Temperature">
                <Parameter Index="0x2000" SubIndex="0" SymbolName="Raw" DataType="INTEGER16"
                           AccessType="ro" Factor="0.1" Unit="degC"
                           MinimumValue="-400" MaximumValue="850" DefaultValue="0">
                    <Description>Motor temperature</Description>
                </Parameter>
            </Group>
        """)
        var = dictionary[0x2000]
        self.assertIsInstance(var, od.ODVariable)
        self.assertIs(dictionary["Temperature"], var)
        self.assertEqual(var.description, "Motor temperature")
        self.assertEqual(var.data_type, od.INTEGER16)
        self.assertEqual(var.access_type, "ro")
        self.assertEqual(var.factor, 0.1)
        self.assertEqual(var.unit, "degC")
        self.assertEqual((var.min, var.max, var.default), (-400, 850, 0))

    def test_array(self):
        dictionary = import_group("""
            <Group SymbolName="Inputs">
                <Description>Analog inputs</Description>
                <Parameter Index="0x2001" SubIndex="0" SymbolName="Count" DataType="UNSIGNED8"/>
                <Parameter Index="0x2001" SubIndex="1" SymbolName="Voltage"
                           DataType="UNSIGNED16" ObjectType="ARRAY" Unit="mV"/>
            </Group>
        """)
        array = dictionary["Inputs"]
        self.assertIsInstance(array, od.ODArray)
        self.assertEqual(array.description, "Analog inputs")
        self.assertEqual(array[0].data_type, od.UNSIGNED8)
        self.assertEqual(array[1].unit, "mV")

    def test_record_with_value_and_bit_descriptions(self):
        dictionary = import_group("""
            <Group SymbolName="Drive">
                <Description>Drive status</Description>
                <Parameter Index="0x2002" SubIndex="0" SymbolName="Count" DataType="UNSIGNED8"/>
                <Parameter Index="0x2002" SubIndex="1" SymbolName="Status"
                           DataType="UNSIGNED16">
                    <ValueFieldDefs>
                        <ValueFieldDef Value="0x10" Description="Ready"/>
                    </ValueFieldDefs>
                    <BitFieldDefs>
                        <BitFieldDef Name="Mode" Bit="2,3"/>
                    </BitFieldDefs>
                </Parameter>
            </Group>
        """)
        record = dictionary[0x2002]
        self.assertIsInstance(record, od.ODRecord)
        self.assertEqual(record.description, "Drive status")
        self.assertIs(record["Status"], record[1])
        self.assertEqual(record[1].value_descriptions, {16: "Ready"})
        self.assertEqual(record[1].bit_definitions, {"Mode": [2, 3]})

    def test_unknown_data_type_warns_and_keeps_parameter(self):
        with self.assertLogs("canopen.objectdictionary.epf", level="WARNING") as logs:
            dictionary = import_group("""
                <Group SymbolName="Custom">
                    <Parameter Index="0x2003" SubIndex="0" SymbolName="Raw" DataType="VENDOR"/>
                </Group>
            """)
        self.assertIn("VENDOR", logs.output[0])
        self.assertIs(dictionary["Custom"], dictionary[0x2003])
