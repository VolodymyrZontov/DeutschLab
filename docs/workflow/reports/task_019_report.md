# Task 019 Report

## Что сделано

- Подтверждено и зафиксировано покрытие тестами режима `Drill` по всем слоям:
  - parser/repository для `drill_state.txt`;
  - domain-логика окна из 5, повтора и перехода;
  - API-контракты для `Drill`;
  - frontend smoke-сценарий `Drill`.
- Обновлена пользовательская и техническая документация под Phase 5:
  - режим `Drill` и его ограничения;
  - актуальная терминология `Random`;
  - ограничения `Problem`/`case-toggle` в `Drill`;
  - хранение прогресса в `drill_state.txt`.
- Подтверждено отсутствие регрессий в `Random`, `Test` и проблемном режиме через полный тест-ран.

## Покрытые тестовые сценарии `Drill`

- Parser/Repository:
  - валидный парсинг `drill_state.txt`;
  - ошибка при неполном формате;
  - default-state при отсутствии файла;
  - сохранение и повторное чтение состояния.
- Domain:
  - окно строго из 5 элементов;
  - циклический добор с конца файла;
  - повтор текущего блока при неуспешном прогоне;
  - переход на следующий блок при полном безошибочном прогоне;
  - обязательная проверка падежа в `Drill`.
- API:
  - `config` возвращает `drill`;
  - `blocks` поддерживает `mode=drill` с фиксированным размером и drill-meta;
  - `check` запрещает `check_case=false` для `drill`;
  - корректный сигнал продвижения окна;
  - корректная обработка drill-окна с повторяющимися `item_id`.
- Frontend smoke:
  - выбор `Drill` и блокировка `Problem/block size/case-toggle`;
  - auto-repeat/auto-transition drill-блоков;
  - отсутствие влияния смены режима launch-form на уже активную `Random` сессию.

## Обновленные документы

- `README.md`
- `app/frontend/README.md`
- `app/backend/README.md`
- `docs/api_contract.md`

## Измененные файлы

- `README.md`
- `app/frontend/README.md`
- `app/backend/README.md`
- `docs/workflow/reports/task_019_report.md`

## Команды и результаты

1. `python3 -m unittest discover -s tests -p 'test_*.py' -v`
   - результат: `Ran 50 tests ... OK`

