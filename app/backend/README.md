# Backend Skeleton

## Web Framework

- Выбран `Flask` как минимальный и прагматичный web framework для локального запуска.
- Точка входа приложения: `app/backend/main.py` (`python3 -m app.backend.main`).

## API Endpoints

- `GET /api/trainers`: список доступных тренажеров / вкладок для frontend.
- `GET /api/trainers/verb_preposition/config`: конфигурация вкладки `verb_preposition` для инициализации frontend.
- `POST /api/trainers/verb_preposition/blocks`: запуск нового блока по параметрам режима.
- `POST /api/trainers/verb_preposition/check`: проверка ответа и немедленное обновление статистики.

## Module Zones

- `models/`: внутренние структуры данных и инварианты.
- `parsers/`: контракты и реализация парсинга файлов тренажера.
- `repositories/`: файловые адаптеры чтения/записи.
- `services/`: доменные сервисы (формирование блока, проверка ответов и т.д.).
- `api/`: HTTP транспортный слой.
- `trainers/<trainer_id>/`: точка расширения для конкретного тренажера.

## Extension Convention

- Каждый новый тренажер добавляется отдельным модулем в `trainers/`.
- Для каждого тренажера используются отдельные parser/repository entrypoints.
- Бизнес-логика следующих фаз должна работать через модели и контракты из текущего каркаса.

## Block Selection Entry Point

- `services.BlockSelectionService.build_block(...)`:
  - обычный режим: случайный отбор без повторов;
  - problem-режим: сортировка по `wrong` (desc), `full_correct / shown` (asc), `last_seen` (older first);
  - если problem-кандидатов недостаточно, добор идет по порядку `data.txt`;
  - если `block_size` больше числа элементов, возвращаются все доступные элементы.

## Answer Check Entry Point

- `services.AnswerCheckService`:
  - `evaluate(...)` проверяет предлог и падеж независимо, без побочных эффектов;
  - `update_stats(...)` пересчитывает счетчики (`shown`, `prep_correct`, `case_correct`, `full_correct`, `wrong`, `last_seen`);
  - `check_and_persist(...)` читает текущую статистику, применяет пересчет и сразу сохраняет ее через репозиторий.
