# Phase 1 Plan

## Status

Completed

## Context

DeutschLab - локальное однопользовательское приложение для изучения немецкого языка.

Технологии первой версии:
- backend: Python
- frontend: HTML, CSS, JavaScript

Первая механика:
- тренажер управления глаголов с предлогом и падежом
- пользователь выбирает предлог и падеж `Dat` / `Akk`

В первой версии нужен один тренажер во вкладке `verb_preposition`.

Формат данных:
- `data/verb_preposition/data.txt` хранит учебные выражения
- `data/verb_preposition/stats.txt` хранит статистику

Обязательные поля элемента:
- `id`
- `phrase`
- `base`
- `preposition`
- `case`
- `translation`

Если `stats.txt` отсутствует, приложение должно работать без ошибки и создать файл при первой записи.

## Goal

Подготовить каркас проекта, файловые контракты и backend-ядро для чтения данных тренажера `verb_preposition`.

## Phase Scope

В эту фазу входит только подготовка проектного каркаса и надежное чтение/запись файлов тренажера.
Формирование блоков, выбор проблемных элементов, HTTP API и пользовательский интерфейс в эту фазу не входят.

## Tasks

- Создать структуру backend/frontend директорий и соглашения по модулям.
- Реализовать модели для данных тренажера, статистики и конфигурации блока.
- Реализовать парсер `data.txt` с валидацией секций `[OPTIONS]` и `[ITEMS]`.
- Реализовать парсер `stats.txt` с корректной обработкой отсутствующего файла.
- Реализовать файловый репозиторий для чтения/записи статистики.
- Подготовить стартовый набор данных в `data/verb_preposition/`.
- Добавить unit-тесты на парсинг и файловые сценарии.

## Deliverables

- backend-каркас проекта с отдельными зонами для `models`, `parsers`, `repositories`
- рабочий парсер `data.txt`
- рабочий парсер `stats.txt`
- файловый репозиторий с автосозданием `stats.txt`
- стартовые данные первого тренажера
- unit-тесты на парсинг и файловые операции

## Example Files

### Example `data/verb_preposition/data.txt`

```txt
[OPTIONS]
trainer=verb_preposition
choices=an,auf,bei,fuer,gegen,in,mit,nach,ueber,um,unter,von,vor,zu
version=1

[ITEMS]
id=vp_001 | phrase=sich beschweren bei + Dat. | base=sich beschweren | preposition=bei | case=Dat | translation=жаловаться кому-то
id=vp_002 | phrase=rechnen mit + Dat. | base=rechnen | preposition=mit | case=Dat | translation=рассчитывать на кого-то / что-то
id=vp_003 | phrase=warten auf + Akk. | base=warten | preposition=auf | case=Akk | translation=ждать кого-то / чего-то
```

### Example `data/verb_preposition/stats.txt`

```txt
[STATS]
vp_001 | shown=12 | prep_correct=10 | case_correct=9 | full_correct=8 | wrong=4 | last_seen=2026-04-07T20:15:00
vp_002 | shown=20 | prep_correct=20 | case_correct=20 | full_correct=20 | wrong=0 | last_seen=2026-04-07T20:18:00
```

### Notes For Implementation

- `id` должен быть стабильным и использоваться как ключ статистики.
- Если `stats.txt` еще не существует, это не ошибка.
- Первая запись статистики должна создавать файл в формате, совместимом с примером выше.

## Acceptance Criteria

- Приложение корректно читает `data/verb_preposition/data.txt` и строит внутреннюю модель тренажера.
- При отсутствии `stats.txt` backend возвращает пустую статистику без ошибки.
- После первой записи статистики `stats.txt` создается автоматически в ожидаемом формате.
- Некорректный формат данных приводит к явной ошибке валидации.
- Unit-тесты покрывают позитивные и негативные сценарии парсинга.

## Status Update

Фаза завершена. Каркас проекта, файловые контракты и базовая файловая инфраструктура реализованы.
