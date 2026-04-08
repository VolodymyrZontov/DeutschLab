# Task 001 Report

## Что сделано

- Создан каркас проекта первой версии:
  - `app/backend` с зонами `models`, `parsers`, `repositories` и `trainers`.
  - `app/frontend` с базовой структурой `static/css`, `static/js`, `templates`.
  - `data/verb_preposition` как папка данных тренажера.
- Добавлены внутренние модели данных backend:
  - `TrainerItem` для элементов из `data.txt`.
  - `ItemStats` для статистики из `stats.txt`.
  - `TrainerConfig` для секции `[OPTIONS]`.
  - `SessionBlockConfig` для конфигурации блока/сессии.
- Зафиксированы точки расширения для `verb_preposition`:
  - модуль тренажера `app/backend/trainers/verb_preposition/module.py`;
  - parser/repository entrypoints-заглушки для следующей задачи.
- Добавлены базовые контракты (Protocol) для парсеров и репозиториев.

## Созданные/измененные файлы

- `app/backend/__init__.py`
- `app/backend/README.md`
- `app/backend/models/__init__.py`
- `app/backend/models/trainer_item.py`
- `app/backend/models/item_stats.py`
- `app/backend/models/trainer_config.py`
- `app/backend/models/session_block.py`
- `app/backend/parsers/__init__.py`
- `app/backend/parsers/base.py`
- `app/backend/parsers/verb_preposition.py`
- `app/backend/repositories/__init__.py`
- `app/backend/repositories/base.py`
- `app/backend/repositories/verb_preposition.py`
- `app/backend/trainers/__init__.py`
- `app/backend/trainers/verb_preposition/__init__.py`
- `app/backend/trainers/verb_preposition/module.py`
- `app/frontend/static/css/.gitkeep`
- `app/frontend/static/js/.gitkeep`
- `app/frontend/templates/.gitkeep`
- `data/verb_preposition/.gitkeep`
- `docs/workflow/reports/task_001_report.md`

## Кратко по моделям и полям

- `TrainerItem`:
  - поля: `id`, `phrase`, `base`, `preposition`, `case`, `translation`;
  - инварианты: обязательная непустота всех строковых полей, `case` только `Dat` или `Akk`.
- `ItemStats`:
  - поля: `item_id`, `shown`, `prep_correct`, `case_correct`, `full_correct`, `wrong`, `last_seen`;
  - инварианты: счетчики неотрицательные, `prep_correct/case_correct/full_correct <= shown`.
- `TrainerConfig`:
  - поля: `trainer`, `choices`, `version`;
  - инварианты: непустой `trainer`, минимум один `choice`, положительная `version`.
- `SessionBlockConfig`:
  - поля: `mode`, `problem_mode`, `block_size`;
  - инварианты: `mode` только `learn` или `test`, `block_size > 0`.

## Команды и результаты

1. `python3 -m compileall app/backend`
   - результат: успешно, все созданные backend-модули компилируются без ошибок.
2. `find app -maxdepth 5 -type d | sort`
   - результат: подтверждена целевая структура директорий `backend/frontend`.
3. `git status --short`
   - результат: новые файлы `app/`, `data/`, `docs/workflow/reports/task_001_report.md` отображаются как untracked.

## Что осталось для следующих задач

- Реализовать парсеры `data.txt` и `stats.txt` (task_002).
- Реализовать файловый репозиторий чтения/записи статистики (task_002).
- Добавить стартовые данные и unit-тесты (task_003).
