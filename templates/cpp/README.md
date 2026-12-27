# C++ template pack

Шаблон для C++ пет-проекта. Скопируй файлы из этого каталога в корень проекта (рядом с `CMakeLists.txt`). Набор и содержимое файлов синхронизированы с эталонным тулингом `yet-another-cpp-utils`.

| Файл | Назначение |
|---|---|
| `.clang-format` | Дефолтный стиль форматирования. Источник: [Wintari/cpp-project-dev-stack-preview](https://github.com/Wintari/cpp-project-dev-stack-preview/blob/main/.clang-format), commit `4124fa2`. C++20, 4 пробела, Allman, 120 колонок. |
| `.clang-tidy` | Базовый профиль clang-tidy: clang-analyzer, bugprone, cert, cppcoreguidelines, modernize, performance, portability, readability. Правила имён — camelCase для функций и переменных, CamelCase для типов. |
| `.editorconfig` | Общие настройки UTF-8, LF, финального перевода строки и отступов. |
| `.gitattributes` | Принудительно LF для текстовых файлов. |
| `.gitignore` | Игнорирует сборочные каталоги, `compile_commands.json`, IDE-файлы и Python-кэш. |
| `cppcheckProfile.json` | Параметры профиля cppcheck (`std`, `enable`, `template`, `checkLevel`, ...). |
| `cppcheckSuppressions.txt` | Подавления cppcheck; пустой шаблон с примерами. Добавляй только осознанные исключения. |
| `runClangFormat.py` | Проверяет форматирование всех отслеживаемых git C++-файлов; `--fix` форматирует на месте. |
| `runClangTidy.py` | Запускает clang-tidy с `--warnings-as-errors=*` по `compile_commands.json`, пропуская compile-fail и install-consumer пробы. |
| `runCppcheck.py` | Запускает cppcheck с этим профилем по `compile_commands.json`, также пропуская probe translation units; не требует сторонних Python-пакетов. |

## Как использовать

```powershell
cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Debug -DCMAKE_EXPORT_COMPILE_COMMANDS=ON
cmake --build build
ctest --test-dir build --output-on-failure
python runClangFormat.py
python runClangTidy.py --build-dir build
python runCppcheck.py --build-dir build
```

`runClangFormat.py --fix` форматирует файлы на месте. `runCppcheck.py` берёт `cppcheckProfile.json` рядом с собой; профиль ссылается на `cppcheckSuppressions.txt`. `runCppcheck.py` запускает cppcheck с `--std=c++20`, `--enable=warning,style,performance,portability`, `--inline-suppr`, `--error-exitcode=1`.

## Git и MR

Все изменения в `main` — через отдельную ветку и pull request (MR) с ревью пользователя. MR вливаются только через **Squash and merge**; merge-коммиты и rebase запрещены.

## Проверено на

- clang-format / clang-tidy / clangd 23.1.8 из MSYS2 clang64 (`D:\msys64\clang64\bin`);
- cppcheck 2.23.0 (winget: `Cppcheck.Cppcheck`);
- CMake 4.5.2 и Ninja 1.13.2 (clang64), Python 3.11.

Внимание: LLVM 16 не читает часть ключей `.clang-format` (`AfterPlacementOperator` и др.) — нужен clang-format ≥22; проверено на 23.1.8. Сборка идёт из окружения MSYS2 clang64 (`D:\msys64\clang64.exe`): там в PATH clang++, clangd, clang-format, clang-tidy, CMake и Ninja. DSH LSP использует `D:\msys64\clang64\bin\clangd.exe` — тот же тулчейн.

Для CI: `clang-format --style=file --dry-run -Werror ...`, `clang-tidy` можно запускать с `--warnings-as-errors='*'`, а `runCppcheck.py` уже возвращает ненулевой код при находках (`--error-exitcode=1`).

Общие практики — [PRACTICES.md](PRACTICES.md); решение о дефолтах — [ADR.md](ADR.md); индекс шаблонов — [../README.md](../README.md).
