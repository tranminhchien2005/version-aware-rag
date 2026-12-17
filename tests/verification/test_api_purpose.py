import unittest

from src.verification.verify import api_purpose_gap


class ApiPurposeTests(unittest.TestCase):
    def check_gap(self, question, answer, anchor):
        return api_purpose_gap(question, [], [{"text": answer, "evidence_ids": ["a"]}],
                               [{"chunk_id": "a", "url": "https://docs.python.org/#" + anchor}])

    def test_terminal_is_not_just_eof(self):
        question = "Trong token, hàm nào kiểm tra ký hiệu terminal?"
        answer = "token.ISEOF(x) trả True."
        gap = self.check_gap(question, answer, "token.ISEOF")
        self.assertFalse(gap["complete"])
        self.assertIsNone(self.check_gap(question, "token.ISTERMINAL(x)", "token.ISTERMINAL"))
        self.assertIsNone(self.check_gap("Trong token, kiểm tra EOF thế nào?", answer, "token.ISEOF"))

    def test_sequence_alone_does_not_explain_purpose(self):
        question = "Tham số state được sử dụng như thế nào?"
        answer = "Gọi lần lượt với state == 0, 1, 2, ... đến khi trả None."
        anchor = "rlcompleter.Completer.complete"
        self.assertFalse(self.check_gap(question, answer, anchor)["complete"])
        self.assertIsNone(self.check_gap(question, answer + " Mỗi lần lấy gợi ý tiếp theo.", anchor))
        self.assertIsNone(self.check_gap("Dãy state dừng khi nào?", answer, anchor))
        self.assertIsNone(self.check_gap(question, answer, "other.complete"))
