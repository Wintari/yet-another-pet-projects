## Why

У каждой из шести header-only библиотек cpp_utils был собственный промежуточный `include/`-корень (`libs/<name>/include/yautils/...`). Поскольку все заголовки публичны, нужен единый окончательный путь в репозитории, а `include/` должен появляться только при install.

## What Changes

- Переместить `libs/<name>/include/yautils` → `libs/<name>/yautils` во всех шести библиотеках.
- `cpp_utils_library` SHALL указывать build include root на каталог библиотеки и install interface на `${CMAKE_INSTALL_INCLUDEDIR}`.
- `cpp_utils_install` SHALL устанавливать `yautils/` в `include/yautils/`, сохраняя общий публичный путь `<yautils/...>`.
- Убрать `include` из внутреннего build-пути reflect: generated header кладётся в `build/.../generated/yautils/details/reflectFields.hpp`.
- Обновить README, cppcheck suppression path и install-consumer проверку.

## Capabilities

### Modified Capabilities

- `cmake-targets`

## Impact

Меняются физические пути заголовков, CMake BUILD_INTERFACE и тестовые include-директории. Публичные `#include <yautils/...>`, цели и установленный layout (`include/yautils/...`) не меняются.
