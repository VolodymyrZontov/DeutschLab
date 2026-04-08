# Task 017 Report

## Что сделано

- Расширен API config для поддержки режима `Drill`:
  - `GET /api/trainers/verb_preposition/config` теперь возвращает `modes: ["random", "test", "drill"]`.
- Расширен запуск блока:
  - `POST /api/trainers/verb_preposition/blocks` теперь поддерживает `mode="drill"`.
  - Для `drill`:
    - `block_size` фиксируется в `5`;
    - `problem_mode=true` запрещен;
    - в ответ добавлен явный meta-блок `drill`.
- Расширен endpoint проверки ответа:
  - `POST /api/trainers/verb_preposition/check` принимает `mode`.
  - Для `mode="drill"`:
    - `check_case=false` запрещен (ошибка `400`);
    - в response добавляется `drill`-мета с состоянием текущего окна.
- Реализован transport-сигнал прогрессии окна для frontend:
  - `drill.window_completed` — завершен ли текущий проход окна;
  - `drill.advanced_to_next_window` — был ли переход на следующий drill-блок;
  - `drill.current_start_id` — актуальный start-id после обработки ответа.
- Доработана transport-логика для окон с повторяющимися `item_id`:
  - прогресс окна считается по позициям (`next_index` + `results`), а не по уникальным `item_id`;
  - это исключает потерю прогресса при циклическом доборе (например, окно `vp_001,vp_002,vp_003,vp_001,vp_002`);
  - завершение окна и продвижение `current_start_id` корректно работают даже при повторяющихся вопросах.

## Обновления endpoint-ов и полей

### `GET /api/trainers/verb_preposition/config`

- Добавлено:
  - `config.modes` включает `drill`.

### `POST /api/trainers/verb_preposition/blocks`

- Запрос (drill):
  - минимально: `{ "mode": "drill" }`
- Ответ (drill):
  - стандартные поля блока + meta:
  - `drill.window_size`
  - `drill.current_start_id`
  - `drill.window_completed` (false на старте блока)
  - `drill.advanced_to_next_window` (false на старте блока)

### `POST /api/trainers/verb_preposition/check`

- Добавлено:
  - request-поле `mode` (для `drill`-семантики).
- Ограничения:
  - для `mode="drill"` нельзя отправлять `check_case=false`.
- Ответ (drill):
  - стандартный check-response + meta:
  - `drill.window_size`
  - `drill.current_start_id`
  - `drill.window_completed`
  - `drill.advanced_to_next_window`

## Пример запроса/ответа для запуска drill-блока

Request:

```json
{
  "mode": "drill"
}
```

Response:

```json
{
  "trainer_id": "verb_preposition",
  "mode": "drill",
  "problem_mode": false,
  "block_size": 5,
  "total_items": 5,
  "items": [...],
  "drill": {
    "window_size": 5,
    "current_start_id": "vp_001",
    "window_completed": false,
    "advanced_to_next_window": false
  }
}
```

## Как API отражает переход на следующее окно

- Пока окно не завершено, API возвращает:
  - `window_completed=false`
  - `advanced_to_next_window=false`
- На последнем ответе полного безошибочного прогона:
  - `window_completed=true`
  - `advanced_to_next_window=true`
  - `current_start_id` обновлен на старт следующего окна.

## Как transport обрабатывает окно с повторяющимися `item_id`

- API хранит состояние текущего drill-прогона позиционно:
  - `window_ids` (включая повторы),
  - `next_index` (следующая ожидаемая позиция),
  - `results` (ответы в порядке прохождения).
- За счет позиционного трекинга повторы одного и того же `item_id` считаются как отдельные шаги окна.
- Полный прогон закрывается только после прохождения всех 5 позиций окна.

## Измененные файлы

- `app/backend/api/app.py`
- `docs/api_contract.md`
- `tests/test_api_block_and_answer.py`
- `tests/test_api_integration.py`
- `tests/test_api_trainers_config.py`
- `docs/workflow/reports/task_017_report.md`

## Команды и результаты

1. `python3 -m unittest tests.test_api_trainers_config tests.test_api_block_and_answer tests.test_api_integration -v`
   - результат: `Ran 16 tests ... OK`
2. `python3 -m unittest discover -s tests -p 'test_*.py' -v`
   - результат: `Ran 49 tests ... OK`
