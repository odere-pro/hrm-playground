# AGENTS.md: detect

**Job:** decide if a group is a burst that needs an alert.

- **Requirements:** T-M6, T-M11. Slow trend is Should T-S1.
- **Test:** count in a 2 h window against the baseline (Poisson tail) and at least 3 distinct customers. The values are in S4.
- **Baseline:** divide by the hours that the stream covers before the release. With 0 hours, use the floor.
- **Never tested:** a group with the symptom `question` or `other` (S22). Count it.
- **Degraded:** make a keyword key for each ticket. If one ticket has no signature, test the keyword groups of all tickets too (S17). Label the alert.
- **Rule:** plain Python. Thresholds are named constants. Use a clock argument, never the wall clock.
- **Check:** the planted incident alerts by ticket 5.

Public names: none yet.

Planned: is_burst, keyword_groups.

Planned modules: `detect/burst.py` (T-M6), `detect/keywords.py` (T-M11), `detect/test_burst.py` and `detect/test_keywords.py`. The slow trend (Should T-S1) goes in `detect/trend.py` later.
