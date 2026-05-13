import unittest
from unittest.mock import patch

import src.services.orchestrator as orchestrator


class OrchestratorRoutingTests(unittest.TestCase):
    def test_routes_broad_insight_requests_to_analysis_without_llm(self) -> None:
        cases = [
            "hay tim insight",
            "co gi dang chu y trong du lieu?",
            "tim diem bat thuong trong du lieu",
            "hay phan tich tong quan",
        ]
        with patch.object(orchestrator, "_classify_by_llm", side_effect=AssertionError("LLM should not be called")):
            for question in cases:
                with self.subTest(question=question):
                    decision = orchestrator.classify_intent(question)
                    self.assertEqual(decision.intent, "analysis")
                    self.assertEqual(decision.agent, "analysis_agent")
                    self.assertEqual(decision.method, "rules")

    def test_routes_sql_identifier_question_without_llm(self) -> None:
        question = (
            "Nhung nhan vien nao khong co nguoi quan ly (`employees.manager_id` IS NULL) "
            "nhung khong thuoc vi tri cap cao, neu so voi cac nhan vien con lai trong cung phong ban?"
        )
        with patch.object(orchestrator, "_classify_by_llm", side_effect=AssertionError("LLM should not be called")):
            decision = orchestrator.classify_intent(question)

        self.assertEqual(decision.intent, "sql")
        self.assertEqual(decision.agent, "sql_agent_starter")
        self.assertEqual(decision.method, "rules")

    def test_routes_brainstorm_and_off_topic_chat_without_llm(self) -> None:
        with patch.object(orchestrator, "_classify_by_llm", side_effect=AssertionError("LLM should not be called")):
            brainstorm = orchestrator.classify_intent("goi y cau hoi tiep theo")
            poem = orchestrator.classify_intent("viet bai tho")

        self.assertEqual(brainstorm.intent, "brainstorm")
        self.assertEqual(brainstorm.agent, "brainstorm_agent")
        self.assertEqual(poem.intent, "chat")
        self.assertEqual(poem.agent, "orchestrator")


if __name__ == "__main__":
    unittest.main()
