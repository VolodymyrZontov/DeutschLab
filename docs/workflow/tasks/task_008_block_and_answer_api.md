# Task 008: Block And Answer API

## Status

Current

## Goal

Связать доменную логику формирования блока и проверки ответа с HTTP API, включая предсказуемую обработку ошибок валидации и нештатных запросов.

## Scope

- Реализовать endpoint запуска блока для `verb_preposition`.
- Реализовать endpoint проверки ответа и возврата результата для UI.
- Связать transport-слой с существующими domain services и файловым репозиторием.
- Добавить обработку ошибок валидации.
- Добавить понятные API-ответы и статусы для нештатных сценариев.

## Out Of Scope

- Полный пакет интеграционных тестов API.
- Полная техническая документация с примерами запросов и ответов.
- Полная реализация UI.

## Inputs

- [phase3_plan.md](/Users/zonotvv/Projects/DeutschLab/docs/workflow/planning/phase3_plan.md)
- [task_007_web_app_and_trainer_config_api.md](/Users/zonotvv/Projects/DeutschLab/docs/workflow/tasks/task_007_web_app_and_trainer_config_api.md)

## Deliverables

- Endpoint запуска блока.
- Endpoint проверки ответа.
- Унифицированная обработка ошибок transport-слоя.

## Acceptance Criteria

- Frontend может стартовать блок `verb_preposition` через HTTP API.
- Проверка ответа доступна через отдельный endpoint и не требует вычислений на стороне UI.
- Ошибочные запросы возвращают предсказуемые статусы и понятные сообщения.
- Transport-слой использует существующую backend-логику, а не дублирует ее.
- В отчете исполнителя перечислены основные штатные и нештатные сценарии API.

## Executor Notes

- Не допускай протекания внутренних моделей файлового хранения в публичные JSON-контракты.
- Ошибки валидации и отсутствующих сущностей оформляй единообразно.

## Report Requirements

- Перечислить запросы и ответы для endpoints запуска блока и проверки ответа.
- Описать, какие ошибки и статусы реализованы.
- Указать, какие domain services и repository адаптеры используются под капотом.
