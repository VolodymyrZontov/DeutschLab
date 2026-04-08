# Task 013 Report

## Что сделано

- Выбран минимальный browser-level инструмент smoke/e2e-тестирования:
  - `Playwright (Python sync API)`.
- Добавлен smoke-тест основного пользовательского сценария:
  - `tests/test_frontend_smoke.py`
- Зафиксирована команда запуска smoke-проверки:
  - `python3 -m unittest tests.test_frontend_smoke -v`
- Обновлена frontend-документация с командой smoke-теста:
  - `app/frontend/README.md`
- Добавлен dev requirements-файл для smoke-инструмента:
  - `requirements-dev.txt`

## Покрытый сценарий (шаги)

Тест `test_main_flow_block_to_completion` покрывает:

1. Подъем backend (`python3 -m app.backend.main`) и frontend static server (`python3 -m http.server ...`) внутри теста.
2. Открытие приложения в браузере (Chromium, headless).
3. Проверку отображения вкладки `verb_preposition`.
4. Запуск блока с размером `1`.
5. Проверку, что без выбора предлога/падежа нельзя перейти дальше:
   - клик по `Check`;
   - появляется ошибка;
   - кнопка остается в состоянии `Check`.
6. Выбор предлога и падежа, затем `Check`.
7. Подтверждение смены состояния кнопки `Check -> Next`.
8. Нажатие `Next` на последнем вопросе и проверку завершения блока:
   - отображается `Block complete...`;
   - вопрос скрывается;
   - автозапуск нового блока не происходит.

## Ограничения выбранного подхода

- Тест один (smoke) и проверяет только ключевой happy-path + базовый guardrail.
- Не покрывает кросс-браузерные различия (используется только Chromium).
- Не покрывает визуальные регрессии (snapshot/visual diff отсутствуют).
- Данные сценария зависят от локальной фикстуры `data.txt` и текущих API-контрактов.

## Измененные файлы

- `tests/test_frontend_smoke.py`
- `app/frontend/README.md`
- `requirements-dev.txt`
- `docs/workflow/reports/task_013_report.md`

## Команды и результаты

1. `python3 -m unittest tests.test_frontend_smoke -v`
   - результат: `Ran 1 test ... OK`
2. `python3 -m unittest discover -s tests -p 'test_*.py' -v`
   - результат: `Ran 27 tests ... OK`
3. `python3 -m compileall app/backend tests`
   - результат: успешно, backend и тесты компилируются без ошибок.
4. Подготовка окружения smoke-теста:
   - `python3 -m pip install playwright`
   - `python3 -m playwright install chromium`
   - результат: успешно, Playwright и Chromium установлены.
