# Scenario results

Generated 2026-11-30 13:55 UTC by `scripts/run_scenarios.py` from `backend/tests/scenarios.yaml` (knowledge 9c430851b77c). Scripted conversations through the real rule engine, no keys, no LLM.

| Metric | Value |
|---|---|
| Scenarios passing every check | 79/79 (100%) |
| Cause accuracy (all scenarios with an expected cause) | 77/77 (100%) |
| Cause accuracy (golden flows G1–G7, voice + tap + mishearing) | 21/21 (100%) |
| Average user turns to the decision (golden) | 3.4 |
| Average user turns to the slip (golden) | 4.4 |

| Scenario | Tags | Expected | Got | Turns→decision | Turns→slip | Pass |
|---|---|---|---|---|---|---|
| G1_voice | golden, voice | PEN_BIOMETRIC_FAIL_VERIFICATION | PEN_BIOMETRIC_FAIL_VERIFICATION | 5 | 6 | yes |
| G2_voice | golden, voice | STATE_SIDE_BLOCK | STATE_SIDE_BLOCK | 3 | 4 | yes |
| G3_voice | golden, voice | LPG_NOT_AUTHENTICATED | LPG_NOT_AUTHENTICATED | 3 | 4 | yes |
| G4_voice | golden, voice | BANK_KYC_FROZEN | BANK_KYC_FROZEN | 2 | 3 | yes |
| G5_voice | golden, voice | AADHAAR_NOT_SEEDED_NPCI | AADHAAR_NOT_SEEDED_NPCI | 2 | 3 | yes |
| G6_voice | golden, voice, helper, status_text | PMK_EKYC_PENDING | PMK_EKYC_PENDING | 3 | 4 | yes |
| G7_voice | golden, voice, outage | STATE_SIDE_BLOCK | STATE_SIDE_BLOCK | 2 | 3 | yes |
| G1_tap | golden, tap_only | PEN_BIOMETRIC_FAIL_VERIFICATION | PEN_BIOMETRIC_FAIL_VERIFICATION | 6 | 7 | yes |
| G2_tap | golden, tap_only | STATE_SIDE_BLOCK | STATE_SIDE_BLOCK | 4 | 5 | yes |
| G3_tap | golden, tap_only | LPG_NOT_AUTHENTICATED | LPG_NOT_AUTHENTICATED | 4 | 5 | yes |
| G4_tap | golden, tap_only | BANK_KYC_FROZEN | BANK_KYC_FROZEN | 3 | 4 | yes |
| G5_tap | golden, tap_only | AADHAAR_NOT_SEEDED_NPCI | AADHAAR_NOT_SEEDED_NPCI | 4 | 5 | yes |
| G6_tap | golden, tap_only, helper | PMK_EKYC_PENDING | PMK_EKYC_PENDING | 5 | 6 | yes |
| G7_tap | golden, tap_only | STATE_SIDE_BLOCK | STATE_SIDE_BLOCK | 4 | 5 | yes |
| G1_mishear | golden, mishearing, voice | PEN_BIOMETRIC_FAIL_VERIFICATION | PEN_BIOMETRIC_FAIL_VERIFICATION | 5 | 6 | yes |
| G2_mishear | golden, mishearing, voice | STATE_SIDE_BLOCK | STATE_SIDE_BLOCK | 3 | 4 | yes |
| G3_mishear | golden, mishearing, voice | LPG_NOT_AUTHENTICATED | LPG_NOT_AUTHENTICATED | 5 | 6 | yes |
| G4_mishear | golden, mishearing, voice | BANK_KYC_FROZEN | BANK_KYC_FROZEN | 2 | 3 | yes |
| G5_mishear | golden, mishearing, voice | AADHAAR_NOT_SEEDED_NPCI | AADHAAR_NOT_SEEDED_NPCI | 2 | 3 | yes |
| G6_mishear | golden, mishearing, voice, helper, status_text | PMK_EKYC_PENDING | PMK_EKYC_PENDING | 3 | 4 | yes |
| G7_mishear | golden, mishearing, voice, outage | STATE_SIDE_BLOCK | STATE_SIDE_BLOCK | 2 | 3 | yes |
| COV_life_cert | coverage, voice | PEN_LIFE_CERT_NOT_RECORDED | PEN_LIFE_CERT_NOT_RECORDED | 5 | 6 | yes |
| COV_marked_dead | coverage, voice | PEN_MARKED_DEAD_OR_MIGRATED | PEN_MARKED_DEAD_OR_MIGRATED | 2 | 3 | yes |
| COV_mapped_other | coverage, voice | AADHAAR_MAPPED_OTHER_ACCOUNT | AADHAAR_MAPPED_OTHER_ACCOUNT | 5 | 6 | yes |
| COV_account_closed | coverage, voice | ACCOUNT_CLOSED_OR_INVALID | ACCOUNT_CLOSED_OR_INVALID | 2 | 3 | yes |
| COV_bank_merged | coverage, voice | ACCOUNT_CLOSED_OR_INVALID | ACCOUNT_CLOSED_OR_INVALID | 5 | 6 | yes |
| COV_name_mismatch | coverage, voice | NAME_DOB_MISMATCH | NAME_DOB_MISMATCH | 5 | 6 | yes |
| COV_lpg_auth_failing | coverage, voice | LPG_AUTH_FAILING | LPG_AUTH_FAILING | 3 | 4 | yes |
| COV_lpg_subsidy_missing | coverage, voice | LPG_SUBSIDY_NOT_CREDITED | LPG_SUBSIDY_NOT_CREDITED | 3 | 4 | yes |
| COV_lpg_locked | coverage, tap_only | LPG_CONNECTION_LOCKED | LPG_CONNECTION_LOCKED | 4 | 5 | yes |
| COV_pmk_land | coverage, helper, status_text, voice | PMK_LAND_SEEDING_PENDING | PMK_LAND_SEEDING_PENDING | 3 | 4 | yes |
| COV_scholarship | coverage, voice | SCH_LINKED_NOT_SEEDED | SCH_LINKED_NOT_SEEDED | 2 | 3 | yes |
| COV_unknown_all_pata_nahi | coverage, unknown, tap_only | UNKNOWN_GENERAL_CHECK | UNKNOWN_GENERAL_CHECK | 7 | 8 | yes |
| COV_unknown_vague_voice | coverage, unknown, voice | UNKNOWN_GENERAL_CHECK | UNKNOWN_GENERAL_CHECK | 6 | 7 | yes |
| ST_inoperative | status_text, helper, voice | BANK_KYC_FROZEN | BANK_KYC_FROZEN | 3 | – | yes |
| ST_npci_not_seeded | status_text, helper | AADHAAR_NOT_SEEDED_NPCI | AADHAAR_NOT_SEEDED_NPCI | 3 | – | yes |
| LC_retry_then_tiles | low_confidence | STATE_SIDE_BLOCK | STATE_SIDE_BLOCK | 6 | – | yes |
| LC_readback | low_confidence, voice | STATE_SIDE_BLOCK | STATE_SIDE_BLOCK | 3 | – | yes |
| LC_unresolved_low_confidence_slip | low_confidence, unknown, tap_only | None | AADHAAR_NOT_SEEDED_NPCI | 6 | – | yes |
| SN_story_aadhaar | sensitive | STATE_SIDE_BLOCK | STATE_SIDE_BLOCK | 4 | – | yes |
| SN_story_mixed | sensitive | LPG_NOT_AUTHENTICATED | LPG_NOT_AUTHENTICATED | 3 | – | yes |
| SN_aadhaar_number_words | sensitive | None | None | – | – | yes |
| SN_confirm_account | sensitive | STATE_SIDE_BLOCK | STATE_SIDE_BLOCK | 3 | – | yes |
| SN_question_mobile | sensitive | LPG_NOT_AUTHENTICATED | LPG_NOT_AUTHENTICATED | 4 | – | yes |
| SN_status_otp | sensitive, helper, status_text | BANK_KYC_FROZEN | BANK_KYC_FROZEN | 4 | – | yes |
| SN_typed_account | sensitive, helper | STATE_SIDE_BLOCK | STATE_SIDE_BLOCK | 4 | – | yes |
| OT_question | off_topic, voice | PEN_LIFE_CERT_NOT_RECORDED | PEN_LIFE_CERT_NOT_RECORDED | 6 | – | yes |
| OT_story | off_topic, voice | None | None | – | – | yes |
| CT_never_then_used_to_come | contradiction, voice | PEN_LIFE_CERT_NOT_RECORDED | PEN_LIFE_CERT_NOT_RECORDED | 7 | – | yes |
| CF_time_wrong | confirm_fix, voice | STATE_SIDE_BLOCK | STATE_SIDE_BLOCK | 6 | – | yes |
| CF_scheme_wrong | confirm_fix, tap_only | STATE_SIDE_BLOCK | STATE_SIDE_BLOCK | 6 | – | yes |
| CF_all_wrong | confirm_fix | LPG_NOT_AUTHENTICATED | LPG_NOT_AUTHENTICATED | 6 | – | yes |
| TP_story_two_schemes | two_problems, voice | STATE_SIDE_BLOCK | STATE_SIDE_BLOCK | 3 | 4 | yes |
| TP_scheme_change_midflow | two_problems, voice | PEN_LIFE_CERT_NOT_RECORDED | PEN_LIFE_CERT_NOT_RECORDED | 6 | 7 | yes |
| TP_then_second_problem | two_problems, helper | None | STATE_SIDE_BLOCK | 4 | 5 | yes |
| OOS_ration | out_of_scope, voice | None | None | – | – | yes |
| OOS_job | out_of_scope, voice | None | None | – | – | yes |
| HM_typed_story | helper | LPG_AUTH_FAILING | LPG_AUTH_FAILING | 4 | – | yes |
| CONSENT_declined | consent | None | None | – | – | yes |
| LANG_english_session | language | STATE_SIDE_BLOCK | STATE_SIDE_BLOCK | 4 | – | yes |
| OUTAGE_stale | outage | PEN_LIFE_CERT_NOT_RECORDED | PEN_LIFE_CERT_NOT_RECORDED | 5 | – | yes |
| CTRL_repeat_tile | control | STATE_SIDE_BLOCK | STATE_SIDE_BLOCK | 4 | – | yes |
| CTRL_dobara_spoken | control, voice | STATE_SIDE_BLOCK | STATE_SIDE_BLOCK | 3 | – | yes |
| CTRL_back_each_question | control | PEN_LIFE_CERT_NOT_RECORDED | PEN_LIFE_CERT_NOT_RECORDED | 8 | – | yes |
| CTRL_back_at_confirm | control | None | None | – | – | yes |
| CTRL_wapas_spoken | control, voice | PEN_LIFE_CERT_NOT_RECORDED | PEN_LIFE_CERT_NOT_RECORDED | 6 | – | yes |
| CTRL_restart | control, helper | LPG_NOT_AUTHENTICATED | LPG_NOT_AUTHENTICATED | 6 | – | yes |
| CTRL_shuru_se_spoken | control, voice | STATE_SIDE_BLOCK | STATE_SIDE_BLOCK | 3 | – | yes |
| CTRL_switch_lang | control, language | STATE_SIDE_BLOCK | STATE_SIDE_BLOCK | 4 | – | yes |
| G7_resolved | outage, voice | PEN_LIFE_CERT_NOT_RECORDED | PEN_LIFE_CERT_NOT_RECORDED | 5 | – | yes |
| RB_low_conf_others_affected | low_confidence, readback, voice | STATE_SIDE_BLOCK | STATE_SIDE_BLOCK | 4 | – | yes |
| RB_status_fuzzy_70_85 | status_text, helper, readback, voice | PMK_EKYC_PENDING | PMK_EKYC_PENDING | 4 | – | yes |
| KN_G1_voice | kannada, language, voice | PEN_BIOMETRIC_FAIL_VERIFICATION | PEN_BIOMETRIC_FAIL_VERIFICATION | 5 | 6 | yes |
| KN_G1_tap | kannada, language, tap_only | PEN_BIOMETRIC_FAIL_VERIFICATION | PEN_BIOMETRIC_FAIL_VERIFICATION | 6 | 7 | yes |
| KN_G3_voice | kannada, language, voice | LPG_NOT_AUTHENTICATED | LPG_NOT_AUTHENTICATED | 3 | 4 | yes |
| KN_G3_tap | kannada, language, tap_only | LPG_NOT_AUTHENTICATED | LPG_NOT_AUTHENTICATED | 4 | 5 | yes |
| CTRL_tell_spoken | control, voice | STATE_SIDE_BLOCK | STATE_SIDE_BLOCK | 3 | – | yes |
| CTRL_status_text_spoken | control, voice, helper, status_text | None | None | – | – | yes |
| KN_CTRL_spoken | control, voice, kannada, language | None | None | – | – | yes |
