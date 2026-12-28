# Proposal: relax first-error order

Привести требование `diameter-wire` о first-error к RFC 6733 §7: при нескольких ошибках decode SHALL возвращать только одну — первую, обнаруженную реализацией; порядок обнаружения MAY зависеть от реализации. Убрать строгий wire-order SHALL, которого RFC не требует.

## Why

RFC 6733 §7 (Error Handling, абзац перед 7.1) говорит: «In case there are multiple errors, the Diameter node MUST report only the first error it encountered (detected possibly in some implementation-dependent order)». Наше требование `Structural validation preserves first-error order` было строже RFC: оно предписывало wire-порядок внутри каждого AVP. Текущий hybrid-декодер декодирует scalar AVP сразу, а grouped — отложенно, и поэтому может вернуть ошибку более позднего scalar раньше ошибки ранее идущего grouped. Это допустимо RFC, но противоречит нашему лишнему требованию.

## What Changes

- Удалить requirement `Structural validation preserves first-error order` с обязательным wire-порядком.
- Добавить requirement `Decode reports the first error detected by its implementation`: возвращается одна ошибка, обнаруженная реализацией первой; порядок обнаружения MAY зависеть от реализации.
- Код не меняется: текущее поведение hybrid соответствует новому требованию.
- Тест `FirstErrorOrderPreserved` остаётся проверкой выбранного нами детерминированного порядка проверок внутри scalar AVP, но не является требованием RFC.
