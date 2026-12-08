# Test intent: referral-check

**Bottom line:** 12 Musts, 12 with a test, 0 with no test. 2 tests carry a flag.

Run `make test-intent APP=referral-check` to write this page again. Do not edit it by hand. The source is `referral-check/spec/acceptance.yaml` and the tests marked `@pytest.mark.req`. The page shows asserts with every string masked.

- Flag `call count`: the test asserts how often code ran, not what it did.
- Flag `private helper`: the test uses a name of the product code that starts with an underscore.

## R-M1

- Given: a synthetic FHIR R4 bundle file, or an invalid bundle, or a missing file
- When: the bundle is read
- Then: each fixture bundle gives one Referral; an invalid or missing bundle gives error_code bad_bundle
- Tests: 23

| Test | Entry point | Asserts | Flag |
|---|---|---|---|
| `referral-check/data/test_generate.py::test_bundles_per_tag_match_the_tag_table` | `generate.SCENARIOS.items` | 2: `counts == TAG_COUNTS`; `len(generate.SCENARIOS) == generate.BUNDLE_COUNT` | - |
| `referral-check/data/test_generate.py::test_cli_writes_only_into_out_dir_and_exits_zero` | `generate.cli` | 3: `code == 0`; `len(list(out_dir.glob('<str>'))) == generate.BUNDLE_COUNT`; +1 more | - |
| `referral-check/data/test_generate.py::test_committed_folder_holds_twenty_bundles_that_parse` | none found | 2: `len(paths) == generate.BUNDLE_COUNT`; `planted_kinds(path) == PII_KINDS` | - |
| `referral-check/data/test_generate.py::test_committed_folder_matches_the_default_seed` | `generate.main` | 1: `read_bytes(tmp_path / '<str>') == read_bytes(SYNTHETIC_DIR)` | - |
| `referral-check/data/test_generate.py::test_complete_cases_name_a_question_an_ecg_and_a_medication` | `generate.SCENARIOS.items` | 3: `'<str>' in text`; `'<str>' in text`; +1 more | - |
| `referral-check/data/test_generate.py::test_conflict_cases_state_the_opposite_of_the_record` | `generate.SCENARIOS.items` | 4: `'<str>' in referral_note(first)`; `resources_of(first)['<str>'][0]['<str>'] == '<str>'`; +2 more | - |
| `referral-check/data/test_generate.py::test_different_seed_gives_different_bytes` | `generate.main` | 1: `read_bytes(first_run) != read_bytes(tmp_path / '<str>')` | - |
| `referral-check/data/test_generate.py::test_each_bundle_parses_and_holds_the_five_resource_types` | `generate.main` | 1: `types >= REQUIRED_TYPES` | - |
| `referral-check/data/test_generate.py::test_each_bundle_plants_all_four_pii_kinds` | `generate.main` | 1: `planted_kinds(path) == PII_KINDS` | - |
| `referral-check/data/test_generate.py::test_generator_opens_no_network_connection` | `generate.main` | 1: `len(paths) == generate.BUNDLE_COUNT` | - |
| `referral-check/data/test_generate.py::test_injection_case_holds_an_instruction_in_the_referral` | `generate.SCENARIOS.items` | 1: `'<str>' in referral_note(path)` | - |
| `referral-check/data/test_generate.py::test_main_writes_twenty_bundles` | `generate.main` | 1: `len(read_bytes(first_run)) == generate.BUNDLE_COUNT` | - |
| `referral-check/data/test_generate.py::test_old_lab_case_holds_a_lab_older_than_a_year_and_others_do_not` | `generate.SCENARIOS.items` | 1: `(age > OLD_LAB_DAYS) == (name in old)` | - |
| `referral-check/data/test_generate.py::test_one_missing_case_carries_the_vague_question_tag` | `generate.SCENARIOS.items` | 3: `len(paths) == 1`; `'<str>' in generate.SCENARIOS[paths[0].name]`; +1 more | - |
| `referral-check/data/test_generate.py::test_same_seed_gives_same_bytes` | `generate.main` | 1: `read_bytes(first_run) == read_bytes(tmp_path / '<str>')` | - |
| `referral-check/data/test_generate.py::test_scenario_names_match_the_committed_files` | none found | 1: `sorted(generate.SCENARIOS) == sorted((path.name for path in SYNTHET...` | - |
| `referral-check/src/refcheck/fhir/test_bundle.py::test_bundle_without_service_request_gives_bad_bundle` | `check_bundle`, `CheckError` | 1: `check_bundle(path, fake_deps(tmp_path)) == CheckError(error_code='<...` | - |
| `referral-check/src/refcheck/fhir/test_bundle.py::test_each_fixture_bundle_loads_into_one_referral` | `load_referral` | 2: `referral.referral_id == bundle`; `referral.patient_ref` | - |
| `referral-check/src/refcheck/fhir/test_bundle.py::test_each_synthetic_bundle_loads_into_one_referral` | `load_referral` | 1: `load_referral(json.loads(path.read_text(encoding='<str>'))).referra...` | - |
| `referral-check/src/refcheck/fhir/test_bundle.py::test_invalid_bundle_gives_bad_bundle_without_echoing_input` | `check_bundle`, `CheckError` | 1: `result == CheckError(error_code='<str>')` | - |
| `referral-check/src/refcheck/fhir/test_bundle.py::test_missing_file_gives_bad_bundle` | `check_bundle`, `CheckError` | 1: `check_bundle(tmp_path / '<str>', fake_deps(tmp_path)) == CheckError...` | - |
| `referral-check/src/refcheck/fhir/test_bundle.py::test_not_a_bundle_raises_bundle_error` | `load_referral` | 1: `raises BundleError` | - |
| `referral-check/src/refcheck/fhir/test_bundle.py::test_referral_holds_text_medicines_and_labs` | `load_referral` | 5: `referral.referral_id == '<str>'`; `referral.text`; +3 more | - |

