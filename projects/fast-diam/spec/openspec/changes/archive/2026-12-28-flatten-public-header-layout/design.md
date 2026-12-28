# Design: flatten-public-header-layout

## Repository layout

`fastdiam/` в корне code-репозитория — единственный public и build include root. Внутри остаются логические namespace-подпапки core/avps/messages. Старые каталоги `core/include`, `avps/`, `messages/` после переноса не остаются.

## CMake

Подключается `GNUInstallDirs`. Общий список include-директорий:

- `$<BUILD_INTERFACE:${CMAKE_CURRENT_SOURCE_DIR}>`
- `$<INSTALL_INTERFACE:${CMAKE_INSTALL_INCLUDEDIR}>`

Он используется для fastdiamCore и fastdiamGenerated. Install: `install(DIRECTORY fastdiam DESTINATION ${CMAKE_INSTALL_INCLUDEDIR})`; установленный путь — `include/fastdiam/...`. CMake package export пока не добавляется.

## Generator

`_output_path(relative, out) = out / relative`; по умолчанию `--out = projects/fast-diam/fast-diam`. Раздельного `avps_out` нет. При `--check` лишние заголовки ищутся только в `fastdiam/avps` и `fastdiam/messages`, чтобы не считать core-заголовки и build-дерево generated-выходом.

## Проверки

- generator --check на одном корне;
- reconfigure/build, ctest;
- `cmake --install --prefix <temp>`: наличие `include/fastdiam/{core,avps,messages}`;
- активные docs/spec не содержат старых include-корней.
