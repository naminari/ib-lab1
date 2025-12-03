# Flask Secure API — Авторизация, JWT, CI/CD и Security Pipeline

---

# 📌 API Endpoints

Аутентификация

## 👤 Регистрация пользователя

### POST /auth/register

Создаёт нового пользователя и сохраняет пароль в безопасном виде (Argon2 / bcrypt).

Пример запроса

{
  "username": "alice",
  "password": "secret123",
  "email": "alice@example.com"
}

Ответ

{
  "message": "user_created",
  "user": {
    "username": "alice",
    "created_at": "2025-12-03T01:03:13.870645+00:00"
  }
}

---

## Авторизация и выдача токена

### POST /auth/signin

При успешном входе сервер возвращает JWT токен.

Запрос

{
  "username": "alice",
  "password": "secret123"
}

Ответ

{
  "access_token": "<jwt_here>",
  "token_type": "bearer"
}

---

## Защищённый эндпоинт (JWT required)

### GET /v1/items

Доступ только при переданном действительном JWT в заголовке:

Authorization: Bearer <your_token>

Ответ

{
  "items": []
}

Если токен отсутствует или невалиден:

### Ошибки

401 — Missing token

{
  "error": "Token is missing"
}

401 — Token expired

{
  "error": "Token has expired"
}

404 — User not found

{
  "error": "User not found"
}

---

## Создание нового Item

### POST /v1/items

Authorization: Bearer <token>
Content-Type: application/json

Пример тела

{
  "name": "Notebook",
  "description": "Just a test item"
}

---

# Защита от атак

## SQL Injection (SQLi)

Используется ORM SQLAlchemy:

* никаких ручных SQL строк
* автоматические параметризованные запросы

Пример безопасного запроса:

user = User.query.filter_by(username=username).first()

---

## Защита от XSS

Применяются:

* фильтрация HTML (bleach / html.escape)
* очистка пользовательского ввода
* запрет опасных тегов
* CSP-заголовки

Пример:

safe_content = sanitize_html(comment)
safe_text = sanitize_user_input(username)

---

## Защита аутентификации

### JWT токены:

* подпись HS256
* срок действия: 24 часа
* токен обязателен для всех защищённых API

### Хэширование паролей:

* Argon2 (или bcrypt)
* соль генерируется автоматически
* пароль никогда не хранится в открытом виде

---

# Security CI/CD Pipeline

GitHub Actions автоматически проверяет безопасность проекта при каждом push/pull-request.

## SAST (Static Application Security Testing)

В пайплайне выполняется:

* Bandit — статический анализ кода Python
* Pylint — проверка стиля и потенциальных ошибок
* Safety / pip-audit — проверка уязвимостей зависимостей

## SCA (Software Composition Analysis)

* OWASP Dependency Check — глубокий анализ зависимостей
* pip-audit — CVE-сканирование Python пакетов

## Container Security

(Если Docker присутствует)

* Trivy — проверка Docker-образов и зависимостей

## Security Testing

* pytest — базовые тесты
* интеграционные curl-тесты в CI

---

# Отчёты безопасности

## Bandit

(пример скрина)

<img width="516" src="https://github.com/user-attachments/assets/192a9d82-ebfb-4a9c-a663-8c3dce44978e"/>

## 🛠 OWASP Dependency Check

<img width="1911" src="https://github.com/user-attachments/assets/f42cc911-4b2c-4e72-9d26-2bd31cdb3f92"/>

---

#  Запуск проекта локально

pip install -r requirements.txt
export FLASK_APP=app.py
python3 app.py

---

# Пример ручного тестирования

### Регистрация

curl -X POST http://127.0.0.1:5000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username":"alice","password":"secret123"}'

### Логин

curl -X POST http://127.0.0.1:5000/auth/signin \
  -H "Content-Type: application/json" \
  -d '{"username":"alice","password":"secret123"}'

### Получение items

curl -H "Authorization: Bearer <token>" \
  http://127.0.0.1:5000/v1/items

---