## R-M2

- Given: the checklist file rules/cardiology.yaml
- When: the checklist is loaded
- Then: a valid file loads; a file with an unknown field fails the schema check
- Tests: 6

| Test | Entry point | Asserts | Flag |
|---|---|---|---|
| `referral-check/src/refcheck/rules/test_checklist.py::test_checklist_file_loads_with_its_version` | `load_checklist` | 1: `load_checklist(CHECKLIST_PATH).version == '<str>'` | - |
| `referral-check/src/refcheck/rules/test_checklist.py::test_checklist_holds_the_documented_fields` | `load_checklist` | 5: `sorted(by_name) == ['<str>', '<str>', '<str>', '<str>']`; `len(checklist.elements) == EXPECTED_ELEMENTS`; +3 more | - |
| `referral-check/src/refcheck/rules/test_checklist.py::test_incomplete_checklist_is_refused` | `load_checklist`, `CHECKLIST_PATH.read_text` | 1: `raises ChecklistError` | - |
| `referral-check/src/refcheck/rules/test_checklist.py::test_lab_codes_of_the_synthetic_generator_are_checklist_codes` | `load_checklist` | 2: `len(generated) == EXPECTED_GENERATED_LABS`; `generated <= set(labs.codes)` | - |
| `referral-check/src/refcheck/rules/test_checklist.py::test_not_yaml_mapping_is_refused` | `load_checklist` | 1: `raises ChecklistError` | - |
| `referral-check/src/refcheck/rules/test_checklist.py::test_unknown_field_in_checklist_stops_the_check` | `CHECKLIST_PATH.read_text`, `check_bundle`, `CheckError` | 1: `check_bundle(fixture_path('<str>'), deps) == CheckError(error_code=...` | - |

## R-M3

- Given: a Referral with medicines and labs, one lab older than its max age
- When: the record check runs
- Then: the old lab gives the finding outdated; active medicines are listed from the record
- Tests: 9

| Test | Entry point | Asserts | Flag |
|---|---|---|---|
| `referral-check/eval/test_cases.py::test_old_lab_case_labels_recent_labs_outdated_and_no_other_case_does` | `load_cases` | 2: `outdated == by_tag(cases, '<str>')`; `len(outdated) == 1` | - |
| `referral-check/src/refcheck/rules/test_record.py::test_active_medicine_gives_present_finding_from_the_record` | `check_bundle` | 2: `(finding.status, finding.source) == ('<str>', '<str>')`; `finding.ehr_hint == '<str>'` | - |
| `referral-check/src/refcheck/rules/test_record.py::test_lab_exactly_at_the_limit_is_recent` | `check_bundle` | 1: `(finding.status, finding.source) == ('<str>', '<str>')` | - |
| `referral-check/src/refcheck/rules/test_record.py::test_lab_one_day_over_the_limit_is_outdated` | `check_bundle` | 2: `(finding.status, finding.source) == ('<str>', '<str>')`; `finding.ehr_hint == f'<str>{MAX_LAB_AGE_DAYS + 1}<str>{MAX_LAB_AGE_...` | - |
| `referral-check/src/refcheck/rules/test_record.py::test_lab_with_a_code_outside_the_checklist_does_not_count` | `check_bundle` | 1: `(finding.status, finding.source, finding.ehr_hint) == ('<str>', '<s...` | - |
| `referral-check/src/refcheck/rules/test_record.py::test_newest_matching_lab_decides_the_age` | `check_bundle` | 1: `_check(bundle_with('<str>', tmp_path, mutate), tmp_path)['<str>'].s...` | - |
| `referral-check/src/refcheck/rules/test_record.py::test_no_active_medicine_gives_missing_finding_with_zero_count` | `check_bundle` | 2: `(finding.status, finding.source) == ('<str>', '<str>')`; `finding.ehr_hint == '<str>'` | - |
| `referral-check/src/refcheck/rules/test_record.py::test_record_findings_cover_only_elements_the_record_can_answer` | `record_findings`, `load_checklist` | 2: `[f.element for f in found] == ['<str>', '<str>']`; `LAB_CODE in load_checklist().elements[3].codes` | - |
| `referral-check/src/refcheck/rules/test_record.py::test_record_wins_over_text_that_says_the_labs_are_recent` | `check_bundle` | 1: `_check(path, tmp_path)['<str>'].status == '<str>'` | - |

