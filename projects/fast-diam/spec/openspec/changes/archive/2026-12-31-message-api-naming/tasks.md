# Tasks

- [x] Ввести `ProxiablePolicy` вместо bool-параметра `Message`.
- [x] Переименовать `kindValue` → `messageType` и убрать `*Value`-суффиксы в `message.hpp`.
- [x] Убрать raw `Arena*` из конструктора `Message` и сохранить borrowed-arena семантику.
- [x] Обновить генератор, generated headers, тесты и README.
- [x] Обновить main specs и прогнать ctest/generator/OpenSpec checks.
