# Spec Delta: grammar-generator

## ADDED Requirements

### Requirement: Generated AVP headers include cross-file Grouped dependencies

Сгенерированный AVP-заголовок SHALL включать заголовки других сгенерированных файлов, которые определяют AVP, используемые в его `Grouped`-полях (включая транзитивно вложенные `Grouped`). Собственный заголовок SHALL NOT включаться. Include-директивы SHALL быть детерминированно отсортированы. Для текущего среза, где все `Grouped` находятся в одном файле, вывод не меняется.

#### Scenario: Grouped AVP references an AVP from another generated header
- **WHEN** `Grouped` AVP из `ts29272.hpp` содержит поле AVP из `ietf/base.hpp`
- **THEN** сгенерированный `ts29272.hpp` содержит `#include <fastdiam/avps/ietf/base.hpp>` и не содержит собственный include.

#### Scenario: Nested cross-file dependency is included
- **WHEN** Grouped-поле ссылается на Grouped из другого файла, который ссылается на AVP из третьего файла
- **THEN** заголовок-потребитель включает оба transitive-заголовка без циклов.

#### Scenario: Same-file dependency is not self-included
- **WHEN** все AVP Grouped-поля определены в том же файле
- **THEN** собственный заголовок не включается, а состав текущих четырёх выходных файлов и их include-блоки не меняются.