# Task 010 Report

## Что сделано

- Реализована первая рабочая frontend-оболочка приложения.
- Добавлен базовый layout экрана с панелью вкладок и основной областью `verb_preposition`.
- Реализовано получение списка тренажеров и конфигурации вкладки через существующий backend API.
- Разделены транспорт и UI-слой:
  - API-вызовы в отдельном модуле;
  - отрисовка и состояние shell в отдельном модуле.

## Выбранный frontend-стек и локальный запуск

- Stack: `HTML + CSS + Vanilla JavaScript` (без build-инфраструктуры).
- Причина выбора: минимальный и прагматичный подход для локального однопользовательского приложения.
- Команды локального запуска:
  1. Backend API:
     - `python3 -m app.backend.main`
  2. Frontend static server:
     - `python3 -m http.server 5173 --directory app/frontend`
  3. Открыть:
     - `http://127.0.0.1:5173`

## Основные frontend entrypoints и ключевые модули

- Главная точка входа UI:
  - `app/frontend/index.html`
- Стили:
  - `app/frontend/static/css/app.css`
- API-слой:
  - `app/frontend/static/js/api.js`
  - функции `fetchTrainers()` и `fetchTrainerConfig(trainerId)`
- Shell/layout логика:
  - `app/frontend/static/js/app.js`
- Описание frontend запуска:
  - `app/frontend/README.md`

## Как UI получает список тренажеров и конфигурацию вкладки

- При загрузке `app.js` вызывает `fetchTrainers()` (`GET /api/trainers`) и строит список вкладок динамически.
- Активная вкладка (`verb_preposition`) загружает конфигурацию через `fetchTrainerConfig()` (`GET /api/trainers/verb_preposition/config`).
- UI использует данные API (`choices`, `cases`, `modes`, `version`) без хардкода содержимого ответа внутри HTML-шаблона.

## Измененные файлы

- `app/frontend/index.html`
- `app/frontend/static/css/app.css`
- `app/frontend/static/js/api.js`
- `app/frontend/static/js/app.js`
- `app/frontend/README.md`
- `app/backend/api/app.py`
- `docs/workflow/reports/task_010_report.md`

## Команды и результаты

1. `python3 -m unittest discover -s tests -p 'test_*.py' -v`
   - результат: `Ran 26 tests ... OK`
2. `python3 -m compileall app/backend`
   - результат: успешно, backend-модули компилируются без ошибок.
3. CORS smoke-check API:
   - команда: `python3 - <<'PY' ... PY`
   - результат: `cors_smoke_ok`
4. Frontend shell smoke-check:
   - команда: `python3 -m http.server 5173 --directory app/frontend` + `curl http://127.0.0.1:5173/index.html`
   - результат: `frontend_shell_smoke_ok`
