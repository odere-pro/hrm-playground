# Mutation test: referral-check

- Date: 2026-12-08
- Score: 89.0 percent (243 of 273 mutants killed)
- Threshold: 80 percent (the script exits 1 below it)
- Target: 90 percent (not met)
- Scope: `merge/`, `validate/`, `rules/`
- Command: `make mutate APP=referral-check` (opt-in, not in `make check`)

## Survivors (30)

- `refcheck.rules.assemble.x__is_satisfied__mutmut_1`: `if finding.status == "stated_absent":` became `if finding.status != "stated_absent":`.
- `refcheck.rules.assemble.x__is_satisfied__mutmut_2`: `if finding.status == "stated_absent":` became `if finding.status == "XXstated_absentXX":`.
- `refcheck.rules.assemble.x__is_satisfied__mutmut_3`: `if finding.status == "stated_absent":` became `if finding.status == "STATED_ABSENT":`.
- `refcheck.rules.assemble.x_assemble__mutmut_10`: `known.get(e.element) or Finding(element=e.element, status="missing", source="rule") for e in checklist.elements` became `known.get(e.element) or Finding(status="missing", source="rule") for e in checklist.elements`.
- `refcheck.rules.assemble.x_assemble__mutmut_11`: `known.get(e.element) or Finding(element=e.element, status="missing", source="rule") for e in checklist.elements` became `known.get(e.element) or Finding(element=e.element, source="rule") for e in checklist.elements`.
- `refcheck.rules.assemble.x_assemble__mutmut_12`: `known.get(e.element) or Finding(element=e.element, status="missing", source="rule") for e in checklist.elements` became `known.get(e.element) or Finding(element=e.element, status="missing", ) for e in checklist.elements`.
- `refcheck.rules.assemble.x_assemble__mutmut_13`: `known.get(e.element) or Finding(element=e.element, status="missing", source="rule") for e in checklist.elements` became `known.get(e.element) or Finding(element=e.element, status="XXmissingXX", source="rule") for e in checklist.elements`.
- `refcheck.rules.assemble.x_assemble__mutmut_14`: `known.get(e.element) or Finding(element=e.element, status="missing", source="rule") for e in checklist.elements` became `known.get(e.element) or Finding(element=e.element, status="MISSING", source="rule") for e in checklist.elements`.
- `refcheck.rules.assemble.x_assemble__mutmut_15`: `known.get(e.element) or Finding(element=e.element, status="missing", source="rule") for e in checklist.elements` became `known.get(e.element) or Finding(element=e.element, status="missing", source="XXruleXX") for e in checklist.elements`.
- `refcheck.rules.assemble.x_assemble__mutmut_16`: `known.get(e.element) or Finding(element=e.element, status="missing", source="rule") for e in checklist.elements` became `known.get(e.element) or Finding(element=e.element, status="missing", source="RULE") for e in checklist.elements`.
- `refcheck.rules.assemble.x_assemble__mutmut_1`: `degraded: bool = False,` became `degraded: bool = True,`.
- `refcheck.rules.assemble.x_assemble__mutmut_20`: `complete = all(_is_satisfied(f, e) for f, e in zip(ordered, checklist.elements, strict=True))` became `complete = all(_is_satisfied(f, None) for f, e in zip(ordered, checklist.elements, strict=True))`.
- `refcheck.rules.assemble.x_assemble__mutmut_25`: `complete = all(_is_satisfied(f, e) for f, e in zip(ordered, checklist.elements, strict=True))` became `complete = all(_is_satisfied(f, e) for f, e in zip(ordered, checklist.elements, strict=None))`.
- `refcheck.rules.assemble.x_assemble__mutmut_28`: `complete = all(_is_satisfied(f, e) for f, e in zip(ordered, checklist.elements, strict=True))` became `complete = all(_is_satisfied(f, e) for f, e in zip(ordered, checklist.elements, ))`.
- `refcheck.rules.assemble.x_assemble__mutmut_29`: `complete = all(_is_satisfied(f, e) for f, e in zip(ordered, checklist.elements, strict=True))` became `complete = all(_is_satisfied(f, e) for f, e in zip(ordered, checklist.elements, strict=False))`.
- `refcheck.rules.assemble.x_assemble__mutmut_44`: `versions=Versions(rules=checklist.version, prompt=prompt, model=model),` became `versions=Versions(rules=checklist.version, prompt=prompt, model=None),`.
- `refcheck.rules.assemble.x_assemble__mutmut_7`: `known.get(e.element) or Finding(element=e.element, status="missing", source="rule") for e in checklist.elements` became `known.get(e.element) or Finding(element=None, status="missing", source="rule") for e in checklist.elements`.
- `refcheck.rules.assemble.x_assemble__mutmut_8`: `known.get(e.element) or Finding(element=e.element, status="missing", source="rule") for e in checklist.elements` became `known.get(e.element) or Finding(element=e.element, status=None, source="rule") for e in checklist.elements`.
- `refcheck.rules.assemble.x_assemble__mutmut_9`: `known.get(e.element) or Finding(element=e.element, status="missing", source="rule") for e in checklist.elements` became `known.get(e.element) or Finding(element=e.element, status="missing", source=None) for e in checklist.elements`.
- `refcheck.rules.checklist.x_load_checklist__mutmut_3`: `data = yaml.safe_load(path.read_text(encoding="utf-8"))` became `data = yaml.safe_load(path.read_text(encoding=None))`.
- `refcheck.rules.checklist.x_load_checklist__mutmut_5`: `data = yaml.safe_load(path.read_text(encoding="utf-8"))` became `data = yaml.safe_load(path.read_text(encoding="UTF-8"))`.
- `refcheck.rules.checklist.x_load_checklist__mutmut_7`: `raise ChecklistError(f"{path.name}: {type(exc).__name__}") from None` became `raise ChecklistError(None) from None`.
- `refcheck.rules.checklist.x_load_checklist__mutmut_8`: `raise ChecklistError(f"{path.name}: {type(exc).__name__}") from None` became `raise ChecklistError(f"{path.name}: {type(None).__name__}") from None`.
- `refcheck.rules.checklist.x_load_checklist__mutmut_9`: `raise ChecklistError(f"{path.name}: {exc.error_count()} schema errors") from None` became `raise ChecklistError(None) from None`.
- `refcheck.rules.record.x__lab__mutmut_41`: `return Finding(element=element.element, status="present", source="ehr", ehr_hint=f"{len(ages)} lab results")` became `return Finding(element=element.element, status="present", source="ehr", ehr_hint=None)`.
- `refcheck.rules.record.x__lab__mutmut_45`: `return Finding(element=element.element, status="present", source="ehr", ehr_hint=f"{len(ages)} lab results")` became `return Finding(element=element.element, status="present", source="ehr", )`.
- `refcheck.validate.question.x__is_complaint_only__mutmut_9`: `answer.element == QUESTION_ELEMENT and answer.status == "present" and QUESTION_MARK not in (answer.quote or "")` became `answer.element == QUESTION_ELEMENT and answer.status == "present" and QUESTION_MARK not in (answer.quote or "XXXX")`.
- `refcheck.validate.quotes.x__quote_ok__mutmut_2`: `return True` became `return False`.
- `refcheck.validate.quotes.x__quote_ok__mutmut_6`: `quote = _normal(answer.quote or "")` became `quote = _normal(answer.quote or "XXXX")`.
- `refcheck.validate.quotes.x_check_quotes__mutmut_14`: `a if _quote_ok(a, evidence_text) else ElementStatus(element=a.element, status="unclear", quote=None)` became `a if _quote_ok(a, evidence_text) else ElementStatus(element=a.element, status="unclear", )`.