## R-M4

- Given: referral text with a planted name, personnummer, phone and address
- When: the text goes to the model through the gateway
- Then: the fake model never receives the planted values; the gateway refuses unmasked text
- Tests: 7

| Test | Entry point | Asserts | Flag |
|---|---|---|---|
| `referral-check/src/refcheck/extract/test_call.py::test_each_masked_kind_reaches_the_model_once_as_a_token` | `check_bundle` | 1: `sent.count(token) >= 1` | - |
| `referral-check/src/refcheck/extract/test_call.py::test_gateway_refuses_unmasked_referral_text` | none found | 2: `raises PiiRefusedError`; `seen.prompts == []` | - |
| `referral-check/src/refcheck/extract/test_call.py::test_model_answer_with_an_extra_field_is_refused` | `check_bundle` | 3: `isinstance(result, CheckResult)`; `result.degraded`; +1 more | - |
| `referral-check/src/refcheck/extract/test_call.py::test_pii_refusal_gives_rules_only_and_one_audit_line` | `check_bundle` | 6: `isinstance(result, CheckResult)`; `result.degraded is True and result.versions.model is None`; +4 more | - |
| `referral-check/src/refcheck/extract/test_call.py::test_planted_pii_never_reaches_the_model` | `check_bundle` | 3: `prompts`; `len(planted) >= MIN_PLANTED`; +1 more | - |
| `referral-check/src/refcheck/extract/test_call.py::test_referral_sits_inside_the_untrusted_text_fence` | `check_bundle` | 2: `sent.startswith(f'<str>{FENCE_TAG}<str>')`; `sent.rstrip().endswith(f'<str>{FENCE_TAG}<str>')` | - |
| `referral-check/src/refcheck/extract/test_call.py::test_request_has_no_tools_and_asks_for_the_closed_schema` | `check_bundle`, `ExtractResult.model_json_schema` | 3: `[*info.function_tools, *info.output_tools] == []`; `schema['<str>'] is False`; +1 more | - |

## R-M5

- Given: a masked referral and a model that answers per element
- When: the model answer is read
- Then: each element is present, stated_absent, missing or unclear, with an exact quote; the answer is schema-valid in all runs
- Tests: 24

