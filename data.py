# -*- coding: utf-8 -*-
"""
Тестовые данные для мок-сервера REST API Zulip.

Поле "_case" — служебное, не часть настоящего API; поясняет, какую ситуацию
из реестра моделирует пользователь. Вырезается перед отдачей клиенту.

Данные намеренно пересекаются по email с мок-сервером Яндекс 360
(см. соседний проект mock_yandex360), чтобы связку можно было тестировать
сквозным образом: часть пользователей должна сматчиться, часть — нет.

ID кастомного профильного поля-ключа: 1 ("Корпоративная почта Яндекс 360").
"""

BOT_EMAIL = "skillmap-integration-bot@zulip.skillmap-corp.ru"
API_KEY = "zk_test_apikey_9f3a7c"  # используется как пароль в HTTP Basic

CUSTOM_PROFILE_FIELDS = [
    {
        "id": 1,
        "name": "Корпоративная почта Яндекс 360",
        "type": 1,  # SHORT_TEXT
        "hint": "Укажите свой корпоративный адрес @skillmap-corp.ru, если вы сотрудник компании",
        "field_data": "",
        "order": 1,
        "display_in_profile_summary": True,
        "required": True,
    },
]

FIELD_KEY = "1"  # ключ в profile_data, соответствующий полю выше


def pd(value):
    """Собирает значение кастомного поля-ключа для profile_data."""
    if value is None:
        return {}
    return {FIELD_KEY: {"value": value, "rendered_value": f"<p>{value}</p>"}}


