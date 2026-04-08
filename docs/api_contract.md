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
    "modes": ["random", "test", "drill"],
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
  "mode": "random",
  "problem_mode": false,
  "block_size": 3
}
```

Example response `200`:

```json
{
  "trainer_id": "verb_preposition",
  "mode": "random",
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

Example request for `drill` mode:

```json
{
  "mode": "drill"
}
```

Example response `200` for `drill` mode:

```json
{
  "trainer_id": "verb_preposition",
  "mode": "drill",
  "problem_mode": false,
  "block_size": 5,
  "total_items": 5,
  "items": [
    {
      "id": "vp_001",
      "base": "sich beschweren",
      "translation": "жаловаться кому-то",
      "preposition_options": ["bei", "an", "mit"]
    }
  ],
  "drill": {
    "window_size": 5,
    "current_start_id": "vp_001",
    "window_completed": false,
    "advanced_to_next_window": false
  }
}
```

Validation error response `400`:

```json
{
  "error": "Invalid request",
  "details": "block_size must be integer"
}
```

Compatibility note:
- API-слой временно принимает legacy-значение `mode=learn` и канонизирует его в `mode=random` в ответе.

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

Example request for `drill` mode:

```json
{
  "mode": "drill",
  "item_id": "vp_001",
  "preposition": "bei",
  "case": "Dat",
  "check_case": true
}
```

Example response `200` for `drill` mode:

```json
{
  "trainer_id": "verb_preposition",
  "item_id": "vp_001",
  "case_checked": true,
  "preposition_correct": true,
  "case_correct": true,
  "full_correct": true,
  "correct_answer": {
    "preposition": "bei",
    "case": "Dat"
  },
  "correct_phrase": "sich beschweren bei + Dat.",
  "example_de": "Ich beschwere mich bei dem Chef.",
  "example_ru": "Я жалуюсь шефу.",
  "drill": {
    "window_size": 5,
    "current_start_id": "vp_001",
    "window_completed": false,
    "advanced_to_next_window": false
  }
}
```

On the last answer of a full and perfect drill run, API reports progression:

```json
{
  "drill": {
    "window_size": 5,
    "current_start_id": "vp_006",
    "window_completed": true,
    "advanced_to_next_window": true
  }
}
```

Transport note for small datasets:
- Если drill-окно содержит повторяющиеся `item_id` (например, при циклическом доборе до 5), прогресс считается по позициям внутри окна, а не по уникальным `item_id`.
- Это гарантирует корректное закрытие окна и продвижение `current_start_id` даже при повторах.

Example request with disabled case check:

```json
{
  "item_id": "vp_001",
  "preposition": "bei",
  "check_case": false
}
```

For `drill` mode, `check_case=false` is rejected:

```json
{
  "error": "Validation error",
  "details": "check_case=false is not allowed in drill mode"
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
