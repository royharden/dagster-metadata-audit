import contextlib
import io
import json
import unittest

from audit import report


def row(name="A", count=1, status="ok"):
    return {"asset": name, "row_count": count, "status": status}


class AuditTests(unittest.TestCase):
    def test_exact_workflow_and_repeatability(self):
        before, after = [row()], [row("B", 2), row("A", 0, "failed")]
        expected = ('{"current_total_rows":2,"current_failures":1,"assets":'
                    '[{"asset":"A","change":"changed","row_delta":-1,"status":"failed"},'
                    '{"asset":"B","change":"new","row_delta":null,"status":"ok"}]}')
        self.assertEqual(report(before, after), expected)
        self.assertEqual(report(before, list(reversed(after))), expected)
        self.assertEqual(report(before, after).encode(), report(before, after).encode())

    def test_all_classifications(self):
        result = json.loads(report([row("A"), row("B"), row("C")],
                                   [row("A"), row("B", 1, "failed"), row("D", 0)]))
        self.assertEqual(result["assets"], [
            {"asset": "A", "change": "unchanged", "row_delta": 0, "status": "ok"},
            {"asset": "B", "change": "changed", "row_delta": 0, "status": "failed"},
            {"asset": "C", "change": "removed", "row_delta": None, "status": None},
            {"asset": "D", "change": "new", "row_delta": None, "status": "ok"}])

    def test_empty_and_bounds(self):
        self.assertEqual(report([], []), '{"current_total_rows":0,"current_failures":0,"assets":[]}')
        self.assertEqual(json.loads(report([], [row("x" * 64, 0)]))["current_total_rows"], 0)
        self.assertEqual(len(json.loads(report([], [row(str(i)) for i in range(100)]))["assets"]), 100)

    def test_reject_atomically_in_either_snapshot(self):
        invalid = [[row(), row()], [row(count=-1)], [row(count=True)],
                   [row(count=False)], [row(count=1.0)], [row(status="unknown")],
                   [row("")], [row(" ")], [row("x" * 65)],
                   [dict(row(), extra=1)], [{"asset": "A"}], [None], {},
                   [row(str(i)) for i in range(101)]]
        for bad in invalid:
            for before, after in ((bad, [row("Z")]), ([row("Z")], bad)):
                with self.subTest(bad=bad), contextlib.redirect_stdout(io.StringIO()) as output:
                    with self.assertRaises(ValueError):
                        report(before, after)
                    self.assertEqual(output.getvalue(), "")


if __name__ == "__main__":
    unittest.main()
