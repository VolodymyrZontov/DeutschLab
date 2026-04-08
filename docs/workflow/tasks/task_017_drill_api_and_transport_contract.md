# Task 017: Drill API And Transport Contract

## Status

Backlog

## Goal

Открыть режим `Drill` через HTTP API так, чтобы frontend мог обнаружить его, запускать drill-блоки и корректно понимать состояние перехода между окнами.

## Scope

- Расширить API конфигурации новым режимом `Drill`.
- Обновить endpoint запуска блока, чтобы он поддерживал `Drill`.
- Обновить endpoint проверки ответа и transport-слой под обязательную case-check семантику в `Drill`.
- Вернуть frontend данные, достаточные для понимания, что текущий блок является drill-блоком и перешел ли он на следующее окно.
- Зафиксировать контракт API для режима `Drill`.

## Out Of Scope

- Полная UI-реализация режима `Drill`.
- Browser-level e2e сценарии.

## Inputs

- [phase5_plan.md](/Users/zonotvv/Projects/DeutschLab/docs/workflow/planning/phase5_plan.md)
- [task_016_drill_domain_window_and_progression.md](/Users/zonotvv/Projects/DeutschLab/docs/workflow/tasks/task_016_drill_domain_window_and_progression.md)
- [docs/api_contract.md](/Users/zonotvv/Projects/DeutschLab/docs/api_contract.md)

## Deliverables

- API-поддержка режима `Drill`.
- Обновленные JSON-контракты для config / blocks / check.
- Обновленная transport-обработка граничных случаев `Drill`.

## Acceptance Criteria

- Frontend видит `Drill` в конфигурации как отдельный режим.
- API запуска блока поддерживает `Drill` и возвращает данные, достаточные для прохождения текущего окна.
- API проверки ответа для `Drill` не допускает ослабления проверки через `check_case=false`.
- Transport-слой явно сообщает frontend, произошел ли переход на следующее drill-окно после успешного прогона.
- Transport-слой корректно работает даже если drill-окно содержит повторяющиеся `item_id` из-за циклического добора до 5 элементов.
- Повторяющиеся элементы внутри одного drill-окна не ломают подсчет завершения окна и не блокируют продвижение `current_start_id`.
- Контракт API для `Drill` задокументирован и не ломает существующие сценарии `Random` и `Test`.
- В отчете исполнителя перечислены обновленные endpoints, поля запросов/ответов и новые статусы/ограничения для `Drill`.

## Executor Notes

- Не дублируй domain-логику перехода между drill-окнами в API-слое.
- Если нужен новый response-мета-блок для `Drill`, делай его явным и пригодным для дальнейшего расширения.
- Не опирайся на предположение, что `window_ids` в drill-вопросах всегда уникальны: при малом наборе данных цикл добора может вернуть повторяющиеся элементы, и transport-state обязан это поддерживать.

## Report Requirements

- Перечислить обновления API config / blocks / check для `Drill`.
- Показать пример запроса и ответа для запуска drill-блока.
- Показать, как API отражает продвижение на следующее окно.
- Отдельно описать, как transport-слой обрабатывает drill-окно с повторяющимися `item_id` внутри одного прогона.
