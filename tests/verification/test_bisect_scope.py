import unittest

from src.core.pipeline import Pipeline
from tests.fixtures import CONFIG, QueueClient, chunk, retriever, verdict, verification


class BisectScopeTests(unittest.TestCase):
    def run_case(self, api, question, answer, source, *, use_model=False):
        evidence = dict(chunk(), url=f"https://docs.python.org/3.11/library/bisect.html#bisect.bisect_{api}",
                        text="Fixture\n" + source)
        draft = {"status": "answer", "claims": [{"text": answer, "applies_to": ["3.11"], "evidence_ids": ["d311"]}]}
        responses = [draft]
        if use_model:
            responses.append(verification(verdict(eid="d311")))
        client = QueueClient(responses)
        pipeline = Pipeline(retriever([evidence]), client, CONFIG)
        baseline, checked = pipeline.run_verified(question, ["3.11"])
        self.assertEqual(baseline["status"], "answer")
        self.assertEqual(checked["paired_b_run_id"], baseline["run_id"])
        self.assertEqual([call["purpose"] for call in client.calls], ["generate", "verify"] if use_model else ["generate"])
        return checked

    def test_both_apis_check_the_subject_of_the_relation(self):
        for api, point_side, value_side, source in (
            ("left", "trước", "phải", "The insertion point will be before (to the left of) any existing entries."),
            ("right", "sau", "trái", "Returns an insertion point which comes after (to the right of) any existing entries of x."),
        ):
            question = f"Gọi bisect.bisect_{api}([1, 2, 2], 2) thì giá trị bằng 2 nằm ở phía nào của điểm chèn?"
            for answer, expected in (
                (f"Giá trị bằng 2 nằm bên {value_side} của điểm chèn.", "answer"),
                (f"Điểm chèn nằm {point_side} các phần tử bằng 2.", "answer"),
                (f"Giá trị bằng 2 nằm bên {'trái' if value_side == 'phải' else 'phải'} của điểm chèn.",
                 "insufficient_evidence"),
            ):
                with self.subTest(api=api, answer=answer):
                    record = self.run_case(api, question, answer, source)
                    self.assertEqual(record["status"], expected)
                    self.assertTrue(record["verification"][0]["rule_override"])

    def test_bisection_questions_outside_proven_scope_use_semantic_verification(self):
        question = "Gọi bisect_left([1, 2, 2], 2) thì điểm chèn nằm trước hay sau các phần tử bằng 2?"
        answer = "Điểm chèn nằm trước các phần tử bằng 2."
        source = "The insertion point will be before (to the left of) any existing entries."
        for q, doc in ((question.replace("[1, 2, 2]", "[2, 1, 2]"), source),
                       (question.replace("[1, 2, 2]", "[1, 3, 3]"), source),
                       (question + " Chỉ số bao nhiêu?", source),
                       (question, "Locate the insertion point."),
                       (question, source.replace("any existing entries.", ""))):
            with self.subTest(question=q, source=doc):
                record = self.run_case("left", q, answer, doc, use_model=True)
                self.assertNotIn("rule_override", record["verification"][0])

    def test_bounded_bisection_uses_the_original_array_indices(self):
        template = ("Trong danh sách [1, 2, 2, 2, 4], chỉ tìm từ vị trí 1 đến trước vị trí 3. "
                    "Nếu dùng bisect_{api} tìm chỗ chèn 2 thì chỉ số trả về là bao nhiêu?")
        for api, operators, correct, incorrect in (
            ("left", ("<", ">="), "Chỉ số trả về là 1.", "Chỉ số trả về là 0."),
            ("right", ("<=", ">"), "Chỉ số trả về là 3, ngay sau hai số 2 thuộc đoạn tìm kiếm.",
             "Chỉ số trả về là 4, ngay sau toàn bộ các số 2 của danh sách."),
        ):
            left, right = operators
            source = (f"all(val {left} x for val in a[lo : i]) for the left side and "
                      f"all(val {right} x for val in a[i : hi]) for the right side")
            question = template.format(api=api)
            for answer, status in ((correct, "answer"), (incorrect, "insufficient_evidence")):
                with self.subTest(api=api, answer=answer):
                    self.assertEqual(self.run_case(api, question, answer, source)["status"], status)
            for q, text in ((question.replace("vị trí 3", "vị trí 6"), source),
                            (question, source.replace("for the right side", ""))):
                with self.subTest(question=q, source=text):
                    self.run_case(api, q, correct, text, use_model=True)

    def test_bisection_compares_x_to_keys_without_calling_key_on_x(self):
        source = ("The function is used to extract a comparison key from each element in the array. "
                  "To support searching complex records, the key function is not applied to the x value.")
        for api in ("left", "right"):
            question = (f"Muốn dùng bisect_{api} để tìm chỗ chèn theo độ dài trong danh sách chuỗi, với key là len. "
                        "Nếu đã biết độ dài cần tìm là 2, đối số x nên là số 2 hay một chuỗi dài hai ký tự?")
            correct = (f"Truyền x là số 2 vì bisect_{api} so sánh trực tiếp x với khóa độ dài "
                       "của từng chuỗi được xét.")
            incorrect = f"Truyền x là chuỗi dài hai ký tự vì bisect_{api} gọi len trên x trước khi so sánh."
            for answer, status in ((correct, "answer"), (incorrect, "insufficient_evidence")):
                with self.subTest(api=api, answer=answer):
                    self.assertEqual(self.run_case(api, question, answer, source)["status"], status)
            self.run_case(api, question, correct, source.replace("not applied", "applied"), use_model=True)

    def test_hi_exclusion_and_original_index_explain_explicit_contradictions(self):
        for api, operators, index in (("left", ("<", ">="), 2), ("right", ("<=", ">"), 3)):
            left, right = operators
            source = (f"all(val {left} x for val in a[lo : i]) for the left side and "
                      f"all(val {right} x for val in a[i : hi]) for the right side")
            boundary_question = (f"Dãy là [1, 3, 5, 7, 9]. Dùng bisect_{api} để tìm chỗ chèn 9 với lo bằng 1 "
                                 "và hi bằng 4. Phần tử tại vị trí 4 có được đem ra so sánh không?")
            boundary_wrong = "Phần tử ở chỉ số 4 vẫn nằm trong phần tìm kiếm vì hi được tính cả."
            frame_question = (f"Với dãy [1, 3, 5, 7, 9], tìm chỗ chèn 5 bằng bisect_{api} khi bắt đầu từ chỉ số 1 "
                              "và dừng trước chỉ số 4. Chỉ số trả về theo dãy ban đầu hay theo đoạn đang xét?")
            for question, answer, label, explanation in (
                (boundary_question, boundary_wrong, "contradicted", "hi=4 là cận trên loại trừ"),
                (boundary_question, "Phần tử ở chỉ số 4 không nằm trong phần tìm kiếm vì hi là cận trên loại trừ.",
                 "supported", "hi=4 là cận trên loại trừ"),
                (frame_question, f"bisect_{api} trả chỉ số {index} theo dãy ban đầu.", "supported", "tính theo dãy gốc"),
                (frame_question, f"bisect_{api} trả chỉ số {index - 1} theo đoạn đang xét.",
                 "contradicted", "tính theo dãy gốc"),
            ):
                with self.subTest(api=api, answer=answer):
                    checked, = self.run_case(api, question, answer, source)["verification"]
                    self.assertEqual(checked["label"], label)
                    self.assertIn(explanation, checked["reason"])
            self.run_case(api, boundary_question.replace("tại vị trí 4", "tại vị trí 3"),
                          boundary_wrong, source, use_model=True)
            self.run_case(api, frame_question, f"bisect_{api} trả chỉ số {index} theo dãy ban đầu.",
                          source.replace("for the right side", ""), use_model=True)
