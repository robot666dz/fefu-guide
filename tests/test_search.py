"""Focused retrieval tests for multilingual knowledge search."""
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import search
import glossary
from kb import KB


class SearchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.kb = KB().load()

    def test_arabic_punctuation_and_inflection_for_visa_extension(self):
        tokens = search.terms("أجدد التأشيرة؟")
        self.assertIn("اجدد", tokens)
        self.assertTrue(glossary.expand_parts("أجدد التأشيرة؟"))
        results = self.kb.search("أجدد التأشيرة؟", k=5)
        self.assertTrue(results)
        self.assertIn("Продление визы", results[0][1]["name"])

    def test_lost_passport_prefers_lost_document_procedure(self):
        results = self.kb.search("my passport is lost", k=8)
        names = [doc["name"] for _, doc in results]
        self.assertTrue(names)
        self.assertEqual(names[0], "Документы - Потеря паспорта визы или миграционной карты")
        self.assertFalse(any("Спорт" in name for name in names[:4]))

    def test_exact_terms_are_not_expanded_into_nearby_words(self):
        index = search.BM25().build([["passport"], ["password"]])
        results = index.search({"passport": 1.0}, k=5)
        self.assertEqual([i for _, i in results], [0])

    def test_typo_recovery_still_works_for_unknown_query_terms(self):
        index = search.BM25().build([["passport"]])
        results = index.search({"passprot": 1.0}, k=5)
        self.assertEqual([i for _, i in results], [0])

    def test_all_eight_languages_find_visa_extension(self):
        queries = [
            "Как продлить визу?", "How do I renew my visa?", "كيف أجدد التأشيرة؟",
            "如何办理签证延期？", "¿Cómo puedo renovar mi visa?",
            "Comment renouveler mon visa ?", "비자를 연장하려면 어떻게 해야 하나요?",
            "ビザを延長するにはどうすればいいですか？",
        ]
        for query in queries:
            with self.subTest(query=query):
                results = self.kb.search(query, k=5)
                self.assertTrue(results)
                self.assertIn("Продление визы", results[0][1]["name"])

    def test_all_eight_languages_find_dormitory_prices(self):
        queries = [
            "Сколько стоит общежитие?", "How much does the dormitory cost?",
            "كم تكلفة السكن الجامعي؟", "宿舍费用是多少？",
            "¿Cuánto cuesta el dormitorio?", "Combien coûte le logement universitaire ?",
            "기숙사 비용은 얼마인가요?", "学生寮の費用はいくらですか？",
        ]
        for query in queries:
            with self.subTest(query=query):
                results = self.kb.search(query, k=5)
                self.assertTrue(results)
                self.assertTrue(any(term in results[0][1]["name"] for term in ("Сколько стоит проживание", "Current Prices Confirmed", "FEFU Dormitory Accommodation Prices")))

    def test_all_eight_languages_find_lost_passport_procedure(self):
        queries = [
            "Я потерял паспорт", "I lost my passport", "لقد فقدت جواز سفري",
            "我的护照丢了", "He perdido mi pasaporte", "J’ai perdu mon passeport",
            "여권을 잃어버렸어요", "パスポートを紛失しました",
        ]
        for query in queries:
            with self.subTest(query=query):
                results = self.kb.search(query, k=5)
                self.assertTrue(results)
                self.assertIn("Потеря паспорта", results[0][1]["name"])

    def test_building_identifier_is_preserved_as_a_single_term(self):
        tokens = search.terms("корпус 8.2, комната 12")
        self.assertIn("8.2", tokens)


if __name__ == "__main__":
    unittest.main()
