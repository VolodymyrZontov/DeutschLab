# Task 007: Web App And Trainer Config API

## Status

Completed

## Goal

Поднять минимальное локальное web-приложение на Python и открыть через HTTP API информацию, необходимую frontend для обнаружения тренажеров и конфигурации вкладки `verb_preposition`.

## Scope

- Выбрать и зафиксировать минимальный Python web framework для локального запуска.
- Подготовить каркас web-приложения и точку входа backend.
- Реализовать endpoint списка тренажеров / вкладок.
- Реализовать endpoint конфигурации `verb_preposition`, достаточный для инициализации frontend.
- Изолировать frontend от файлового формата `data.txt` и `stats.txt`.

## Out Of Scope

- Endpoint запуска блока.
- Endpoint проверки ответа.
- Полный пакет интеграционных тестов API.
- Полное описание всех API в документации.
- UI-реализация.

## Inputs

- [phase3_plan.md](/Users/zonotvv/Projects/DeutschLab/docs/workflow/planning/phase3_plan.md)
- [task_006_domain_logic_tests.md](/Users/zonotvv/Projects/DeutschLab/docs/workflow/tasks/task_006_domain_logic_tests.md)

## Deliverables

- Минимальное web-приложение для локального запуска.
- Endpoint списка тренажеров / вкладок.
- Endpoint конфигурации `verb_preposition`.
- Зафиксированный выбор web framework в коде и документации проекта.

## Acceptance Criteria

- Backend поднимается локально как web-приложение на выбранном framework.
- Frontend может получить список тренажеров / вкладок через HTTP API.
- Frontend может получить конфигурацию `verb_preposition` через отдельный endpoint.
- API-ответы не раскрывают формат хранения `data.txt` и `stats.txt`.
- В отчете исполнителя указано, какой framework выбран и почему он был использован.

## Executor Notes

- Выбирай минимальный и прагматичный стек без лишней инфраструктуры.
- Формат ответов делай стабильным и пригодным для дальнейшего расширения без ломки контракта.

## Report Requirements

- Указать выбранный web framework и точку входа приложения.
- Перечислить реализованные endpoints и их назначение.
- Кратко описать формат ответа для списка тренажеров и конфигурации `verb_preposition`.
