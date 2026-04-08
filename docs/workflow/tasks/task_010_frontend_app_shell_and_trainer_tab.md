# Task 010: Frontend App Shell And Trainer Tab

## Status

Current

## Goal

Поднять первую рабочую frontend-оболочку приложения, которая подключается к backend API и открывает вкладку тренажера `verb_preposition`.

## Scope

- Выбрать и зафиксировать минимальный frontend-стек для локального однопользовательского приложения.
- Подготовить структуру frontend-приложения и точку локального запуска.
- Реализовать базовый layout приложения.
- Получать список тренажеров и конфигурацию `verb_preposition` через существующий HTTP API.
- Отобразить вкладку `verb_preposition` как основную пользовательскую точку входа.

## Out Of Scope

- Запуск блока вопросов.
- Полный question flow.
- Проверка ответа и визуальная обратная связь.
- e2e/smoke-тесты пользовательского сценария.

## Inputs

- [phase4_plan.md](/Users/zonotvv/Projects/DeutschLab/docs/workflow/planning/phase4_plan.md)
- [task_009_api_tests_and_docs.md](/Users/zonotvv/Projects/DeutschLab/docs/workflow/tasks/task_009_api_tests_and_docs.md)
- [api_contract.md](/Users/zonotvv/Projects/DeutschLab/docs/api_contract.md)

## Deliverables

- Frontend-приложение с локальной точкой входа.
- Базовый layout экрана приложения.
- Вкладка `verb_preposition`, инициализируемая через API.
- Зафиксированный в проекте выбор frontend-стека.

## Acceptance Criteria

- Приложение поднимается локально как отдельный frontend.
- UI получает список тренажеров и конфигурацию `verb_preposition` без хардкода API-ответов в компонентах.
- Пользователь видит экран приложения и вкладку `verb_preposition`.
- В коде разделены shell/layout и работа с API, без смешивания transport-логики с разметкой в одном месте.
- В отчете исполнителя указан выбранный frontend-стек, способ локального запуска и путь к основной точке входа.

## Executor Notes

- Выбирай прагматичный стек без тяжелой инфраструктуры.
- Сразу закладывай структуру, пригодную для следующего шага с состоянием сессии и question flow.

## Report Requirements

- Указать выбранный frontend-стек и команды локального запуска.
- Перечислить основные frontend entrypoints и ключевые модули.
- Кратко описать, как UI получает список тренажеров и конфигурацию вкладки.