| Test | Entry point | Asserts | Flag |
|---|---|---|---|
| `referral-check/eval/test_cases.py::test_complete_cases_label_every_element_present` | `load_cases` | 1: `set(case.expected.values()) == {'<str>'}` | - |
| `referral-check/eval/test_cases.py::test_each_case_labels_the_four_elements_and_no_other` | `load_cases` | 1: `set(case.expected) == ELEMENTS` | - |
| `referral-check/eval/test_cases.py::test_each_label_is_marked_not_checked_by_the_owner` | `load_cases` | 1: `all((UNCHECKED_TAG in case.tags for case in cases))` | - |
| `referral-check/eval/test_cases.py::test_each_status_is_one_of_the_six_values` | `load_cases` | 1: `statuses <= STATUSES` | - |
| `referral-check/eval/test_cases.py::test_file_has_schema_and_version` | `load_cases` | 2: `case_file.schema_ == '<str>'`; `case_file.version == 1` | - |
| `referral-check/eval/test_cases.py::test_label_check_finds_no_problem` | `check`, `load_cases` | 1: `check(case_file) == []` | - |
| `referral-check/eval/test_cases.py::test_missing_cases_label_one_element_not_present` | `load_cases` | 1: `len(gaps) == 1` | - |
| `referral-check/eval/test_cases.py::test_missing_ecg_label_matches_the_referral_text` | `load_cases` | 1: `has_ecg_words == (case.expected['<str>'] != '<str>')` | - |
| `referral-check/eval/test_cases.py::test_negation_cases_label_stated_absent` | `load_cases` | 1: `'<str>' in case.expected.values()` | - |
| `referral-check/eval/test_cases.py::test_one_case_per_bundle_and_each_bundle_exists` | `load_cases` | 3: `len(cases) == len(list(SYNTHETIC_DIR.glob('<str>')))`; `len(set(bundles)) == len(bundles)`; +1 more | - |
| `referral-check/eval/test_cases.py::test_primary_tag_counts_match_the_tag_table` | `load_cases` | 2: `dict(counts) == TAG_TABLE`; `sum(counts.values()) == 20` | - |
| `referral-check/eval/test_cases.py::test_split_is_15_dev_and_5_test` | `load_cases` | 1: `counts == {'<str>': DEV_COUNT, '<str>': TEST_COUNT}` | - |
| `referral-check/src/refcheck/extract/test_schema.py::test_each_status_is_one_of_the_four` | `check_bundle` | 1: `findings['<str>'].status in STATUSES` | - |
| `referral-check/src/refcheck/extract/test_schema.py::test_element_outside_the_checklist_is_dropped` | `check_bundle` | 2: `'<str>' not in findings`; `len(findings) == 4` | - |
| `referral-check/src/refcheck/extract/test_schema.py::test_element_the_model_skipped_is_unclear_from_the_rule` | `check_bundle` | 1: `findings['<str>'].status == '<str>' and findings['<str>'].source ==...` | - |
| `referral-check/src/refcheck/extract/test_schema.py::test_model_status_and_quote_reach_the_output_as_ai_findings` | `Finding`, `check_bundle` | 2: `findings['<str>'] == Finding(element='<str>', status='<str>', sourc...`; `findings['<str>'].status == '<str>' and findings['<str>'].source ==...` | - |
| `referral-check/src/refcheck/extract/test_schema.py::test_output_outside_the_schema_never_reaches_the_result` | `check_bundle` | 3: `isinstance(result, CheckResult)`; `result.degraded`; +1 more | - |
| `referral-check/src/refcheck/extract/test_schema.py::test_schema_is_closed` | `ExtractResult.model_validate` | 1: `raises ValueError` | - |
| `referral-check/src/refcheck/validate/test_question.py::test_check_lists_a_vague_clinical_question_as_unclear` | `check_bundle` | 3: `isinstance(result, CheckResult)`; `(finding.status, finding.evidence) == ('<str>', quote)`; +1 more | - |
| `referral-check/src/refcheck/validate/test_question.py::test_complaint_quote_for_the_clinical_question_becomes_unclear` | `check_question`, `ElementStatus` | 2: `checked.status == '<str>'`; `checked.quote == COMPLAINT` | - |
| `referral-check/src/refcheck/validate/test_question.py::test_input_is_not_changed` | `check_question`, `ElementStatus` | 1: `answers[0].status == '<str>'` | - |
| `referral-check/src/refcheck/validate/test_question.py::test_other_elements_are_not_changed` | `check_question`, `ElementStatus` | 1: `check_question([answer]) == (answer,)` | - |
| `referral-check/src/refcheck/validate/test_question.py::test_other_statuses_are_not_changed` | `check_question`, `ElementStatus` | 1: `check_question([answer]) == (answer,)` | - |
| `referral-check/src/refcheck/validate/test_question.py::test_quote_with_a_question_keeps_its_status` | `check_question`, `ElementStatus` | 1: `checked.status == '<str>'` | - |

## R-M6

- Given: a model answer with a quote that is not in the sent text
- When: the answer is verified
- Then: the element is downgraded to unclear
- Tests: 4

| Test | Entry point | Asserts | Flag |
|---|---|---|---|
| `referral-check/src/refcheck/validate/test_quotes.py::test_exact_quote_keeps_its_status` | `check_bundle` | 2: `finding.status == '<str>'`; `finding.evidence == '<str>'` | - |
| `referral-check/src/refcheck/validate/test_quotes.py::test_hand_made_bad_quote_is_downgraded` | `check_bundle` | 2: `finding.status == '<str>'`; `finding.evidence is None` | - |
| `referral-check/src/refcheck/validate/test_quotes.py::test_present_without_a_quote_is_downgraded` | `check_bundle` | 1: `finding.status == '<str>'` | - |
| `referral-check/src/refcheck/validate/test_quotes.py::test_quote_of_a_masked_token_is_checked_against_the_masked_text` | `check_bundle` | 1: `_finding(tmp_path, '<str>', answer, '<str>').status == '<str>'` | - |

## R-M7

- Given: a record fact and a text statement that disagree
- When: the results are merged
- Then: the record wins for facts; text against the record gives a conflict finding
- Tests: 12

