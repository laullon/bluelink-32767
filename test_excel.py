import io
import unittest
from contextlib import redirect_stdout
from types import SimpleNamespace
from unittest.mock import Mock, patch

from bluelink_excel import read_rows, report_excel

HEADER = (None, "Distance(km)", "Energy Usage (kWh)", "Recuperation (kWh)")


class ExcelTests(unittest.TestCase):
    def test_text_numbers_and_unknown_distance(self):
        rows = [("Title",), HEADER, (None, "Less than 1 km", "0.01", "0"),
                (None, 286, "34.99", "3.16"), (None, None)]
        self.assertEqual(read_rows(rows), [(3, None, 0.01, 0), (4, 286, 34.99, 3.16)])

    def test_spanish_headers_and_decimal_comma(self):
        rows = [("Recuperación (kWh)", "Distancia (km)", "Consumo de energía (kWh)"),
                ("3,16", "286,0", "34,99")]
        self.assertEqual(read_rows(rows), [(2, 286, 34.99, 3.16)])

    def test_invalid_export(self):
        for rows in ([], [HEADER], [("Distance(mi)", *HEADER[2:]), (2, 1, 0)],
                     [HEADER, (None, 12, "NaN", 1)], [HEADER, (None, -1, 1, 0)]):
            with self.assertRaises(ValueError):
                read_rows(rows)

    def test_totals_only_and_no_private_labels(self):
        book = Mock()
        book.active.values = [HEADER, ("private", 286, 34.99, 3.16),
                              ("private", 200, 0, 0), ("private", "Less than 1 km", 1, 0)]
        module = SimpleNamespace(load_workbook=Mock(return_value=book))
        with patch.dict("sys.modules", {"openpyxl": module}), redirect_stdout(io.StringIO()) as out:
            self.assertEqual(report_excel("local.xlsx"), 0)
        book.close.assert_called_once()
        text = out.getvalue()
        self.assertIn("8.17", text)
        self.assertIn("12.23", text)
        self.assertIn("1/3", text)
        self.assertNotIn("private", text)
        self.assertNotIn("32767", text)
