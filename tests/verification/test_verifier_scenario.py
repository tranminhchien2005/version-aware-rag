import unittest

from src.verification.verify import scenario_issues, validate_verdicts


class ScenarioVerificationTests(unittest.TestCase):
    def issues(self, question, text, anchor, body):
        claim = {"claim_id": "c1", "text": text, "evidence_ids": ["s"]}
        source = {"chunk_id": "s", "url": "https://example.org/#" + anchor, "text": body}
        return scenario_issues(question, [claim], [source])

    def test_one_transfer_is_not_arbitrary_negative_rotation(self):
        args = ("collections.deque.rotate", "Rotating one step to the left is equivalent to moving one item.")
        claim = "Với số bước âm, collections.deque xoay sang trái, tương đương với việc lấy phần tử ở đầu trái sang cuối."
        self.assertIn("c1", self.issues("", claim, *args))
        self.assertFalse(self.issues("", claim.replace("số bước âm", "n=-1"), *args))
        self.assertFalse(self.issues("", "Với số bước âm, deque xoay sang trái.", *args))
        self.assertFalse(self.issues("", claim, args[0], "Rotate to the left."))

    def test_comparison_depends_on_question_premise(self):
        args = ("heapq.heapreplace", "Pop and return the smallest item from the heap.")
        claim = "Trả về phần tử nhỏ nhất ban đầu của đống (nhỏ hơn giá trị mới)."
        premise = "Thêm phần tử mới nhỏ hơn phần tử đầu."
        self.assertIn("c1", self.issues(premise, claim, *args))
        self.assertFalse(self.issues(premise, claim.replace("nhỏ hơn", "lớn hơn"), *args))
        self.assertFalse(self.issues(premise.replace("nhỏ hơn", "lớn hơn"), claim, *args))

    def test_rotation_counts_transfer_operations(self):
        args = ("collections.deque.rotate", "Rotating one step to the left is equivalent to moving one item.")
        claim = "Quay sang trái hai nấc luôn cho cùng kết quả như chỉ chuyển phần tử đầu xuống cuối đúng một lần."
        self.assertIn("c1", self.issues("", claim, *args))
        self.assertFalse(self.issues("", claim.replace("một lần", "2 lần"), *args))
        self.assertFalse(self.issues("", "Quay sang trái hai nấc trên deque không rỗng tương ứng thực hiện hai lần "
                                     "thao tác chuyển phần tử đầu xuống cuối.", *args))
        self.assertFalse(self.issues("", claim.replace("luôn", "trên deque có một phần tử"), *args))
        self.assertIn("c1", self.issues("", "Với deque có phần tử, một lượt lấy bên trái rồi nối sang phải là đủ "
                                        "để mô phỏng rotate(k) cho bất kỳ số nguyên k nhỏ hơn 0.", *args))

    def test_heap_comparison_binds_returned_and_inserted_values(self):
        args = ("heapq.heapreplace", "Pop and return the smallest item from the heap.")
        premise = "Thêm phần tử mới nhỏ hơn phần tử đầu."
        claim = "Nếu gọi kết quả của heapreplace là r và giá trị chèn là x, tình huống đã nêu cho {}."
        for wrong in ("r < x", "x > r"):
            self.assertIn("c1", self.issues(premise, claim.format(wrong), *args))
        for correct in ("x < r", "r > x", "y < x"):
            self.assertFalse(self.issues(premise, claim.format(correct), *args))
        self.assertIn("c1", self.issues(premise, "Theo giả thiết, giá trị mà heapreplace lấy ra từ heap cũ "
                                        "bé hơn món vừa đưa vào.", *args))

    def test_repeated_left_rotation_is_supported_with_sources_for_each_version(self):
        text = ("Rotate the deque n steps to the right. If n is negative, rotate to the left.\n\n"
                "When the deque is not empty, rotating one step to the right is equivalent "
                "to d.appendleft(d.pop()), and rotating one step to the left is equivalent to d.append(d.popleft()).")
        evidence = [{"chunk_id": version, "source_version": version, "evidence_role": "ordinary",
                     "url": f"https://docs.python.org/{version}/library/collections.html#collections.deque.rotate",
                     "text": text} for version in ("3.10", "3.11")]
        claim = {"claim_id": "c1", "applies_to": ["3.10", "3.11"], "evidence_ids": ["3.10", "3.11"],
                 "text": "Quay sang trái hai nấc trên deque không rỗng tương ứng thực hiện hai lần "
                         "thao tác chuyển phần tử đầu xuống cuối."}
        result = {"verdicts": [{"claim_id": "c1", "label": "insufficient", "evidence_ids": [],
                                "reason": "Nguồn chỉ minh họa một bước."}]}
        verdict = validate_verdicts(result, [claim], evidence, {})[0]
        self.assertEqual(verdict["label"], "supported")
        self.assertEqual(verdict["evidence_ids"], ["3.10", "3.11"])
        for incomplete in (claim["text"].replace("không rỗng", "rỗng"), claim["text"].replace("hai lần", "một lần")):
            self.assertEqual(validate_verdicts(result, [dict(claim, text=incomplete)], evidence, {})[0]["label"],
                             "insufficient")
        self.assertEqual(validate_verdicts(result, [dict(claim, evidence_ids=["3.10"])], evidence, {})[0]["label"],
                         "insufficient")