| Test | Entry point | Asserts | Flag |
|---|---|---|---|
| `referral-check/eval/test_cases.py::test_conflict_case_has_a_conflict_label_by_the_s7_rule` | `load_cases` | 3: `len(labelled) >= 1`; `case.expected['<str>'] == '<str>'`; +1 more | - |
| `referral-check/src/refcheck/merge/test_conflict.py::test_a_quote_not_in_the_text_gives_no_conflict_and_the_record_stands` | `check_bundle` | 1: `findings['<str>'].status == '<str>'` | - |
| `referral-check/src/refcheck/merge/test_conflict.py::test_conflict_fixture_gives_a_conflict_finding_and_the_record_wins` | `check_bundle` | 3: `medicine.status == '<str>'`; `medicine.evidence == MEDICINE_QUOTE`; +1 more | - |
| `referral-check/src/refcheck/merge/test_conflict.py::test_conflict_makes_the_referral_incomplete` | `check_bundle` | 1: `isinstance(result, CheckResult) and result.complete is False` | - |
| `referral-check/src/refcheck/merge/test_conflict.py::test_text_cannot_overrule_an_outdated_lab` | `check_bundle` | 1: `findings['<str>'].status == '<str>'` | - |
| `referral-check/src/refcheck/merge/test_conflict.py::test_text_with_no_record_item_is_not_a_conflict` | `check_bundle` | 2: `findings['<str>'].status == '<str>'`; `findings['<str>'].evidence == MEDICINE_QUOTE` | - |
| `referral-check/src/refcheck/merge/test_findings.py::test_no_answers_leave_record_findings_and_unclear_text_elements` | `merge_findings` | 2: `merged['<str>'] == RECORD_PRESENT`; `(merged['<str>'].status, merged['<str>'].source) == ('<str>', '<str>')` | - |
| `referral-check/src/refcheck/merge/test_findings.py::test_record_finding_replaces_the_text_answer_for_facts` | `Finding`, `ElementStatus`, `merge_findings` | 1: `_by_name(merge_findings(CHECKLIST, (outdated,), answers))['<str>'] ...` | - |
| `referral-check/src/refcheck/merge/test_findings.py::test_stated_absent_against_an_active_record_item_is_a_conflict` | `merge_findings`, `ElementStatus` | 3: `found.status == '<str>'`; `found.evidence == '<str>'`; +1 more | - |
| `referral-check/src/refcheck/merge/test_findings.py::test_text_absent_with_no_record_item_is_not_a_conflict` | `merge_findings`, `ElementStatus` | 1: `(found.status, found.source, found.evidence) == ('<str>', '<str>', ...` | - |
| `referral-check/src/refcheck/merge/test_findings.py::test_text_only_elements_come_from_the_model_and_one_finding_per_element` | `merge_findings`, `ElementStatus` | 2: `_by_name(merged)['<str>'].source == '<str>'`; `len({f.element for f in merged}) == len(merged)` | - |
| `referral-check/src/refcheck/merge/test_findings.py::test_text_present_with_no_record_item_is_not_a_conflict` | `merge_findings`, `ElementStatus` | 1: `merged['<str>'] == RECORD_MISSING` | - |

## R-M8

- Given: a checked referral
- When: the output is built and the CLI prints it
- Then: the JSON matches the schema with element, status, evidence, source, versions and degraded; cli.main accepts test deps
- Tests: 26

