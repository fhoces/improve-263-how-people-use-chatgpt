"""Unit tests for build_request.py. Made-up inputs: they check that the code runs as written,
not any number of the paper."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "code"))
import build_request as br  # noqa: E402


class TestTable2Example(unittest.TestCase):
    """The paper's own synthetic example (Table 2, PAPER lines 378 to 386)."""

    def setUp(self):
        self.prompt = br.load_prompt()
        self.conv = [
            {"role": "user", "content": "give me 3 cultural activities to do with teens"},
            {"role": "assistant", "content": "1. Visit a museum ..."},
            {"role": "user", "content": "10 more"},
        ]

    def test_last_message_and_context(self):
        req = br.build_request(self.conv, 2, self.prompt)
        msgs = req["messages"]
        self.assertEqual(msgs[0]["role"], "system")
        self.assertEqual(msgs[-1], {"role": "user", "content": "10 more"})
        self.assertEqual(len(msgs) - 2, 2)  # two prior messages between prompt and target
        self.assertEqual(req["model"], "gpt-5-mini")

    def test_transcript_layout(self):
        req = br.build_request(self.conv, 2, self.prompt, layout="transcript")
        self.assertEqual(len(req["messages"]), 1)
        self.assertTrue(req["messages"][0]["content"].endswith("[user]: 10 more"))

    def test_prompt_file(self):
        self.assertIn("the only acceptable responses are 1 and 0", self.prompt)


class TestLimits(unittest.TestCase):
    def test_ten_prior_messages_at_most(self):
        conv = [{"role": "user" if i % 2 == 0 else "assistant", "content": "m%d" % i}
                for i in range(15)]
        req = br.build_request(conv, 14, "P")
        body = req["messages"][1:]
        self.assertEqual(len(body), 11)
        self.assertEqual(body[0]["content"], "m4")
        self.assertEqual(body[-1]["content"], "m14")

    def test_truncation_5000(self):
        conv = [{"role": "user", "content": "x" * 7000}]
        req = br.build_request(conv, 0, "P")
        self.assertEqual(len(req["messages"][-1]["content"]), 5000)

    def test_target_must_be_user(self):
        conv = [{"role": "assistant", "content": "a"}]
        with self.assertRaises(ValueError):
            br.build_request(conv, 0, "P")

    def test_privacy_filter_is_an_empty_slot(self):
        self.assertEqual(br.privacy_filter("abc"), "abc")


if __name__ == "__main__":
    unittest.main()
