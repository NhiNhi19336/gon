"""Tests for ngu_canh.py. Run: python3 -m unittest discover -s tests"""
import contextlib
import importlib.util
import io
import os
import shutil
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "..", "plugins", "gon", "skills", "ngu-canh", "ngu_canh.py")
SAMPLE = os.path.join(HERE, "fixtures", "sample.jsonl")  # synthetic transcript, no real data

spec = importlib.util.spec_from_file_location("ngu_canh", SCRIPT)
nc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(nc)


def run(*argv):
    nc.LANG[0] = "vi"
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        nc.main(list(argv))
    return buf.getvalue()


class Metrics(unittest.TestCase):
    def test_real_usage_totals(self):
        m = dict(nc.metrics(SAMPLE))
        self.assertEqual(m["lượt"], 4)
        self.assertEqual(m["ngữ cảnh cuối"], 37600)
        self.assertEqual(m["nền"], 20000)
        self.assertEqual(m["output"], 750)
        self.assertEqual(m["input đã xử lý"], 122000)
        self.assertEqual(m["  không cache"], 40)

    def test_attribution_sums_to_growth(self):
        steps = nc.parse(SAMPLE)
        nc.attribute(steps)
        for s in steps[1:]:
            self.assertAlmostEqual(sum(it["tok"] for it in s["items"]) + s["system"], s["rest"], delta=1)


class Output(unittest.TestCase):
    def test_breakdown_en(self):
        out = run(SAMPLE, "--en")
        self.assertIn("Context: 37.6k tokens · 4 turns", out)
        self.assertIn("package-lock.json: generated file → deny", out)
        self.assertIn("npm test: long output", out)
        self.assertLess(out.index("package-lock.json"), out.index("npm test"))

    def test_breakdown_vi(self):
        self.assertIn("Ngữ cảnh: 37.6k token", run(SAMPLE))

    def test_compare_same_session(self):
        out = run("--compare", SAMPLE, SAMPLE, "--en")
        self.assertIn("final context", out)
        self.assertNotIn("+1%", out)

    def test_list_reads_only_config_dir(self):
        tmp = tempfile.mkdtemp()
        old = os.environ.get("CLAUDE_CONFIG_DIR")
        try:
            os.makedirs(os.path.join(tmp, "projects", "p"))
            shutil.copy(SAMPLE, os.path.join(tmp, "projects", "p", "abc.jsonl"))
            os.environ["CLAUDE_CONFIG_DIR"] = tmp
            out = run("--list", "--en")
            self.assertIn("abc", out)
            self.assertIn("fix the failing test", out)
        finally:
            if old is None:
                os.environ.pop("CLAUDE_CONFIG_DIR", None)
            else:
                os.environ["CLAUDE_CONFIG_DIR"] = old
            shutil.rmtree(tmp)


if __name__ == "__main__":
    unittest.main()