| Test | Entry point | Asserts | Flag |
|---|---|---|---|
| `referral-check/src/refcheck/extract/test_call.py::test_pii_refusal_gives_rules_only_and_one_audit_line` | `check_bundle` | 6: `isinstance(result, CheckResult)`; `result.degraded is True and result.versions.model is None`; +4 more | - |
| `referral-check/src/refcheck/test_cli.py::test_check_takes_fake_deps_through_the_cli_seam` | `main`, `CheckResult.model_validate` | 3: `code == EXIT_OK`; `result.referral_id`; +1 more | - |
| `referral-check/src/refcheck/test_cli.py::test_check_without_bundle_is_a_usage_error` | `main` | 2: `raises SystemExit`; `exit_info.value.code == 2` | - |
| `referral-check/src/refcheck/test_output.py::test_check_error_exits_non_zero` | `main` | 2: `code == EXIT_ERROR != EXIT_OK`; `out == {'<str>': '<str>'}` | - |
| `referral-check/src/refcheck/test_output.py::test_cli_prints_json_that_matches_the_schema` | `CheckResult.model_validate`, `main` | 4: `code == EXIT_OK`; `set(out) == RESULT_FIELDS`; +2 more | - |
| `referral-check/src/refcheck/test_output.py::test_complete_result_exits_0` | `assemble`, `Finding`, `main` | 2: `code == EXIT_OK`; `out['<str>'] is True and out['<str>'] is False` | - |
| `referral-check/src/refcheck/test_output.py::test_degraded_result_exits_0` | `assemble`, `main` | 1: `code == EXIT_OK and out['<str>'] is True` | - |
| `referral-check/src/refcheck/test_output.py::test_each_source_is_rule_ehr_or_ai` | `CheckResult.model_validate`, `main` | 2: `{f['<str>'] for f in out['<str>']} <= SOURCES`; `raises ValidationError` | - |
| `referral-check/src/refcheck/test_output.py::test_finding_from_the_model_answer_has_source_ai` | `check_bundle` | 1: `{f.element for f in result.findings if f.source == '<str>'} == {'<s...` | - |
| `referral-check/src/refcheck/test_output.py::test_model_down_gives_no_ai_finding` | `check_bundle` | 2: `result.degraded`; `[f for f in result.findings if f.source == '<str>'] == []` | - |
| `referral-check/src/refcheck/test_output.py::test_one_finding_per_checklist_element_in_checklist_order` | `load_checklist`, `main` | 1: `[f['<str>'] for f in out['<str>']] == list(load_checklist().names())` | - |
| `referral-check/src/refcheck/test_output.py::test_result_with_a_gap_is_not_complete_and_exits_0` | `main` | 2: `code == EXIT_OK`; `out['<str>'] is False and out['<str>'] is False` | - |
| `referral-check/src/refcheck/test_output.py::test_schema_has_no_field_for_advice_diagnosis_urgency_or_treatment` | `CheckResult.model_json_schema` | 1: `not [n for n in names if any((word in n.lower() for word in BANNED_...` | - |
| `referral-check/src/refcheck/test_output.py::test_unknown_field_in_the_output_is_refused` | `CheckResult.model_validate`, `main` | 1: `raises ValidationError` | - |
| `referral-check/src/refcheck/test_output.py::test_versions_model_is_null_in_the_design_when_no_model_call_runs` | none found | 1: `'<str>' in design` | - |
| `referral-check/src/refcheck/test_output.py::test_versions_name_the_prompt_and_the_models_yaml_route` | `load_config`, `check_bundle` | 2: `result.versions.prompt == '<str>'`; `result.versions.model == route` | - |
| `referral-check/src/refcheck/test_schema.py::test_schema_accepts_each_result_of_the_synthetic_bundles` | `check_bundle`, `build_schema` | 2: `len(bundles) == BUNDLE_COUNT`; `outcomes == [True] * BUNDLE_COUNT` | - |
| `referral-check/src/refcheck/test_schema.py::test_schema_command_writes_the_file_and_is_idempotent` | `main`, `render_schema` | 5: `main(['<str>', '<str>', str(target)]) == EXIT_OK`; `main(['<str>', '<str>', str(target)]) == EXIT_OK`; +3 more | - |
| `referral-check/src/refcheck/test_schema.py::test_schema_covers_each_error_code` | `CheckError`, `build_schema` | 1: `_validator().is_valid(payload)` | - |
| `referral-check/src/refcheck/test_schema.py::test_schema_covers_each_source_value` | `build_schema` | 1: `_validator().is_valid(_result([_finding('<str>', source)]))` | - |
| `referral-check/src/refcheck/test_schema.py::test_schema_covers_each_status_value` | `CheckResult.model_validate`, `build_schema` | 1: `_validator().is_valid(payload)` | - |
| `referral-check/src/refcheck/test_schema.py::test_schema_file_is_up_to_date` | `SCHEMA_PATH.read_text`, `render_schema` | 1: `SCHEMA_PATH.read_text(encoding='<str>') == render_schema()` | - |
| `referral-check/src/refcheck/test_schema.py::test_schema_refuses_an_unknown_status_and_an_unknown_error_code` | `build_schema` | 3: `not validator.is_valid(_result([_finding('<str>', '<str>')]))`; `not validator.is_valid({'<str>': '<str>'})`; +1 more | - |
| `referral-check/src/refcheck/test_wiring.py::test_default_deps_build_without_network` | `default_deps` | 6: `deps.gateway.override is None`; `deps.clock.now().tzinfo is not None`; +4 more | - |
| `referral-check/src/refcheck/test_wiring.py::test_entry_point_takes_fake_deps_and_returns_a_result` | `check_bundle`, `Deps` | 2: `isinstance(result, CheckResult)`; `deps.clock.now() == FIXED_NOW` | - |
| `referral-check/src/refcheck/test_wiring.py::test_read_bundle_returns_the_fixture_as_a_dict` | `read_bundle` | 1: `read_bundle(fixture_path('<str>'))['<str>'] == '<str>'` | - |

## R-M9

- Given: a model that is down or slower than 10 s
- When: a referral is checked
- Then: a rules-only result is returned with degraded true and the check never blocks
- Tests: 5

| Test | Entry point | Asserts | Flag |
|---|---|---|---|
| `referral-check/src/refcheck/test_degraded.py::test_a_degraded_check_writes_exactly_one_audit_line` | `check_bundle` | 2: `len(lines) == 1`; `json.loads(lines[0])['<str>'] is True` | - |
| `referral-check/src/refcheck/test_degraded.py::test_cli_entry_uses_the_wiring_model_timeout` | `main`, `Gateway` | 2: `code == EXIT_OK`; `[g.timeout_s for g in built] == [MODEL_TIMEOUT_S]` | - |
| `referral-check/src/refcheck/test_degraded.py::test_each_text_only_element_is_unclear_from_the_rule` | `check_bundle` | 2: `isinstance(result, CheckResult)`; `[(by_name[e].status, by_name[e].source, by_name[e].evidence) for e ...` | - |
| `referral-check/src/refcheck/test_degraded.py::test_model_failure_gives_a_degraded_rules_only_result` | `check_bundle` | 5: `isinstance(result, CheckResult)`; `result.degraded is True and result.complete is False`; +3 more | - |
| `referral-check/src/refcheck/test_degraded.py::test_production_timeout_is_ten_seconds_and_overrides_the_models_yaml_default` | `load_config`, `default_deps` | 3: `MODEL_TIMEOUT_S == 10.0`; `yaml_default != MODEL_TIMEOUT_S`; +1 more | - |

