# Task 007 Report

## Что сделано

- Поднят минимальный HTTP/API слой на Python.
- Выбран web framework: `Flask`.
- Добавлен app factory и точка входа backend-приложения для локального запуска.
- Реализованы endpoint’ы:
  - список тренажеров / вкладок;
  - конфигурация `verb_preposition`.
- API-контракты возвращают frontend-ориентированные данные и не раскрывают формат `data.txt` / `stats.txt`.

## Выбранный framework и точка входа

- Framework: `Flask` (`requirements.txt`).
- Причина выбора: минимальный и прагматичный стек для локального запуска без лишней инфраструктуры, быстрый путь к стабильным JSON-endpoint’ам.
- Точка входа приложения: `app/backend/main.py`.
- App factory: `app/backend/api/app.py` (`create_app(...)`).

## Реализованные endpoints и назначение

- `GET /api/trainers`
  - назначение: вернуть список доступных вкладок/тренажеров для инициализации frontend-навигации.
- `GET /api/trainers/verb_preposition/config`
  - назначение: вернуть конфигурацию вкладки `verb_preposition` (choices, cases, modes, version), достаточную для инициализации UI.
  - для неизвестного trainer id возвращается `404`.

## Форматы ответов

- `GET /api/trainers`:
  - формат: `{ "trainers": [ { "id", "title", "tab" } ] }`
- `GET /api/trainers/verb_preposition/config`:
  - формат:  
    `{ "trainer": { "id", "title" }, "config": { "choices", "cases", "modes", "supports_problem_mode", "version" } }`
- Форматы стабильны и расширяемы; frontend получает доменные поля, а не файловую структуру.

## Измененные файлы

- `requirements.txt`
- `app/backend/api/__init__.py`
- `app/backend/api/app.py`
- `app/backend/main.py`
- `app/backend/README.md`
- `tests/test_api_trainers_config.py`
- `docs/workflow/reports/task_007_report.md`

## Команды и результаты

1. `python3 -m pip install Flask`
   - результат: успешно, установлен `Flask==3.1.3`.
2. `python3 -m unittest discover -s tests -p 'test_*.py' -v`
   - результат: `Ran 19 tests ... OK`.
3. `python3 -m compileall app/backend tests`
   - результат: успешно, модули компилируются без ошибок.
4. Smoke-check API через Flask test client:
   - команда: `python3 - <<'PY' ... PY`
   - результат: `api_smoke_ok`
   - проверено получение списка тренажеров и конфигурации `verb_preposition`.
