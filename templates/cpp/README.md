# C++ template pack

Шаблон для C++ пет-проекта. Скопируй файлы из этого каталога в корень проекта (рядом с `CMakeLists.txt`).

| Файл | Назначение |
|---|---|
| `.clang-format` | Дефолтный стиль форматирования. Источник: [Wintari/cpp-project-dev-stack-preview](https://github.com/Wintari/cpp-project-dev-stack-preview/blob/main/.clang-format), commit `4124fa2`. C++20, 4 пробела, Allman, 120 колонок. |
| `.clang-tidy` | Базовый профиль clang-tidy: clang-analyzer, bugprone, cert, cppcoreguidelines, modernize, performance, portability, readability с отключёнными шумными проверками. |
| `cppcheck-profile.json` | Параметры профиля cppcheck (`std`, `enable`, `template`, `checkLevel`, ...). |
| `cppcheck-suppressions.txt` | Подавления cppcheck. Пустой шаблон с примерами; добавляй только осознанные исключения. |
| `run_cppcheck.py` | Запускает cppcheck с этим профилем по `compile_commands.json`; не требует сторонних Python-пакетов. |

## Как использовать

```powershell
cmake -B build -DCMAKE_EXPORT_COMPILE_COMMANDS=ON
clang-format --style=file -i path/to/file.cpp
clang-tidy -p build path/to/file.cpp
python run_cppcheck.py --build-dir build
```

`run_cppcheck.py` запускает cppcheck с `--project=build/compile_commands.json`, `--std=c++20`, `--enable=warning,style,performance,portability`, `--inline-suppr`, `--error-exitcode=1`. Настройки профиля — в `cppcheck-profile.json`; при необходимости поправь его под проект.

## Git и MR

Все изменения в `main` — через отдельную ветку и pull request (MR) с ревью пользователя. MR вливаются только через **Squash and merge**; merge-коммиты и rebase запрещены.

## Проверено на

- clang-format / clang-tidy / clangd 23.1.8 из MSYS2 clang64 (`D:\msys64\clang64\bin`);
- cppcheck 2.23.0 (winget: `Cppcheck.Cppcheck`);
- CMake 4.5.2 и Ninja 1.13.2 (clang64), Python 3.11.

Внимание: LLVM 16 не читает часть ключей `.clang-format` (`AfterPlacementOperator` и др.) — нужен clang-format ≥22; проверено на 23.1.8. Сборка идёт из окружения MSYS2 clang64 (`D:\msys64\clang64.exe`): там в PATH clang++, clangd, clang-format, clang-tidy, CMake и Ninja. DSH LSP использует `D:\msys64\clang64\bin\clangd.exe` — тот же тулчейн.

Для CI: `clang-format --style=file --dry-run -Werror ...`, `clang-tidy` можно запускать с `--warnings-as-errors='*'`, а `run_cppcheck.py` уже возвращает ненулевой код при находках (`--error-exitcode=1`).

Общие практики — [PRACTICES.md](PRACTICES.md); решение о дефолтах — [ADR.md](ADR.md); индекс шаблонов — [../README.md](../README.md).