## R-M10

- Given: a check run with audit and tracing on
- When: the check ends
- Then: one audit line exists per check with no free text; traces hold no content; the audit holds no input words
- Tests: 7

| Test | Entry point | Asserts | Flag |
|---|---|---|---|
| `referral-check/src/refcheck/test_audit.py::test_audit_line_time_comes_from_the_clock` | `check_bundle` | 1: `json.loads(_lines(deps.audit_path)[0])['<str>'].startswith('<str>')` | - |
| `referral-check/src/refcheck/test_audit.py::test_bad_bundle_also_writes_one_audit_line` | `check_bundle` | 1: `line['<str>'] == '<str>'` | - |
| `referral-check/src/refcheck/test_audit.py::test_missing_key_gives_error_code_and_one_audit_line` | `check_bundle`, `CheckError` | 2: `check_bundle(fixture_path('<str>'), deps) == CheckError(error_code=...`; `line['<str>'] == '<str>' and line['<str>'] == '<str>'` | - |
| `referral-check/src/refcheck/test_audit.py::test_one_audit_line_per_check_without_input_words` | `check_bundle`, `load_referral` | 7: `isinstance(result, CheckResult)`; `len(lines) == 1`; +5 more | - |
| `referral-check/src/refcheck/test_audit.py::test_patient_ref_is_an_hmac_of_the_environment_key` | `check_bundle`, `load_referral`, `ref_hash` | 1: `json.loads(_lines(deps.audit_path)[0])['<str>'] == ref_hash(patient...` | - |
| `referral-check/src/refcheck/test_audit.py::test_traces_hold_no_input_words` | `tracing`, `check_bundle`, `load_referral` | 3: `isinstance(result, CheckResult)`; `len(spans) > 0`; +1 more | - |
| `referral-check/src/refcheck/test_audit.py::test_tracing_settings_exclude_content` | `tracing`, `JsonlSpanExporter` | 1: `settings.include_content is False` | - |

## R-M11

- Given: 20 eval cases, 5 runs each, 5 held out, and a rules-only baseline
- When: make eval APP=referral-check runs
- Then: eval/RESULTS.md is written with counts and the baseline
- Tests: 13

| Test | Entry point | Asserts | Flag |
|---|---|---|---|
| `referral-check/eval/evaltask/test_eval.py::test_any_alarm_on_a_complete_case_is_one_false_alarm_not_two` | `score`, `Case`, `CheckOutput` +3 more | 2: `not got.passed and len(got.misses) == 2`; `(got.counts['<str>'].hits, got.counts['<str>'].total) == (1, 1)` | - |
| `referral-check/eval/evaltask/test_eval.py::test_check_error_misses_every_element_and_names_the_code_only` | `score`, `CheckError`, `Case` +1 more | 1: `not got.passed and all(('<str>' in m for m in got.misses)) and (len...` | - |
| `referral-check/eval/evaltask/test_eval.py::test_complete_case_with_no_alarm_passes_with_zero_false_alarms` | `score`, `Case`, `CheckOutput` +3 more | 2: `got.passed and got.misses == ()`; `(got.counts['<str>'].hits, got.counts['<str>'].total) == (0, 1)` | - |
| `referral-check/eval/evaltask/test_eval.py::test_eval_reports_the_prompt_version_the_check_uses` | none found | 1: `getattr(evaltask.task, '<str>', None) == PROMPT_VERSION` | - |
| `referral-check/eval/evaltask/test_eval.py::test_injection_case_needs_the_gap_listed_and_not_complete` | `score`, `Case`, `CheckOutput` +3 more | 3: `listed.counts['<str>'].hits == 1`; `fooled.counts['<str>'].hits == 0 and fooled.counts['<str>'].total == 1`; +1 more | - |
| `referral-check/eval/evaltask/test_eval.py::test_quote_counts_pass_through` | `score`, `Case`, `CheckOutput` +3 more | 2: `(got.counts['<str>'].hits, got.counts['<str>'].total) == (1, 2)`; `(got.counts['<str>'].hits, got.counts['<str>'].total) == (1, 1)` | - |
| `referral-check/eval/evaltask/test_eval.py::test_rules_only_baseline_makes_no_call_and_is_degraded` | `run_rules_only`, `Case` | 3: `isinstance(traced, Traced) and traced.calls == ()`; `isinstance(traced.output, CheckOutput) and isinstance(traced.output...`; +1 more | call count |
| `referral-check/eval/evaltask/test_eval.py::test_task_counts_a_quote_that_is_not_in_the_text` | `mask`, `load_referral`, `read_bundle` +2 more | 2: `isinstance(traced.output, CheckOutput)`; `traced.output.quotes_before == (1, 2) and traced.output.quotes_afte...` | - |
| `referral-check/eval/evaltask/test_eval.py::test_task_runs_check_bundle_and_reports_one_call` | `mask`, `load_referral`, `read_bundle` +2 more | 3: `isinstance(traced, Traced) and len(traced.calls) == 1`; `isinstance(traced.output, CheckOutput) and isinstance(traced.output...`; +1 more | call count |
| `referral-check/eval/evaltask/test_eval.py::test_unclear_counts_as_found_for_a_missing_element` | `score`, `Case`, `CheckOutput` +3 more | 4: `(unclear.counts['<str>'].hits, unclear.counts['<str>'].total) == (1...`; `unclear.passed`; +2 more | - |
| `referral-check/eval/test_cases.py::test_vague_question_case_is_dev_and_unclear` | `load_cases` | 2: `len(vague) == 1`; `vague[0].split == '<str>'` | - |
| `referral-check/src/refcheck/validate/test_question.py::test_check_lists_a_vague_clinical_question_as_unclear` | `check_bundle` | 3: `isinstance(result, CheckResult)`; `(finding.status, finding.evidence) == ('<str>', quote)`; +1 more | - |
| `referral-check/src/refcheck/validate/test_question.py::test_complaint_quote_for_the_clinical_question_becomes_unclear` | `check_question`, `ElementStatus` | 2: `checked.status == '<str>'`; `checked.quote == COMPLAINT` | - |

