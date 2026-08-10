# -*- coding: utf-8 -*-
"""
Мок-сервер REST API Zulip для тестирования логики матчинга SkillMap.

Повторяет пути и формат ответов настоящего API Zulip:
    GET   /api/v1/users
    GET   /api/v1/users/<user_id_or_email>
    GET   /api/v1/realm/profile_fields
    PATCH /api/v1/users/<user_id>

Авторизация — как в настоящем API: HTTP Basic, где логин — email бота,
пароль — API-ключ. Значения заданы в data.BOT_EMAIL / data.API_KEY.

Дополнительно (не часть настоящего API — только для тестирования, см. README):
    ?simulate=429      — вернуть 429 Too Many Requests
    ?simulate=500      — вернуть 500 Internal Server Error
    ?simulate=no_email_scope — эмулировать бота без прав видеть delivery_email
                               (все адреса в ответе становятся null)
    GET /_meta/cases   — список всех заложенных edge-кейсов с пояснениями
"""

import copy
from flask import Flask, request, jsonify

from data import BOT_EMAIL, API_KEY, CUSTOM_PROFILE_FIELDS, USERS, FIELD_KEY

app = Flask(__name__)
app.config["JSON_AS_ASCII"] = False


def strip_meta(obj):
    clean = copy.deepcopy(obj)
    clean.pop("_case", None)
    return clean


def check_auth():
    """HTTP Basic: email бота как логин, API-ключ как пароль."""
    auth = request.authorization
    if auth is None or auth.username != BOT_EMAIL or auth.password != API_KEY:
        return jsonify({
            "result": "error",
            "msg": "Invalid API key or email",
            "code": "UNAUTHORIZED",
        }), 401
    return None


def maybe_simulate_error():
    sim = request.args.get("simulate")
    if sim == "429":
        return jsonify({
            "result": "error",
            "msg": "Too many requests",
            "code": "RATE_LIMIT_HIT",
            "retry-after": 5.0,
        }), 429
    if sim == "500":
        return jsonify({
            "result": "error",
            "msg": "Internal server error",
            "code": "INTERNAL_SERVER_ERROR",
        }), 500
    return None


def apply_visibility_simulation(users):
    """
    ?simulate=no_email_scope — эмуляция бота без прав на просмотр реальных
    адресов: delivery_email пропадает у всех, как если бы организация
    ограничила email_address_visibility, а бот не был бы админом.
    Смысл: показать разработчику, что БЕЗ прав администратора интеграция
    получит A1 массово, а не точечно.
    """
    if request.args.get("simulate") == "no_email_scope":
        out = []
        for u in users:
            u2 = copy.deepcopy(u)
            u2["delivery_email"] = None
            out.append(u2)
        return out
    return users


# ---------------------------------------------------------------------------
# USERS
# ---------------------------------------------------------------------------

@app.route("/api/v1/users", methods=["GET"])
def list_users():
    auth_err = check_auth()
    if auth_err:
        return auth_err
    sim_err = maybe_simulate_error()
    if sim_err:
        return sim_err

    include_custom = request.args.get("include_custom_profile_fields", "false").lower() == "true"

    users = apply_visibility_simulation(USERS)
    members = []
    for u in users:
        clean = strip_meta(u)
        if not include_custom:
            clean.pop("profile_data", None)
        members.append(clean)

    return jsonify({
        "result": "success",
        "msg": "",
        "members": members,
    })


@app.route("/api/v1/users/<path:identifier>", methods=["GET"])
def get_user(identifier):
    auth_err = check_auth()
    if auth_err:
        return auth_err
    sim_err = maybe_simulate_error()
    if sim_err:
        return sim_err

    users = apply_visibility_simulation(USERS)

    found = None
    if identifier.isdigit():
        uid = int(identifier)
        found = next((u for u in users if u["user_id"] == uid), None)
    else:
        # поиск по delivery_email или по синтетическому email
        found = next(
            (u for u in users if u.get("delivery_email") == identifier or u.get("email") == identifier),
            None,
        )

    if not found:
        return jsonify({
            "result": "error",
            "msg": f"No such user: {identifier}",
            "code": "BAD_REQUEST",
        }), 400

    return jsonify({"result": "success", "msg": "", "user": strip_meta(found)})


# ---------------------------------------------------------------------------
# КАСТОМНЫЕ ПРОФИЛЬНЫЕ ПОЛЯ
# ---------------------------------------------------------------------------

@app.route("/api/v1/realm/profile_fields", methods=["GET"])
def list_profile_fields():
    auth_err = check_auth()
    if auth_err:
        return auth_err
    sim_err = maybe_simulate_error()
    if sim_err:
        return sim_err

    return jsonify({
        "result": "success",
        "msg": "",
        "custom_fields": CUSTOM_PROFILE_FIELDS,
    })


# ---------------------------------------------------------------------------
# PATCH — редактирование пользователя (для сценария "оператор чинит значение поля")
# ---------------------------------------------------------------------------

@app.route("/api/v1/users/<int:user_id>", methods=["PATCH"])
def update_user(user_id):
    auth_err = check_auth()
    if auth_err:
        return auth_err
    sim_err = maybe_simulate_error()
    if sim_err:
        return sim_err

    user = next((u for u in USERS if u["user_id"] == user_id), None)
    if not user:
        return jsonify({"result": "error", "msg": f"No such user: {user_id}", "code": "BAD_REQUEST"}), 400

    # Zulip принимает profile_data как JSON-строку вида [{"id":1,"value":"..."}]
    import json as _json
    raw = request.form.get("profile_data") or (request.get_json(silent=True) or {}).get("profile_data")
    if raw:
        try:
            entries = _json.loads(raw) if isinstance(raw, str) else raw
            for entry in entries:
                fid = str(entry.get("id"))
                if fid == FIELD_KEY:
                    user["profile_data"][FIELD_KEY] = {
                        "value": entry.get("value"),
                        "rendered_value": f"<p>{entry.get('value')}</p>",
                    }
        except Exception:
            return jsonify({"result": "error", "msg": "Malformed profile_data", "code": "BAD_REQUEST"}), 400

    full_name = request.form.get("full_name")
    if full_name:
        user["full_name"] = full_name

    return jsonify({"result": "success", "msg": ""})


# ---------------------------------------------------------------------------
# Служебное
# ---------------------------------------------------------------------------

@app.route("/_meta/cases", methods=["GET"])
def meta_cases():
    cases = []
    for u in USERS:
        cases.append({
            "user_id": u["user_id"],
            "full_name": u["full_name"],
            "delivery_email": u["delivery_email"],
            "custom_field_value": u["profile_data"].get(FIELD_KEY, {}).get("value"),
            "case": u.get("_case", "—"),
        })
    return jsonify({
        "bot_email": BOT_EMAIL,
        "api_key": API_KEY,
        "users_total": len(USERS),
        "cases": cases,
    })


@app.route("/", methods=["GET"])
def index():
    return jsonify({
        "service": "mock-zulip-api",
        "endpoints": [
            "GET   /api/v1/users?include_custom_profile_fields=true",
            "GET   /api/v1/users/<user_id_or_email>",
            "GET   /api/v1/realm/profile_fields",
            "PATCH /api/v1/users/<user_id>",
            "GET   /_meta/cases (список заложенных edge-кейсов, без авторизации)",
        ],
        "auth": "HTTP Basic: username=<bot_email>, password=<api_key>",
        "bot_email": BOT_EMAIL,
        "api_key_hint": "см. /_meta/cases",
        "simulate_errors": ["?simulate=429", "?simulate=500", "?simulate=no_email_scope"],
    })


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5361, debug=True)
