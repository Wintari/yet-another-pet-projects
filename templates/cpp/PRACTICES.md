# Общие практики C++

Живой документ. Сюда складываем договорённости по C++ пет-проектам по мере того, как они появляются в работе. Правила одного проекта остаются в его README/спеках; здесь — общее для всех.

## Базовый профиль C++ проекта

- **Стандарт:** C++20 (зафиксировано в `.clang-format`: `Standard: c++20`). Менять — только осознанным решением и фиксировать здесь.
- **Форматирование:** [`.clang-format`](.clang-format) — копия дефолта из [cpp-project-dev-stack-preview](https://github.com/Wintari/cpp-project-dev-stack-preview/blob/main/.clang-format) (commit `4124fa2`): 4 пробела, Allman, 120 колонок, указатель влево, C++20.
  - Запуск: `python runClangFormat.py --fix`; в CI — `python runClangFormat.py` (dry-run с `--Werror`).
  - Нужен clang-format ≥22; проверено на 23.1.8 из MSYS2 clang64 (LLVM 16 не извлекает часть ключей).
- **clang-tidy:** [`.clang-tidy`](.clang-tidy) — clang-analyzer-*, bugprone-*, cert-*, cppcoreguidelines-*, modernize-*, performance-*, portability-*, readability-* с исключениями шумных проверок и правилами именования из yet-another-cpp-utils.
  - `cmake -B build -DCMAKE_EXPORT_COMPILE_COMMANDS=ON` → `python runClangTidy.py --build-dir build`.
  - Раннер передаёт `--warnings-as-errors=*` и пропускает compile-fail/install-consumer пробы.
- **cppcheck:** [профиль](cppcheckProfile.json) + [подавления](cppcheckSuppressions.txt) + [раннер](runCppcheck.py).
  - `python runCppcheck.py --build-dir build` (из корня проекта); требует `cppcheck` в PATH (2.23.0).
  - Флаги: `--std=c++20`, `--enable=warning,style,performance,portability`, `--inline-suppr`, `--error-exitcode=1`; probe translation units фильтруются.
- **Редактор и git:** [`.editorconfig`](.editorconfig), [`.gitattributes`](.gitattributes), [`.gitignore`](.gitignore) копируются из шаблона вместе с тулингом.
- **Compile database:** обязательна для clang-tidy/clangd/cppcheck; генерируй CMake с `CMAKE_EXPORT_COMPILE_COMMANDS=ON`.

Шаблон целиком: [README.md](README.md). Скопируй файлы в корень нового C++ проекта и добавь команды проверок в его `## Checks`.

## Копилка практик

Раздел пополняется по ходу работы. Здесь зафиксирован стартовый тулинг и первое общее правило MR; правила дизайна (владение, ошибки, границы API, аллокации, ABI и т. п.) добавляем, когда они реально сработали в проекте.

### MR: только squash merge
- Статус: принято
- Почему: один MR даёт один линейный коммит в `main`; merge-коммиты и rebase не используются.
- Как проверять: в GitHub у MR выбирать **Squash and merge**; merge commit и rebase запрещены.

### Шаблон записи

```text
### <Короткое правило>
- Статус: предложено | принято
- Почему: <какая проблема/опыт>
- Как проверять: <команда, ревью, тест или ссылка на пример>
```

## Связанные документы

- [README.md](README.md) — как применять шаблон.
- [ADR.md](ADR.md) — решение о дефолтах C++.
- [cpp-project-dev-stack-preview](https://github.com/Wintari/cpp-project-dev-stack-preview) — прежний обзор стека и тул-гайды (референс).
