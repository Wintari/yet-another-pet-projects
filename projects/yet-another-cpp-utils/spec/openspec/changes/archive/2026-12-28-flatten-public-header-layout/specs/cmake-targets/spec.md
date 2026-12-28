## ADDED Requirements

### Requirement: Library-local public header paths

Заголовки каждой библиотеки SHALL находиться непосредственно в `libs/<name>/yautils/...` без промежуточного `include/`. Её CMake-цель SHALL иметь `$<BUILD_INTERFACE:${CMAKE_CURRENT_SOURCE_DIR}>` (каталог библиотеки) и `$<INSTALL_INTERFACE:${CMAKE_INSTALL_INCLUDEDIR}>`. Публичный include-путь `<yautils/...>` SHALL сохраняться.

#### Scenario: Build-tree include root is the library directory
- **WHEN** потребитель подключает `yautils::expected` через `add_subdirectory`
- **THEN** `#include <yautils/expected.hpp>` разрешается из `libs/expected/yautils/expected.hpp`

#### Scenario: Header has no extra include directory
- **WHEN** проверяется дерево библиотеки после переноса
- **THEN** `libs/<name>/include` отсутствует, а заголовки лежат в `libs/<name>/yautils`

### Requirement: Installed yautils headers

`cpp_utils_install` SHALL устанавливать `yautils/` каждой библиотеки в `${CMAKE_INSTALL_INCLUDEDIR}/yautils`. Generated reflect header SHALL устанавливаться в `include/yautils/details` и быть доступен тому же include-потребителю.

#### Scenario: Installed include layout
- **WHEN** cpp_utils установлен через CMake install
- **THEN** файлы находятся в `<prefix>/include/yautils/allocators/...`, `.../include/yautils/expected.hpp` и т.д., а не в `include/allocators/...`

#### Scenario: Install-consumer builds
- **WHEN** запускается тест `cpp_utils_install_consumer`
- **THEN** `find_package(cpp_utils CONFIG REQUIRED)` и все `#include <yautils/...>` компилируются из установленного prefix
