# Task 005 Report

## Что сделано

- Реализована доменная модель результата проверки ответа:
  - `app/backend/models/answer_check.py` (`AnswerCheckResult`)
- Реализован сервис проверки и обновления статистики:
  - `app/backend/services/answer_check.py` (`AnswerCheckService`)
- Обновлены экспорты и документация сервисного слоя:
  - `app/backend/models/__init__.py`
  - `app/backend/services/__init__.py`
  - `app/backend/README.md`

## Модель результата проверки и правила обновления счетчиков

- `AnswerCheckResult` содержит:
  - `item_id`
  - `selected_preposition`
  - `selected_case`
  - `preposition_correct`
  - `case_correct`
  - `full_correct`
  - `correct_preposition`
  - `correct_case`
- `AnswerCheckService.evaluate(...)`:
  - отдельно оценивает предлог и падеж;
  - вычисляет `full_correct` как `preposition_correct and case_correct`.
- `AnswerCheckService.update_stats(...)`:
  - всегда увеличивает `shown` на 1;
  - увеличивает `prep_correct` только если предлог верный;
  - увеличивает `case_correct` только если падеж верный;
  - увеличивает `full_correct` только при полностью верном ответе;
  - увеличивает `wrong` при любом не полностью верном ответе;
  - обновляет `last_seen` на каждый проверенный ответ;
  - создает начальную статистику, если записи еще нет.

## Где и как сохраняется статистика

- Сохранение выполняется в `AnswerCheckService.check_and_persist(...)`.
- Шаги:
  1. `evaluate(...)` возвращает чистый результат проверки.
  2. `repository.read_stats()` читает текущую статистику.
  3. `update_stats(...)` пересчитывает статистику нужного элемента.
  4. `repository.save_stats(...)` сохраняет обновленную статистику сразу после проверки.
- Сервис использует контракт репозитория с методами `read_stats()` и `save_stats(...)`.

## Сценарии полного, частичного и полностью неверного ответа

- Полностью верный (`предлог=true`, `падеж=true`):
  - растут: `shown`, `prep_correct`, `case_correct`, `full_correct`;
  - `wrong` не растет.
- Частично верный:
  - если верен только предлог: растут `shown`, `prep_correct`, `wrong`;
  - если верен только падеж: растут `shown`, `case_correct`, `wrong`;
  - `full_correct` не растет.
- Полностью неверный (`предлог=false`, `падеж=false`):
  - растут `shown` и `wrong`;
  - `prep_correct`, `case_correct`, `full_correct` не растут.
- Во всех случаях обновляется `last_seen`.

## Измененные файлы

- `app/backend/models/answer_check.py`
- `app/backend/models/__init__.py`
- `app/backend/services/answer_check.py`
- `app/backend/services/__init__.py`
- `app/backend/README.md`
- `docs/workflow/reports/task_005_report.md`

## Команды и результаты

1. `python3 -m unittest discover -s tests -p 'test_*.py' -v`
   - результат: `Ran 7 tests ... OK`
2. `python3 -m compileall app/backend`
   - результат: успешно, модули компилируются без ошибок.
3. Smoke-check `AnswerCheckService`:
   - команда: `python3 - <<'PY' ... PY`
   - результат: `answer_check_smoke_ok`
   - проверено:
     - независимая оценка предлога/падежа;
     - корректный пересчет `shown`, `prep_correct`, `case_correct`, `full_correct`, `wrong`, `last_seen`;
     - немедленное сохранение статистики через файловый репозиторий.
