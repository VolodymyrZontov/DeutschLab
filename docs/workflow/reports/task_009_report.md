# Task 009 Report

## Что сделано

- Добавлены интеграционные API-тесты:
  - `tests/test_api_integration.py`
- Подготовлена техническая документация API с примерами запросов/ответов:
  - `docs/api_contract.md`

## Покрытые API-сценарии

- Штатные:
  - `GET /api/trainers`
  - `GET /api/trainers/verb_preposition/config`
  - `POST /api/trainers/verb_preposition/blocks`
  - `POST /api/trainers/verb_preposition/check`
- Нештатные:
  - ошибка валидации запроса к `/blocks` (`400`, невалидный `block_size`);
  - неизвестный `trainer_id` (`404`);
  - отсутствующий `item_id` при `/check` (`404`).

## Документ с API-контрактом

- Путь: `docs/api_contract.md`
- В документе описаны:
  - основные endpoints;
  - поля запросов и ответов;
  - единый формат ошибок;
  - примеры JSON для штатных и нештатных сценариев;
  - базовые заметки для frontend-интеграции.

## Измененные файлы

- `tests/test_api_integration.py`
- `docs/api_contract.md`
- `docs/workflow/reports/task_009_report.md`

## Команды и результаты

1. `python3 -m unittest discover -s tests -p 'test_*.py' -v`
   - результат: `Ran 26 tests ... OK`
2. `python3 -m compileall app/backend tests docs`
   - результат: успешно, код и тесты компилируются без ошибок.
3. API smoke-check:
   - команда: `python3 - <<'PY' ... PY`
   - результат: `api_integration_smoke_ok`
   - проверено: полный штатный сценарий + ошибка валидации `/blocks`.
