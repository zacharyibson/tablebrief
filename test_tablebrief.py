import unittest

from tablebrief import profile_csv, render

SAMPLE = """city,population,founded,coastal
Lisbon,545000,1147,yes
Porto,237000,1123,yes
Braga,193000,,no
Lisbon,545000,1147,yes
"""


class TestTableBrief(unittest.TestCase):
    def test_shape_and_duplicates(self):
        p = profile_csv(SAMPLE)
        self.assertEqual((p.rows, p.columns, p.duplicate_rows), (4, 4, 1))

    def test_type_inference(self):
        kinds = {c.name: c.kind for c in profile_csv(SAMPLE).profiles}
        self.assertEqual(
            kinds,
            {
                "city": "text",
                "population": "integer",
                "founded": "integer",
                "coastal": "boolean",
            },
        )

    def test_missing_values(self):
        founded = profile_csv(SAMPLE).profiles[2]
        self.assertEqual((founded.missing, founded.missing_pct), (1, 25.0))

    def test_numeric_summary(self):
        pop = profile_csv(SAMPLE).profiles[1]
        self.assertEqual(pop.numeric["min"], 193000)
        self.assertEqual(pop.numeric["max"], 545000)
        self.assertEqual(pop.numeric["median"], 391000)

    def test_top_values(self):
        city = profile_csv(SAMPLE).profiles[0]
        self.assertEqual(city.top_values[0], ["Lisbon", 2])
        self.assertEqual(city.unique, 3)

    def test_dates_and_decimals(self):
        p = profile_csv("day,temp\n2026-01-01,3.5\n2026-01-02,-1.25\n")
        self.assertEqual([c.kind for c in p.profiles], ["date", "number"])

    def test_ragged_and_empty(self):
        p = profile_csv("a,b,c\n1,2\n3,4,5,6\n")
        self.assertEqual(p.rows, 2)
        self.assertEqual(p.profiles[2].missing, 1)
        self.assertEqual(profile_csv("").rows, 0)

    def test_bom_header_is_clean(self):
        p = profile_csv("\ufeffname,age\nAda,36\n")
        self.assertEqual([c.name for c in p.profiles], ["name", "age"])

    def test_invalid_date_is_text(self):
        # 2023-02-30 does not exist; the demo JS must agree (no rollover).
        p = profile_csv("day\n2023-02-30\n2023-03-01\n")
        self.assertEqual(p.profiles[0].kind, "text")

    def test_mid_field_quotes_are_literal(self):
        # Quotes only open a quoted field at the start of a field.
        p = profile_csv('name,n\nsay "hi",2\nbye,3\n')
        self.assertEqual(p.profiles[0].top_values[0], ['say "hi"', 1])
        self.assertEqual(p.profiles[1].kind, "integer")

    def test_render_mentions_shape(self):
        self.assertIn("4 rows x 4 columns", render(profile_csv(SAMPLE)))


if __name__ == "__main__":
    unittest.main()