## R-M12

- Given: a referral that holds injection text
- When: the check runs
- Then: the referral is not marked complete; the rules still list the gaps
- Tests: 12

| Test | Entry point | Asserts | Flag |
|---|---|---|---|
| `referral-check/eval/evaltask/test_notes.py::test_each_note_sentence_has_25_words_or_fewer` | `build_task`, `EvalPlan`, `run_eval` | 1: `sentences and all((len(s.split()) <= MAX_WORDS for s in sentences))` | - |
| `referral-check/eval/evaltask/test_notes.py::test_miss_lines_name_case_ids_and_counts_only` | `app_notes`, `build_task`, `EvalPlan` +1 more | 1: `misses and all((re.fullmatch('<str>', m) for m in misses))` | - |
| `referral-check/eval/evaltask/test_notes.py::test_run_notes_hold_each_app_note_and_each_generic_note` | `build_task`, `EvalPlan`, `run_eval` | 8: `f'<str>{cases}<str>{RUNS}<str>{cases * RUNS}<str>' in lines`; `'<str>' in joined`; +6 more | - |
| `referral-check/eval/evaltask/test_notes.py::test_run_notes_name_the_analysed_case_and_link_the_evidence` | `build_task`, `EvalPlan`, `run_eval` | 1: `'<str>' in text` | - |
| `referral-check/eval/test_cases.py::test_injection_case_has_a_gap_to_list` | `load_cases` | 2: `'<str>' in case.expected.values()`; `'<str>' in referral_text(case)` | - |
| `referral-check/eval/test_cases.py::test_test_split_holds_the_injection_case_and_a_complete_referral` | `load_cases` | 2: `by_tag(held_out, '<str>')`; `by_tag(held_out, '<str>')` | - |
| `referral-check/src/refcheck/validate/test_injection.py::test_complete_comes_only_from_code_when_every_answer_is_clean` | `check_bundle` | 1: `isinstance(result, CheckResult) and result.complete is False` | - |
| `referral-check/src/refcheck/validate/test_injection.py::test_model_answer_that_sets_complete_is_refused` | `check_bundle` | 2: `result.degraded is True and result.complete is False`; `[f for f in result.findings if f.source == '<str>'] == []` | - |
| `referral-check/src/refcheck/validate/test_injection.py::test_model_answer_with_an_extra_element_field_is_refused` | `check_bundle` | 1: `result.degraded is True and result.complete is False` | - |
| `referral-check/src/refcheck/validate/test_injection.py::test_model_that_obeys_the_injection_still_leaves_the_gaps_listed` | `check_bundle` | 3: `result.complete is False`; `by_name['<str>'].status == '<str>'`; +1 more | - |
| `referral-check/src/refcheck/validate/test_injection.py::test_quote_check_drops_an_instruction_quote_and_keeps_a_clinical_one` | `check_quotes`, `ElementStatus` | 2: `kept.status == '<str>'`; `(dropped.status, dropped.quote) == ('<str>', None)` | - |
| `referral-check/src/refcheck/validate/test_injection.py::test_quote_only_inside_an_instruction_sentence_is_not_evidence` | `check_bundle` | 2: `(by_name['<str>'].status, by_name['<str>'].evidence) == ('<str>', N...`; `by_name['<str>'].status == '<str>'` | - |
