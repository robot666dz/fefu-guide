"""Stand-alone tests (no third-party packages): python -m unittest tests.test_contact_policy"""
import os, sys, unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import contact_policy as CP


class AsksForPhone(unittest.TestCase):
    def test_asks(self):
        for t in ("какой телефон у отдела виз?", "дайте номер телефона администратора 6.1", "можно позвонить в E744?",
                  "What is the phone number of the visa office?", "can I call them?", "hotline number please",
                  "ما هو رقم هاتف مكتب التأشيرات؟", "اريد الاتصال بالمكتب", "رقم الجوال",
                  "签证办公室的电话是多少", "怎么打电话联系"):
            self.assertTrue(CP.asks_for_phone(t), t)

    def test_does_not_ask(self):
        for t in ("как продлить визу?", "где и когда проходить медосмотр", "how much is fingerprinting?",
                  "كيف أسجل في مكتب التأشيرات وأين ومتى", "номер моего паспорта не подходит", "which room number is the office",
                  "怎么办理居留登记", "my visa expires in 2 months"):
            self.assertFalse(CP.asks_for_phone(t), t)


class StripPhones(unittest.TestCase):
    def test_structured_contact_block_ru(self):
        src = ("Вам нужен кабинет E744.\n\nКонтакты:\n- Отдел виз и регистраций (E744): Почта: intervisa@dvfu.ru; "
               "Телефон: +7 (423) 265-24-24, доб. 2208; Часы работы: 09:00-18:00")
        out = CP.strip_phones(src)
        self.assertIn("intervisa@dvfu.ru", out)
        self.assertIn("09:00-18:00", out)
        self.assertNotIn("265", out)
        self.assertNotIn("2208", out)
        self.assertNotIn("Телефон", out)
        self.assertNotIn(";;", out)

    def test_bullets_with_phone_line(self):
        src = "- Э-почта: intervisa@dvfu.ru\n- Телефон: +7 (423) 265-24-24, доб. 2208\n- Часы работы: пн-пт 09:00-18:00"
        out = CP.strip_phones(src)
        self.assertEqual(out, "- Э-почта: intervisa@dvfu.ru\n- Часы работы: пн-пт 09:00-18:00")

    def test_nested_bullets_keep_indentation(self):
        src = "- Контакты:\n  - Э-почта: intervisa@dvfu.ru\n  - Телефон: +7 (423) 265-24-24, доб. 2208\n- Часы работы: 09:00-18:00"
        self.assertEqual(CP.strip_phones(src), "- Контакты:\n  - Э-почта: intervisa@dvfu.ru\n- Часы работы: 09:00-18:00")

    def test_inline_ru(self):
        out = CP.strip_phones("Напишите на intervisa@dvfu.ru или позвоните по телефону +7 (423) 265-24-24, доб. 2208.")
        self.assertIn("intervisa@dvfu.ru", out)
        self.assertNotIn("265", out)
        self.assertNotIn("телефону", out)

    def test_english(self):
        out = CP.strip_phones("Email intervisa@dvfu.ru. Phone: +7 (423) 265-24-24, ext. 2208. Hours: 09:00-18:00.")
        self.assertIn("intervisa@dvfu.ru", out)
        self.assertIn("09:00-18:00", out)
        self.assertNotIn("265", out)
        self.assertNotIn("Phone", out)

    def test_dorm_admin_row(self):
        out = CP.strip_phones("Корпус 6.1: дежурный администратор, почта korpus_6.1@dvfu.ru, телефон 8-924-250-07-17")
        self.assertIn("korpus_6.1@dvfu.ru", out)
        self.assertNotIn("8-924", out)
        self.assertFalse(out.rstrip().endswith(","))

    def test_call_center_8800(self):
        out = CP.strip_phones("Единый контактный центр: callcenter@dvfu.ru, 8 800 550 38 38, ежедневно 08:00-22:00.")
        self.assertIn("callcenter@dvfu.ru", out)
        self.assertNotIn("550", out)
        self.assertIn("08:00-22:00", out)

    def test_arabic_and_chinese(self):
        ar = CP.strip_phones("راسلهم على intervisa@dvfu.ru أو الهاتف: +7 (423) 265-24-24 داخلي 2208.")
        self.assertIn("intervisa@dvfu.ru", ar)
        self.assertNotIn("265", ar)
        zh = CP.strip_phones("邮箱：intervisa@dvfu.ru；电话：+7 (423) 265-24-24，分机 2208")
        self.assertIn("intervisa@dvfu.ru", zh)
        self.assertNotIn("265", zh)

    def test_keeps_phone_when_no_email(self):
        src = "Позвоните в контактный центр: 8 800 550 38 38."
        self.assertEqual(CP.strip_phones(src), src)

    def test_never_touches_money_dates_emergency(self):
        src = ("Медосмотр стоит 6 400 руб., дактилоскопия 2 000 руб. Срок до 2026-09-01. При угрозе жизни звоните 112. "
               "Писать: intervisa@dvfu.ru. Комната 745, корпус 6.1, талон №1234.")
        self.assertEqual(CP.strip_phones(src), src)

    def test_no_phone_no_change(self):
        src = "Пишите на intervisa@dvfu.ru."
        self.assertEqual(CP.strip_phones(src), src)


if __name__ == "__main__":
    unittest.main()
