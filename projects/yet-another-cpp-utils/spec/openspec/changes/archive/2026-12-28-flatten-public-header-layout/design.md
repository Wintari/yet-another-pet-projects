# Design: flatten-public-header-layout

## Header roots

Для каждой библиотеки `libs/<name>/yautils/...` становится окончательным публичным путём: `cpp_utils_library` добавляет `$<BUILD_INTERFACE:${CMAKE_CURRENT_SOURCE_DIR}>` (каталог библиотеки) и `$<INSTALL_INTERFACE:${CMAKE_INSTALL_INCLUDEDIR}>`. Проверка `if(EXISTS <lib>/yautils)` сохраняется.

Установка: `install(DIRECTORY "<libdir>/yautils/" DESTINATION "${CMAKE_INSTALL_INCLUDEDIR}/yautils")`. Trailing slash копирует содержимое, destination обязан включать `yautils`, иначе получится `include/allocators/...` вместо `include/yautils/allocators/...`.

## Reflect generated header

`reflectGeneratedIncludeDir` становится `build/.../generated` (без `include`); generated file уже лежит по `yautils/details/reflectFields.hpp`. Install по-прежнему кладёт его в `include/yautils/details`; build include root и generated root остаются отдельными.

## Проверки и совместимость

- cmake configure/build, полный ctest (51/51), включая install-consumer.
- после install все шесть `yautils/<lib>` находятся под `include/yautils`.
- удалены `include`-подкаталоги библиотек; docs и cppcheck suppression обновлены.
- CMake package export не меняется.
