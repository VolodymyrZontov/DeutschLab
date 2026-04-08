# Task 014 Report

## Что сделано

- Доработан backend и frontend сценарий `verb_preposition` под новые product decisions:
  - ровно `3` варианта предлога на вопрос;
  - глобальный case-toggle в шапке UI;
  - backend-aware режим проверки без падежа;
  - обновленная схема подсветки после `Check`.
- Закрыто замечание по стабильности question state:
  - переключение global case-toggle после уже выполненного `Check` не переводит вопрос обратно в `Check`;
  - повторный `check` для того же вопроса без явного `Next` не выполняется.
- Выполнена дополнительная доработка по обновленному `data/verb_preposition/data.txt`:
  - в формат элементов добавлены поля `example_de` и `example_ru`;
  - парсер, модель данных и API-ответ `/check` расширены этими полями;
  - frontend-блок правильного ответа теперь всегда показывает:
    - `Correct: <phrase>`
    - `example_de`
    - `example_ru`

## Как формируется набор из `3` вариантов предлога

- Формирование перенесено в backend (`POST /blocks`) и выполняется для каждого вопроса отдельно.
- Для каждого элемента блока backend строит `preposition_options`:
  - всегда включает правильный предлог;
  - добавляет `2` случайных уникальных дистрактора из `trainer_config.choices`;
  - перемешивает порядок.
- Frontend не вычисляет правильные варианты, а использует `preposition_options`, пришедшие от API.

## Как работает переключатель проверки падежа

- Переключатель расположен в шапке приложения (`Check case (Dat/Akk)`), виден до старта блока и во время прохождения.
- По умолчанию выключен (`false`).
- При выключении:
  - блок выбора падежа скрывается;
  - UI не требует `Dat/Akk` для `Check`;
  - запрос `/check` передает `check_case: false`.

## Обновленный контракт `POST /check`

- Включенная проверка падежа:
  - request: `{ item_id, preposition, case, check_case: true }`
  - response: `case_checked: true`, `case_correct: true|false`
- Выключенная проверка падежа:
  - request: `{ item_id, preposition, check_case: false }` (`case` optional/null)
  - response: `case_checked: false`, `case_correct: null`
- В обоих режимах в response также возвращаются:
  - `correct_phrase` — строка `phrase` из `data.txt` для `item_id`;
  - `example_de` — немецкий пример из `data.txt`;
  - `example_ru` — русский пример из `data.txt`.
- Контракт и примеры обновлены в:
  - `docs/api_contract.md`

## Что происходит со статистикой при выключенной проверке падежа

- `case_correct` не увеличивается.
- `full_correct` рассчитывается только по активным измерениям проверки:
  - при `check_case=false` зависит только от корректности предлога.
- `wrong` рассчитывается консистентно с активными измерениями:
  - при `check_case=false` увеличивается только если предлог неверный.
- Логика реализована в `AnswerCheckService` через `check_case` и покрыта тестами.

## Новая схема подсветки после `Check`

- Правильный вариант всегда подсвечивается зеленым (`result-correct`).
- Если пользователь выбрал неверный вариант, его выбранный вариант дополнительно подсвечивается красным (`result-wrong`).
- Если пользователь выбрал правильный вариант, остается только зеленая подсветка без красной.
- Для выключенного case-toggle case-feedback не показывается как обязательная часть проверки.
- В текстовом блоке ответа после проверки оставлена только строка:
  - `Correct: <phrase>`
  - где `<phrase>` приходит из backend как исходное `phrase` по `item_id` (например, `gratulieren zu + Dat.`).
  - строки `Preposition: ...`, `Overall: ...`, `Your answer: ...` удалены.

## Поведение case-toggle до и после проверки текущего вопроса

- До `Check`:
  - переключение влияет на текущий вопрос сразу (скрытие/показ блока падежа, требование выбора падежа).
- После `Check`:
  - переключение не сбрасывает `checked` состояние;
  - кнопка остается в `Next`;
  - вопрос не переоткрывается для повторного `check`.

## Измененные файлы

- `app/backend/models/answer_check.py`
- `app/backend/models/trainer_item.py`
- `app/backend/services/answer_check.py`
- `app/backend/api/app.py`
- `app/backend/parsers/verb_preposition.py`
- `app/frontend/index.html`
- `app/frontend/static/css/app.css`
- `app/frontend/static/js/api.js`
- `app/frontend/static/js/app.js`
- `app/frontend/static/js/sessionState.js`
- `app/frontend/README.md`
- `docs/api_contract.md`
- `tests/test_answer_check_service.py`
- `tests/test_api_block_and_answer.py`
- `tests/test_api_integration.py`
- `tests/test_api_trainers_config.py`
- `tests/test_block_selection_service.py`
- `tests/test_verb_preposition_parsers.py`
- `tests/test_verb_preposition_repository.py`
- `tests/test_frontend_smoke.py`
- `docs/workflow/reports/task_014_report.md`

## Обновленные тесты и результаты запуска

- Обновлены тесты:
  - `tests/test_answer_check_service.py` (режим без проверки падежа, запись статистики);
  - `tests/test_api_block_and_answer.py` (контракт `/blocks` с `preposition_options`, `/check` с `check_case=false`);
  - `tests/test_verb_preposition_parsers.py` (новые поля `example_de/example_ru` в `data.txt`);
  - `tests/test_api_integration.py` и `tests/test_api_trainers_config.py` (фикстуры `data.txt` в новом формате);
  - `tests/test_block_selection_service.py` (конструктор `TrainerItem` с новыми полями);
  - `tests/test_frontend_smoke.py` (case-toggle до/после `Check`, новая схема подсветки).
- Команды и результаты:
  1. `python3 -m unittest tests.test_verb_preposition_parsers tests.test_verb_preposition_repository tests.test_api_trainers_config tests.test_api_block_and_answer tests.test_api_integration tests.test_answer_check_service tests.test_block_selection_service -v`
     - результат: `Ran 29 tests ... OK`
  2. `python3 -m unittest tests.test_frontend_smoke -v`
     - результат: `Ran 1 test ... OK`
  3. `python3 -m unittest discover -s tests -p 'test_*.py' -v`
     - результат: `Ran 30 tests ... OK`
