# refine-codec-hot-path

Review decoder/encoder hot path; remove compile-time-redundant checks from runtime loops, add inline and branch hints, preserve validation/error order.
