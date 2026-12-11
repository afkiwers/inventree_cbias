"""Run with Django initialized in an InvenTree environment."""
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import patch

from inventree_cbias.CbiasPlugin import CbiasPlugin, Part


class CapacitorDetectionTests(TestCase):
    def test_detection_marker_is_independent_of_nominal_value(self):
        plugin = CbiasPlugin()
        settings = {'CATEGORY_KEYWORD': 'capacitor', 'CAPACITANCE_PARAMETER': 'Value'}
        part = SimpleNamespace(category=SimpleNamespace(pathstring='Passives/Resistors'))
        with patch.object(plugin, 'get_setting', side_effect=settings.get), \
             patch.object(Part.objects, 'select_related') as query, \
             patch.object(plugin, 'parameter_template_names', return_value={'value'}) as templates:
            query.return_value.filter.return_value.first.return_value = part
            names = plugin.parameter_names()
            self.assertTrue(plugin.is_capacitor(1, names))

            settings['DETECTION_PARAMETER'] = '  Capacitor Type  '
            self.assertFalse(plugin.is_capacitor(1, names))
            for indicator in ('capacitor type', 'cbias curve', 'cbias'):
                with self.subTest(indicator=indicator):
                    templates.return_value = {'value', indicator}
                    self.assertTrue(plugin.is_capacitor(1, names))

            templates.return_value = {'value'}
            part.category.pathstring = 'Passives/Capacitors/Ceramic'
            self.assertTrue(plugin.is_capacitor(1, names))
            self.assertEqual(plugin.parameter_names()['capacitance'], 'Value')
