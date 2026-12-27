# Tasks

- [x] Разбить `generate.py` на детерминированный набор файлов `avps/ietf/base.hpp`, `avps/3gpp/ts29272.hpp`, `messages/3gpp/ts29272/ulr.hpp`, `messages/3gpp/ts29272/ula.hpp`; убрать `S6aRegistry` и лишние includes; `--out` сделать include-корнем, `--check` проверять все файлы.
- [x] Перегенерировать заголовки, удалить старый `fastdiam/generated/s6a.hpp`, обновить include и локальный registry в `generated/tests/s6aTests.cpp`.
- [x] Обновить generator README и дизайн-документацию; пройти ctest, ASan, clang-format, clang-tidy, cppcheck и generator --check.
- [x] Пройти openspec verify и архивировать change.