USERS = [

    # --- Контрольные "чистые" случаи ---
    {
        "user_id": 20001, "_case": "чистый матч по delivery_email — контрольный случай",
        "delivery_email": "i.petrova@skillmap-corp.ru",
        "email": "i.petrova@skillmap-corp.ru",
        "full_name": "Ирина Петрова", "role": 400, "is_active": True,
        "is_bot": False, "bot_type": None, "bot_owner_id": None,
        "is_guest": False, "is_admin": False, "is_owner": False,
        "date_joined": "2024-02-10T09:00:00Z", "timezone": "Asia/Yekaterinburg",
        "avatar_url": None, "profile_data": pd("i.petrova@skillmap-corp.ru"),
    },
    {
        "user_id": 20002, "_case": "чистый матч по delivery_email — контрольный случай",
        "delivery_email": "a.sidorov@skillmap-corp.ru",
        "email": "a.sidorov@skillmap-corp.ru",
        "full_name": "Андрей Сидоров", "role": 400, "is_active": True,
        "is_bot": False, "bot_type": None, "bot_owner_id": None,
        "is_guest": False, "is_admin": False, "is_owner": False,
        "date_joined": "2023-05-20T09:00:00Z", "timezone": "Asia/Yekaterinburg",
        "avatar_url": None, "profile_data": pd(None),  # поле не заполнено, но email и так совпадёт
    },

    # --- Целевой путь: матч через кастомное поле, а не через delivery_email ---
    {
        "user_id": 20003, "_case": "матч через кастомное поле-ключ (delivery_email личный, но поле заполнено верно)",
        "delivery_email": "kirill.sm.dev@gmail.com",
        "email": "kirill.sm.dev@gmail.com",
        "full_name": "Кирилл Смирнов", "role": 400, "is_active": True,
        "is_bot": False, "bot_type": None, "bot_owner_id": None,
        "is_guest": False, "is_admin": False, "is_owner": False,
        "date_joined": "2025-10-05T09:00:00Z", "timezone": "Asia/Yekaterinburg",
        "avatar_url": None, "profile_data": pd("k.smirnov@skillmap-corp.ru"),
    },

    # --- А1: реальная почта скрыта настройкой видимости ---
    {
        "user_id": 20004, "_case": "А1 — delivery_email скрыт (email_address_visibility), поле не заполнено",
        "delivery_email": None,
        "email": "user20004@zulip.skillmap-corp.ru",  # синтетический API-адрес
        "full_name": "Наталья Смирнова", "role": 400, "is_active": True,
        "is_bot": False, "bot_type": None, "bot_owner_id": None,
        "is_guest": False, "is_admin": False, "is_owner": False,
        "date_joined": "2026-03-01T09:00:00Z", "timezone": "Asia/Yekaterinburg",
        "avatar_url": None, "profile_data": pd(None),
    },

    # --- А2: регистрация на личную почту, поле не заполнено ---
    {
        "user_id": 20005, "_case": "А2 — регистрация на личную почту, нет учётки в Я360",
        "delivery_email": "artem.kovalev.89@gmail.com",
        "email": "artem.kovalev.89@gmail.com",
        "full_name": "Артём Ковалёв", "role": 400, "is_active": True,
        "is_bot": False, "bot_type": None, "bot_owner_id": None,
        "is_guest": False, "is_admin": False, "is_owner": False,
        "date_joined": "2026-05-12T09:00:00Z", "timezone": "Asia/Yekaterinburg",
        "avatar_url": None, "profile_data": pd(None),
    },

    # --- А4: кастомное поле заполнено с ошибкой ---
    {
        "user_id": 20006, "_case": "А4 — кастомное поле заполнено с опечаткой, сотрудник с таким адресом не найден",
        "delivery_email": "polina.rait@yandex.ru",
        "email": "polina.rait@yandex.ru",
        "full_name": "Полина Райт", "role": 400, "is_active": True,
        "is_bot": False, "bot_type": None, "bot_owner_id": None,
        "is_guest": False, "is_admin": False, "is_owner": False,
        "date_joined": "2026-06-01T09:00:00Z", "timezone": "Asia/Yekaterinburg",
        "avatar_url": None, "profile_data": pd("p.raiter@skillmap-corp.ru"),  # опечатка: raiter вместо rait
    },

    # --- Б2: несколько учёток Zulip указывают на одного сотрудника Я360 ---
    {
        "user_id": 20007, "_case": "Б2 — старая учётка практики, указывает на того же сотрудника, что и 20008",
        "delivery_email": "dm.volkov.old@gmail.com",
        "email": "dm.volkov.old@gmail.com",
        "full_name": "Дмитрий Волков", "role": 400, "is_active": True,
        "is_bot": False, "bot_type": None, "bot_owner_id": None,
        "is_guest": False, "is_admin": False, "is_owner": False,
        "date_joined": "2023-01-15T09:00:00Z", "timezone": "Asia/Yekaterinburg",
        "avatar_url": None, "profile_data": pd("d.volkov@skillmap-corp.ru"),
    },
    {
        "user_id": 20008, "_case": "Б2 — новая (пересозданная) учётка того же человека, конфликт N:1",
        "delivery_email": "d.volkov.dev@gmail.com",
        "email": "d.volkov.dev@gmail.com",
        "full_name": "Dmitry Volkov", "role": 400, "is_active": True,
        "is_bot": False, "bot_type": None, "bot_owner_id": None,
        "is_guest": False, "is_admin": False, "is_owner": False,
        "date_joined": "2026-04-02T09:00:00Z", "timezone": "Asia/Yekaterinburg",
        "avatar_url": None, "profile_data": pd("d.volkov@skillmap-corp.ru"),
    },

    # --- Б3: переиспользованный адрес (старая учётка на адрес, который Я360 уже отдал новому человеку) ---
    {
        "user_id": 20009, "_case": "Б3 — зарегистрирован давно на адрес, который в Я360 теперь принадлежит другому человеку",
        "delivery_email": "e.morozova@skillmap-corp.ru",
        "email": "e.morozova@skillmap-corp.ru",
        "full_name": "Елена Морозова", "role": 400, "is_active": True,
        "is_bot": False, "bot_type": None, "bot_owner_id": None,
        "is_guest": False, "is_admin": False, "is_owner": False,
        "date_joined": "2021-07-01T09:00:00Z",  # значительно раньше createdAt новой Морозовой в Я360 (2026-02-01)
        "timezone": "Asia/Yekaterinburg", "avatar_url": None, "profile_data": pd(None),
    },

    # --- Г2: деактивированная учётка Zulip ---
    {
        "user_id": 20010, "_case": "Г2 — деактивированная учётка (is_active=false), сотрудник в Я360 активен",
        "delivery_email": "t.egorova@skillmap-corp.ru",
        "email": "t.egorova@skillmap-corp.ru",
        "full_name": "Татьяна Егорова", "role": 400, "is_active": False,
        "is_bot": False, "bot_type": None, "bot_owner_id": None,
        "is_guest": False, "is_admin": False, "is_owner": False,
        "date_joined": "2024-05-01T09:00:00Z", "timezone": "Asia/Yekaterinburg",
        "avatar_url": None, "profile_data": pd(None),
    },

    # --- Г3: гость ---
    {
        "user_id": 20011, "_case": "Г3 — гость (role=600), статус не определён автоматически",
        "delivery_email": "external.consultant@partner-agency.ru",
        "email": "external.consultant@partner-agency.ru",
        "full_name": "Игорь Беляков", "role": 600, "is_active": True,
        "is_bot": False, "bot_type": None, "bot_owner_id": None,
        "is_guest": True, "is_admin": False, "is_owner": False,
        "date_joined": "2026-07-01T09:00:00Z", "timezone": "Europe/Moscow",
        "avatar_url": None, "profile_data": pd(None),
    },

    # --- Г4: боты ---
    {
        "user_id": 20012, "_case": "Г4 — сервисный бот, исключается из матчинга",
        "delivery_email": "notification-bot@zulip.skillmap-corp.ru",
        "email": "notification-bot@zulip.skillmap-corp.ru",
        "full_name": "Notification Bot", "role": 400, "is_active": True,
        "is_bot": True, "bot_type": 1, "bot_owner_id": 20002,
        "is_guest": False, "is_admin": False, "is_owner": False,
        "date_joined": "2022-01-01T09:00:00Z", "timezone": "UTC",
        "avatar_url": None, "profile_data": {},
    },

    # --- В1: совпадение по имени, но не тот человек (риск тёзки) ---
    {
        "user_id": 20013, "_case": "В1 — full_name совпадает с реальным сотрудником Я360, но это другой человек (тёзка)",
        "delivery_email": "maksim.baranov.contractor@outlook.com",
        "email": "maksim.baranov.contractor@outlook.com",
        "full_name": "Максим Баранов", "role": 400, "is_active": True,
        "is_bot": False, "bot_type": None, "bot_owner_id": None,
        "is_guest": False, "is_admin": False, "is_owner": False,
        "date_joined": "2026-06-20T09:00:00Z", "timezone": "Europe/Moscow",
        "avatar_url": None, "profile_data": pd(None),
    },

    # --- В2: имя не сравнимо технически (ник/латиница) + скрытая почта ---
    {
        "user_id": 20014, "_case": "В2 — full_name — нечитаемый ник, delivery_email скрыт, сопоставить по ФИО нельзя",
        "delivery_email": None,
        "email": "user20014@zulip.skillmap-corp.ru",
        "full_name": "vli_92", "role": 400, "is_active": True,
        "is_bot": False, "bot_type": None, "bot_owner_id": None,
        "is_guest": False, "is_admin": False, "is_owner": False,
        "date_joined": "2026-01-10T09:00:00Z", "timezone": "Asia/Yekaterinburg",
        "avatar_url": None, "profile_data": pd(None),
    },

    # --- обычные пользователи для наполнения пагинации ---
    {
        "user_id": 20015, "_case": "обычный практикант без пары в Я360 (наполнение пагинации)",
        "delivery_email": "practice.newbie1@mail.ru",
        "email": "practice.newbie1@mail.ru",
        "full_name": "Алексей Титов", "role": 400, "is_active": True,
        "is_bot": False, "bot_type": None, "bot_owner_id": None,
        "is_guest": False, "is_admin": False, "is_owner": False,
        "date_joined": "2026-07-15T09:00:00Z", "timezone": "Asia/Yekaterinburg",
        "avatar_url": None, "profile_data": pd(None),
    },
    {
        "user_id": 20016, "_case": "обычный практикант без пары в Я360 (наполнение пагинации)",
        "delivery_email": "practice.newbie2@mail.ru",
        "email": "practice.newbie2@mail.ru",
        "full_name": "Дарья Кулагина", "role": 400, "is_active": True,
        "is_bot": False, "bot_type": None, "bot_owner_id": None,
        "is_guest": False, "is_admin": False, "is_owner": False,
        "date_joined": "2026-07-20T09:00:00Z", "timezone": "Asia/Yekaterinburg",
        "avatar_url": None, "profile_data": pd(None),
    },
]
