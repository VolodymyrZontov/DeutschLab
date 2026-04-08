# DeutschLab API Contract (Phase 3)

Документ описывает HTTP-контракты, необходимые frontend для работы с тренажером `verb_preposition`.

## Base

- Local URL: `http://127.0.0.1:8000`
- Content-Type: `application/json`

## Endpoints

### `GET /api/trainers`

Назначение: получить список доступных вкладок/тренажеров.

Example response `200`:

```json
{
  "trainers": [
    {
      "id": "verb_preposition",
      "title": "Verb + Preposition",
      "tab": "verb_preposition"
    }
  ]
}
```

### `GET /api/trainers/verb_preposition/config`

Назначение: получить конфигурацию вкладки для инициализации UI.

Example response `200`:

```json
{
  "trainer": {
    "id": "verb_preposition",
    "title": "Verb + Preposition"
  },
  "config": {
    "choices": ["an", "auf", "bei", "mit", "ueber"],
    "cases": ["Dat", "Akk"],
    "modes": ["learn", "test"],
    "supports_problem_mode": true,
    "version": 1
  }
}
```

Unknown trainer response `404`:

```json
{
  "error": "Trainer not found",
  "details": "unknown"
}
```

### `POST /api/trainers/verb_preposition/blocks`

Назначение: запустить новый блок вопросов.

Example request:

```json
{
  "mode": "learn",
  "problem_mode": false,
  "block_size": 3
}
```

Example response `200`:

```json
{
  "trainer_id": "verb_preposition",
  "mode": "learn",
  "problem_mode": false,
  "block_size": 3,
  "total_items": 3,
  "items": [
    {
      "id": "vp_001",
      "base": "sich beschweren",
      "translation": "жаловаться кому-то",
      "preposition_options": ["bei", "an", "mit"]
    }
  ]
}
```

Validation error response `400`:

```json
{
  "error": "Invalid request",
  "details": "block_size must be integer"
}
```

### `POST /api/trainers/verb_preposition/check`

Назначение: проверить ответ и сразу обновить статистику.

Example request:

```json
{
  "item_id": "vp_001",
  "preposition": "bei",
  "case": "Akk",
  "check_case": true
}
```

Example response `200`:

```json
{
  "trainer_id": "verb_preposition",
  "item_id": "vp_001",
  "case_checked": true,
  "preposition_correct": true,
  "case_correct": false,
  "full_correct": false,
  "correct_answer": {
    "preposition": "bei",
    "case": "Dat"
  },
  "correct_phrase": "sich beschweren bei + Dat.",
  "example_de": "Ich beschwere mich bei dem Chef.",
  "example_ru": "Я жалуюсь шефу."
}
```

Example request with disabled case check:

```json
{
  "item_id": "vp_001",
  "preposition": "bei",
  "check_case": false
}
```

Example response `200` with disabled case check:

```json
{
  "trainer_id": "verb_preposition",
  "item_id": "vp_001",
  "case_checked": false,
  "preposition_correct": true,
  "case_correct": null,
  "full_correct": true,
  "correct_answer": {
    "preposition": "bei",
    "case": "Dat"
  },
  "correct_phrase": "sich beschweren bei + Dat.",
  "example_de": "Ich beschwere mich bei dem Chef.",
  "example_ru": "Я жалуюсь шефу."
}
```

Not found response `404`:

```json
{
  "error": "Item not found",
  "details": "vp_999"
}
```

## Error Model

API использует единый формат ошибки:

```json
{
  "error": "Human readable error",
  "details": "Optional technical/context detail"
}
```

Основные статусы:
- `400` — ошибка валидации входного запроса
- `404` — отсутствующий trainer/item
- `500` — ошибка данных тренажера (валидация/чтение контентных файлов)

## Notes For Frontend

- Frontend не читает `data.txt` / `stats.txt` напрямую.
- В ответе `/blocks` нет правильных ответов (`preposition`, `case`), но есть `preposition_options` для UI.
- Для запуска локально: `python3 -m app.backend.main`.
