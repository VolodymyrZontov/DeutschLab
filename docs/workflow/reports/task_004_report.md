# Task 004 Report

## Что сделано

- Реализован доменный сервис формирования блока:
  - `app/backend/services/block_selection.py`
  - публичная точка входа: `BlockSelectionService.build_block(...)`
- Добавлен пакет `app/backend/services`:
  - `app/backend/services/__init__.py`
- Обновлена backend-документация по сервисной зоне и правилам отбора:
  - `app/backend/README.md`

## Реализованные правила формирования блока

- Обычный режим (`problem_mode=False`):
  - каждый вызов сервиса формирует новый блок;
  - выбор идет случайно (`random.sample`) без повторов;
  - если `block_size >= len(items)`, возвращаются все доступные элементы (без дублей).
- Problem-режим (`problem_mode=True`):
  - сначала используются элементы, для которых есть статистика;
  - сортировка кандидатов:
    1. `wrong` по убыванию;
    2. `full_correct / shown` по возрастанию;
    3. `last_seen` от более давних к более новым.
  - поведение при `shown=0` зафиксировано явно:
    - ratio считается `inf` (элемент уходит в конец среди кандидатов с тем же `wrong`);
    - `last_seen=None` трактуется как очень старое значение (`datetime.min`).
  - если problem-кандидатов недостаточно, добор идет по порядку `data.txt` (входной список `items`) без повторов.

## Нехватка статистики и большой `block_size`

- Если статистики нет (`stats_by_id` пустой), problem-режим возвращает элементы по порядку `items`.
- Если статистики частично недостаточно, сначала берутся отсортированные problem-кандидаты, затем выполняется добор по исходному порядку `items`.
- Если `block_size` больше числа доступных элементов, сервис возвращает все доступные элементы ровно по одному разу.

## Добавленные модули и публичные точки входа

- `app/backend/services/block_selection.py`
  - `BlockSelectionService`
  - `BlockSelectionService.build_block(config, items, stats_by_id)`
- `app/backend/services/__init__.py`
  - экспорт `BlockSelectionService`

## Измененные файлы

- `app/backend/services/__init__.py`
- `app/backend/services/block_selection.py`
- `app/backend/README.md`
- `docs/workflow/reports/task_004_report.md`
- `docs/workflow/tasks/task_004_block_selection_services.md`
- `docs/workflow/tasks/task_005_answer_check_and_stats_update.md`
- `docs/workflow/task_queue.md`

## Команды и результаты

1. `python3 -m unittest discover -s tests -p 'test_*.py' -v`
   - результат: `Ran 7 tests ... OK`
2. Smoke-check сервиса блока:
   - команда: `python3 - <<'PY' ... PY`
   - результат: `block_service_smoke_ok`
   - проверено:
     - случайный отбор без повторов;
     - обработка `block_size` больше доступных элементов;
     - problem-сортировка и добор по порядку `items`.
3. `python3 -m compileall app/backend`
   - результат: успешно, модули компилируются без ошибок.
