# Reproducing the release and testing I/O changes

[Test index](../testing.md) · [How to run the checks](../qualification.md)

M6l reproduced the tested package. M6m used a separate development executable. Only the Infinix ran the new I/O checks.

[Release](#m6l-release-stabilization-2026-12-28) · [Installer](#host-installer) · [Clean build](#clean-export-and-standalone-release) · [I/O fixes](#m6m-runtime-io-reliability-2026-12-28) ·
[Position files](#position-file-regression) · [Child processes](#delayed-child-exit-and-saturation) · [Rust tests](#rust-regressions) · [Listener tests](#native-listener-fixtures) ·
[Device smoke](#infinix-final-development-smoke) · [Release verification](#release-and-installation-after-m6m) · [Disk full](#exact-enospc-writer-error)

## M6l release stabilization 2026-12-28

Local checkpoint before the release tooling changes, input hashes, toolchain and first launcher rebuild from an index export. All dates in this section use Asia/Manila. Only the release builds map the working directory to the path recorded by M6k in Rust vendor locations and the generated InputFlinger source name.

```text
$ git log -1 --oneline
d01a74d Checkpoint native compatibility work through M6k and two Android 16 qualifications
exit=0
$ sha256sum target/m6/candidate/fps-overlay target/m6/candidate/inventory.json target/m6/aarch64-linux-android/release/fps-overlay target/m6/launcher/aarch64-linux-android/release/fps-overlay scripts/device_run.sh
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  target/m6/candidate/fps-overlay
9e3f20310ddb9c0536b5fb0ccef4187ee71f0ea4dd5c825f8a3ff7f532a3a4cf  target/m6/candidate/inventory.json
726a17639f889441214ed1f78ec4346b2a6b73535b9668b499d8bddc54f7428a  target/m6/aarch64-linux-android/release/fps-overlay
381c56ec2adcc311b86188cba85070e3eb60655b44d1fdc5aba154918523d503  target/m6/launcher/aarch64-linux-android/release/fps-overlay
2da707160c607b743adfdb282ed63faa79398d9dca0e0b4a7572d257548025f1  scripts/device_run.sh
exit=0
$ cargo --version
cargo 1.99.1 (5f94df478 2026-08-27) (built from a source tarball)
exit=0
$ rustc --version --verbose
rustc 1.99.1 (58cf8f9c3 2026-10-13) (built from a source tarball)
binary: rustc
commit-hash: 58cf8f9c35b355199727627d07ae34a4e2846d67
commit-date: 2026-10-13
host: aarch64-linux-android
release: 1.99.1
LLVM version: 21.1.8
exit=0
$ cat "$HOME/android-sdk/ndk/android-ndk-r30/source.properties"
Pkg.Desc = Android NDK
Pkg.Revision = 30.0.16248370
Pkg.BaseRevision = 30.0.16248370
Pkg.ReleaseName = r30
exit=0
$ sha256sum "$PREFIX/bin/aidl"
e7a86121b927cd36083a9635d16e489cb1dddb86c3d06f4c89612760caef5e01  /data/data/com.termux/files/usr/bin/aidl
exit=0
$ git checkout-index --all --prefix=target/m6l/preview/
exit=0
$ python3 -B -S - <<'PY'
from pathlib import Path
import subprocess,os,hashlib
p=Path('target/m6l/preview').resolve()
env=dict(os.environ,RUSTFLAGS=f'--remap-path-prefix={p}={Path.cwd()}',CARGO_TARGET_AARCH64_LINUX_ANDROID_LINKER=str(p/'scripts/cc-ndk.sh'))
subprocess.run(['cargo','build','--offline','--locked','--release','--target','aarch64-linux-android','--target-dir','target/m6/launcher'],cwd=p,env=env,check=True)
launcher=Path('target/m6/launcher/aarch64-linux-android/release/fps-overlay')
print('rebuilt launcher',hashlib.sha256((p/launcher).read_bytes()).hexdigest())
assert (p/launcher).read_bytes()==launcher.read_bytes()
PY
   Compiling libm v0.2.16
   Compiling foldhash v0.1.5
   Compiling equivalent v1.0.3
   Compiling libc v0.2.191
   Compiling allocator-api2 v0.2.22
   Compiling fps-overlay v0.1.0 (/data/data/com.termux/files/home/fps-overlay/target/m6l/preview)
   Compiling hashbrown v0.15.5
   Compiling core_maths v0.1.1
   Compiling ttf-parser v0.25.1
   Compiling fontdue v0.9.5
    Finished `release` profile [optimized] target(s) in 17.46s
rebuilt launcher 381c56ec2adcc311b86188cba85070e3eb60655b44d1fdc5aba154918523d503
exit=0
```

### Runtime regression review

The first parallel run reached the peer-close assertion in the real seqpacket backpressure test without a send error. Another test spawning a child can retain the descriptor between fork and exec despite CLOEXEC. The fixture now shuts down the socket before dropping it. The first rerun is below; the final version also shares the receive closure and is checked again in the rebuild section. Each suite's three ignored cases run with the isolated API 31 and 32 fixtures.

<details>
<summary>Transcript 1 · 501 lines</summary>

```text
$ cargo test --offline --locked --target-dir target/m6/launcher --target aarch64-linux-android
    Blocking waiting for file lock on package cache
    Blocking waiting for file lock on package cache
   Compiling fps-overlay v0.1.0 (/data/data/com.termux/files/home/fps-overlay)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 14.96s
     Running unittests src/main.rs (target/m6/launcher/aarch64-linux-android/debug/deps/fps_overlay-c7f87e9423e6a9df)

running 122 tests
test binder::surface_flinger::tests::death_fixture ... ignored, use tests/m6d_listener.py: requires the isolated native fixture
test binder::surface_flinger::tests::native_fixture ... ignored, use tests/m6d_listener.py: requires the isolated native fixture
test binder::surface_flinger::tests::supervised_fixture ... ignored, use tests/m6j_listener.py: checked local fixture, no platform service
test binder::surface_flinger::tests::rejects_bad_tables_and_unsupported_devices_before_service_lookup ... ok
test backend::tests::qualification_is_exact_and_experiments_stop_at_sdk_boundary ... ok
test binder::tests::exception_outcome_mapping ... ok
test binder::tests::focus_and_window_attach_only_to_their_own_services ... ok
test binder::tests::bounded_status_and_truncated_focus_replies ... ok
test binder::tests::focused_child_selection ... ok
test binder::tests::parcel_bounds_reject_impossible_or_misaligned_offsets ... ok
test binder::tests::fps_callback_owns_immutable_userdata_until_last_reference ... ok
test binder::tests::missing_live_helpers_disable_the_client ... ok
test binder::tests::parse_child_tasks_rejects_structural_garbage ... ok
test binder::tests::parse_child_tasks_structured ... ok
test dispatcher::tests::removal_distinguishes_other_identifiers_from_renamed_layers ... ok
test binder::tests::unavailable_binder_keeps_focus_fallback_and_disables_transactions ... ok
test dispatcher::tests::versioned_dispatcher_requires_both_live_lists_and_one_exact_owner ... ok
test backend::probe::tests::unknown_exit_status_stops_selection ... ok
test dumpsys::tests::captured_markers_are_independent ... ok
test dispatcher::tests::require_one_matching_window_and_responsive_channel ... ok
test dumpsys::tests::never_returns_a_partial_or_denied_result ... ok
test dumpsys::tests::rejects_wrong_or_unattributed_display ... ok
test backend::probe::tests::an_open_writer_cannot_block_or_certify_a_reply_after_exit ... ok
test dumpsys::tests::malformed_or_conflicting_evidence_invalidates_the_snapshot ... ok
test dumpsys::tests::stack_and_root_task_dumps_keep_the_resumed_child ... ok
test dumpsys::tests::simultaneous_resumes_need_a_unique_focused_leaf ... ok
test fps::fmt_tests::fps_stats_and_focus_reset ... ok
test input::replay::both_finished_formats_survive_short_writes ... ok
test fps::fmt_tests::integer_rounding ... ok
test input::replay::do_not_guess_the_wire_or_change_bases_mid_gesture ... ok
test fps::fmt_tests::half_up_ties ... ok
test input::replay::dispatch_and_consumer_message_contracts ... ok
test input::replay::raw_rotations_follow_the_selected_wire ... ok
test input::replay::malformed_secondary_pointer_cannot_pin_a_layout ... ok
test input::tests::ack_layout ... ok
test backend::probe::tests::timeout_and_cancellation_kill_reap_and_check_input_even_after_stdout_eof ... ok
test input::replay::motion_lengths_counts_and_actions ... ok
test input::tests::backpressure_cannot_extend_deadline_or_grow_queue ... ok
test input::tests::aosp_pointer_base_168 ... ok
test input::tests::golden_landscape ... ok
test input::tests::ack_queue_survives_real_seqpacket_backpressure ... FAILED
test input::tests::ack_queue_retains_packets_until_whole_send_succeeds ... ok
test input::tests::golden_reverse_landscape ... ok
test input::tests::rejects_duplicate_ids_and_unsupported_fixed_body ... ok
test input::tests::multi_pointer_selection ... ok
test input::tests::rejects_truncated_and_nonmotion ... ok
test dumpsys::command::tests::reject_overflow_instead_of_parsing_a_valid_prefix ... ok
test input::tests::golden_portrait ... ok
test layer::identity::tests::a_second_buffer_needs_no_window_metadata_to_be_ambiguous ... ok
test input::tests::rejects_incomplete_records_and_invalid_pointer_counts ... ok
test input::tests::rejects_nonfinite_coords ... ok
test input::tests::validate_every_pointer_and_action_on_both_layouts ... ok
test layer::identity::tests::blast_focus_is_on_child_below_leaf_task ... ok
test layer::identity::tests::exact_name_is_not_identity ... ok
test layer::tests::bracketed_latency_requires_stable_layer_and_unbroken_evidence ... ok
test layer::timing::tests::fence_endpoints_count_latches_across_variable_refresh_once ... ok
test layer::identity::tests::require_unique_identity_and_primary_focus_across_entire_snapshot ... ok
test layer::identity::tests::reject_overlay_system_hidden_or_unfocused_content ... ok
test layer::timing::tests::idle_expires_anchor_and_stale_pending_transitions ... ok
test layer::timing::tests::no_fence_evidence_no_sample_even_at_regular_intervals ... ok
test layer::timing::tests::ring_wrap_retains_a_unique_pivot_and_stable_ready_values ... ok
test layer_metric_is_explicit_and_cannot_be_hidden_or_simulated ... ok
test layer::timing::tests::require_one_complete_well_formed_history ... ok
test live::tests::denied_optional_sources_are_latched_across_reconnects ... ok
test layer::timing::tests::replacement_invalid_gaps_and_unstable_fields_cannot_make_endpoints ... ok
test live::tests::idle_expires_current_value_only_and_rejects_stale_or_invalid_timestamps ... ok
test live::tests::late_dump_cannot_override_new_focus_or_a_reconnected_session ... ok
test live::tests::layer_readings_never_cross_layer_or_focus_generations ... ok
test live::tests::failed_unregister_retains_ownership_but_rejects_samples_until_retry ... ok
test live::tests::delayed_fps_samples_cannot_cross_registrations ... ok
test live::tests::listener_gain_that_triggered_failed_removal_is_retried_without_a_snapshot ... ok
test live::tests::malformed_registration_is_retired_before_retarget_and_shutdown_is_idempotent ... ok
test live::tests::measurement_requires_both_focus_and_a_current_sample ... ok
test live::tests::missing_optional_methods_use_polling_and_clear_lost_focus ... ok
test live::tests::missing_provider_keeps_listener_and_asynchronous_dump_independent ... ok
test live::tests::provider_recovers_without_tearing_down_focus_or_accepting_an_old_source ... ok
test live::tests::new_listener_gain_during_removal_backoff_survives_without_snapshot_access ... ok
test live::tests::removal_denial_permanently_disables_only_the_provider ... ok
test live::tests::permanent_denial_does_not_retry_on_timer_focus_or_service_death ... ok
test live::tests::provider_retry_does_not_accept_a_pre_restart_snapshot ... ok
test live::tests::service_death_bounds_backoff_and_invalidates_all_old_events ... ok
test live::tests::superseded_dump_latches_permission_denial_but_not_task ... ok
test live::tests::transient_focus_lookup_miss_polls_during_backoff_then_subscribes ... ok
test model::tests::clamp_edges ... ok
test live::tests::unavailable_and_unbundled_sources_do_not_start_a_live_session ... ok
test dumpsys::command::tests::deadline_bounds_both_blocked_stdout_and_a_child_alive_after_eof ... ok
test model::tests::nonfinite_state_rejected_and_clamped ... ok
test live::tests::stale_task_reseeds_and_retries_same_focus_after_backoff ... ok
test backend::probe::tests::failed_full_trial_requires_removal_after_death_before_retry ... ok
test model::tests::slop_diagonal_exact ... ok
test model::tests::slop_boundary ... ok
test model::tests::multi_pointer_active_only ... ok
test model::tests::rotation_recovers_overlay_without_a_touch ... ok
test model::tests::tap_without_drag ... ok
test registry::tests::source_does_not_depend_on_graphics_or_guess_at_a_neighbor ... ok
test render::tests::premultiplied_alpha_scales_rgb ... ok
test render::tests::pill_corners_transparent_center_opaque ... ok
test terminal_cli ... ok
test tests::cli_help_is_flag_token_not_value ... ok
test render::tests::circle_corners_transparent_center_opaque ... ok
test tests::cli_spec_flags ... ok
test tests::cli_rejects_nonfinite_and_huge_hold ... ok
test tests::cli_edge_cases_exit2 ... ok
test tests::passive_cli_needs_no_loaded_shim ... ok
test model::tests::failed_rename_removes_only_our_temp_file ... ok
test tests::cli_verbose_flag ... ok
test tests::fps_color_rgba_byte_order ... ok
test tests::pollhup_on_socketpair_peer_close ... ok
test model::tests::state_roundtrip_atomic ... ok
test tests::poll_timeout_exact_not_capped ... ok
test tests::wake_eventfd_is_valid ... ok
test tests::synthetic_timer_ignores_expired_binder_timers ... ok
test touch::tests::mouse_and_pen_hover_neither_break_a_drag_nor_choose_its_layout ... ok
test tests::window_info_profile_table ... ok
test touch::tests::down_after_rotation_validates_against_new_bounds_and_pins_layout ... ok
test touch::tests::seqpacket_drag_cancel_and_malformed_input ... ok
test tests::wm_density_prefers_override ... ok
test touch::tests::timeline_gets_no_reply_and_invalid_dispatch_cancels_drag ... ok
test touch::tests::all_wires_keep_reply_order_and_receipt_time_across_backpressure ... ok
test layer::tests::worker_discards_history_after_retarget_and_stops_after_denial ... ok
test backend::probe::tests::exact_reply_and_successful_exit_must_agree_with_candidate ... ok
test layer::identity::tests::reject_damage_and_unbounded_or_inconsistent_trees ... ok

failures:

---- input::tests::ack_queue_survives_real_seqpacket_backpressure stdout ----

thread 'input::tests::ack_queue_survives_real_seqpacket_backpressure' (5889) panicked at src/input.rs:598:9:
assertion failed: queue.flush(sender.as_raw_fd()).is_err()
note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace


failures:
    input::tests::ack_queue_survives_real_seqpacket_backpressure

test result: FAILED. 118 passed; 1 failed; 3 ignored; 0 measured; 0 filtered out; finished in 0.51s

error: test failed, to rerun pass `--bin fps-overlay`
exit=101
$ cargo test --offline --locked --no-default-features --target-dir target/m6/terminal --target aarch64-linux-android
    Blocking waiting for file lock on package cache
    Blocking waiting for file lock on package cache
   Compiling fps-overlay v0.1.0 (/data/data/com.termux/files/home/fps-overlay)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 3.32s
     Running unittests src/main.rs (target/m6/terminal/aarch64-linux-android/debug/deps/fps_overlay-186a0523ab924b53)

running 63 tests
test binder::surface_flinger::tests::death_fixture ... ignored, use tests/m6d_listener.py: requires the isolated native fixture
test binder::surface_flinger::tests::native_fixture ... ignored, use tests/m6d_listener.py: requires the isolated native fixture
test binder::surface_flinger::tests::supervised_fixture ... ignored, use tests/m6j_listener.py: checked local fixture, no platform service
test binder::surface_flinger::tests::rejects_bad_tables_and_unsupported_devices_before_service_lookup ... ok
test binder::tests::focus_and_window_attach_only_to_their_own_services ... ok
test binder::tests::exception_outcome_mapping ... ok
test binder::tests::focused_child_selection ... ok
test binder::tests::bounded_status_and_truncated_focus_replies ... ok
test binder::tests::parcel_bounds_reject_impossible_or_misaligned_offsets ... ok
test binder::tests::parse_child_tasks_rejects_structural_garbage ... ok
test binder::tests::fps_callback_owns_immutable_userdata_until_last_reference ... ok
test binder::tests::missing_live_helpers_disable_the_client ... ok
test binder::tests::parse_child_tasks_structured ... ok
test binder::tests::unavailable_binder_keeps_focus_fallback_and_disables_transactions ... ok
test dumpsys::tests::never_returns_a_partial_or_denied_result ... ok
test dumpsys::tests::captured_markers_are_independent ... ok
test dumpsys::tests::rejects_wrong_or_unattributed_display ... ok
test dumpsys::tests::malformed_or_conflicting_evidence_invalidates_the_snapshot ... ok
test fps::fmt_tests::fps_stats_and_focus_reset ... ok
test fps::fmt_tests::half_up_ties ... ok
test dumpsys::tests::simultaneous_resumes_need_a_unique_focused_leaf ... ok
test fps::fmt_tests::integer_rounding ... ok
test layer::identity::tests::a_second_buffer_needs_no_window_metadata_to_be_ambiguous ... ok
test dumpsys::tests::stack_and_root_task_dumps_keep_the_resumed_child ... ok
test layer::identity::tests::blast_focus_is_on_child_below_leaf_task ... ok
test layer::identity::tests::exact_name_is_not_identity ... ok
test layer::identity::tests::reject_overlay_system_hidden_or_unfocused_content ... ok
test layer::timing::tests::idle_expires_anchor_and_stale_pending_transitions ... ok
test layer::identity::tests::require_unique_identity_and_primary_focus_across_entire_snapshot ... ok
test layer::timing::tests::no_fence_evidence_no_sample_even_at_regular_intervals ... ok
test layer::tests::bracketed_latency_requires_stable_layer_and_unbroken_evidence ... ok
test layer::timing::tests::fence_endpoints_count_latches_across_variable_refresh_once ... ok
test layer::timing::tests::replacement_invalid_gaps_and_unstable_fields_cannot_make_endpoints ... ok
test layer::timing::tests::ring_wrap_retains_a_unique_pivot_and_stable_ready_values ... ok
test layer::timing::tests::require_one_complete_well_formed_history ... ok
test layer_metric_is_explicit_and_cannot_be_hidden_or_simulated ... ok
test live::tests::idle_expires_current_value_only_and_rejects_stale_or_invalid_timestamps ... ok
test live::tests::late_dump_cannot_override_new_focus_or_a_reconnected_session ... ok
test live::tests::layer_readings_never_cross_layer_or_focus_generations ... ok
test live::tests::failed_unregister_retains_ownership_but_rejects_samples_until_retry ... ok
test live::tests::malformed_registration_is_retired_before_retarget_and_shutdown_is_idempotent ... ok
test live::tests::denied_optional_sources_are_latched_across_reconnects ... ok
test live::tests::missing_optional_methods_use_polling_and_clear_lost_focus ... ok
test live::tests::listener_gain_that_triggered_failed_removal_is_retried_without_a_snapshot ... ok
test live::tests::measurement_requires_both_focus_and_a_current_sample ... ok
test live::tests::missing_provider_keeps_listener_and_asynchronous_dump_independent ... ok
test live::tests::permanent_denial_does_not_retry_on_timer_focus_or_service_death ... ok
test live::tests::provider_recovers_without_tearing_down_focus_or_accepting_an_old_source ... ok
test live::tests::provider_retry_does_not_accept_a_pre_restart_snapshot ... ok
test live::tests::removal_denial_permanently_disables_only_the_provider ... ok
test live::tests::service_death_bounds_backoff_and_invalidates_all_old_events ... ok
test live::tests::stale_task_reseeds_and_retries_same_focus_after_backoff ... ok
test live::tests::new_listener_gain_during_removal_backoff_survives_without_snapshot_access ... ok
test live::tests::superseded_dump_latches_permission_denial_but_not_task ... ok
test dumpsys::command::tests::reject_overflow_instead_of_parsing_a_valid_prefix ... ok
test live::tests::delayed_fps_samples_cannot_cross_registrations ... ok
test live::tests::transient_focus_lookup_miss_polls_during_backoff_then_subscribes ... ok
test live::tests::unavailable_and_unbundled_sources_do_not_start_a_live_session ... ok
test registry::tests::source_does_not_depend_on_graphics_or_guess_at_a_neighbor ... ok
test terminal_cli ... ok
test layer::identity::tests::reject_damage_and_unbounded_or_inconsistent_trees ... ok
test dumpsys::command::tests::deadline_bounds_both_blocked_stdout_and_a_child_alive_after_eof ... ok
test layer::tests::worker_discards_history_after_retarget_and_stops_after_denial ... ok

test result: ok. 60 passed; 0 failed; 3 ignored; 0 measured; 0 filtered out; finished in 0.28s

exit=0
$ cargo test --offline --locked --target-dir target/m6/launcher --target aarch64-linux-android
   Compiling fps-overlay v0.1.0 (/data/data/com.termux/files/home/fps-overlay)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 5.21s
     Running unittests src/main.rs (target/m6/launcher/aarch64-linux-android/debug/deps/fps_overlay-c7f87e9423e6a9df)

running 122 tests
test binder::surface_flinger::tests::death_fixture ... ignored, use tests/m6d_listener.py: requires the isolated native fixture
test binder::surface_flinger::tests::native_fixture ... ignored, use tests/m6d_listener.py: requires the isolated native fixture
test binder::surface_flinger::tests::supervised_fixture ... ignored, use tests/m6j_listener.py: checked local fixture, no platform service
test backend::tests::qualification_is_exact_and_experiments_stop_at_sdk_boundary ... ok
test binder::tests::exception_outcome_mapping ... ok
test binder::surface_flinger::tests::rejects_bad_tables_and_unsupported_devices_before_service_lookup ... ok
test binder::tests::bounded_status_and_truncated_focus_replies ... ok
test binder::tests::focused_child_selection ... ok
test binder::tests::fps_callback_owns_immutable_userdata_until_last_reference ... ok
test binder::tests::parcel_bounds_reject_impossible_or_misaligned_offsets ... ok
test binder::tests::parse_child_tasks_rejects_structural_garbage ... ok
test binder::tests::parse_child_tasks_structured ... ok
test binder::tests::unavailable_binder_keeps_focus_fallback_and_disables_transactions ... ok
test dispatcher::tests::removal_distinguishes_other_identifiers_from_renamed_layers ... ok
test backend::probe::tests::unknown_exit_status_stops_selection ... ok
test binder::tests::focus_and_window_attach_only_to_their_own_services ... ok
test binder::tests::missing_live_helpers_disable_the_client ... ok
test dispatcher::tests::versioned_dispatcher_requires_both_live_lists_and_one_exact_owner ... ok
test dumpsys::tests::captured_markers_are_independent ... ok
test dumpsys::tests::malformed_or_conflicting_evidence_invalidates_the_snapshot ... ok
test dumpsys::tests::never_returns_a_partial_or_denied_result ... ok
test dumpsys::tests::rejects_wrong_or_unattributed_display ... ok
test dumpsys::tests::simultaneous_resumes_need_a_unique_focused_leaf ... ok
test dumpsys::tests::stack_and_root_task_dumps_keep_the_resumed_child ... ok
test fps::fmt_tests::fps_stats_and_focus_reset ... ok
test dumpsys::command::tests::reject_overflow_instead_of_parsing_a_valid_prefix ... ok
test fps::fmt_tests::integer_rounding ... ok
test fps::fmt_tests::half_up_ties ... ok
test input::replay::both_finished_formats_survive_short_writes ... ok
test input::replay::do_not_guess_the_wire_or_change_bases_mid_gesture ... ok
test input::replay::dispatch_and_consumer_message_contracts ... ok
test input::replay::malformed_secondary_pointer_cannot_pin_a_layout ... ok
test input::replay::raw_rotations_follow_the_selected_wire ... ok
test input::tests::ack_layout ... ok
test input::tests::ack_queue_retains_packets_until_whole_send_succeeds ... ok
test input::tests::ack_queue_survives_real_seqpacket_backpressure ... ok
test input::replay::motion_lengths_counts_and_actions ... ok
test input::tests::backpressure_cannot_extend_deadline_or_grow_queue ... ok
test input::tests::golden_landscape ... ok
test input::tests::aosp_pointer_base_168 ... ok
test dispatcher::tests::require_one_matching_window_and_responsive_channel ... ok
test input::tests::multi_pointer_selection ... ok
test input::tests::rejects_duplicate_ids_and_unsupported_fixed_body ... ok
test input::tests::rejects_incomplete_records_and_invalid_pointer_counts ... ok
test input::tests::rejects_nonfinite_coords ... ok
test input::tests::rejects_truncated_and_nonmotion ... ok
test input::tests::golden_reverse_landscape ... ok
test input::tests::validate_every_pointer_and_action_on_both_layouts ... ok
test layer::identity::tests::a_second_buffer_needs_no_window_metadata_to_be_ambiguous ... ok
test input::tests::golden_portrait ... ok
test layer::identity::tests::exact_name_is_not_identity ... ok
test layer::identity::tests::blast_focus_is_on_child_below_leaf_task ... ok
test layer::identity::tests::reject_overlay_system_hidden_or_unfocused_content ... ok
test layer::identity::tests::require_unique_identity_and_primary_focus_across_entire_snapshot ... ok
test backend::probe::tests::an_open_writer_cannot_block_or_certify_a_reply_after_exit ... ok
test layer::tests::bracketed_latency_requires_stable_layer_and_unbroken_evidence ... ok
test layer::timing::tests::fence_endpoints_count_latches_across_variable_refresh_once ... ok
test backend::probe::tests::failed_full_trial_requires_removal_after_death_before_retry ... ok
test backend::probe::tests::timeout_and_cancellation_kill_reap_and_check_input_even_after_stdout_eof ... ok
test layer::timing::tests::idle_expires_anchor_and_stale_pending_transitions ... ok
test layer::timing::tests::require_one_complete_well_formed_history ... ok
test layer::timing::tests::ring_wrap_retains_a_unique_pivot_and_stable_ready_values ... ok
test live::tests::delayed_fps_samples_cannot_cross_registrations ... ok
test live::tests::denied_optional_sources_are_latched_across_reconnects ... ok
test live::tests::failed_unregister_retains_ownership_but_rejects_samples_until_retry ... ok
test layer::timing::tests::no_fence_evidence_no_sample_even_at_regular_intervals ... ok
test live::tests::idle_expires_current_value_only_and_rejects_stale_or_invalid_timestamps ... ok
test layer::timing::tests::replacement_invalid_gaps_and_unstable_fields_cannot_make_endpoints ... ok
test layer_metric_is_explicit_and_cannot_be_hidden_or_simulated ... ok
test live::tests::layer_readings_never_cross_layer_or_focus_generations ... ok
test live::tests::late_dump_cannot_override_new_focus_or_a_reconnected_session ... ok
test live::tests::listener_gain_that_triggered_failed_removal_is_retried_without_a_snapshot ... ok
test live::tests::missing_optional_methods_use_polling_and_clear_lost_focus ... ok
test live::tests::measurement_requires_both_focus_and_a_current_sample ... ok
test live::tests::missing_provider_keeps_listener_and_asynchronous_dump_independent ... ok
test live::tests::malformed_registration_is_retired_before_retarget_and_shutdown_is_idempotent ... ok
test live::tests::new_listener_gain_during_removal_backoff_survives_without_snapshot_access ... ok
test live::tests::provider_retry_does_not_accept_a_pre_restart_snapshot ... ok
test live::tests::provider_recovers_without_tearing_down_focus_or_accepting_an_old_source ... ok
test live::tests::permanent_denial_does_not_retry_on_timer_focus_or_service_death ... ok
test live::tests::removal_denial_permanently_disables_only_the_provider ... ok
test live::tests::service_death_bounds_backoff_and_invalidates_all_old_events ... ok
test live::tests::stale_task_reseeds_and_retries_same_focus_after_backoff ... ok
test live::tests::superseded_dump_latches_permission_denial_but_not_task ... ok
test live::tests::transient_focus_lookup_miss_polls_during_backoff_then_subscribes ... ok
test live::tests::unavailable_and_unbundled_sources_do_not_start_a_live_session ... ok
test model::tests::clamp_edges ... ok
test model::tests::rotation_recovers_overlay_without_a_touch ... ok
test model::tests::slop_boundary ... ok
test layer::identity::tests::reject_damage_and_unbounded_or_inconsistent_trees ... ok
test model::tests::multi_pointer_active_only ... ok
test model::tests::slop_diagonal_exact ... ok
test model::tests::tap_without_drag ... ok
test registry::tests::source_does_not_depend_on_graphics_or_guess_at_a_neighbor ... ok
test render::tests::circle_corners_transparent_center_opaque ... ok
test render::tests::premultiplied_alpha_scales_rgb ... ok
test terminal_cli ... ok
test tests::cli_edge_cases_exit2 ... ok
test tests::cli_help_is_flag_token_not_value ... ok
test tests::cli_rejects_nonfinite_and_huge_hold ... ok
test tests::cli_spec_flags ... ok
test tests::cli_verbose_flag ... ok
test tests::fps_color_rgba_byte_order ... ok
test tests::passive_cli_needs_no_loaded_shim ... ok
test tests::poll_timeout_exact_not_capped ... ok
test tests::pollhup_on_socketpair_peer_close ... ok
test tests::synthetic_timer_ignores_expired_binder_timers ... ok
test tests::wake_eventfd_is_valid ... ok
test tests::window_info_profile_table ... ok
test tests::wm_density_prefers_override ... ok
test backend::probe::tests::exact_reply_and_successful_exit_must_agree_with_candidate ... ok
test render::tests::pill_corners_transparent_center_opaque ... ok
test touch::tests::mouse_and_pen_hover_neither_break_a_drag_nor_choose_its_layout ... ok
test model::tests::failed_rename_removes_only_our_temp_file ... ok
test model::tests::nonfinite_state_rejected_and_clamped ... ok
test touch::tests::all_wires_keep_reply_order_and_receipt_time_across_backpressure ... ok
test touch::tests::down_after_rotation_validates_against_new_bounds_and_pins_layout ... ok
test touch::tests::seqpacket_drag_cancel_and_malformed_input ... ok
test model::tests::state_roundtrip_atomic ... ok
test touch::tests::timeline_gets_no_reply_and_invalid_dispatch_cancels_drag ... ok
test dumpsys::command::tests::deadline_bounds_both_blocked_stdout_and_a_child_alive_after_eof ... ok
test layer::tests::worker_discards_history_after_retarget_and_stops_after_denial ... ok

test result: ok. 119 passed; 0 failed; 3 ignored; 0 measured; 0 filtered out; finished in 0.39s

exit=0
$ python3 -B -S tests/m6d_listener.py
    Blocking waiting for file lock on package cache
    Finished `test` profile [unoptimized + debuginfo] target(s) in 0.06s
     Running unittests src/main.rs (target/m6/terminal/aarch64-linux-android/debug/deps/fps_overlay-186a0523ab924b53)

running 1 test
measurement source=sf_listener metric=task_fps state=waiting reason=focus
measurement source=sf_listener metric=task_fps state=waiting reason=first sample
live focus task=42 (stats reset)
FPS callback registered task=42 generation=1; waiting for first sample
measurement source=sf_listener metric=task_fps state=active
measurement source=sf_listener metric=task_fps state=unavailable reason=FPS unregister failed; retry in 2s
live unavailable: FPS unregister failed; retry in 2s
FPS callback unregistered task=42 generation=1
measurement source=sf_listener metric=task_fps state=waiting reason=first sample
live focus task=7 (stats reset)
FPS callback registered task=7 generation=2; waiting for first sample
measurement source=sf_listener metric=task_fps state=active
FPS callback unregistered task=7 generation=2
measurement source=sf_listener metric=task_fps state=waiting reason=first sample
live focus task=42 (stats reset)
FPS callback registered task=42 generation=3; waiting for first sample
measurement source=sf_listener metric=task_fps state=active
FPS callback unregistered task=42 generation=3
measurement source=sf_listener metric=task_fps state=waiting reason=focus
measurement source=sf_listener metric=task_fps state=unavailable reason=addFpsListener denied (READ_FRAME_BUFFER)
live unavailable: addFpsListener denied (READ_FRAME_BUFFER)
measurement source=sf_listener metric=task_fps state=waiting reason=focus
measurement source=sf_listener metric=task_fps state=waiting reason=first sample
live focus task=42 (stats reset)
FPS callback registered task=42 generation=1; waiting for first sample
measurement source=sf_listener metric=task_fps state=unavailable reason=removeFpsListener denied (READ_FRAME_BUFFER)
live unavailable: removeFpsListener denied (READ_FRAME_BUFFER)
measurement source=sf_listener metric=task_fps state=waiting reason=focus
measurement source=sf_listener metric=task_fps state=unavailable reason=FPS registration failed; re-seed in 2s
live unavailable: FPS registration failed; re-seed in 2s
FPS callback unregistered task=7 generation=1
measurement source=sf_listener metric=task_fps state=waiting reason=first sample
live focus task=7 (stats reset)
FPS callback registered task=7 generation=2; waiting for first sample
measurement source=sf_listener metric=task_fps state=active
measurement source=sf_listener metric=task_fps state=unavailable reason=FPS service disconnected
live unavailable: FPS service disconnected
measurement source=sf_listener metric=task_fps state=waiting reason=focus
measurement source=sf_listener metric=task_fps state=waiting reason=first sample
live focus task=7 (stats reset)
FPS callback registered task=7 generation=3; waiting for first sample
measurement source=sf_listener metric=task_fps state=active
FPS callback unregistered task=7 generation=3
M6d native fixture API 31: PASS
test binder::surface_flinger::tests::native_fixture ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 62 filtered out; finished in 0.02s

    Finished `test` profile [unoptimized + debuginfo] target(s) in 0.02s
     Running unittests src/main.rs (target/m6/terminal/aarch64-linux-android/debug/deps/fps_overlay-186a0523ab924b53)

running 1 test
M6d death fixture API 31: PASS
test binder::surface_flinger::tests::death_fixture ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 62 filtered out; finished in 0.04s

    Finished `test` profile [unoptimized + debuginfo] target(s) in 0.02s
     Running unittests src/main.rs (target/m6/terminal/aarch64-linux-android/debug/deps/fps_overlay-186a0523ab924b53)

running 1 test
measurement source=sf_listener metric=task_fps state=waiting reason=focus
measurement source=sf_listener metric=task_fps state=waiting reason=first sample
live focus task=42 (stats reset)
FPS callback registered task=42 generation=1; waiting for first sample
measurement source=sf_listener metric=task_fps state=active
measurement source=sf_listener metric=task_fps state=unavailable reason=FPS unregister failed; retry in 2s
live unavailable: FPS unregister failed; retry in 2s
FPS callback unregistered task=42 generation=1
measurement source=sf_listener metric=task_fps state=waiting reason=first sample
live focus task=7 (stats reset)
FPS callback registered task=7 generation=2; waiting for first sample
measurement source=sf_listener metric=task_fps state=active
FPS callback unregistered task=7 generation=2
measurement source=sf_listener metric=task_fps state=waiting reason=first sample
live focus task=42 (stats reset)
FPS callback registered task=42 generation=3; waiting for first sample
measurement source=sf_listener metric=task_fps state=active
FPS callback unregistered task=42 generation=3
measurement source=sf_listener metric=task_fps state=waiting reason=focus
measurement source=sf_listener metric=task_fps state=unavailable reason=addFpsListener denied (READ_FRAME_BUFFER)
live unavailable: addFpsListener denied (READ_FRAME_BUFFER)
measurement source=sf_listener metric=task_fps state=waiting reason=focus
measurement source=sf_listener metric=task_fps state=waiting reason=first sample
live focus task=42 (stats reset)
FPS callback registered task=42 generation=1; waiting for first sample
measurement source=sf_listener metric=task_fps state=unavailable reason=removeFpsListener denied (READ_FRAME_BUFFER)
live unavailable: removeFpsListener denied (READ_FRAME_BUFFER)
measurement source=sf_listener metric=task_fps state=waiting reason=focus
measurement source=sf_listener metric=task_fps state=unavailable reason=FPS registration failed; re-seed in 2s
live unavailable: FPS registration failed; re-seed in 2s
FPS callback unregistered task=7 generation=1
measurement source=sf_listener metric=task_fps state=waiting reason=first sample
live focus task=7 (stats reset)
FPS callback registered task=7 generation=2; waiting for first sample
measurement source=sf_listener metric=task_fps state=active
measurement source=sf_listener metric=task_fps state=unavailable reason=FPS service disconnected
live unavailable: FPS service disconnected
measurement source=sf_listener metric=task_fps state=waiting reason=focus
measurement source=sf_listener metric=task_fps state=waiting reason=first sample
live focus task=7 (stats reset)
FPS callback registered task=7 generation=3; waiting for first sample
measurement source=sf_listener metric=task_fps state=active
FPS callback unregistered task=7 generation=3
M6d native fixture API 32: PASS
test binder::surface_flinger::tests::native_fixture ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 62 filtered out; finished in 0.02s

    Finished `test` profile [unoptimized + debuginfo] target(s) in 0.03s
     Running unittests src/main.rs (target/m6/terminal/aarch64-linux-android/debug/deps/fps_overlay-186a0523ab924b53)

running 1 test
M6d death fixture API 32: PASS
test binder::surface_flinger::tests::death_fixture ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 62 filtered out; finished in 0.06s

exit=0
$ python3 -B -S tests/m6j_listener.py
    Blocking waiting for file lock on package cache
   Compiling fps-overlay v0.1.0 (/data/data/com.termux/files/home/fps-overlay)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 1.95s
     Running unittests src/main.rs (target/m6/worker/aarch64-linux-android/debug/deps/fps_overlay-186a0523ab924b53)

running 1 test
M6j supervised fixture API 31: PASS (16 workers, bounded wait, reaping, recovery)
test binder::surface_flinger::tests::supervised_fixture ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 62 filtered out; finished in 3.81s

    Finished `test` profile [unoptimized + debuginfo] target(s) in 0.04s
     Running unittests src/main.rs (target/m6/worker/aarch64-linux-android/debug/deps/fps_overlay-186a0523ab924b53)

running 1 test
M6j supervised fixture API 32: PASS (16 workers, bounded wait, reaping, recovery)
test binder::surface_flinger::tests::supervised_fixture ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 62 filtered out; finished in 3.87s

exit=0
```

</details>

### Offline modules, package and fallback

The slot, registry, attestation, dispatcher/status, import, resolver and loader checks complement source review and the previous M6k device runs. Local fixture success does not enable any additional SDK.

<details>
<summary>Transcript 2 · 200 lines</summary>

```text
$ clang++ -std=c++20 -Wall -Wextra -Werror -Ishim tests/release_slots.cpp -o target/m6l/release-slots
exit=0
$ target/m6l/release-slots
PASS reservation cancellation, retirement, handoff, invalid indices, delayed fence, dropped frame, duplicate/stale releases, late callback, HUP and invalid fd
exit=0
$ python3 -B -S tests/m6c_resolver.py
PASS DEX 039/041, stored/deflated, optional groups, wrong types/order, duplicate, collision, incomplete scans
PASS live resolver: independent query, listener and FPS groups, legacy stack, invalid codes, collisions, duplicate definitions and incomplete scans
exit=0
$ python3 -B -S tests/m6b_imports.py
API 30: platform helpers=3 public=0 parcelSize=False optionalPoolCheck=False
API 31: platform helpers=4 public=1 parcelSize=True optionalPoolCheck=False
API 32: platform helpers=4 public=1 parcelSize=True optionalPoolCheck=False
API 33: platform helpers=4 public=1 parcelSize=True optionalPoolCheck=False
API 34: platform helpers=5 public=1 parcelSize=True optionalPoolCheck=True
API 35: platform helpers=5 public=1 parcelSize=True optionalPoolCheck=True
API 36.0: platform helpers=5 public=1 parcelSize=True optionalPoolCheck=True
API 36.1: platform helpers=5 public=1 parcelSize=True optionalPoolCheck=True
API 37.0: platform helpers=5 public=1 parcelSize=True optionalPoolCheck=True
API 37.2: platform helpers=5 public=1 parcelSize=True optionalPoolCheck=True
target/m6/launcher/aarch64-linux-android/release/fps-overlay
fps-overlay: API 30 checked 122 imports ['LIBBINDER_NDK', 'LIBC', 'LIBC_P'], NEEDED=['libdl.so', 'libbinder_ndk.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
target/m6/terminal/aarch64-linux-android/release/fps-overlay
fps-overlay: API 30 checked 111 imports ['LIBBINDER_NDK', 'LIBC'], NEEDED=['libdl.so', 'libbinder_ndk.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
fps-overlay: API 30 checked 122 imports ['LIBBINDER_NDK', 'LIBC', 'LIBC_P'], NEEDED=['libdl.so', 'libbinder_ndk.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
PASS API 30 startup, Binder, zlib and backend lookups; sha256=726a17639f889441214ed1f78ec4346b2a6b73535b9668b499d8bddc54f7428a
exit=0
$ python3 -B -S tests/m6h_matrix.py
PASS ARM64 InputMessage offsets, lengths and strides: 10 revisions
30   libfps_android11_v4.so: input=False sha256=9cac88da37e311b1aa2e4c798667ceab65be281bf834ab7d2b2fb30fd3de6e23
31   libfps_android12_v4.so: input=False sha256=b2f7d512e9b55efbdafaf9c3c2a1b0fadd68a8ef2a3d35c24d6014b8dbb41e54
32   libfps_android12l_v4.so: input=False sha256=9a20167dfc399dae2c8cadc152b0a610859212f3276a2cd60ebe75e415baaf02
33   libfps_android13_v4.so: input=False sha256=4df6c605d71c6c19e9a25b87b0378e28b072c092720460786d54c6e3f3c016bd
34   libfps_android14_v4.so: input=False sha256=d06fa3d62a3784d85790ef77ba38c00546781df07aad07a4c4f8305bc683f2b1
35   libfps_android15_v4.so: input=False sha256=0fa53a8eeedab8eac9cc64a0927d11047bd7792b4ba2e8fe7bddc16701878817
36.0 libfps_draw_v4.so: input=False sha256=73a1009f9ff4bf8caf2ef53b2ec6d1898f6fccb065d14de35d48134aea5e5ad0
36.1 libfps_qpr2_v4.so: input=False sha256=58f707af3ba8a1019c2b449b58b9553318a185d990adcee33dfc2d58ee20d05e
37.0 libfps_android17_v4.so: input=False sha256=1768e0a4b49ff2af33a63d223ab3515fea73a7f4474cd13f6e1104cd98a9b97c
37.2 libfps_android17_qpr2_v4.so: input=False sha256=c99fc5341e847b1f6c68adb1d97bb8ead8f8f0bef61c3ed1c3afd664991aadd7
36.0 libfps_full_v4.so: input=True sha256=67ad6539886f829a7f13559e3a1611d026bee05a7348234ae3d6d0caa5359710
PASS draw-only imports and SDK 36.0 full positive control
exit=0
$ python3 -B -S tests/m6i_registry.py
PASS registry v1: 13 unique IDs, 3 eligible, unknown/composite/reserved IDs and wrong ABI rejected
PASS native-only: inert runtime names refused before load and during load, query and version
PASS FPSPACK2 fixture: all 10 offline IDs and composite requests refused before load
PASS full/draw/qpr2: exact SONAME, v4 table, input capabilities and single activation after success or failure
exit=0
$ python3 -B -S tests/m6i_attest.py
PASS packaged ELF import counts, ABI, SDK/minor, page, firmware and Transaction family
PASS input-only build ID change, missing or truncated library, draw isolation and rollback
PASS re-packed missing export, wrong GNU version, dependency, SONAME and query rejection
exit=0
$ python3 -B -S tests/m6i_status.py
PASS M6i status: independent downgrade, focus, idle, recovery, layer, synthetic and stress
exit=0
$ python3 -B -S scripts/m6j_package.py --check
launcher: API 30 checked 122 imports ['LIBBINDER_NDK', 'LIBC', 'LIBC_P'], NEEDED=['libdl.so', 'libbinder_ndk.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
fps-overlay: API 30 checked 122 imports ['LIBBINDER_NDK', 'LIBC', 'LIBC_P'], NEEDED=['libdl.so', 'libbinder_ndk.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
fps-overlay bytes=1892376 sha256=9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324
inventory.json bytes=70823 sha256=9e3f20310ddb9c0536b5fb0ccef4187ee71f0ea4dd5c825f8a3ff7f532a3a4cf
   1 SDK 36.0 full     profile-or-experimental imports=189 fixtureGaps=0
   2 SDK 36.0 draw     profile-or-experimental imports=70 fixtureGaps=0
   4 SDK 36.1 draw     experimental            imports=87 fixtureGaps=0
   8 SDK 35   draw     offline                 imports=91 fixtureGaps=0
  16 SDK 34   draw     offline                 imports=91 fixtureGaps=1
  32 SDK 33   draw     offline                 imports=110 fixtureGaps=4
  64 SDK 37.0 draw     offline                 imports=89 fixtureGaps=2
 128 SDK 37.2 draw     offline                 imports=90 fixtureGaps=4
 256 SDK 30   draw     offline                 imports=114 fixtureGaps=7
 512 SDK 31   draw     offline                 imports=119 fixtureGaps=6
1024 SDK 32   draw     offline                 imports=120 fixtureGaps=7
2048 SDK 31   listener offline                 imports=20 fixtureGaps=0
4096 SDK 32   listener offline                 imports=20 fixtureGaps=0
PASS FPSPACK2 byte comparison and matching FPSPACK1 rollback; no qualification
exit=0
$ python3 -B -S tests/m6j_modules.py
PASS listener API, QPR2 SONAME, composite ID refusals
PASS wrong ELF class, dependency, query, GNU version and unavailable symbol
PASS refusal of a 4 KiB-only PT_LOAD
PASS refusal of a valid version attributed to the wrong direct library
exit=0
$ python3 -B -S tests/m6j_bundle.py
PASS v1 to v2: complete inventory, eligible mask 7, offline mask 8184
PASS index: index digest mismatch
PASS payload: index digest mismatch
PASS digest: index digest mismatch
PASS payload hash: payload digest mismatch
PASS padding hash: index digest mismatch
PASS padding: nonzero v2 padding
PASS truncated: invalid footer
PASS trailing byte: unexpected trailing bytes
PASS missing listener: incomplete v2 inventory
PASS version: invalid footer
PASS empty: invalid entry count
PASS capacity: invalid entry count
PASS duplicate: duplicate backend
PASS unknown: wrong v2 module ID or ABI
PASS composite: wrong v2 module ID or ABI
PASS graphics ABI: wrong v2 module ID or ABI
PASS listener ABI: wrong v2 module ID or ABI
PASS misaligned: invalid payload range
PASS overlap: invalid payload range
PASS overflow: invalid payload range
PASS listener SDK swap: wrong v2 module ELF
PASS class: invalid backend ELF
PASS dependency: wrong v2 module ELF
PASS SONAME: wrong v2 module ELF
PASS query: wrong v2 module ELF
PASS sparse oversize file: invalid package size
PASS M5g launcher refuses v2 inventory
PASS rejected stages preserved v2; rollback restored v1 and its report; no extraction
exit=0
$ python3 -B -S tests/m6j_kit.py
test_failures_and_cleanup (__main__.Kits.test_failures_and_cleanup) ... ok
test_partial_and_damaged (__main__.Kits.test_partial_and_damaged) ... ok
test_profile_and_graphics_evidence (__main__.Kits.test_profile_and_graphics_evidence) ... ok
test_reproducible_and_extractable (__main__.Kits.test_reproducible_and_extractable) ... ok
test_returned_runs (__main__.Kits.test_returned_runs) ... ok

----------------------------------------------------------------------
Ran 5 tests in 2.803s

OK
exit=0
$ python3 -B -S tests/m6b_passive.py target/m6/candidate/fps-overlay target/m6/terminal/aarch64-linux-android/release/fps-overlay
PASS SDK 36: --layer-fps refused without lock, child process or Binder activity
PASS /data/data/com.termux/files/home/fps-overlay/target/m6/candidate/fps-overlay: --help, -h, --compat (v2 package read-only, no extraction), no Binder or graphics activity
PASS SDK 36: --layer-fps refused without lock, child process or Binder activity
PASS /data/data/com.termux/files/home/fps-overlay/target/m6/terminal/aarch64-linux-android/release/fps-overlay: --help, -h, --compat (terminal rejected --compat), no Binder or graphics activity
exit=0
$ python3 -B -S tests/compat_probe.py
PASS Binder lookups: unreadable, near matches, API 30, API 31 and all five exports
PASS transaction and QPR2 lookups: unreadable, partial, const and non-const exports
PASS setBuffer: unreadable, neither, SDK 34 only, SDK 35 only and both exports
PASS SDK 33 libgui lookups: unreadable, newer overloads and exact matches
PASS complete, absent, weak, conflicting providers, version mismatch, stripped, malformed, unreadable
exit=0
$ python3 -B -S tests/loader_probe.py
launcher: API 33 checked 21 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
libfps_probe_1.so: API 33 checked 3 imports ['LIBC'], NEEDED=['libc.so'], 3 LOAD segments 4/16 KiB OK
libfps_probe_2.so: API 33 checked 3 imports ['LIBC'], NEEDED=['libc.so'], 3 LOAD segments 4/16 KiB OK
target/loader-probe/fps-loader-probe bytes=36456 sha256=2739612aecacaa073a7aa6352a9f5ada02ce10dfaf518ec7af6ca3f593e98535
initial sha256=2739612aecacaa073a7aa6352a9f5ada02ce10dfaf518ec7af6ca3f593e98535
--compat exit=0 package=1 page=4096 entries=2 mode=inspect
backend=1 abi=1 offset=16384 length=3520
backend=2 abi=1 offset=32768 length=3520
--run exit=0 package=1 page=4096 entries=2 mode=run
backend=1 result=11 local=yes
backend=2 result=21 local=yes
libfps_probe_1.so: API 33 checked 3 imports ['LIBC'], NEEDED=['libc.so'], 3 LOAD segments 4/16 KiB OK
libfps_probe_2.so: API 33 checked 3 imports ['LIBC'], NEEDED=['libc.so'], 3 LOAD segments 4/16 KiB OK
update sha256=b326ae99abe6d2db8326c0ad04c9ffc09e6cc77fc76855586e2ed9c6899dd2d5
--compat exit=0 package=1 page=4096 entries=2 mode=inspect
backend=1 abi=1 offset=16384 length=3520
backend=2 abi=1 offset=32768 length=3520
--run exit=0 package=1 page=4096 entries=2 mode=run
backend=1 result=12 local=yes
backend=2 result=22 local=yes
reject corrupt update and keep installed revision
--help exit=0 usage: fps-loader-probe --compat | --run
--run exit=1 package: invalid footer
--run exit=1 package: index digest mismatch
--run exit=1 package: duplicate backend
--run exit=1 backend=1 unsupported ABI
package=1 page=4096 entries=2 mode=run
backend=2 result=21 local=yes
--run exit=1 package: invalid payload range
--run exit=1 package: invalid payload range
--run exit=1 package: payload digest mismatch
--run exit=1 package: invalid backend ELF
--run exit=0 package=1 page=4096 entries=2 mode=run
backend=1 result=12 local=yes
backend=2 result=22 local=yes
libfps_probe_99.so: API 33 checked 3 imports ['LIBC'], NEEDED=['libc.so'], 3 LOAD segments 4/16 KiB OK
--help exit=0 usage: fps-loader-probe --compat | --run
--compat exit=0 package=1 page=4096 entries=2 mode=inspect
backend=1 abi=1 offset=16384 length=3584
backend=2 abi=1 offset=32768 length=3520
--run exit=1 backend=1 load failed: dlopen failed: library "libfps_probe_99.so" not found: needed by /data/data/com.termux/files/usr/tmp/tmp_2b_zp7p/local/probe.next in namespace (default)
package=1 page=4096 entries=2 mode=run
backend=2 result=21 local=yes
--run exit=1 backend=1 load failed: dlopen failed: cannot locate symbol "fps_probe_unavailable" referenced by "/data/data/com.termux/files/usr/tmp/tmp_2b_zp7p/local/probe.next"...
package=1 page=4096 entries=2 mode=run
backend=2 result=21 local=yes
--run exit=1 backend=1 incompatible table
package=1 page=4096 entries=2 mode=run
backend=2 result=21 local=yes
--run exit=1 backend=1 incompatible table
package=1 page=4096 entries=2 mode=run
backend=2 result=21 local=yes
rollback sha256=2739612aecacaa073a7aa6352a9f5ada02ce10dfaf518ec7af6ca3f593e98535
--compat exit=0 package=1 page=4096 entries=2 mode=inspect
backend=1 abi=1 offset=16384 length=3520
backend=2 abi=1 offset=32768 length=3520
--run exit=0 package=1 page=4096 entries=2 mode=run
backend=1 result=11 local=yes
backend=2 result=21 local=yes
PASS package checks, isolated loads, update, rejection, rollback and cleanup
exit=0
```

</details>

### Host installer

The tests use a fake ADB with local copies of the exact two packages. Independent passive inspection below records the actual output of each executable.

```text
$ sh -n scripts/install_release.sh
exit=0
$ sh -n scripts/run_adb.sh
exit=0
$ python3 -B -S tests/m6l_install.py
test_failed_checks_preserve_install (__main__.Install.test_failed_checks_preserve_install) ... ok
test_install_and_rollback (__main__.Install.test_install_and_rollback) ... ok
test_local_checks_before_adb (__main__.Install.test_local_checks_before_adb) ... ok
test_repository_commands_and_exit_status (__main__.Install.test_repository_commands_and_exit_status) ... ok

----------------------------------------------------------------------
Ran 4 tests in 3.044s

OK
exit=0
$ target/m6/aarch64-linux-android/release/fps-overlay --compat
mode=passive sdk=36 fingerprint=Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys qualified=true page=4096 sdk_full=36.0
package=1 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=true
registry=1 provider=window_manager metric=task_fps cpu=arm64-v8a
candidate=full attestation=ok elf=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
candidate=draw attestation=ok elf=arm64-v8a ids=pinned exports=69 libgui.so=fef25475422c7dc24210d3a914952695 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
exit=0
$ target/m6/candidate/fps-overlay --compat
mode=passive sdk=36 fingerprint=Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys qualified=true page=4096 sdk_full=36.0
package=2 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=true
inventory=13 eligibleMask=7 offlineMask=8184
registry=1 provider=window_manager metric=task_fps cpu=arm64-v8a
candidate=full attestation=ok elf=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
candidate=draw attestation=ok elf=arm64-v8a ids=pinned exports=69 libgui.so=fef25475422c7dc24210d3a914952695 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
exit=0
```

### Isolated build diagnostics

The first draft filtered out a vendored Cargo asset; the corrected builder excludes probe screenshots only. A second attempt built all modules but rejected the result because of a different launcher digest. The first change to the socket fixture, even under cfg(test), affected release bytes. The preview export was rebuilt with that test edit, a shorter edit, then the final refactor with the original source file size. Only the last matched. No altered package was installed. The clean export below is the verification of the complete release.

<details>
<summary>Transcript 3 · 412 lines</summary>

```text
$ python3 -B -S - <<'PY'
from pathlib import Path
from hashlib import sha256
import sys
sys.path.insert(0,'scripts')
from m6l_build import rebuild
work = Path('target/m6l/isolated').resolve()
work.mkdir()
out = rebuild(work)
for item in ('candidate/fps-overlay','candidate/inventory.json','aarch64-linux-android/release/fps-overlay'):
 data=(out/item).read_bytes()
 print(item,sha256(data).hexdigest())
 assert data==(Path('target/m6')/item).read_bytes()
PY
Checked link fixtures and 266 cached headers; rebuilding in isolation
using cached /data/data/com.termux/files/home/fps-overlay/target/m6l/isolated/build/full-lib/libgui.so
using cached /data/data/com.termux/files/home/fps-overlay/target/m6l/isolated/build/full-lib/libc++.so
using cached /data/data/com.termux/files/home/fps-overlay/target/m6l/isolated/build/full-lib/libutils.so
using cached /data/data/com.termux/files/home/fps-overlay/target/m6l/isolated/build/full-lib/libui.so
using cached /data/data/com.termux/files/home/fps-overlay/target/m6l/isolated/build/full-lib/libbinder.so
using cached /data/data/com.termux/files/home/fps-overlay/target/m6l/isolated/build/full-lib/libinput.so
using cached /data/data/com.termux/files/home/fps-overlay/target/m6l/isolated/build/full-lib/libnativewindow.so
using cached /data/data/com.termux/files/home/fps-overlay/target/m6l/isolated/build/full-lib/libbinder_ndk.so
using cached /data/data/com.termux/files/home/fps-overlay/target/m6l/isolated/build/full-lib/liblog.so
cached libs hash-verified against SHA256SUMS
error: failed to calculate checksum of: /data/data/com.termux/files/home/fps-overlay/target/m6l/isolated/vendor/fontdue/images/rasterize_glyf.png

Caused by:
  failed to open file `/data/data/com.termux/files/home/fps-overlay/target/m6l/isolated/vendor/fontdue/images/rasterize_glyf.png`

Caused by:
  No such file or directory (os error 2)
Traceback (most recent call last):
  File "/data/data/com.termux/files/home/fps-overlay/target/m6l/isolated/scripts/m6j_modules.py", line 198, in <module>
    main()
    ~~~~^^
  File "/data/data/com.termux/files/home/fps-overlay/target/m6l/isolated/scripts/m6j_modules.py", line 183, in main
    subprocess.run(['./scripts/build.sh', '--offline'], cwd=ROOT, check=True)
    ~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/data/data/com.termux/files/usr/lib/python3.14/subprocess.py", line 578, in run
    raise CalledProcessError(retcode, process.args,
                             output=stdout, stderr=stderr)
subprocess.CalledProcessError: Command '['./scripts/build.sh', '--offline']' returned non-zero exit status 101.
Traceback (most recent call last):
  File "<stdin>", line 8, in <module>
  File "/data/data/com.termux/files/home/fps-overlay/scripts/m6l_build.py", line 58, in rebuild
    subprocess.run([sys.executable, '-B', '-S', 'scripts/' + command[0], *command[1:]],
    ~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
                   cwd=work, check=True, env=env)
                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/data/data/com.termux/files/usr/lib/python3.14/subprocess.py", line 578, in run
    raise CalledProcessError(retcode, process.args,
                             output=stdout, stderr=stderr)
subprocess.CalledProcessError: Command '['/data/data/com.termux/files/usr/bin/python3', '-B', '-S', 'scripts/m6j_modules.py', '--rebuild']' returned non-zero exit status 1.
exit=1
$ python3 -B -S - <<'PY'
from pathlib import Path
from hashlib import sha256
import sys
sys.path.insert(0,'scripts')
from m6l_build import rebuild
work = Path('target/m6l/rebuilt').resolve()
work.mkdir()
out = rebuild(work)
for item in ('candidate/fps-overlay','candidate/inventory.json','aarch64-linux-android/release/fps-overlay'):
 data=(out/item).read_bytes()
 print(item,sha256(data).hexdigest())
 assert data==(Path('target/m6')/item).read_bytes()
PY
Checked link fixtures and 266 cached headers; rebuilding in isolation
using cached /data/data/com.termux/files/home/fps-overlay/target/m6l/rebuilt/build/full-lib/libgui.so
using cached /data/data/com.termux/files/home/fps-overlay/target/m6l/rebuilt/build/full-lib/libc++.so
using cached /data/data/com.termux/files/home/fps-overlay/target/m6l/rebuilt/build/full-lib/libutils.so
using cached /data/data/com.termux/files/home/fps-overlay/target/m6l/rebuilt/build/full-lib/libui.so
using cached /data/data/com.termux/files/home/fps-overlay/target/m6l/rebuilt/build/full-lib/libbinder.so
using cached /data/data/com.termux/files/home/fps-overlay/target/m6l/rebuilt/build/full-lib/libinput.so
using cached /data/data/com.termux/files/home/fps-overlay/target/m6l/rebuilt/build/full-lib/libnativewindow.so
using cached /data/data/com.termux/files/home/fps-overlay/target/m6l/rebuilt/build/full-lib/libbinder_ndk.so
using cached /data/data/com.termux/files/home/fps-overlay/target/m6l/rebuilt/build/full-lib/liblog.so
cached libs hash-verified against SHA256SUMS
   Compiling libm v0.2.16
   Compiling equivalent v1.0.3
   Compiling foldhash v0.1.5
   Compiling allocator-api2 v0.2.22
   Compiling libc v0.2.191
   Compiling fps-overlay v0.1.0 (/data/data/com.termux/files/home/fps-overlay/target/m6l/rebuilt)
   Compiling hashbrown v0.15.5
   Compiling core_maths v0.1.1
   Compiling ttf-parser v0.25.1
   Compiling fontdue v0.9.5
    Finished `release` profile [optimized] target(s) in 21.08s
fps-overlay: API 30 checked 122 imports ['LIBBINDER_NDK', 'LIBC', 'LIBC_P'], NEEDED=['libdl.so', 'libbinder_ndk.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
libfps_full_v4.so: 189/189 imports verified, input=True, NEEDED=['libgui.so', 'libbinder.so', 'libutils.so', 'libnativewindow.so', 'libc++.so', 'libdl.so', 'libc.so'], 4/16 KiB OK sha256=67ad6539886f829a7f13559e3a1611d026bee05a7348234ae3d6d0caa5359710
libfps_draw_v4.so: 70/70 imports verified, input=False, NEEDED=['libgui.so', 'libutils.so', 'libnativewindow.so', 'libc++.so', 'libdl.so', 'libc.so'], 4/16 KiB OK sha256=73a1009f9ff4bf8caf2ef53b2ec6d1898f6fccb065d14de35d48134aea5e5ad0
libfps_qpr2_v4.so: 87/87 imports verified, input=False, NEEDED=['libgui.so', 'libbinder.so', 'libutils.so', 'libnativewindow.so', 'libc++.so', 'libbinder_ndk.so', 'libdl.so', 'libc.so'], 4/16 KiB OK sha256=58f707af3ba8a1019c2b449b58b9553318a185d990adcee33dfc2d58ee20d05e
fps-overlay: API 30 checked 122 imports ['LIBBINDER_NDK', 'LIBC', 'LIBC_P'], NEEDED=['libdl.so', 'libbinder_ndk.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
target/m6/aarch64-linux-android/release/fps-overlay bytes=1297800 sha256=01d6eda9be90b38b4e967b29fdc2384246bf52a0992533ee347256b144630426
== readelf -d target/m6/compat
  0x0000000000000001 (NEEDED)     Shared library: [libdl.so]
  0x0000000000000001 (NEEDED)     Shared library: [libz.so]
  0x0000000000000001 (NEEDED)     Shared library: [libc.so]
-rwx------. 1 u0_a316 u0_a316 51K Dec 28 00:24 target/m6/compat
== readelf -d target/m6/qpr2-compat
  0x0000000000000001 (NEEDED)     Shared library: [libdl.so]
  0x0000000000000001 (NEEDED)     Shared library: [libz.so]
  0x0000000000000001 (NEEDED)     Shared library: [libc.so]
-rwx------. 1 u0_a316 u0_a316 50K Dec 28 00:24 target/m6/qpr2-compat
API 36 private link fixtures verified. Runtime qualification remains pending.
API 31 libfps_listener_v1.so: 20 imports verified, 4/16 KiB OK sha256=5b26497e10cce831af3908db37bf42c95d48ff97cb488ecf1ac6fd6b14d5a834
API 32 libfps_listener_v1.so: 20 imports verified, 4/16 KiB OK sha256=89cef30fb331de81098c5db55faacfa15d26bbe2f08f1eca0255a6c915a25c26
30 factory.so: 42 imports, 0 expected SDK 36 gaps, no input, 4/16 KiB OK sha256=036740eeff5451466a2fe2db5aaef6a33859b2942bf1f89b83e8902e32d7234d
compat-factory: API 30 checked 45 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
30 libfps_android11_v4.so: 114 imports, 7 expected SDK 36 gaps, no input, 4/16 KiB OK sha256=9cac88da37e311b1aa2e4c798667ceab65be281bf834ab7d2b2fb30fd3de6e23
compat-draw: API 30 checked 45 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 30 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 30 checked 15 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 30 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 30 checked 23 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 30 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 30 checked 24 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 30 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 30 checked 25 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
M6g target/m6/draw/30 manifest sha256=1c8e6e86ff62e739b1d31260c0debd0f02bfd1cfb244b5254d82f7c1cd188998
31 factory.so: 47 imports, 0 expected SDK 36 gaps, no input, 4/16 KiB OK sha256=b3af37bd16edcaf4255b528bcb44dc58e63f25e28cb8a99704103d762b5b17b8
compat-factory: API 30 checked 45 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
31 libfps_android12_v4.so: 119 imports, 6 expected SDK 36 gaps, no input, 4/16 KiB OK sha256=b2f7d512e9b55efbdafaf9c3c2a1b0fadd68a8ef2a3d35c24d6014b8dbb41e54
compat-draw: API 30 checked 45 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 30 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 30 checked 15 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 30 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 30 checked 23 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 30 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 30 checked 24 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 30 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 30 checked 25 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
M6g target/m6/draw/31 manifest sha256=cceefc73defa652008635c64d0847b90b008d1bc123d4594707c145774590299
32 factory.so: 47 imports, 0 expected SDK 36 gaps, no input, 4/16 KiB OK sha256=edb01dfdd9f2ff5665176e906d548ac1c20fa15e09a14854b628b0b47a81c4c4
compat-factory: API 30 checked 45 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
32 libfps_android12l_v4.so: 120 imports, 7 expected SDK 36 gaps, no input, 4/16 KiB OK sha256=9a20167dfc399dae2c8cadc152b0a610859212f3276a2cd60ebe75e415baaf02
compat-draw: API 30 checked 45 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 30 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 30 checked 15 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 30 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 30 checked 23 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 30 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 30 checked 24 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 30 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 30 checked 25 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
M6g target/m6/draw/32 manifest sha256=97f838e80c671a4e24c6879a66241614c3406c69fa9dddcb27d450782cca6fb1
37.0 factory.so: 49 imports, 0 expected SDK 36 gaps, no input, 4/16 KiB OK sha256=3a14ac077d5d7749ebfcf3b3ca4fbbd2518aca7d889d7d4144d0d8338d934bea
compat-factory: API 33 checked 45 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
37.0 libfps_android17_v4.so: 89 imports, 2 expected SDK 36 gaps, no input, 4/16 KiB OK sha256=1768e0a4b49ff2af33a63d223ab3515fea73a7f4474cd13f6e1104cd98a9b97c
compat-draw: API 33 checked 45 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 33 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 33 checked 14 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 33 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 33 checked 22 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 33 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 33 checked 23 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 33 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 33 checked 24 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
M6f target/m6/draw/37.0 manifest sha256=a6d0f3607f8d296ec6bb05aa6875d4dfcca0c80c89533ed55d8c5143eaff9071
37.2 factory.so: 50 imports, 2 expected SDK 36 gaps, no input, 4/16 KiB OK sha256=3c77d24877449d974cca1a56b62097a5b69a415a7d00ae58e9ca566001810ef7
compat-factory: API 33 checked 45 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
37.2 libfps_android17_qpr2_v4.so: 90 imports, 4 expected SDK 36 gaps, no input, 4/16 KiB OK sha256=c99fc5341e847b1f6c68adb1d97bb8ead8f8f0bef61c3ed1c3afd664991aadd7
compat-draw: API 33 checked 45 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 33 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 33 checked 14 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 33 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 33 checked 22 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 33 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 33 checked 23 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 33 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 33 checked 24 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
M6f target/m6/draw/37.2 manifest sha256=6807bcd0a1e3b1429684aeda018118281810dc8caa12b0009adf860ad75ba6d0
libfps_android13_v4.so: 106/110 imports verified; 4 expected absent from link fixtures, input=False, NEEDED=['libgui.so', 'libbinder.so', 'libutils.so', 'libnativewindow.so', 'libc++.so', 'libdl.so', 'libc.so'], 4/16 KiB OK sha256=c67142f0697c8c470f462e4d2844149028ac55da10a82f11e4ee9d2f34592b6f
libfps_android14_v4.so: 90/91 imports verified; 1 expected absent from link fixtures, input=False, NEEDED=['libgui.so', 'libbinder.so', 'libutils.so', 'libnativewindow.so', 'libc++.so', 'libbinder_ndk.so', 'libdl.so', 'libc.so'], 4/16 KiB OK sha256=d06fa3d62a3784d85790ef77ba38c00546781df07aad07a4c4f8305bc683f2b1
libfps_android15_v4.so: 91/91 imports verified, input=False, NEEDED=['libgui.so', 'libbinder.so', 'libutils.so', 'libnativewindow.so', 'libc++.so', 'libbinder_ndk.so', 'libdl.so', 'libc.so'], 4/16 KiB OK sha256=0fa53a8eeedab8eac9cc64a0927d11047bd7792b4ba2e8fe7bddc16701878817
PASS 1 SDK 36.0 libfps_full_v4.so: 189 imports, 0 expected SDK 36 gaps, 4/16 KiB OK sha256=67ad6539886f829a7f13559e3a1611d026bee05a7348234ae3d6d0caa5359710
PASS 2 SDK 36.0 libfps_draw_v4.so: 70 imports, 0 expected SDK 36 gaps, 4/16 KiB OK sha256=73a1009f9ff4bf8caf2ef53b2ec6d1898f6fccb065d14de35d48134aea5e5ad0
PASS 4 SDK 36.1 libfps_qpr2_v4.so: 87 imports, 0 expected SDK 36 gaps, 4/16 KiB OK sha256=58f707af3ba8a1019c2b449b58b9553318a185d990adcee33dfc2d58ee20d05e
PASS 8 SDK 35 libfps_android15_v4.so: 91 imports, 0 expected SDK 36 gaps, 4/16 KiB OK sha256=0fa53a8eeedab8eac9cc64a0927d11047bd7792b4ba2e8fe7bddc16701878817
PASS 16 SDK 34 libfps_android14_v4.so: 91 imports, 1 expected SDK 36 gaps, 4/16 KiB OK sha256=d06fa3d62a3784d85790ef77ba38c00546781df07aad07a4c4f8305bc683f2b1
PASS 32 SDK 33 libfps_android13_v4.so: 110 imports, 4 expected SDK 36 gaps, 4/16 KiB OK sha256=c67142f0697c8c470f462e4d2844149028ac55da10a82f11e4ee9d2f34592b6f
PASS 64 SDK 37.0 libfps_android17_v4.so: 89 imports, 2 expected SDK 36 gaps, 4/16 KiB OK sha256=1768e0a4b49ff2af33a63d223ab3515fea73a7f4474cd13f6e1104cd98a9b97c
PASS 128 SDK 37.2 libfps_android17_qpr2_v4.so: 90 imports, 4 expected SDK 36 gaps, 4/16 KiB OK sha256=c99fc5341e847b1f6c68adb1d97bb8ead8f8f0bef61c3ed1c3afd664991aadd7
PASS 256 SDK 30 libfps_android11_v4.so: 114 imports, 7 expected SDK 36 gaps, 4/16 KiB OK sha256=9cac88da37e311b1aa2e4c798667ceab65be281bf834ab7d2b2fb30fd3de6e23
PASS 512 SDK 31 libfps_android12_v4.so: 119 imports, 6 expected SDK 36 gaps, 4/16 KiB OK sha256=b2f7d512e9b55efbdafaf9c3c2a1b0fadd68a8ef2a3d35c24d6014b8dbb41e54
PASS 1024 SDK 32 libfps_android12l_v4.so: 120 imports, 7 expected SDK 36 gaps, 4/16 KiB OK sha256=9a20167dfc399dae2c8cadc152b0a610859212f3276a2cd60ebe75e415baaf02
PASS 2048 SDK 31 libfps_listener_v1.so: 20 imports, 0 expected SDK 36 gaps, 4/16 KiB OK sha256=5b26497e10cce831af3908db37bf42c95d48ff97cb488ecf1ac6fd6b14d5a834
PASS 4096 SDK 32 libfps_listener_v1.so: 20 imports, 0 expected SDK 36 gaps, 4/16 KiB OK sha256=89cef30fb331de81098c5db55faacfa15d26bbe2f08f1eca0255a6c915a25c26
launcher: API 30 checked 122 imports ['LIBBINDER_NDK', 'LIBC', 'LIBC_P'], NEEDED=['libdl.so', 'libbinder_ndk.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
fps-overlay: API 30 checked 122 imports ['LIBBINDER_NDK', 'LIBC', 'LIBC_P'], NEEDED=['libdl.so', 'libbinder_ndk.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
fps-overlay bytes=1892376 sha256=37649d5c08631282323085578d97a1885b203743f5ffa7f0c0ebbd4ee2dfb846
inventory.json bytes=70823 sha256=102eb3fc2bb0827e8ceec7a69aa5411cc2fa66ad9dbae5b550c791fcffa566b5
   1 SDK 36.0 full     profile-or-experimental imports=189 fixtureGaps=0
   2 SDK 36.0 draw     profile-or-experimental imports=70 fixtureGaps=0
   4 SDK 36.1 draw     experimental            imports=87 fixtureGaps=0
   8 SDK 35   draw     offline                 imports=91 fixtureGaps=0
  16 SDK 34   draw     offline                 imports=91 fixtureGaps=1
  32 SDK 33   draw     offline                 imports=110 fixtureGaps=4
  64 SDK 37.0 draw     offline                 imports=89 fixtureGaps=2
 128 SDK 37.2 draw     offline                 imports=90 fixtureGaps=4
 256 SDK 30   draw     offline                 imports=114 fixtureGaps=7
 512 SDK 31   draw     offline                 imports=119 fixtureGaps=6
1024 SDK 32   draw     offline                 imports=120 fixtureGaps=7
2048 SDK 31   listener offline                 imports=20 fixtureGaps=0
4096 SDK 32   listener offline                 imports=20 fixtureGaps=0
PASS FPSPACK2 candidate and matching FPSPACK1 rollback; no qualification
candidate/fps-overlay 37649d5c08631282323085578d97a1885b203743f5ffa7f0c0ebbd4ee2dfb846
Traceback (most recent call last):
  File "<stdin>", line 12, in <module>
AssertionError
exit=1
$ python3 -B -S - <<'PY'
from pathlib import Path
import json
original, rebuild = [json.loads((Path(base)/'candidate/inventory.json').read_text()) for base in ('target/m6','target/m6l/rebuilt/target/m6')]
print('differing fields:',[k for k in original if original[k]!=rebuild[k]])
print('matching modules:',sum(a==b for a,b in zip(original['modules'],rebuild['modules'])))
PY
differing fields: ['launcher_sha256', 'sha256']
matching modules: 13
exit=0
$ python3 -B -S - <<'PY'
from pathlib import Path
import subprocess,os,hashlib
p=Path('target/m6l/preview').resolve()
import shutil
shutil.copyfile('src/input.rs',p/'src/input.rs')
env=dict(os.environ,RUSTFLAGS=f'--remap-path-prefix={p}={Path.cwd()}',CARGO_TARGET_AARCH64_LINUX_ANDROID_LINKER=str(p/'scripts/cc-ndk.sh'))
subprocess.run(['cargo','build','--offline','--locked','--release','--target','aarch64-linux-android','--target-dir','target/m6/launcher'],cwd=p,env=env,check=True)
launcher=Path('target/m6/launcher/aarch64-linux-android/release/fps-overlay')
print('rebuilt launcher',hashlib.sha256((p/launcher).read_bytes()).hexdigest())
assert (p/launcher).read_bytes()==launcher.read_bytes()
PY
   Compiling fps-overlay v0.1.0 (/data/data/com.termux/files/home/fps-overlay/target/m6l/preview)
    Finished `release` profile [optimized] target(s) in 9.70s
rebuilt launcher a7de2379ba88f18aaa2a3e9eceb721017f59ec99d7b9bbee647dd06aed94049b
Traceback (most recent call last):
  File "<stdin>", line 10, in <module>
AssertionError
exit=1
$ python3 -B -S - <<'PY'
from pathlib import Path
import subprocess,os,hashlib
p=Path('target/m6l/preview').resolve()
raw=subprocess.check_output(['git','show','HEAD:src/input.rs'])
(p/'src/input.rs').write_bytes(raw.replace(b'drop(receiver);', b'assert_eq!(unsafe { libc::shutdown(receiver.as_raw_fd(), libc::SHUT_RDWR) }, 0);'))
env=dict(os.environ,RUSTFLAGS=f'--remap-path-prefix={p}={Path.cwd()}',CARGO_TARGET_AARCH64_LINUX_ANDROID_LINKER=str(p/'scripts/cc-ndk.sh'))
subprocess.run(['cargo','build','--offline','--locked','--release','--target','aarch64-linux-android','--target-dir','target/m6/launcher'],cwd=p,env=env,check=True)
launcher=Path('target/m6/launcher/aarch64-linux-android/release/fps-overlay')
print('rebuilt launcher',hashlib.sha256((p/launcher).read_bytes()).hexdigest())
assert (p/launcher).read_bytes()==launcher.read_bytes()
PY
   Compiling fps-overlay v0.1.0 (/data/data/com.termux/files/home/fps-overlay/target/m6l/preview)
    Finished `release` profile [optimized] target(s) in 8.86s
rebuilt launcher 0d88c8e3e311a9238dfdba6ac8e570c9c62c99351932fc491e170458abd7fa16
Traceback (most recent call last):
  File "<stdin>", line 10, in <module>
AssertionError
exit=1
$ python3 -B -S - <<'PY'
from pathlib import Path
import subprocess,os,hashlib
p=Path('target/m6l/preview').resolve()
import shutil
shutil.copyfile('src/input.rs',p/'src/input.rs')
env=dict(os.environ,RUSTFLAGS=f'--remap-path-prefix={p}={Path.cwd()}',CARGO_TARGET_AARCH64_LINUX_ANDROID_LINKER=str(p/'scripts/cc-ndk.sh'))
subprocess.run(['cargo','build','--offline','--locked','--release','--target','aarch64-linux-android','--target-dir','target/m6/launcher'],cwd=p,env=env,check=True)
launcher=Path('target/m6/launcher/aarch64-linux-android/release/fps-overlay')
print('rebuilt launcher',hashlib.sha256((p/launcher).read_bytes()).hexdigest())
assert (p/launcher).read_bytes()==launcher.read_bytes()
PY
   Compiling fps-overlay v0.1.0 (/data/data/com.termux/files/home/fps-overlay/target/m6l/preview)
    Finished `release` profile [optimized] target(s) in 10.22s
rebuilt launcher 381c56ec2adcc311b86188cba85070e3eb60655b44d1fdc5aba154918523d503
exit=0
$ cargo test --offline --locked --target-dir target/m6/launcher --target aarch64-linux-android
   Compiling fps-overlay v0.1.0 (/data/data/com.termux/files/home/fps-overlay)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 4.06s
     Running unittests src/main.rs (target/m6/launcher/aarch64-linux-android/debug/deps/fps_overlay-c7f87e9423e6a9df)

running 122 tests
test binder::surface_flinger::tests::death_fixture ... ignored, use tests/m6d_listener.py: requires the isolated native fixture
test binder::surface_flinger::tests::native_fixture ... ignored, use tests/m6d_listener.py: requires the isolated native fixture
test binder::surface_flinger::tests::supervised_fixture ... ignored, use tests/m6j_listener.py: checked local fixture, no platform service
test backend::tests::qualification_is_exact_and_experiments_stop_at_sdk_boundary ... ok
test binder::surface_flinger::tests::rejects_bad_tables_and_unsupported_devices_before_service_lookup ... ok
test binder::tests::exception_outcome_mapping ... ok
test binder::tests::bounded_status_and_truncated_focus_replies ... ok
test binder::tests::focus_and_window_attach_only_to_their_own_services ... ok
test binder::tests::focused_child_selection ... ok
test binder::tests::fps_callback_owns_immutable_userdata_until_last_reference ... ok
test binder::tests::parse_child_tasks_rejects_structural_garbage ... ok
test binder::tests::parse_child_tasks_structured ... ok
test binder::tests::unavailable_binder_keeps_focus_fallback_and_disables_transactions ... ok
test binder::tests::missing_live_helpers_disable_the_client ... ok
test backend::probe::tests::unknown_exit_status_stops_selection ... ok
test dispatcher::tests::removal_distinguishes_other_identifiers_from_renamed_layers ... ok
test binder::tests::parcel_bounds_reject_impossible_or_misaligned_offsets ... ok
test dispatcher::tests::versioned_dispatcher_requires_both_live_lists_and_one_exact_owner ... ok
test dumpsys::tests::captured_markers_are_independent ... ok
test dumpsys::tests::malformed_or_conflicting_evidence_invalidates_the_snapshot ... ok
test dumpsys::tests::never_returns_a_partial_or_denied_result ... ok
test dumpsys::tests::rejects_wrong_or_unattributed_display ... ok
test dumpsys::tests::simultaneous_resumes_need_a_unique_focused_leaf ... ok
test dumpsys::tests::stack_and_root_task_dumps_keep_the_resumed_child ... ok
test fps::fmt_tests::fps_stats_and_focus_reset ... ok
test dispatcher::tests::require_one_matching_window_and_responsive_channel ... ok
test fps::fmt_tests::half_up_ties ... ok
test input::replay::both_finished_formats_survive_short_writes ... ok
test fps::fmt_tests::integer_rounding ... ok
test input::replay::dispatch_and_consumer_message_contracts ... ok
test input::replay::do_not_guess_the_wire_or_change_bases_mid_gesture ... ok
test input::replay::malformed_secondary_pointer_cannot_pin_a_layout ... ok
test dumpsys::command::tests::reject_overflow_instead_of_parsing_a_valid_prefix ... ok
test input::tests::ack_layout ... ok
test input::replay::motion_lengths_counts_and_actions ... ok
test input::replay::raw_rotations_follow_the_selected_wire ... ok
test input::tests::ack_queue_survives_real_seqpacket_backpressure ... ok
test input::tests::aosp_pointer_base_168 ... ok
test input::tests::backpressure_cannot_extend_deadline_or_grow_queue ... ok
test input::tests::golden_landscape ... ok
test input::tests::golden_reverse_landscape ... ok
test input::tests::multi_pointer_selection ... ok
test input::tests::rejects_duplicate_ids_and_unsupported_fixed_body ... ok
test input::tests::golden_portrait ... ok
test input::tests::rejects_nonfinite_coords ... ok
test input::tests::ack_queue_retains_packets_until_whole_send_succeeds ... ok
test backend::probe::tests::timeout_and_cancellation_kill_reap_and_check_input_even_after_stdout_eof ... ok
test layer::identity::tests::a_second_buffer_needs_no_window_metadata_to_be_ambiguous ... ok
test input::tests::rejects_incomplete_records_and_invalid_pointer_counts ... ok
test layer::identity::tests::blast_focus_is_on_child_below_leaf_task ... ok
test backend::probe::tests::an_open_writer_cannot_block_or_certify_a_reply_after_exit ... ok
test input::tests::validate_every_pointer_and_action_on_both_layouts ... ok
test layer::identity::tests::exact_name_is_not_identity ... ok
test input::tests::rejects_truncated_and_nonmotion ... ok
test layer::identity::tests::reject_overlay_system_hidden_or_unfocused_content ... ok
test layer::identity::tests::require_unique_identity_and_primary_focus_across_entire_snapshot ... ok
test layer::timing::tests::idle_expires_anchor_and_stale_pending_transitions ... ok
test layer::timing::tests::fence_endpoints_count_latches_across_variable_refresh_once ... ok
test layer::timing::tests::no_fence_evidence_no_sample_even_at_regular_intervals ... ok
test layer::tests::bracketed_latency_requires_stable_layer_and_unbroken_evidence ... ok
test layer::timing::tests::ring_wrap_retains_a_unique_pivot_and_stable_ready_values ... ok
test layer_metric_is_explicit_and_cannot_be_hidden_or_simulated ... ok
test layer::timing::tests::replacement_invalid_gaps_and_unstable_fields_cannot_make_endpoints ... ok
test live::tests::delayed_fps_samples_cannot_cross_registrations ... ok
test layer::timing::tests::require_one_complete_well_formed_history ... ok
test live::tests::denied_optional_sources_are_latched_across_reconnects ... ok
test live::tests::late_dump_cannot_override_new_focus_or_a_reconnected_session ... ok
test live::tests::layer_readings_never_cross_layer_or_focus_generations ... ok
test live::tests::failed_unregister_retains_ownership_but_rejects_samples_until_retry ... ok
test live::tests::idle_expires_current_value_only_and_rejects_stale_or_invalid_timestamps ... ok
test live::tests::malformed_registration_is_retired_before_retarget_and_shutdown_is_idempotent ... ok
test live::tests::measurement_requires_both_focus_and_a_current_sample ... ok
test live::tests::missing_provider_keeps_listener_and_asynchronous_dump_independent ... ok
test live::tests::missing_optional_methods_use_polling_and_clear_lost_focus ... ok
test live::tests::listener_gain_that_triggered_failed_removal_is_retried_without_a_snapshot ... ok
test live::tests::provider_recovers_without_tearing_down_focus_or_accepting_an_old_source ... ok
test live::tests::permanent_denial_does_not_retry_on_timer_focus_or_service_death ... ok
test live::tests::new_listener_gain_during_removal_backoff_survives_without_snapshot_access ... ok
test live::tests::removal_denial_permanently_disables_only_the_provider ... ok
test backend::probe::tests::failed_full_trial_requires_removal_after_death_before_retry ... ok
test live::tests::stale_task_reseeds_and_retries_same_focus_after_backoff ... ok
test live::tests::provider_retry_does_not_accept_a_pre_restart_snapshot ... ok
test dumpsys::command::tests::deadline_bounds_both_blocked_stdout_and_a_child_alive_after_eof ... ok
test live::tests::unavailable_and_unbundled_sources_do_not_start_a_live_session ... ok
test live::tests::service_death_bounds_backoff_and_invalidates_all_old_events ... ok
test model::tests::multi_pointer_active_only ... ok
test live::tests::transient_focus_lookup_miss_polls_during_backoff_then_subscribes ... ok
test live::tests::superseded_dump_latches_permission_denial_but_not_task ... ok
test model::tests::rotation_recovers_overlay_without_a_touch ... ok
test model::tests::slop_diagonal_exact ... ok
test model::tests::clamp_edges ... ok
test model::tests::nonfinite_state_rejected_and_clamped ... ok
test model::tests::slop_boundary ... ok
test model::tests::tap_without_drag ... ok
test registry::tests::source_does_not_depend_on_graphics_or_guess_at_a_neighbor ... ok
test render::tests::circle_corners_transparent_center_opaque ... ok
test layer::identity::tests::reject_damage_and_unbounded_or_inconsistent_trees ... ok
test terminal_cli ... ok
test tests::cli_help_is_flag_token_not_value ... ok
test tests::cli_rejects_nonfinite_and_huge_hold ... ok
test tests::cli_spec_flags ... ok
test tests::cli_verbose_flag ... ok
test tests::fps_color_rgba_byte_order ... ok
test tests::passive_cli_needs_no_loaded_shim ... ok
test tests::poll_timeout_exact_not_capped ... ok
test tests::pollhup_on_socketpair_peer_close ... ok
test tests::synthetic_timer_ignores_expired_binder_timers ... ok
test tests::wake_eventfd_is_valid ... ok
test render::tests::premultiplied_alpha_scales_rgb ... ok
test tests::cli_edge_cases_exit2 ... ok
test model::tests::failed_rename_removes_only_our_temp_file ... ok
test tests::window_info_profile_table ... ok
test tests::wm_density_prefers_override ... ok
test touch::tests::mouse_and_pen_hover_neither_break_a_drag_nor_choose_its_layout ... ok
test touch::tests::down_after_rotation_validates_against_new_bounds_and_pins_layout ... ok
test touch::tests::seqpacket_drag_cancel_and_malformed_input ... ok
test touch::tests::timeline_gets_no_reply_and_invalid_dispatch_cancels_drag ... ok
test touch::tests::all_wires_keep_reply_order_and_receipt_time_across_backpressure ... ok
test render::tests::pill_corners_transparent_center_opaque ... ok
test model::tests::state_roundtrip_atomic ... ok
test backend::probe::tests::exact_reply_and_successful_exit_must_agree_with_candidate ... ok
test layer::tests::worker_discards_history_after_retarget_and_stops_after_denial ... ok

test result: ok. 119 passed; 0 failed; 3 ignored; 0 measured; 0 filtered out; finished in 0.50s

exit=0
$ rustfmt --edition 2021 --check src/input.rs
exit=0
```

</details>

### Installed Infinix baseline

The installed executable and launcher still matched their expected hashes. Status 1 meant stopped.

```text
$ adb devices
List of devices attached
emulator-5554	device

exit=0
$ ANDROID_SERIAL=emulator-5554 adb get-serialno
emulator-5554
exit=0
$ adb -s emulator-5554 shell sha256sum /data/local/tmp/fps-overlay /data/local/tmp/fps_overlay.sh
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/fps-overlay
2da707160c607b743adfdb282ed63faa79398d9dca0e0b4a7572d257548025f1  /data/local/tmp/fps_overlay.sh
exit=0
$ adb -s emulator-5554 shell /data/local/tmp/fps-overlay --compat
mode=passive sdk=36 fingerprint=Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys qualified=true page=4096 sdk_full=36.0
package=2 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=true
inventory=13 eligibleMask=7 offlineMask=8184
registry=1 provider=window_manager metric=task_fps cpu=arm64-v8a
candidate=full attestation=ok elf=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
candidate=draw attestation=ok elf=arm64-v8a ids=pinned exports=69 libgui.so=fef25475422c7dc24210d3a914952695 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
exit=0
$ ANDROID_SERIAL=emulator-5554 scripts/run_adb.sh --status
not running
exit=1
```

### Clean export and standalone release

A clean Git index export of the M6l build, installer and release guide had no target directory. Only pinned device link libraries and header inputs were copied in. The full build ran independently from packaging the original M6k artifacts. The resulting directories matched including the ZIP, guide, installer and checksums. The host release test covers damaged or mixed files and passive inspection after extraction.

<details>
<summary>Transcript 4 · 224 lines</summary>

```text
$ git checkout-index --all --prefix=target/m6l/checkout/
exit=0
$ python3 -B -S - <<'PY'
from pathlib import Path
import sys,shutil
sys.path.insert(0,'scripts')
from m6l_build import ROOT,headers
checkout=ROOT/'target/m6l/checkout'
files=[*headers(),*(ROOT/'build/full-lib').glob('*.so')]
for path in files:
 dest=checkout/path.relative_to(ROOT)
 assert not dest.exists()
 dest.parent.mkdir(parents=True,exist_ok=True)
 shutil.copyfile(path,dest)
print(len(files),'cached inputs, existing target directory:',(checkout/'target').exists())
PY
275 cached inputs, existing target directory: False
exit=0
$ python3 -B -S target/m6l/checkout/scripts/release.py
Checked link fixtures and 266 cached headers; rebuilding in isolation
using cached /data/data/com.termux/files/home/fps-overlay/target/m6l/checkout/target/releases/tmp35sacjne/build/full-lib/libgui.so
using cached /data/data/com.termux/files/home/fps-overlay/target/m6l/checkout/target/releases/tmp35sacjne/build/full-lib/libc++.so
using cached /data/data/com.termux/files/home/fps-overlay/target/m6l/checkout/target/releases/tmp35sacjne/build/full-lib/libutils.so
using cached /data/data/com.termux/files/home/fps-overlay/target/m6l/checkout/target/releases/tmp35sacjne/build/full-lib/libui.so
using cached /data/data/com.termux/files/home/fps-overlay/target/m6l/checkout/target/releases/tmp35sacjne/build/full-lib/libbinder.so
using cached /data/data/com.termux/files/home/fps-overlay/target/m6l/checkout/target/releases/tmp35sacjne/build/full-lib/libinput.so
using cached /data/data/com.termux/files/home/fps-overlay/target/m6l/checkout/target/releases/tmp35sacjne/build/full-lib/libnativewindow.so
using cached /data/data/com.termux/files/home/fps-overlay/target/m6l/checkout/target/releases/tmp35sacjne/build/full-lib/libbinder_ndk.so
using cached /data/data/com.termux/files/home/fps-overlay/target/m6l/checkout/target/releases/tmp35sacjne/build/full-lib/liblog.so
cached libs hash-verified against SHA256SUMS
   Compiling libm v0.2.16
   Compiling equivalent v1.0.3
   Compiling libc v0.2.191
   Compiling allocator-api2 v0.2.22
   Compiling foldhash v0.1.5
   Compiling fps-overlay v0.1.0 (/data/data/com.termux/files/home/fps-overlay/target/m6l/checkout/target/releases/tmp35sacjne)
   Compiling hashbrown v0.15.5
   Compiling core_maths v0.1.1
   Compiling ttf-parser v0.25.1
   Compiling fontdue v0.9.5
    Finished `release` profile [optimized] target(s) in 15.00s
fps-overlay: API 30 checked 122 imports ['LIBBINDER_NDK', 'LIBC', 'LIBC_P'], NEEDED=['libdl.so', 'libbinder_ndk.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
libfps_full_v4.so: 189/189 imports verified, input=True, NEEDED=['libgui.so', 'libbinder.so', 'libutils.so', 'libnativewindow.so', 'libc++.so', 'libdl.so', 'libc.so'], 4/16 KiB OK sha256=67ad6539886f829a7f13559e3a1611d026bee05a7348234ae3d6d0caa5359710
libfps_draw_v4.so: 70/70 imports verified, input=False, NEEDED=['libgui.so', 'libutils.so', 'libnativewindow.so', 'libc++.so', 'libdl.so', 'libc.so'], 4/16 KiB OK sha256=73a1009f9ff4bf8caf2ef53b2ec6d1898f6fccb065d14de35d48134aea5e5ad0
libfps_qpr2_v4.so: 87/87 imports verified, input=False, NEEDED=['libgui.so', 'libbinder.so', 'libutils.so', 'libnativewindow.so', 'libc++.so', 'libbinder_ndk.so', 'libdl.so', 'libc.so'], 4/16 KiB OK sha256=58f707af3ba8a1019c2b449b58b9553318a185d990adcee33dfc2d58ee20d05e
fps-overlay: API 30 checked 122 imports ['LIBBINDER_NDK', 'LIBC', 'LIBC_P'], NEEDED=['libdl.so', 'libbinder_ndk.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
target/m6/aarch64-linux-android/release/fps-overlay bytes=1297800 sha256=726a17639f889441214ed1f78ec4346b2a6b73535b9668b499d8bddc54f7428a
== readelf -d target/m6/compat
  0x0000000000000001 (NEEDED)     Shared library: [libdl.so]
  0x0000000000000001 (NEEDED)     Shared library: [libz.so]
  0x0000000000000001 (NEEDED)     Shared library: [libc.so]
-rwx------. 1 u0_a316 u0_a316 51K Dec 28 00:28 target/m6/compat
== readelf -d target/m6/qpr2-compat
  0x0000000000000001 (NEEDED)     Shared library: [libdl.so]
  0x0000000000000001 (NEEDED)     Shared library: [libz.so]
  0x0000000000000001 (NEEDED)     Shared library: [libc.so]
-rwx------. 1 u0_a316 u0_a316 50K Dec 28 00:28 target/m6/qpr2-compat
API 36 private link fixtures verified. Runtime qualification remains pending.
API 31 libfps_listener_v1.so: 20 imports verified, 4/16 KiB OK sha256=5b26497e10cce831af3908db37bf42c95d48ff97cb488ecf1ac6fd6b14d5a834
API 32 libfps_listener_v1.so: 20 imports verified, 4/16 KiB OK sha256=89cef30fb331de81098c5db55faacfa15d26bbe2f08f1eca0255a6c915a25c26
30 factory.so: 42 imports, 0 expected SDK 36 gaps, no input, 4/16 KiB OK sha256=036740eeff5451466a2fe2db5aaef6a33859b2942bf1f89b83e8902e32d7234d
compat-factory: API 30 checked 45 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
30 libfps_android11_v4.so: 114 imports, 7 expected SDK 36 gaps, no input, 4/16 KiB OK sha256=9cac88da37e311b1aa2e4c798667ceab65be281bf834ab7d2b2fb30fd3de6e23
compat-draw: API 30 checked 45 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 30 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 30 checked 15 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 30 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 30 checked 23 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 30 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 30 checked 24 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 30 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 30 checked 25 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
M6g target/m6/draw/30 manifest sha256=1c8e6e86ff62e739b1d31260c0debd0f02bfd1cfb244b5254d82f7c1cd188998
31 factory.so: 47 imports, 0 expected SDK 36 gaps, no input, 4/16 KiB OK sha256=b3af37bd16edcaf4255b528bcb44dc58e63f25e28cb8a99704103d762b5b17b8
compat-factory: API 30 checked 45 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
31 libfps_android12_v4.so: 119 imports, 6 expected SDK 36 gaps, no input, 4/16 KiB OK sha256=b2f7d512e9b55efbdafaf9c3c2a1b0fadd68a8ef2a3d35c24d6014b8dbb41e54
compat-draw: API 30 checked 45 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 30 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 30 checked 15 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 30 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 30 checked 23 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 30 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 30 checked 24 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 30 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 30 checked 25 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
M6g target/m6/draw/31 manifest sha256=cceefc73defa652008635c64d0847b90b008d1bc123d4594707c145774590299
32 factory.so: 47 imports, 0 expected SDK 36 gaps, no input, 4/16 KiB OK sha256=edb01dfdd9f2ff5665176e906d548ac1c20fa15e09a14854b628b0b47a81c4c4
compat-factory: API 30 checked 45 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
32 libfps_android12l_v4.so: 120 imports, 7 expected SDK 36 gaps, no input, 4/16 KiB OK sha256=9a20167dfc399dae2c8cadc152b0a610859212f3276a2cd60ebe75e415baaf02
compat-draw: API 30 checked 45 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 30 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 30 checked 15 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 30 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 30 checked 23 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 30 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 30 checked 24 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 30 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 30 checked 25 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
M6g target/m6/draw/32 manifest sha256=97f838e80c671a4e24c6879a66241614c3406c69fa9dddcb27d450782cca6fb1
37.0 factory.so: 49 imports, 0 expected SDK 36 gaps, no input, 4/16 KiB OK sha256=3a14ac077d5d7749ebfcf3b3ca4fbbd2518aca7d889d7d4144d0d8338d934bea
compat-factory: API 33 checked 45 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
37.0 libfps_android17_v4.so: 89 imports, 2 expected SDK 36 gaps, no input, 4/16 KiB OK sha256=1768e0a4b49ff2af33a63d223ab3515fea73a7f4474cd13f6e1104cd98a9b97c
compat-draw: API 33 checked 45 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 33 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 33 checked 14 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 33 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 33 checked 22 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 33 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 33 checked 23 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 33 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 33 checked 24 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
M6f target/m6/draw/37.0 manifest sha256=a6d0f3607f8d296ec6bb05aa6875d4dfcca0c80c89533ed55d8c5143eaff9071
37.2 factory.so: 50 imports, 2 expected SDK 36 gaps, no input, 4/16 KiB OK sha256=3c77d24877449d974cca1a56b62097a5b69a415a7d00ae58e9ca566001810ef7
compat-factory: API 33 checked 45 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
37.2 libfps_android17_qpr2_v4.so: 90 imports, 4 expected SDK 36 gaps, no input, 4/16 KiB OK sha256=c99fc5341e847b1f6c68adb1d97bb8ead8f8f0bef61c3ed1c3afd664991aadd7
compat-draw: API 33 checked 45 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 33 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 33 checked 14 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 33 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 33 checked 22 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 33 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 33 checked 23 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 33 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 33 checked 24 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
M6f target/m6/draw/37.2 manifest sha256=6807bcd0a1e3b1429684aeda018118281810dc8caa12b0009adf860ad75ba6d0
libfps_android13_v4.so: 106/110 imports verified; 4 expected absent from link fixtures, input=False, NEEDED=['libgui.so', 'libbinder.so', 'libutils.so', 'libnativewindow.so', 'libc++.so', 'libdl.so', 'libc.so'], 4/16 KiB OK sha256=c67142f0697c8c470f462e4d2844149028ac55da10a82f11e4ee9d2f34592b6f
libfps_android14_v4.so: 90/91 imports verified; 1 expected absent from link fixtures, input=False, NEEDED=['libgui.so', 'libbinder.so', 'libutils.so', 'libnativewindow.so', 'libc++.so', 'libbinder_ndk.so', 'libdl.so', 'libc.so'], 4/16 KiB OK sha256=d06fa3d62a3784d85790ef77ba38c00546781df07aad07a4c4f8305bc683f2b1
libfps_android15_v4.so: 91/91 imports verified, input=False, NEEDED=['libgui.so', 'libbinder.so', 'libutils.so', 'libnativewindow.so', 'libc++.so', 'libbinder_ndk.so', 'libdl.so', 'libc.so'], 4/16 KiB OK sha256=0fa53a8eeedab8eac9cc64a0927d11047bd7792b4ba2e8fe7bddc16701878817
PASS 1 SDK 36.0 libfps_full_v4.so: 189 imports, 0 expected SDK 36 gaps, 4/16 KiB OK sha256=67ad6539886f829a7f13559e3a1611d026bee05a7348234ae3d6d0caa5359710
PASS 2 SDK 36.0 libfps_draw_v4.so: 70 imports, 0 expected SDK 36 gaps, 4/16 KiB OK sha256=73a1009f9ff4bf8caf2ef53b2ec6d1898f6fccb065d14de35d48134aea5e5ad0
PASS 4 SDK 36.1 libfps_qpr2_v4.so: 87 imports, 0 expected SDK 36 gaps, 4/16 KiB OK sha256=58f707af3ba8a1019c2b449b58b9553318a185d990adcee33dfc2d58ee20d05e
PASS 8 SDK 35 libfps_android15_v4.so: 91 imports, 0 expected SDK 36 gaps, 4/16 KiB OK sha256=0fa53a8eeedab8eac9cc64a0927d11047bd7792b4ba2e8fe7bddc16701878817
PASS 16 SDK 34 libfps_android14_v4.so: 91 imports, 1 expected SDK 36 gaps, 4/16 KiB OK sha256=d06fa3d62a3784d85790ef77ba38c00546781df07aad07a4c4f8305bc683f2b1
PASS 32 SDK 33 libfps_android13_v4.so: 110 imports, 4 expected SDK 36 gaps, 4/16 KiB OK sha256=c67142f0697c8c470f462e4d2844149028ac55da10a82f11e4ee9d2f34592b6f
PASS 64 SDK 37.0 libfps_android17_v4.so: 89 imports, 2 expected SDK 36 gaps, 4/16 KiB OK sha256=1768e0a4b49ff2af33a63d223ab3515fea73a7f4474cd13f6e1104cd98a9b97c
PASS 128 SDK 37.2 libfps_android17_qpr2_v4.so: 90 imports, 4 expected SDK 36 gaps, 4/16 KiB OK sha256=c99fc5341e847b1f6c68adb1d97bb8ead8f8f0bef61c3ed1c3afd664991aadd7
PASS 256 SDK 30 libfps_android11_v4.so: 114 imports, 7 expected SDK 36 gaps, 4/16 KiB OK sha256=9cac88da37e311b1aa2e4c798667ceab65be281bf834ab7d2b2fb30fd3de6e23
PASS 512 SDK 31 libfps_android12_v4.so: 119 imports, 6 expected SDK 36 gaps, 4/16 KiB OK sha256=b2f7d512e9b55efbdafaf9c3c2a1b0fadd68a8ef2a3d35c24d6014b8dbb41e54
PASS 1024 SDK 32 libfps_android12l_v4.so: 120 imports, 7 expected SDK 36 gaps, 4/16 KiB OK sha256=9a20167dfc399dae2c8cadc152b0a610859212f3276a2cd60ebe75e415baaf02
PASS 2048 SDK 31 libfps_listener_v1.so: 20 imports, 0 expected SDK 36 gaps, 4/16 KiB OK sha256=5b26497e10cce831af3908db37bf42c95d48ff97cb488ecf1ac6fd6b14d5a834
PASS 4096 SDK 32 libfps_listener_v1.so: 20 imports, 0 expected SDK 36 gaps, 4/16 KiB OK sha256=89cef30fb331de81098c5db55faacfa15d26bbe2f08f1eca0255a6c915a25c26
launcher: API 30 checked 122 imports ['LIBBINDER_NDK', 'LIBC', 'LIBC_P'], NEEDED=['libdl.so', 'libbinder_ndk.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
fps-overlay: API 30 checked 122 imports ['LIBBINDER_NDK', 'LIBC', 'LIBC_P'], NEEDED=['libdl.so', 'libbinder_ndk.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
fps-overlay bytes=1892376 sha256=9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324
inventory.json bytes=70823 sha256=9e3f20310ddb9c0536b5fb0ccef4187ee71f0ea4dd5c825f8a3ff7f532a3a4cf
   1 SDK 36.0 full     profile-or-experimental imports=189 fixtureGaps=0
   2 SDK 36.0 draw     profile-or-experimental imports=70 fixtureGaps=0
   4 SDK 36.1 draw     experimental            imports=87 fixtureGaps=0
   8 SDK 35   draw     offline                 imports=91 fixtureGaps=0
  16 SDK 34   draw     offline                 imports=91 fixtureGaps=1
  32 SDK 33   draw     offline                 imports=110 fixtureGaps=4
  64 SDK 37.0 draw     offline                 imports=89 fixtureGaps=2
 128 SDK 37.2 draw     offline                 imports=90 fixtureGaps=4
 256 SDK 30   draw     offline                 imports=114 fixtureGaps=7
 512 SDK 31   draw     offline                 imports=119 fixtureGaps=6
1024 SDK 32   draw     offline                 imports=120 fixtureGaps=7
2048 SDK 31   listener offline                 imports=20 fixtureGaps=0
4096 SDK 32   listener offline                 imports=20 fixtureGaps=0
PASS FPSPACK2 candidate and matching FPSPACK1 rollback; no qualification
PASS fps-overlay-0.1.0-m6k-arm64: M6k executable, matching v1 rollback, inventory and checksums
ea3ac30b894b332566f19f049e761021773757fc4b52e1f81126de932e2db30f  fps-overlay-0.1.0-m6k-arm64.zip
Release: /data/data/com.termux/files/home/fps-overlay/target/m6l/checkout/target/releases/fps-overlay-0.1.0-m6k-arm64
exit=0
$ python3 -B -S - <<'PY'
import sys
sys.path.insert(0, 'scripts')
from release import ARCHIVE, ROOT, RELEASE, OUTPUT, package, publish
original = ROOT / 'target/m6'
files = package(original/'candidate/fps-overlay',original/RELEASE,original/'candidate/inventory.json')
OUTPUT.parent.mkdir(parents=True,exist_ok=True)
publish(OUTPUT, files)
print(files[ARCHIVE+'.sha256'].decode(),files['SHA256SUMS'].decode(),sep='',end='')
PY
ea3ac30b894b332566f19f049e761021773757fc4b52e1f81126de932e2db30f  fps-overlay-0.1.0-m6k-arm64.zip
23c825b167e74297bc54388a2282e9250a546d26d4bd9bebee6c2deb144bfc93  README.md
c2010de533869a3f35e40fe704d5c99f3e79480d4411c8084e1075c9d036e8d1  THIRD-PARTY.txt
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  fps-overlay
726a17639f889441214ed1f78ec4346b2a6b73535b9668b499d8bddc54f7428a  fps-overlay-v1
2da707160c607b743adfdb282ed63faa79398d9dca0e0b4a7572d257548025f1  fps_overlay.sh
faba87df58f86dafdd663b2e57a9651d8b5c5d5aa085be1a32138b564723eed7  install.sh
9e3f20310ddb9c0536b5fb0ccef4187ee71f0ea4dd5c825f8a3ff7f532a3a4cf  inventory.json
exit=0
$ python3 -B -S scripts/release.py --check
PASS fps-overlay-0.1.0-m6k-arm64: M6k executable, matching v1 rollback, inventory and checksums
ea3ac30b894b332566f19f049e761021773757fc4b52e1f81126de932e2db30f  fps-overlay-0.1.0-m6k-arm64.zip
Release: /data/data/com.termux/files/home/fps-overlay/target/releases/fps-overlay-0.1.0-m6k-arm64
exit=0
$ python3 -B -S tests/m6l_release.py
fps-overlay-0.1.0-m6k-arm64.zip: OK
README.md: OK
THIRD-PARTY.txt: OK
fps-overlay: OK
fps-overlay-v1: OK
fps_overlay.sh: OK
install.sh: OK
inventory.json: OK
PASS extracted v2 and rollback passive inspection
PASS reproducible ZIP; shortened executable, rollback and inventory rejected
PASS extra files and modified installer prevent reuse; prior archive preserved
exit=0
$ diff -qr target/releases/fps-overlay-0.1.0-m6k-arm64 target/m6l/checkout/target/releases/fps-overlay-0.1.0-m6k-arm64
exit=0
$ ls -lh target/releases/fps-overlay-0.1.0-m6k-arm64/
total 6.4M
-rw-r--r--. 1 u0_a316 u0_a316 2.5K Dec 28 00:29 README.md
-rw-r--r--. 1 u0_a316 u0_a316  556 Dec 28 00:29 SHA256SUMS
-rw-r--r--. 1 u0_a316 u0_a316  36K Dec 28 00:29 THIRD-PARTY.txt
-rwxr-xr-x. 1 u0_a316 u0_a316 1.9M Dec 28 00:29 fps-overlay
-rw-r--r--. 1 u0_a316 u0_a316 3.2M Dec 28 00:29 fps-overlay-0.1.0-m6k-arm64.zip
-rw-r--r--. 1 u0_a316 u0_a316   98 Dec 28 00:29 fps-overlay-0.1.0-m6k-arm64.zip.sha256
-rwxr-xr-x. 1 u0_a316 u0_a316 1.3M Dec 28 00:29 fps-overlay-v1
-rwxr-xr-x. 1 u0_a316 u0_a316 3.4K Dec 28 00:29 fps_overlay.sh
-rwxr-xr-x. 1 u0_a316 u0_a316 3.0K Dec 28 00:29 install.sh
-rw-r--r--. 1 u0_a316 u0_a316  70K Dec 28 00:29 inventory.json
exit=0
$ python3 -B -S - <<'PY'
from pathlib import Path
paths = [file for base in ('scripts','tests') for file in Path(base).glob('*.py')]
for path in paths:
 compile(path.read_bytes(), str(path), 'exec')
print(len(paths), 'Python files parsed')
PY
119 Python files parsed
exit=0
```

</details>

### Infinix installation and live smoke

A short-lived PID was observed during concurrent local package tests. Rechecking immediately before installation showed no overlay. Installed the identical v2 files with the standalone installer. The foreground smoke used no state file and expired normally. The initial broad directory scan encountered an unrelated inaccessible entry; the scoped staging-path check passed. Final status and pidof returning 1 indicate a stopped process. No OPPO retest or device rollback was needed for unchanged runtime bytes.

<details>
<summary>Transcript 5 · 66 lines</summary>

```text
$ adb -s emulator-5554 shell getprop ro.product.model
Infinix X6873
exit=0
$ adb -s emulator-5554 shell pidof fps-overlay
17760
exit=0
$ ANDROID_SERIAL=emulator-5554 scripts/run_adb.sh --status
not running
exit=1
$ adb -s emulator-5554 shell pidof fps-overlay
exit=1
$ ANDROID_SERIAL=emulator-5554 sh target/releases/fps-overlay-0.1.0-m6k-arm64/install.sh
fps-overlay: 1 file pushed, 0 skipped. 176.0 MB/s (1892376 bytes in 0.010s)
fps_overlay.sh: 1 file pushed, 0 skipped. 16.4 MB/s (3453 bytes in 0.000s)
mode=passive sdk=36 fingerprint=Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys qualified=true page=4096 sdk_full=36.0
package=2 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=true
inventory=13 eligibleMask=7 offlineMask=8184
registry=1 provider=window_manager metric=task_fps cpu=arm64-v8a
candidate=full attestation=ok elf=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
candidate=draw attestation=ok elf=arm64-v8a ids=pinned exports=69 libgui.so=fef25475422c7dc24210d3a914952695 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
Installed /data/local/tmp/fps-overlay sha256=9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324
exit=0
$ adb -s emulator-5554 shell /data/local/tmp/fps-overlay --stats --color --verbose --hold-secs 7
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=full pid=18738 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=18729 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=379 (children=Some([379]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=379 (stats reset)
FPS callback registered task=379 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=7s input=true
measurement source=window_manager metric=task_fps state=active
live fps task=379 fps=90 samples=1 avg=90 min=90 max=90
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
live fps task=379 fps=90 samples=3 avg=90 min=90 max=90
loop done presented=4 skipped=0 wakeups=6
FPS callback unregistered task=379 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
exit=0
$ adb -s emulator-5554 shell sha256sum /data/local/tmp/fps-overlay /data/local/tmp/fps_overlay.sh
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/fps-overlay
2da707160c607b743adfdb282ed63faa79398d9dca0e0b4a7572d257548025f1  /data/local/tmp/fps_overlay.sh
exit=0
$ adb -s emulator-5554 shell 'find /data/local/tmp -maxdepth 1 -name "fps-install.*"'
find: '/data/local/tmp/rootd.sock': Permission denied
exit=1
$ adb -s emulator-5554 shell 'test ! -d /data/local/tmp/fps-install.*'
exit=0
$ ANDROID_SERIAL=emulator-5554 scripts/run_adb.sh --status
not running
exit=1
$ adb -s emulator-5554 shell pidof fps-overlay
exit=1
```

</details>

## M6m runtime I/O reliability 2026-12-28

### Baseline and test boundaries

The installed Infinix copy and the local M6k archive were retained. The serial
`emulator-5554` identifies the physical X6873 in this Termux setup. Status 1
means no previously running overlay. No OPPO or other Android build was used.

```text
$ git log -1 --oneline
4305dfd Reproduce and package the tested M6k overlay with checked installation and rollback
exit=0
$ python3 -B -S scripts/release.py --check
PASS fps-overlay-0.1.0-m6k-arm64: M6k executable, matching v1 rollback, inventory and checksums
ea3ac30b894b332566f19f049e761021773757fc4b52e1f81126de932e2db30f  fps-overlay-0.1.0-m6k-arm64.zip
Release: /data/data/com.termux/files/home/fps-overlay/target/releases/fps-overlay-0.1.0-m6k-arm64
exit=0
$ adb devices
List of devices attached
emulator-5554	device

exit=0
$ adb -s emulator-5554 shell getprop ro.build.fingerprint
Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys
exit=0
$ adb -s emulator-5554 shell id -u
2000
exit=0
$ adb -s emulator-5554 shell 'dumpsys power | grep mWakefulness='
  mWakefulness=Awake
exit=0
$ ANDROID_SERIAL=emulator-5554 scripts/run_adb.sh --status
not running
exit=1
$ adb -s emulator-5554 shell sha256sum /data/local/tmp/fps-overlay /data/local/tmp/fps_overlay.sh
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/fps-overlay
2da707160c607b743adfdb282ed63faa79398d9dca0e0b4a7572d257548025f1  /data/local/tmp/fps_overlay.sh
exit=0
```

### Reproduce output failures before changing the launcher

Android denied `/dev/full` to both the Termux and shell UIDs. A child file-size
limit exercises a real failed write without filling storage. The M6k CLI died
with SIGABRT (-6) on EPIPE, or SIGXFSZ (-25) before it could handle EFBIG.
With SIGXFSZ ignored, the previous Rust writer still aborted. No graphics or
Binder session was started for these baseline failures.

<details>
<summary>Transcript 6 · 72 lines</summary>

```text
$ python3 -B -S - <<'PY'
from pathlib import Path
import os, subprocess, resource
resource.setrlimit(resource.RLIMIT_CORE,(0,0))
exe=Path('target/releases/fps-overlay-0.1.0-m6k-arm64/fps-overlay')
r,w=os.pipe()
os.close(r)
with open('/dev/full','wb',buffering=0) as full:
 for sink,target in [('closed pipe',w),('/dev/full',full)]:
  for option in ('--help','--compat','--bad-option'):
   error = option=='--bad-option'
   op=subprocess.run([exe,option],stdout=subprocess.PIPE if error else target,stderr=target if error else subprocess.PIPE,timeout=5)
   print(sink,option,'rc=',op.returncode,'stderr=',op.stderr)
os.close(w)
PY
Traceback (most recent call last):
  File "<stdin>", line 7, in <module>
PermissionError: [Errno 13] Permission denied: '/dev/full'
exit=1
$ adb -s emulator-5554 shell 'echo test >/dev/full'
/system/bin/sh: can't create /dev/full: Permission denied
exit=1
$ adb -s emulator-5554 shell 'ulimit -f'
unlimited
exit=0
$ python3 -B -S - <<'PY'
from pathlib import Path
import os, subprocess, resource
resource.setrlimit(resource.RLIMIT_CORE,(0,0))
exe=Path('target/releases/fps-overlay-0.1.0-m6k-arm64/fps-overlay')
r,w=os.pipe()
os.close(r)
import tempfile,signal
signal.signal(signal.SIGXFSZ,signal.SIG_IGN)
with tempfile.TemporaryFile(dir='target') as full:
 resource.setrlimit(resource.RLIMIT_FSIZE,(0,0))
 for sink,target in [('closed pipe',w),('log size limit',full)]:
  for option in ('--help','--compat','--bad-option'):
   error = option=='--bad-option'
   op=subprocess.run([exe,option],stdout=subprocess.PIPE if error else target,stderr=target if error else subprocess.PIPE,timeout=5)
   print(sink,option,'rc=',op.returncode,'stderr=',op.stderr)
os.close(w)
PY
closed pipe --help rc= -6 stderr= b"\nthread 'main' (32210) panicked at /rustc/58cf8f9c35b355199727627d07ae34a4e2846d67/library/std/src/io/stdio.rs:1168:9:\nfailed printing to stdout: Broken pipe (os error 32)\nnote: run with `RUST_BACKTRACE=1` environment variable to display a backtrace\n"
closed pipe --compat rc= -6 stderr= b"\nthread 'main' (32218) panicked at /rustc/58cf8f9c35b355199727627d07ae34a4e2846d67/library/std/src/io/stdio.rs:1168:9:\nfailed printing to stdout: Broken pipe (os error 32)\nnote: run with `RUST_BACKTRACE=1` environment variable to display a backtrace\n"
closed pipe --bad-option rc= -6 stderr= None
log size limit --help rc= -25 stderr= b''
log size limit --compat rc= -25 stderr= b''
log size limit --bad-option rc= -25 stderr= None
exit=0
$ python3 -B -S - <<'PY'
from pathlib import Path
import os, subprocess, resource
resource.setrlimit(resource.RLIMIT_CORE,(0,0))
exe=Path('target/releases/fps-overlay-0.1.0-m6k-arm64/fps-overlay')
r,w=os.pipe()
os.close(r)
import tempfile,signal
signal.signal(signal.SIGXFSZ,signal.SIG_IGN)
with tempfile.TemporaryFile(dir='target') as full:
 resource.setrlimit(resource.RLIMIT_FSIZE,(0,0))
 for sink,target in [('log size limit',full)]:
  for option in ('--help','--compat','--bad-option'):
   error = option=='--bad-option'
   op=subprocess.run([exe,option],restore_signals=False, stdout=subprocess.PIPE if error else target,stderr=target if error else subprocess.PIPE,timeout=5)
   print(sink,option,'rc=',op.returncode,'stderr=',op.stderr)
os.close(w)
PY
log size limit --help rc= -6 stderr= b"\nthread 'main' (315) panicked at /rustc/58cf8f9c35b355199727627d07ae34a4e2846d67/library/std/src/io/stdio.rs:1168:9:\nfailed printing to stdout: File too large (os error 27)\nnote: run with `RUST_BACKTRACE=1` environment variable to display a backtrace\n"
log size limit --compat rc= -6 stderr= b"\nthread 'main' (389) panicked at /rustc/58cf8f9c35b355199727627d07ae34a4e2846d67/library/std/src/io/stdio.rs:1168:9:\nfailed printing to stdout: File too large (os error 27)\nnote: run with `RUST_BACKTRACE=1` environment variable to display a backtrace\n"
log size limit --bad-option rc= -6 stderr= None
exit=0
```

</details>

### Position file regression

The first run added the failure cases to the old reader; the second exercised
the changed reader and save destination check. The timeout fixture opened a
writer to release the old reader before failing.

<details>
<summary>Transcript 7 · 82 lines</summary>

```text
$ cargo test --offline --locked --target-dir target/m6m/state --target aarch64-linux-android model::
   Compiling libm v0.2.16
   Compiling equivalent v1.0.3
   Compiling allocator-api2 v0.2.22
   Compiling libc v0.2.191
   Compiling foldhash v0.1.5
   Compiling fps-overlay v0.1.0 (/data/data/com.termux/files/home/fps-overlay)
   Compiling hashbrown v0.15.5
   Compiling core_maths v0.1.1
   Compiling ttf-parser v0.25.1
   Compiling fontdue v0.9.5
    Finished `test` profile [unoptimized + debuginfo] target(s) in 24.58s
     Running unittests src/main.rs (target/m6m/state/aarch64-linux-android/debug/deps/fps_overlay-c7f87e9423e6a9df)

running 12 tests
test model::tests::clamp_edges ... ok
test model::tests::rotation_recovers_overlay_without_a_touch ... ok
test model::tests::multi_pointer_active_only ... ok
test model::tests::slop_diagonal_exact ... ok
test model::tests::slop_boundary ... ok
test model::tests::tap_without_drag ... ok
test model::tests::nonfinite_state_rejected_and_clamped ... ok
test model::tests::state_rejects_oversized_files_even_with_valid_prefixes ... FAILED
test model::tests::failed_rename_removes_only_our_temp_file ... ok
test model::tests::state_does_not_follow_or_replace_symlinks ... FAILED
test model::tests::state_roundtrip_atomic ... ok
test model::tests::state_does_not_wait_for_a_fifo_writer_or_replace_the_fifo ... FAILED

failures:

---- model::tests::state_rejects_oversized_files_even_with_valid_prefixes stdout ----

thread 'model::tests::state_rejects_oversized_files_even_with_valid_prefixes' (31624) panicked at src/model.rs:263:9:
assertion `left == right` failed
  left: Some((10.0, 20.25))
 right: None
note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace

---- model::tests::state_does_not_follow_or_replace_symlinks stdout ----

thread 'model::tests::state_does_not_follow_or_replace_symlinks' (31622) panicked at src/model.rs:306:9:
assertion `left == right` failed
  left: Some((42.0, 96.0))
 right: None

---- model::tests::state_does_not_wait_for_a_fifo_writer_or_replace_the_fifo stdout ----

thread 'model::tests::state_does_not_wait_for_a_fifo_writer_or_replace_the_fifo' (31623) panicked at src/model.rs:284:13:
state reader waited for a FIFO writer


failures:
    model::tests::state_does_not_follow_or_replace_symlinks
    model::tests::state_does_not_wait_for_a_fifo_writer_or_replace_the_fifo
    model::tests::state_rejects_oversized_files_even_with_valid_prefixes

test result: FAILED. 9 passed; 3 failed; 0 ignored; 0 measured; 113 filtered out; finished in 2.01s

error: test failed, to rerun pass `--bin fps-overlay`
exit=101
$ cargo test --offline --locked --target-dir target/m6m/state --target aarch64-linux-android model::
   Compiling fps-overlay v0.1.0 (/data/data/com.termux/files/home/fps-overlay)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 2.99s
     Running unittests src/main.rs (target/m6m/state/aarch64-linux-android/debug/deps/fps_overlay-c7f87e9423e6a9df)

running 12 tests
test model::tests::clamp_edges ... ok
test model::tests::rotation_recovers_overlay_without_a_touch ... ok
test model::tests::multi_pointer_active_only ... ok
test model::tests::slop_boundary ... ok
test model::tests::slop_diagonal_exact ... ok
test model::tests::tap_without_drag ... ok
test model::tests::nonfinite_state_rejected_and_clamped ... ok
test model::tests::state_rejects_oversized_files_even_with_valid_prefixes ... ok
test model::tests::state_does_not_wait_for_a_fifo_writer_or_replace_the_fifo ... ok
test model::tests::rejected_destination_removes_only_our_temp_file ... ok
test model::tests::state_does_not_follow_or_replace_symlinks ... ok
test model::tests::state_roundtrip_atomic ... ok

test result: ok. 12 passed; 0 failed; 0 ignored; 0 measured; 113 filtered out; finished in 0.05s

exit=0
```

</details>

### Delayed child exit and saturation

In a disposable copy only, replace the kill call with EPERM; real children
sleep one second. The first comparison used an intermediate implementation
with a temporary reaper thread. It could delay cleanup after thread creation
failure until the next capture, so the final version uses the main poll loop.

<details>
<summary>Transcript 8 · 71 lines</summary>

```text
$ python3 -B -S - <<'PY'
from pathlib import Path
import subprocess, tempfile
path = Path('src/dumpsys/command.rs')
rlib = next(Path('target/m6/launcher/aarch64-linux-android/debug/deps').glob('liblibc-*.rlib'))
main = '''
mod command;
use std::{io, process::{Child, Command}, sync::atomic::{AtomicUsize, Ordering::SeqCst}, time::{Duration, Instant}};
static ATTEMPTS: AtomicUsize = AtomicUsize::new(0);
fn deny_kill(_: &mut Child) -> io::Result<()> {
    ATTEMPTS.fetch_add(1, SeqCst);
    Err(io::Error::from_raw_os_error(libc::EPERM))
}
fn threads() -> usize { std::fs::read_dir("/proc/self/task").unwrap().count() }
fn fast() -> bool {
    let mut cmd = Command::new("sh");
    cmd.args(["-c", "printf ok"]);
    command::capture(&mut cmd, 100, Instant::now()+Duration::from_secs(1), None)
        .is_some_and(|(exit,data)| exit.success() && data==b"ok")
}
fn main() {
    let before = std::env::args().nth(1).unwrap()=="4305dfd";
    assert!(fast());
    assert_eq!(threads(), 1);
    let count = if before { 1 } else { 4 };
    for i in 1..=count {
        let start = Instant::now();
        let mut cmd = Command::new("sleep");
        cmd.arg("1");
        assert!(command::capture(&mut cmd, 100, start+Duration::from_millis(100), None).is_none());
        let elapsed = start.elapsed().as_millis();
        println!("attempt={i} kill=EPERM deadline=100ms elapsed={elapsed}ms");
        assert!(if before { elapsed >= 1000 } else { (100..500).contains(&elapsed) });
    }
    assert_eq!(ATTEMPTS.load(SeqCst), count);
    if !before {
        assert_eq!(threads(), 2);
        let start = Instant::now();
        for _ in 0..50 { assert!(!fast()); }
        println!("4 pending; 50 further attempts rejected in {} us; one reaper",start.elapsed().as_micros());
        assert_eq!(ATTEMPTS.load(SeqCst), 4);
        std::thread::sleep(Duration::from_millis(1400));
    }
    assert_eq!(unsafe {libc::waitpid(-1, std::ptr::null_mut(), libc::WNOHANG)}, -1);
    assert_eq!(io::Error::last_os_error().raw_os_error(), Some(libc::ECHILD));
    assert_eq!(threads(), 1);
    assert!(fast());
    println!("waitpid: ECHILD, no worker remains, subsequent capture passed");
}
'''
for label, source in [('4305dfd', subprocess.check_output(['git','show',f'4305dfd:{path}'],text=True)), ('M6m', path.read_text())]:
    print(label, flush=True)
    assert source.count('let _ = child.kill();') == 1
    with tempfile.TemporaryDirectory(dir='target/m6m') as d:
        root = Path(d)
        (root/'main.rs').write_text(main)
        (root/'command.rs').write_text(source.replace('let _ = child.kill();','let _ = crate::deny_kill(&mut child);'))
        subprocess.run(['rustc','--edition=2021','--extern',f'libc={rlib}',root/'main.rs','-o',root/'probe'],check=True)
        subprocess.run([root/'probe',label],timeout=6,check=True)
PY
4305dfd
attempt=1 kill=EPERM deadline=100ms elapsed=1016ms
waitpid: ECHILD, no worker remains, subsequent capture passed
M6m
attempt=1 kill=EPERM deadline=100ms elapsed=113ms
attempt=2 kill=EPERM deadline=100ms elapsed=112ms
attempt=3 kill=EPERM deadline=100ms elapsed=112ms
attempt=4 kill=EPERM deadline=100ms elapsed=112ms
4 pending; 50 further attempts rejected in 1691 us; one reaper
waitpid: ECHILD, no worker remains, subsequent capture passed
exit=0
```

</details>

The final fixture counts main-loop wake requests and uses the same poll
timeout as the launcher. It checks the cap, eventual ECHILD, return to an
infinite idle wait and recovery without allocating a worker thread.

<details>
<summary>Transcript 9 · 81 lines</summary>

```text
$ python3 -B -S - <<'PY'
from pathlib import Path
import subprocess, tempfile
path = Path('src/dumpsys/command.rs')
rlib = next(Path('target/m6/launcher/aarch64-linux-android/debug/deps').glob('liblibc-*.rlib'))
main = '''
mod command;
use std::{io, process::{Child, Command}, sync::atomic::{AtomicUsize, Ordering::SeqCst}, time::{Duration, Instant}};
static WAKES: AtomicUsize = AtomicUsize::new(0);
fn wake_main() { WAKES.fetch_add(1, SeqCst); }
static ATTEMPTS: AtomicUsize = AtomicUsize::new(0);
fn deny_kill(_: &mut Child) -> io::Result<()> {
    ATTEMPTS.fetch_add(1, SeqCst);
    Err(io::Error::from_raw_os_error(libc::EPERM))
}
fn threads() -> usize { std::fs::read_dir("/proc/self/task").unwrap().count() }
fn fast() -> bool {
    let mut cmd = Command::new("sh");
    cmd.args(["-c", "printf ok"]);
    command::capture(&mut cmd, 100, Instant::now()+Duration::from_secs(1), None)
        .is_some_and(|(exit,data)| exit.success() && data==b"ok")
}
fn main() {
    let before = std::env::args().nth(1).unwrap()=="4305dfd";
    assert!(fast());
    assert_eq!(threads(), 1);
    let count = if before { 1 } else { 4 };
    for i in 1..=count {
        let start = Instant::now();
        let mut cmd = Command::new("sleep");
        cmd.arg("1");
        assert!(command::capture(&mut cmd, 100, start+Duration::from_millis(100), None).is_none());
        let elapsed = start.elapsed().as_millis();
        println!("attempt={i} kill=EPERM deadline=100ms elapsed={elapsed}ms");
        assert!(if before { elapsed >= 1000 } else { (100..500).contains(&elapsed) });
    }
    assert_eq!(ATTEMPTS.load(SeqCst), count);
    if !before {
        assert_eq!(threads(), 1);
        assert_eq!(WAKES.load(SeqCst), 4);
        let start = Instant::now();
        for _ in 0..50 { assert!(!fast()); }
        println!("4 pending; 50 further attempts rejected in {} us; no extra worker",start.elapsed().as_micros());
        assert_eq!(ATTEMPTS.load(SeqCst), 4);
        let mut polls = 0;
        loop {
            let ms = command::reap_timeout(-1);
            if ms == -1 { break; }
            assert_eq!(ms, 100);
            unsafe { libc::poll(std::ptr::null_mut(), 0, ms); }
            polls += 1;
            assert!(polls < 25);
        }
        println!("{polls} timed polls; idle timeout restored");
    }
    assert_eq!(unsafe {libc::waitpid(-1, std::ptr::null_mut(), libc::WNOHANG)}, -1);
    assert_eq!(io::Error::last_os_error().raw_os_error(), Some(libc::ECHILD));
    assert_eq!(threads(), 1);
    assert!(fast());
    println!("waitpid: ECHILD, no worker remains, subsequent capture passed");
}
'''
for label, source in [('M6m', path.read_text())]:
    print(label, flush=True)
    assert source.count('let _ = child.kill();') == 1
    with tempfile.TemporaryDirectory(dir='target/m6m') as d:
        root = Path(d)
        (root/'main.rs').write_text(main)
        (root/'command.rs').write_text(source.replace('let _ = child.kill();','let _ = crate::deny_kill(&mut child);'))
        subprocess.run(['rustc','--edition=2021','--extern',f'libc={rlib}',root/'main.rs','-o',root/'probe'],check=True)
        subprocess.run([root/'probe',label],timeout=6,check=True)
PY
M6m
attempt=1 kill=EPERM deadline=100ms elapsed=111ms
attempt=2 kill=EPERM deadline=100ms elapsed=110ms
attempt=3 kill=EPERM deadline=100ms elapsed=111ms
attempt=4 kill=EPERM deadline=100ms elapsed=111ms
4 pending; 50 further attempts rejected in 432 us; no extra worker
10 timed polls; idle timeout restored
waitpid: ECHILD, no worker remains, subsequent capture passed
exit=0
```

</details>

### Rust regressions

The final event-loop version passed both suites. Session traces interleaved
with the test harness come from the fallible stdout writer. The three ignored
cases require native fixtures and run in isolation below.

<details>
<summary>Transcript 10 · 817 lines</summary>

```text
$ rustfmt --edition 2021 --check src/output.rs src/dumpsys/command.rs
exit=0
$ cargo test --offline --locked --target-dir target/m6m/state --target aarch64-linux-android
    Blocking waiting for file lock on package cache
    Blocking waiting for file lock on package cache
   Compiling fps-overlay v0.1.0 (/data/data/com.termux/files/home/fps-overlay)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 3.50s
     Running unittests src/main.rs (target/m6m/state/aarch64-linux-android/debug/deps/fps_overlay-c7f87e9423e6a9df)

running 127 tests
test binder::surface_flinger::tests::death_fixture ... ignored, use tests/m6d_listener.py: requires the isolated native fixture
test binder::surface_flinger::tests::native_fixture ... ignored, use tests/m6d_listener.py: requires the isolated native fixture
test binder::surface_flinger::tests::supervised_fixture ... ignored, use tests/m6j_listener.py: checked local fixture, no platform service
test backend::tests::qualification_is_exact_and_experiments_stop_at_sdk_boundary ... ok
test binder::tests::bounded_status_and_truncated_focus_replies ... ok
test binder::tests::exception_outcome_mapping ... ok
test binder::surface_flinger::tests::rejects_bad_tables_and_unsupported_devices_before_service_lookup ... ok
test binder::tests::fps_callback_owns_immutable_userdata_until_last_reference ... ok
test binder::tests::focus_and_window_attach_only_to_their_own_services ... ok
test binder::tests::focused_child_selection ... ok
test binder::tests::parse_child_tasks_rejects_structural_garbage ... ok
test binder::tests::missing_live_helpers_disable_the_client ... ok
test binder::tests::parcel_bounds_reject_impossible_or_misaligned_offsets ... ok
test backend::probe::tests::unknown_exit_status_stops_selection ... ok
test binder::tests::unavailable_binder_keeps_focus_fallback_and_disables_transactions ... ok
test binder::tests::parse_child_tasks_structured ... ok
test dispatcher::tests::removal_distinguishes_other_identifiers_from_renamed_layers ... ok
test dumpsys::command::tests::delayed_exit_releases_the_caller_then_the_event_loop_reaps ... ok
test dispatcher::tests::versioned_dispatcher_requires_both_live_lists_and_one_exact_owner ... ok
test dispatcher::tests::require_one_matching_window_and_responsive_channel ... ok
test dumpsys::tests::captured_markers_are_independent ... ok
test dumpsys::tests::malformed_or_conflicting_evidence_invalidates_the_snapshot ... ok
test dumpsys::tests::never_returns_a_partial_or_denied_result ... ok
test dumpsys::tests::rejects_wrong_or_unattributed_display ... ok
test dumpsys::command::tests::externally_reaped_pid_is_no_longer_ours_to_signal ... ok
test backend::probe::tests::timeout_and_cancellation_kill_reap_and_check_input_even_after_stdout_eof ... ok
test dumpsys::tests::simultaneous_resumes_need_a_unique_focused_leaf ... ok
test fps::fmt_tests::half_up_ties ... ok
test dumpsys::tests::stack_and_root_task_dumps_keep_the_resumed_child ... ok
test input::replay::both_finished_formats_survive_short_writes ... ok
test input::replay::dispatch_and_consumer_message_contracts ... ok
test input::replay::do_not_guess_the_wire_or_change_bases_mid_gesture ... ok
test fps::fmt_tests::integer_rounding ... ok
test input::replay::malformed_secondary_pointer_cannot_pin_a_layout ... ok
test fps::fmt_tests::fps_stats_and_focus_reset ... ok
test input::replay::raw_rotations_follow_the_selected_wire ... ok
test backend::probe::tests::an_open_writer_cannot_block_or_certify_a_reply_after_exit ... ok
test input::tests::ack_queue_retains_packets_until_whole_send_succeeds ... ok
test input::tests::ack_queue_survives_real_seqpacket_backpressure ... ok
test input::replay::motion_lengths_counts_and_actions ... ok
test input::tests::aosp_pointer_base_168 ... ok
test input::tests::ack_layout ... ok
test input::tests::golden_reverse_landscape ... ok
test input::tests::golden_landscape ... ok
test input::tests::golden_portrait ... ok
test input::tests::rejects_incomplete_records_and_invalid_pointer_counts ... ok
test dumpsys::command::tests::reject_overflow_instead_of_parsing_a_valid_prefix ... ok
test input::tests::backpressure_cannot_extend_deadline_or_grow_queue ... ok
test input::tests::multi_pointer_selection ... ok
test input::tests::rejects_nonfinite_coords ... ok
test input::tests::rejects_duplicate_ids_and_unsupported_fixed_body ... ok
test input::tests::rejects_truncated_and_nonmotion ... ok
test input::tests::validate_every_pointer_and_action_on_both_layouts ... ok
test layer::identity::tests::a_second_buffer_needs_no_window_metadata_to_be_ambiguous ... ok
test layer::identity::tests::blast_focus_is_on_child_below_leaf_task ... ok
test layer::identity::tests::reject_overlay_system_hidden_or_unfocused_content ... ok
test layer::identity::tests::require_unique_identity_and_primary_focus_across_entire_snapshot ... ok
test layer::identity::tests::exact_name_is_not_identity ... ok
test layer::timing::tests::fence_endpoints_count_latches_across_variable_refresh_once ... ok
test layer::timing::tests::idle_expires_anchor_and_stale_pending_transitions ... ok
test layer::tests::bracketed_latency_requires_stable_layer_and_unbroken_evidence ... ok
test layer::timing::tests::no_fence_evidence_no_sample_even_at_regular_intervals ... ok
test layer::timing::tests::ring_wrap_retains_a_unique_pivot_and_stable_ready_values ... ok
test layer_metric_is_explicit_and_cannot_be_hidden_or_simulated ... ok
test dumpsys::command::tests::deadline_bounds_both_blocked_stdout_and_a_child_alive_after_eof ... ok
measurement source=window_manager metric=task_fps state=waiting reason=focus
WARN stack listener Security; focus poller active (500ms)
live seed task=42 (children=Some([42]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=42 (stats reset)
FPS callback registered task=42 generation=1; waiting for first sample
measurement source=window_manager metric=task_fps state=unavailable reason=no reliable focus source
live unavailable: no reliable focus source
test layer::timing::tests::require_one_complete_well_formed_history ... ok
FPS callback unregistered task=42 generation=1
measurement source=window_manager metric=task_fps state=unavailable reason=focus service disconnected
live unavailable: focus service disconnected
live seed task=42 (children=Some([42]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=42 (stats reset)
FPS callback registered task=42 generation=2; waiting for first sample
measurement source=window_manager metric=task_fps state=unavailable reason=no reliable focus source
live unavailable: no reliable focus source
FPS callback unregistered task=42 generation=2
measurement source=window_manager metric=task_fps state=waiting reason=focus
live seed task=42 (children=Some([42]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=42 (stats reset)
FPS callback registered task=42 generation=3; waiting for first sample
FPS callback unregistered task=42 generation=3
stack listener registered epoch=1
live seed task=42 (children=Some([42]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=42 (stats reset)
FPS callback registered task=42 generation=1; waiting for first sample
measurement source=window_manager metric=task_fps state=active
FPS callback unregistered task=42 generation=1
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=7 (stats reset)
FPS callback registered task=7 generation=2; waiting for first sample
measurement source=window_manager metric=task_fps state=active
FPS callback unregistered task=7 generation=2
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=42 (stats reset)
FPS callback registered task=42 generation=3; waiting for first sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=focus lost; waiting for next task
live unavailable: focus lost; waiting for next task
FPS callback unregistered task=42 generation=3
stack listener unregistered
test live::tests::denied_optional_sources_are_latched_across_reconnects ... ok
test live::tests::delayed_fps_samples_cannot_cross_registrations ... ok
test layer::timing::tests::replacement_invalid_gaps_and_unstable_fields_cannot_make_endpoints ... ok
measurement source=sf_latency metric=layer_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=42 (children=Some([42]) dumpsys_resumed=None dumpsys_root=None)
measurement source=sf_latency metric=layer_fps state=waiting reason=checking layer
live layer FPS task=42 generation=1 unavailable: checking layer
measurement source=sf_latency metric=layer_fps state=unavailable reason=waiting for two verified presentation timestamps
live layer FPS unavailable: waiting for two verified presentation timestamps
measurement source=sf_latency metric=layer_fps state=active
measurement source=sf_latency metric=layer_fps state=unavailable reason=waiting for two verified presentation timestamps
live layer FPS unavailable: waiting for two verified presentation timestamps
measurement source=sf_latency metric=layer_fps state=active
measurement source=sf_latency metric=layer_fps state=unavailable reason=timeout
live layer FPS unavailable: timeout
measurement source=sf_latency metric=layer_fps state=waiting reason=checking layer
live layer FPS task=7 generation=2 unavailable: checking layer
live layer FPS task=42 generation=3 unavailable: checking layer
measurement source=sf_latency metric=layer_fps state=unavailable reason=waiting for two verified presentation timestamps
live layer FPS unavailable: waiting for two verified presentation timestamps
measurement source=sf_latency metric=layer_fps state=active
measurement source=sf_latency metric=layer_fps state=unavailable reason=idle or no fresh verified presentation interval
live layer FPS unavailable: idle or no fresh verified presentation interval
measurement source=sf_latency metric=layer_fps state=unavailable reason=SurfaceFlinger dump permission denied
live layer FPS unavailable: SurfaceFlinger dump permission denied
stack listener unregistered
test live::tests::layer_readings_never_cross_layer_or_focus_generations ... ok
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=42 (children=Some([42]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=42 (stats reset)
FPS callback registered task=42 generation=1; waiting for first sample
measurement source=window_manager metric=task_fps state=unavailable reason=FPS unregister failed; retry in 2s
live unavailable: FPS unregister failed; retry in 2s
FPS callback unregistered task=42 generation=1
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=7 (stats reset)
FPS callback registered task=7 generation=2; waiting for first sample
FPS callback unregistered task=7 generation=2
stack listener unregistered
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=42 (children=Some([42]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=42 (stats reset)
FPS callback registered task=42 generation=1; waiting for first sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
FPS callback unregistered task=42 generation=1
stack listener unregistered
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=7 (stats reset)
FPS callback registered task=7 generation=1; waiting for first sample
measurement source=window_manager metric=task_fps state=unavailable reason=focus service disconnected
live unavailable: focus service disconnected
FPS callback unregistered task=7 generation=1
stack listener unregistered
stack listener registered epoch=2
live seed task=42 (children=None dumpsys_resumed=Some(42) dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=42 (stats reset)
FPS callback registered task=42 generation=2; waiting for first sample
FPS callback unregistered task=42 generation=2
stack listener unregistered
test live::tests::failed_unregister_retains_ownership_but_rejects_samples_until_retry ... ok
test live::tests::idle_expires_current_value_only_and_rejects_stale_or_invalid_timestamps ... ok
test live::tests::late_dump_cannot_override_new_focus_or_a_reconnected_session ... ok
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=42 (stats reset)
FPS callback registered task=42 generation=1; waiting for first sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=focus service disconnected
live unavailable: focus service disconnected
FPS callback unregistered task=42 generation=1
stack listener unregistered
stack listener registered epoch=2
live seed task=42 (children=Some([42]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=42 (stats reset)
FPS callback registered task=42 generation=2; waiting for first sample
measurement source=window_manager metric=task_fps state=active
FPS callback unregistered task=42 generation=2
stack listener unregistered
test live::tests::measurement_requires_both_focus_and_a_current_sample ... ok
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=42 (children=Some([42]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=unavailable reason=FPS registration failed; re-seed in 2s
live unavailable: FPS registration failed; re-seed in 2s
FPS callback unregistered task=42 generation=1
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=7 (stats reset)
FPS callback registered task=7 generation=2; waiting for first sample
FPS callback unregistered task=7 generation=2
stack listener unregistered
test live::tests::malformed_registration_is_retired_before_retarget_and_shutdown_is_idempotent ... ok
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
measurement source=window_manager metric=task_fps state=unavailable reason=no reliable focus source
live unavailable: no reliable focus source
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=42 (stats reset)
FPS callback registered task=42 generation=1; waiting for first sample
measurement source=window_manager metric=task_fps state=unavailable reason=FPS unregister failed; retry in 2s
live unavailable: FPS unregister failed; retry in 2s
measurement source=none metric=task_fps state=unavailable reason=missing protocol
live unavailable: missing protocol
stack listener registered epoch=1
live seed task=2 (children=None dumpsys_resumed=Some(2) dumpsys_root=Some(1))
focus task=2 (FPS unavailable)
focus task=7 (FPS unavailable)
stack listener unregistered
measurement source=window_manager metric=task_fps state=waiting reason=focus
WARN stack listener Failed(-38); focus poller active (500ms)
live seed task=2 (children=None dumpsys_resumed=Some(2) dumpsys_root=Some(1))
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=2 (stats reset)
FPS callback registered task=2 generation=1; waiting for first sample
live seed task=7 (children=None dumpsys_resumed=Some(7) dumpsys_root=Some(1))
FPS callback unregistered task=2 generation=1
live focus task=7 (stats reset)
FPS callback registered task=7 generation=2; waiting for first sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=no reliable focus source
live unavailable: no reliable focus source
FPS callback unregistered task=7 generation=2
test live::tests::missing_provider_keeps_listener_and_asynchronous_dump_independent ... ok
FPS callback unregistered task=42 generation=1
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=8 (stats reset)
FPS callback registered task=8 generation=2; waiting for first sample
FPS callback unregistered task=8 generation=2
stack listener unregistered
test live::tests::missing_optional_methods_use_polling_and_clear_lost_focus ... ok
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=42 (children=Some([42]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=unavailable reason=registerTaskFpsCallback permission denied
live unavailable: registerTaskFpsCallback permission denied
focus task=7 (FPS unavailable)
stack listener unregistered
stack listener registered epoch=2
live seed task=42 (children=Some([42]) dumpsys_resumed=None dumpsys_root=None)
focus task=42 (FPS unavailable)
stack listener unregistered
test live::tests::new_listener_gain_during_removal_backoff_survives_without_snapshot_access ... ok
test live::tests::permanent_denial_does_not_retry_on_timer_focus_or_service_death ... ok
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
measurement source=window_manager metric=task_fps state=unavailable reason=FPS service disconnected
live unavailable: FPS service disconnected
measurement source=window_manager metric=task_fps state=waiting reason=focus
live seed task=7 (children=None dumpsys_resumed=Some(7) dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=7 (stats reset)
FPS callback registered task=7 generation=1; waiting for first sample
FPS callback unregistered task=7 generation=1
stack listener unregistered
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=42 (children=Some([42]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=42 (stats reset)
FPS callback registered task=42 generation=1; waiting for first sample
measurement source=window_manager metric=task_fps state=unavailable reason=unregisterTaskFpsCallback permission denied
live unavailable: unregisterTaskFpsCallback permission denied
focus task=42 (FPS unavailable)
stack listener unregistered
test live::tests::provider_retry_does_not_accept_a_pre_restart_snapshot ... ok
test live::tests::removal_denial_permanently_disables_only_the_provider ... ok
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=42 (children=Some([42]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=42 (stats reset)
FPS callback registered task=42 generation=1; waiting for first sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=focus service disconnected
live unavailable: focus service disconnected
FPS callback unregistered task=42 generation=1
stack listener unregistered
measurement source=window_manager metric=task_fps state=unavailable reason=no reliable focus source
live unavailable: no reliable focus source
stack listener registered epoch=8
live seed task=42 (children=Some([42]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=42 (stats reset)
FPS callback registered task=42 generation=2; waiting for first sample
measurement source=window_manager metric=task_fps state=active
FPS callback unregistered task=42 generation=2
stack listener unregistered
test live::tests::service_death_bounds_backoff_and_invalidates_all_old_events ... ok
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=7 (stats reset)
FPS callback registered task=7 generation=1; waiting for first sample
measurement source=window_manager metric=task_fps state=unavailable reason=no reliable focus source
live unavailable: no reliable focus source
FPS callback unregistered task=7 generation=1
stack listener unregistered
test live::tests::superseded_dump_latches_permission_denial_but_not_task ... ok
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
measurement source=window_manager metric=task_fps state=unavailable reason=no reliable focus source
live unavailable: no reliable focus source
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=42 (stats reset)
FPS callback registered task=42 generation=1; waiting for first sample
measurement source=window_manager metric=task_fps state=unavailable reason=FPS unregister failed; retry in 2s
live unavailable: FPS unregister failed; retry in 2s
FPS callback unregistered task=42 generation=1
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=7 (stats reset)
FPS callback registered task=7 generation=2; waiting for first sample
FPS callback unregistered task=7 generation=2
measurement source=window_manager metric=task_fps state=unavailable reason=stale task; re-seed in 2s
live unavailable: stale task; re-seed in 2s
measurement source=window_manager metric=task_fps state=unavailable reason=no reliable focus source
live unavailable: no reliable focus source
stack listener unregistered
test live::tests::listener_gain_that_triggered_failed_removal_is_retried_without_a_snapshot ... ok
measurement source=none metric=task_fps state=unavailable reason=unsupported SDK
measurement source=none metric=task_fps state=unavailable reason=SurfaceFlinger listener not enabled
measurement source=window_manager metric=task_fps state=waiting reason=focus
test live::tests::unavailable_and_unbundled_sources_do_not_start_a_live_session ... ok
live seed task=7 (children=None dumpsys_resumed=Some(7) dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=7 (stats reset)
FPS callback registered task=7 generation=1; waiting for first sample
measurement source=window_manager metric=task_fps state=unavailable reason=no reliable focus source
live unavailable: no reliable focus source
FPS callback unregistered task=7 generation=1
stack listener registered epoch=3
live seed task=42 (children=Some([42]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=42 (children=Some([42]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=42 (stats reset)
FPS callback registered task=42 generation=1; waiting for first sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=FPS service disconnected
live unavailable: FPS service disconnected
measurement source=replay metric=task_fps state=waiting reason=focus
measurement source=replay metric=task_fps state=waiting reason=first sample
live focus task=42 (stats reset)
FPS callback registered task=42 generation=2; waiting for first sample
measurement source=replay metric=task_fps state=active
FPS callback unregistered task=42 generation=2
stack listener unregistered
live focus task=42 (stats reset)
FPS callback registered task=42 generation=2; waiting for first sample
FPS callback unregistered task=42 generation=2
stack listener unregistered
test live::tests::provider_recovers_without_tearing_down_focus_or_accepting_an_old_source ... ok
test model::tests::clamp_edges ... ok
test live::tests::transient_focus_lookup_miss_polls_during_backoff_then_subscribes ... ok
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=42 (children=Some([42]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=unavailable reason=stale task; re-seed in 2s
live unavailable: stale task; re-seed in 2s
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=42 (stats reset)
FPS callback registered task=42 generation=2; waiting for first sample
FPS callback unregistered task=42 generation=2
stack listener unregistered
test live::tests::stale_task_reseeds_and_retries_same_focus_after_backoff ... ok
test model::tests::rotation_recovers_overlay_without_a_touch ... ok
test model::tests::slop_boundary ... ok
test model::tests::slop_diagonal_exact ... ok
test model::tests::multi_pointer_active_only ... ok
test backend::probe::tests::failed_full_trial_requires_removal_after_death_before_retry ... ok
test layer::identity::tests::reject_damage_and_unbounded_or_inconsistent_trees ... ok
test model::tests::state_rejects_oversized_files_even_with_valid_prefixes ... ok
test model::tests::state_does_not_follow_or_replace_symlinks ... ok
test model::tests::nonfinite_state_rejected_and_clamped ... ok
test model::tests::rejected_destination_removes_only_our_temp_file ... ok
test registry::tests::source_does_not_depend_on_graphics_or_guess_at_a_neighbor ... ok
test model::tests::state_does_not_wait_for_a_fifo_writer_or_replace_the_fifo ... ok
test render::tests::circle_corners_transparent_center_opaque ... ok
test render::tests::premultiplied_alpha_scales_rgb ... ok
test tests::cli_edge_cases_exit2 ... ok
test tests::cli_help_is_flag_token_not_value ... ok
test tests::cli_spec_flags ... ok
test tests::cli_verbose_flag ... ok
test tests::fps_color_rgba_byte_order ... ok
test terminal_cli ... ok
test model::tests::state_roundtrip_atomic ... ok
test model::tests::tap_without_drag ... ok
test backend::probe::tests::exact_reply_and_successful_exit_must_agree_with_candidate ... ok
test tests::wake_eventfd_is_valid ... ok
test tests::cli_rejects_nonfinite_and_huge_hold ... ok
test tests::poll_timeout_exact_not_capped ... ok
test tests::passive_cli_needs_no_loaded_shim ... ok
test touch::tests::down_after_rotation_validates_against_new_bounds_and_pins_layout ... ok
test tests::pollhup_on_socketpair_peer_close ... ok
test touch::tests::seqpacket_drag_cancel_and_malformed_input ... ok
test tests::window_info_profile_table ... ok
test touch::tests::mouse_and_pen_hover_neither_break_a_drag_nor_choose_its_layout ... ok
test tests::wm_density_prefers_override ... ok
test tests::synthetic_timer_ignores_expired_binder_timers ... ok
test touch::tests::timeline_gets_no_reply_and_invalid_dispatch_cancels_drag ... ok
test render::tests::pill_corners_transparent_center_opaque ... ok
test touch::tests::all_wires_keep_reply_order_and_receipt_time_across_backpressure ... ok
test layer::tests::worker_discards_history_after_retarget_and_stops_after_denial ... ok

test result: ok. 124 passed; 0 failed; 3 ignored; 0 measured; 0 filtered out; finished in 0.49s

exit=0
$ cargo test --offline --locked --no-default-features --target-dir target/m6m/terminal --target aarch64-linux-android
    Blocking waiting for file lock on package cache
    Blocking waiting for file lock on package cache
    Blocking waiting for file lock on package cache
   Compiling fps-overlay v0.1.0 (/data/data/com.termux/files/home/fps-overlay)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 3.07s
     Running unittests src/main.rs (target/m6m/terminal/aarch64-linux-android/debug/deps/fps_overlay-186a0523ab924b53)

running 65 tests
test binder::surface_flinger::tests::death_fixture ... ignored, use tests/m6d_listener.py: requires the isolated native fixture
test binder::surface_flinger::tests::native_fixture ... ignored, use tests/m6d_listener.py: requires the isolated native fixture
test binder::surface_flinger::tests::supervised_fixture ... ignored, use tests/m6j_listener.py: checked local fixture, no platform service
test binder::tests::exception_outcome_mapping ... ok
test binder::tests::focus_and_window_attach_only_to_their_own_services ... ok
test binder::surface_flinger::tests::rejects_bad_tables_and_unsupported_devices_before_service_lookup ... ok
test binder::tests::focused_child_selection ... ok
test binder::tests::bounded_status_and_truncated_focus_replies ... ok
test binder::tests::parse_child_tasks_rejects_structural_garbage ... ok
test binder::tests::missing_live_helpers_disable_the_client ... ok
test binder::tests::fps_callback_owns_immutable_userdata_until_last_reference ... ok
test binder::tests::parcel_bounds_reject_impossible_or_misaligned_offsets ... ok
test binder::tests::parse_child_tasks_structured ... ok
test binder::tests::unavailable_binder_keeps_focus_fallback_and_disables_transactions ... ok
test dumpsys::tests::never_returns_a_partial_or_denied_result ... ok
test dumpsys::tests::rejects_wrong_or_unattributed_display ... ok
test dumpsys::tests::malformed_or_conflicting_evidence_invalidates_the_snapshot ... ok
test dumpsys::tests::simultaneous_resumes_need_a_unique_focused_leaf ... ok
test fps::fmt_tests::half_up_ties ... ok
test fps::fmt_tests::fps_stats_and_focus_reset ... ok
test fps::fmt_tests::integer_rounding ... ok
test dumpsys::tests::captured_markers_are_independent ... ok
test layer::identity::tests::a_second_buffer_needs_no_window_metadata_to_be_ambiguous ... ok
test layer::identity::tests::exact_name_is_not_identity ... ok
test dumpsys::tests::stack_and_root_task_dumps_keep_the_resumed_child ... ok
test layer::identity::tests::reject_overlay_system_hidden_or_unfocused_content ... ok
test layer::identity::tests::blast_focus_is_on_child_below_leaf_task ... ok
test layer::identity::tests::require_unique_identity_and_primary_focus_across_entire_snapshot ... ok
test dumpsys::command::tests::externally_reaped_pid_is_no_longer_ours_to_signal ... ok
test layer::tests::bracketed_latency_requires_stable_layer_and_unbroken_evidence ... ok
test dumpsys::command::tests::delayed_exit_releases_the_caller_then_the_event_loop_reaps ... ok
test layer::timing::tests::idle_expires_anchor_and_stale_pending_transitions ... ok
test layer::timing::tests::require_one_complete_well_formed_history ... ok
test layer::timing::tests::fence_endpoints_count_latches_across_variable_refresh_once ... ok
test layer::timing::tests::ring_wrap_retains_a_unique_pivot_and_stable_ready_values ... ok
test layer_metric_is_explicit_and_cannot_be_hidden_or_simulated ... ok
measurement source=window_manager metric=task_fps state=waiting reason=focus
WARN stack listener Security; focus poller active (500ms)
measurement source=window_manager metric=task_fps state=waiting reason=focus
test layer::timing::tests::no_fence_evidence_no_sample_even_at_regular_intervals ... ok
live seed task=42 (children=Some([42]) dumpsys_resumed=None dumpsys_root=None)
stack listener registered epoch=1
live seed task=42 (children=Some([42]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=42 (stats reset)
FPS callback registered task=42 generation=1; waiting for first sample
measurement source=window_manager metric=task_fps state=unavailable reason=no reliable focus source
live unavailable: no reliable focus source
FPS callback unregistered task=42 generation=1
measurement source=window_manager metric=task_fps state=unavailable reason=focus service disconnected
live unavailable: focus service disconnected
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=42 (children=Some([42]) dumpsys_resumed=None dumpsys_root=None)
live focus task=42 (stats reset)
FPS callback registered task=42 generation=1; waiting for first sample
measurement source=window_manager metric=task_fps state=active
FPS callback unregistered task=42 generation=1
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=7 (stats reset)
FPS callback registered task=7 generation=2; waiting for first sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live seed task=42 (children=Some([42]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=42 (stats reset)
FPS callback registered task=42 generation=1; waiting for first sample
live focus task=42 (stats reset)
FPS callback unregistered task=7 generation=2
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=42 (stats reset)
FPS callback registered task=42 generation=3; waiting for first sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=focus lost; waiting for next task
FPS callback registered task=42 generation=2; waiting for first sample
measurement source=window_manager metric=task_fps state=unavailable reason=FPS unregister failed; retry in 2s
live unavailable: FPS unregister failed; retry in 2s
FPS callback unregistered task=42 generation=1
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=7 (stats reset)
FPS callback registered task=7 generation=2; waiting for first sample
FPS callback unregistered task=7 generation=2
stack listener unregistered
measurement source=window_manager metric=task_fps state=unavailable reason=no reliable focus source
live unavailable: no reliable focus source
FPS callback unregistered task=42 generation=2
live unavailable: focus lost; waiting for next task
FPS callback unregistered task=42 generation=3
stack listener unregistered
live seed task=42 (children=Some([42]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=42 (stats reset)
FPS callback registered task=42 generation=3; waiting for first sample
FPS callback unregistered task=42 generation=3
test live::tests::failed_unregister_retains_ownership_but_rejects_samples_until_retry ... ok
test live::tests::delayed_fps_samples_cannot_cross_registrations ... ok
test live::tests::denied_optional_sources_are_latched_across_reconnects ... ok
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=42 (children=Some([42]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=42 (stats reset)
FPS callback registered task=42 generation=1; waiting for first sample
measurement source=window_manager metric=task_fps state=active
measurement source=sf_latency metric=layer_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=42 (children=Some([42]) dumpsys_resumed=None dumpsys_root=None)
measurement source=sf_latency metric=layer_fps state=waiting reason=checking layer
live layer FPS task=42 generation=1 unavailable: checking layer
measurement source=sf_latency metric=layer_fps state=unavailable reason=waiting for two verified presentation timestamps
live layer FPS unavailable: waiting for two verified presentation timestamps
measurement source=sf_latency metric=layer_fps state=active
measurement source=sf_latency metric=layer_fps state=unavailable reason=waiting for two verified presentation timestamps
live layer FPS unavailable: waiting for two verified presentation timestamps
measurement source=sf_latency metric=layer_fps state=active
measurement source=sf_latency metric=layer_fps state=unavailable reason=timeout
live layer FPS unavailable: timeout
measurement source=sf_latency metric=layer_fps state=waiting reason=checking layer
live layer FPS task=7 generation=2 unavailable: checking layer
live layer FPS task=42 generation=3 unavailable: checking layer
measurement source=sf_latency metric=layer_fps state=unavailable reason=waiting for two verified presentation timestamps
live layer FPS unavailable: waiting for two verified presentation timestamps
measurement source=sf_latency metric=layer_fps state=active
measurement source=sf_latency metric=layer_fps state=unavailable reason=idle or no fresh verified presentation interval
live layer FPS unavailable: idle or no fresh verified presentation interval
measurement source=sf_latency metric=layer_fps state=unavailable reason=SurfaceFlinger dump permission denied
live layer FPS unavailable: SurfaceFlinger dump permission denied
stack listener unregistered
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=7 (stats reset)
FPS callback registered task=7 generation=1; waiting for first sample
measurement source=window_manager metric=task_fps state=unavailable reason=focus service disconnected
live unavailable: focus service disconnected
FPS callback unregistered task=7 generation=1
stack listener unregistered
stack listener registered epoch=2
live seed task=42 (children=None dumpsys_resumed=Some(42) dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=42 (stats reset)
FPS callback registered task=42 generation=2; waiting for first sample
FPS callback unregistered task=42 generation=2
stack listener unregistered
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
FPS callback unregistered task=42 generation=1
stack listener unregistered
test live::tests::layer_readings_never_cross_layer_or_focus_generations ... ok
test live::tests::late_dump_cannot_override_new_focus_or_a_reconnected_session ... okmeasurement source=window_manager metric=task_fps state=waiting reason=focus

stack listener registered epoch=1
measurement source=window_manager metric=task_fps state=unavailable reason=no reliable focus source
live unavailable: no reliable focus source
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=42 (stats reset)
FPS callback registered task=42 generation=1; waiting for first sample
measurement source=window_manager metric=task_fps state=unavailable reason=FPS unregister failed; retry in 2s
live unavailable: FPS unregister failed; retry in 2s
FPS callback unregistered task=42 generation=1
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=7 (stats reset)
FPS callback registered task=7 generation=2; waiting for first sample
FPS callback unregistered task=7 generation=2
measurement source=window_manager metric=task_fps state=unavailable reason=stale task; re-seed in 2s
live unavailable: stale task; re-seed in 2s
measurement source=window_manager metric=task_fps state=unavailable reason=no reliable focus source
live unavailable: no reliable focus source
stack listener unregistered
test live::tests::idle_expires_current_value_only_and_rejects_stale_or_invalid_timestamps ... ok
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=42 (children=Some([42]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=unavailable reason=FPS registration failed; re-seed in 2s
live unavailable: FPS registration failed; re-seed in 2s
FPS callback unregistered task=42 generation=1
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=7 (stats reset)
FPS callback registered task=7 generation=2; waiting for first sample
FPS callback unregistered task=7 generation=2
stack listener unregistered
test live::tests::listener_gain_that_triggered_failed_removal_is_retried_without_a_snapshot ... ok
measurement source=window_manager metric=task_fps state=waiting reason=focus
test layer::timing::tests::replacement_invalid_gaps_and_unstable_fields_cannot_make_endpoints ... ok
measurement source=window_manager metric=task_fps state=waiting reason=focus
WARN stack listener Failed(-38); focus poller active (500ms)
live seed task=2 (children=None dumpsys_resumed=Some(2) dumpsys_root=Some(1))
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=2 (stats reset)
FPS callback registered task=2 generation=1; waiting for first sample
live seed task=7 (children=None dumpsys_resumed=Some(7) dumpsys_root=Some(1))
FPS callback unregistered task=2 generation=1
live focus task=7 (stats reset)
FPS callback registered task=7 generation=2; waiting for first sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=no reliable focus source
live unavailable: no reliable focus source
FPS callback unregistered task=7 generation=2
test live::tests::malformed_registration_is_retired_before_retarget_and_shutdown_is_idempotent ... ok
test live::tests::missing_optional_methods_use_polling_and_clear_lost_focus ... ok
stack listener registered epoch=1
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=42 (stats reset)
FPS callback registered task=42 generation=1; waiting for first sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=focus service disconnected
live unavailable: focus service disconnected
FPS callback unregistered task=42 generation=1
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener unregistered
stack listener registered epoch=2
live seed task=42 (children=Some([42]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=42 (stats reset)
FPS callback registered task=42 generation=2; waiting for first sample
measurement source=window_manager metric=task_fps state=active
FPS callback unregistered task=42 generation=2
stack listener unregistered
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=42 (children=Some([42]) dumpsys_resumed=None dumpsys_root=None)
stack listener registered epoch=1
measurement source=window_manager metric=task_fps state=unavailable reason=no reliable focus source
test live::tests::measurement_requires_both_focus_and_a_current_sample ... ok
measurement source=window_manager metric=task_fps state=unavailable reason=registerTaskFpsCallback permission denied
live unavailable: registerTaskFpsCallback permission denied
focus task=7 (FPS unavailable)
stack listener unregistered
stack listener registered epoch=2
live seed task=42 (children=Some([42]) dumpsys_resumed=None dumpsys_root=None)
focus task=42 (FPS unavailable)
stack listener unregistered
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=42 (children=Some([42]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=42 (stats reset)
FPS callback registered task=42 generation=1; waiting for first sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=FPS service disconnected
live unavailable: FPS service disconnected
measurement source=replay metric=task_fps state=waiting reason=focus
measurement source=replay metric=task_fps state=waiting reason=first sample
live focus task=42 (stats reset)
FPS callback registered task=42 generation=2; waiting for first sample
measurement source=replay metric=task_fps state=active
FPS callback unregistered task=42 generation=2
stack listener unregistered
test live::tests::permanent_denial_does_not_retry_on_timer_focus_or_service_death ... ok
test live::tests::provider_recovers_without_tearing_down_focus_or_accepting_an_old_source ... ok
live unavailable: no reliable focus source
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
measurement source=window_manager metric=task_fps state=unavailable reason=FPS service disconnected
live unavailable: FPS service disconnected
measurement source=window_manager metric=task_fps state=waiting reason=focus
live seed task=7 (children=None dumpsys_resumed=Some(7) dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=7 (stats reset)
FPS callback registered task=7 generation=1; waiting for first sample
FPS callback unregistered task=7 generation=1
stack listener unregistered
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=42 (children=Some([42]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=42 (stats reset)
FPS callback registered task=42 generation=1; waiting for first sample
measurement source=window_manager metric=task_fps state=unavailable reason=unregisterTaskFpsCallback permission denied
live unavailable: unregisterTaskFpsCallback permission denied
focus task=42 (FPS unavailable)
stack listener unregistered
test live::tests::provider_retry_does_not_accept_a_pre_restart_snapshot ... ok
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=42 (stats reset)
FPS callback registered task=42 generation=1; waiting for first sample
measurement source=window_manager metric=task_fps state=unavailable reason=FPS unregister failed; retry in 2s
live unavailable: FPS unregister failed; retry in 2s
FPS callback unregistered task=42 generation=1
test live::tests::removal_denial_permanently_disables_only_the_provider ... measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=42 (children=Some([42]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
oklive focus task=42 (stats reset)
FPS callback registered task=42 generation=1; waiting for first sample

measurement source=window_manager metric=task_fps state=waiting reason=first sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=focus service disconnected
live unavailable: focus service disconnected
FPS callback unregistered task=42 generation=1
stack listener unregistered
measurement source=window_manager metric=task_fps state=unavailable reason=no reliable focus source
live unavailable: no reliable focus source
stack listener registered epoch=8
live seed task=42 (children=Some([42]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=42 (stats reset)
FPS callback registered task=42 generation=2; waiting for first sample
measurement source=window_manager metric=task_fps state=active
FPS callback unregistered task=42 generation=2
stack listener unregistered
test live::tests::service_death_bounds_backoff_and_invalidates_all_old_events ... ok
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=42 (children=Some([42]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=unavailable reason=stale task; re-seed in 2s
live unavailable: stale task; re-seed in 2s
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=42 (stats reset)
FPS callback registered task=42 generation=2; waiting for first sample
FPS callback unregistered task=42 generation=2
stack listener unregistered
test dumpsys::command::tests::reject_overflow_instead_of_parsing_a_valid_prefix ... ok
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=7 (stats reset)
FPS callback registered task=7 generation=1; waiting for first sample
test live::tests::stale_task_reseeds_and_retries_same_focus_after_backoff ... ok
measurement source=window_manager metric=task_fps state=waiting reason=focus
live seed task=7 (children=None dumpsys_resumed=Some(7) dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=7 (stats reset)
measurement source=window_manager metric=task_fps state=unavailable reason=no reliable focus source
live unavailable: no reliable focus source
FPS callback registered task=7 generation=1; waiting for first sample
FPS callback unregistered task=7 generation=1
stack listener unregistered
measurement source=window_manager metric=task_fps state=unavailable reason=no reliable focus source
live unavailable: no reliable focus source
FPS callback unregistered task=7 generation=1
stack listener registered epoch=3
live seed task=42 (children=Some([42]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=42 (stats reset)
FPS callback registered task=42 generation=2; waiting for first sample
FPS callback unregistered task=42 generation=2
stack listener unregistered
test live::tests::superseded_dump_latches_permission_denial_but_not_task ... ok
live focus task=8 (stats reset)
FPS callback registered task=8 generation=2; waiting for first sample
FPS callback unregistered task=8 generation=2
stack listener unregistered
test live::tests::transient_focus_lookup_miss_polls_during_backoff_then_subscribes ... ok
measurement source=none metric=task_fps state=unavailable reason=missing protocol
live unavailable: missing protocol
stack listener registered epoch=1
live seed task=2 (children=None dumpsys_resumed=Some(2) dumpsys_root=Some(1))
focus task=2 (FPS unavailable)
focus task=7 (FPS unavailable)
stack listener unregistered
measurement source=none metric=task_fps state=unavailable reason=unsupported SDK
measurement source=none metric=task_fps state=unavailable reason=SurfaceFlinger listener not enabled
test live::tests::new_listener_gain_during_removal_backoff_survives_without_snapshot_access ... ok
test live::tests::missing_provider_keeps_listener_and_asynchronous_dump_independent ... ok
test registry::tests::source_does_not_depend_on_graphics_or_guess_at_a_neighbor ... ok
test live::tests::unavailable_and_unbundled_sources_do_not_start_a_live_session ... ok
test terminal_cli ... ok
test layer::identity::tests::reject_damage_and_unbounded_or_inconsistent_trees ... ok
test dumpsys::command::tests::deadline_bounds_both_blocked_stdout_and_a_child_alive_after_eof ... ok
test layer::tests::worker_discards_history_after_retarget_and_stops_after_denial ... ok

test result: ok. 62 passed; 0 failed; 3 ignored; 0 measured; 0 filtered out; finished in 0.28s

exit=0
```

</details>

### Native listener fixtures

<details>
<summary>Transcript 11 · 146 lines</summary>

```text
$ python3 -B -S tests/m6d_listener.py
   Compiling fps-overlay v0.1.0 (/data/data/com.termux/files/home/fps-overlay)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 4.15s
     Running unittests src/main.rs (target/m6/terminal/aarch64-linux-android/debug/deps/fps_overlay-186a0523ab924b53)

running 1 test
measurement source=sf_listener metric=task_fps state=waiting reason=focus
measurement source=sf_listener metric=task_fps state=waiting reason=first sample
live focus task=42 (stats reset)
FPS callback registered task=42 generation=1; waiting for first sample
measurement source=sf_listener metric=task_fps state=active
measurement source=sf_listener metric=task_fps state=unavailable reason=FPS unregister failed; retry in 2s
live unavailable: FPS unregister failed; retry in 2s
FPS callback unregistered task=42 generation=1
measurement source=sf_listener metric=task_fps state=waiting reason=first sample
live focus task=7 (stats reset)
FPS callback registered task=7 generation=2; waiting for first sample
measurement source=sf_listener metric=task_fps state=active
FPS callback unregistered task=7 generation=2
measurement source=sf_listener metric=task_fps state=waiting reason=first sample
live focus task=42 (stats reset)
FPS callback registered task=42 generation=3; waiting for first sample
measurement source=sf_listener metric=task_fps state=active
FPS callback unregistered task=42 generation=3
measurement source=sf_listener metric=task_fps state=waiting reason=focus
measurement source=sf_listener metric=task_fps state=unavailable reason=addFpsListener denied (READ_FRAME_BUFFER)
live unavailable: addFpsListener denied (READ_FRAME_BUFFER)
measurement source=sf_listener metric=task_fps state=waiting reason=focus
measurement source=sf_listener metric=task_fps state=waiting reason=first sample
live focus task=42 (stats reset)
FPS callback registered task=42 generation=1; waiting for first sample
measurement source=sf_listener metric=task_fps state=unavailable reason=removeFpsListener denied (READ_FRAME_BUFFER)
live unavailable: removeFpsListener denied (READ_FRAME_BUFFER)
measurement source=sf_listener metric=task_fps state=waiting reason=focus
measurement source=sf_listener metric=task_fps state=unavailable reason=FPS registration failed; re-seed in 2s
live unavailable: FPS registration failed; re-seed in 2s
FPS callback unregistered task=7 generation=1
measurement source=sf_listener metric=task_fps state=waiting reason=first sample
live focus task=7 (stats reset)
FPS callback registered task=7 generation=2; waiting for first sample
measurement source=sf_listener metric=task_fps state=active
measurement source=sf_listener metric=task_fps state=unavailable reason=FPS service disconnected
live unavailable: FPS service disconnected
measurement source=sf_listener metric=task_fps state=waiting reason=focus
measurement source=sf_listener metric=task_fps state=waiting reason=first sample
live focus task=7 (stats reset)
FPS callback registered task=7 generation=3; waiting for first sample
measurement source=sf_listener metric=task_fps state=active
FPS callback unregistered task=7 generation=3
M6d native fixture API 31: PASS
test binder::surface_flinger::tests::native_fixture ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 64 filtered out; finished in 0.06s

    Finished `test` profile [unoptimized + debuginfo] target(s) in 0.06s
     Running unittests src/main.rs (target/m6/terminal/aarch64-linux-android/debug/deps/fps_overlay-186a0523ab924b53)

running 1 test
M6d death fixture API 31: PASS
test binder::surface_flinger::tests::death_fixture ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 64 filtered out; finished in 0.04s

    Finished `test` profile [unoptimized + debuginfo] target(s) in 0.02s
     Running unittests src/main.rs (target/m6/terminal/aarch64-linux-android/debug/deps/fps_overlay-186a0523ab924b53)

running 1 test
measurement source=sf_listener metric=task_fps state=waiting reason=focus
measurement source=sf_listener metric=task_fps state=waiting reason=first sample
live focus task=42 (stats reset)
FPS callback registered task=42 generation=1; waiting for first sample
measurement source=sf_listener metric=task_fps state=active
measurement source=sf_listener metric=task_fps state=unavailable reason=FPS unregister failed; retry in 2s
live unavailable: FPS unregister failed; retry in 2s
FPS callback unregistered task=42 generation=1
measurement source=sf_listener metric=task_fps state=waiting reason=first sample
live focus task=7 (stats reset)
FPS callback registered task=7 generation=2; waiting for first sample
measurement source=sf_listener metric=task_fps state=active
FPS callback unregistered task=7 generation=2
measurement source=sf_listener metric=task_fps state=waiting reason=first sample
live focus task=42 (stats reset)
FPS callback registered task=42 generation=3; waiting for first sample
measurement source=sf_listener metric=task_fps state=active
FPS callback unregistered task=42 generation=3
measurement source=sf_listener metric=task_fps state=waiting reason=focus
measurement source=sf_listener metric=task_fps state=unavailable reason=addFpsListener denied (READ_FRAME_BUFFER)
live unavailable: addFpsListener denied (READ_FRAME_BUFFER)
measurement source=sf_listener metric=task_fps state=waiting reason=focus
measurement source=sf_listener metric=task_fps state=waiting reason=first sample
live focus task=42 (stats reset)
FPS callback registered task=42 generation=1; waiting for first sample
measurement source=sf_listener metric=task_fps state=unavailable reason=removeFpsListener denied (READ_FRAME_BUFFER)
live unavailable: removeFpsListener denied (READ_FRAME_BUFFER)
measurement source=sf_listener metric=task_fps state=waiting reason=focus
measurement source=sf_listener metric=task_fps state=unavailable reason=FPS registration failed; re-seed in 2s
live unavailable: FPS registration failed; re-seed in 2s
FPS callback unregistered task=7 generation=1
measurement source=sf_listener metric=task_fps state=waiting reason=first sample
live focus task=7 (stats reset)
FPS callback registered task=7 generation=2; waiting for first sample
measurement source=sf_listener metric=task_fps state=active
measurement source=sf_listener metric=task_fps state=unavailable reason=FPS service disconnected
live unavailable: FPS service disconnected
measurement source=sf_listener metric=task_fps state=waiting reason=focus
measurement source=sf_listener metric=task_fps state=waiting reason=first sample
live focus task=7 (stats reset)
FPS callback registered task=7 generation=3; waiting for first sample
measurement source=sf_listener metric=task_fps state=active
FPS callback unregistered task=7 generation=3
M6d native fixture API 32: PASS
test binder::surface_flinger::tests::native_fixture ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 64 filtered out; finished in 0.02s

    Finished `test` profile [unoptimized + debuginfo] target(s) in 0.02s
     Running unittests src/main.rs (target/m6/terminal/aarch64-linux-android/debug/deps/fps_overlay-186a0523ab924b53)

running 1 test
M6d death fixture API 32: PASS
test binder::surface_flinger::tests::death_fixture ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 64 filtered out; finished in 0.03s

exit=0
$ python3 -B -S tests/m6j_listener.py
   Compiling fps-overlay v0.1.0 (/data/data/com.termux/files/home/fps-overlay)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 3.49s
     Running unittests src/main.rs (target/m6/worker/aarch64-linux-android/debug/deps/fps_overlay-186a0523ab924b53)

running 1 test
M6j supervised fixture API 31: PASS (16 workers, bounded wait, reaping, recovery)
test binder::surface_flinger::tests::supervised_fixture ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 64 filtered out; finished in 3.90s

    Finished `test` profile [unoptimized + debuginfo] target(s) in 0.06s
     Running unittests src/main.rs (target/m6/worker/aarch64-linux-android/debug/deps/fps_overlay-186a0523ab924b53)

running 1 test
M6j supervised fixture API 32: PASS (16 workers, bounded wait, reaping, recovery)
test binder::surface_flinger::tests::supervised_fixture ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 64 filtered out; finished in 4.14s

exit=0
```

</details>

### Isolated builds and package checks

The development tree uses the same pinned inputs and compiler path remaps
as M6l. It does not replace the known-good candidates or the release. The
optional historical M5g launcher was absent from this isolated build tree.

<details>
<summary>Transcript 12 · 209 lines</summary>

```text
$ python3 -B -S - <<'PY'
from pathlib import Path
import sys
sys.path.insert(0, 'scripts')
from m6l_build import rebuild
work = Path('target/m6m/dev').resolve()
work.mkdir(parents=True)
print(rebuild(work))
PY
Checked link fixtures and 266 cached headers; rebuilding in isolation
using cached /data/data/com.termux/files/home/fps-overlay/target/m6m/dev/build/full-lib/libgui.so
using cached /data/data/com.termux/files/home/fps-overlay/target/m6m/dev/build/full-lib/libc++.so
using cached /data/data/com.termux/files/home/fps-overlay/target/m6m/dev/build/full-lib/libutils.so
using cached /data/data/com.termux/files/home/fps-overlay/target/m6m/dev/build/full-lib/libui.so
using cached /data/data/com.termux/files/home/fps-overlay/target/m6m/dev/build/full-lib/libbinder.so
using cached /data/data/com.termux/files/home/fps-overlay/target/m6m/dev/build/full-lib/libinput.so
using cached /data/data/com.termux/files/home/fps-overlay/target/m6m/dev/build/full-lib/libnativewindow.so
using cached /data/data/com.termux/files/home/fps-overlay/target/m6m/dev/build/full-lib/libbinder_ndk.so
using cached /data/data/com.termux/files/home/fps-overlay/target/m6m/dev/build/full-lib/liblog.so
cached libs hash-verified against SHA256SUMS
   Compiling libm v0.2.16
   Compiling allocator-api2 v0.2.22
   Compiling foldhash v0.1.5
   Compiling libc v0.2.191
   Compiling equivalent v1.0.3
   Compiling fps-overlay v0.1.0 (/data/data/com.termux/files/home/fps-overlay/target/m6m/dev)
   Compiling hashbrown v0.15.5
   Compiling core_maths v0.1.1
   Compiling ttf-parser v0.25.1
   Compiling fontdue v0.9.5
    Finished `release` profile [optimized] target(s) in 15.70s
fps-overlay: API 30 checked 122 imports ['LIBBINDER_NDK', 'LIBC', 'LIBC_P'], NEEDED=['libdl.so', 'libbinder_ndk.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
libfps_full_v4.so: 189/189 imports verified, input=True, NEEDED=['libgui.so', 'libbinder.so', 'libutils.so', 'libnativewindow.so', 'libc++.so', 'libdl.so', 'libc.so'], 4/16 KiB OK sha256=67ad6539886f829a7f13559e3a1611d026bee05a7348234ae3d6d0caa5359710
libfps_draw_v4.so: 70/70 imports verified, input=False, NEEDED=['libgui.so', 'libutils.so', 'libnativewindow.so', 'libc++.so', 'libdl.so', 'libc.so'], 4/16 KiB OK sha256=73a1009f9ff4bf8caf2ef53b2ec6d1898f6fccb065d14de35d48134aea5e5ad0
libfps_qpr2_v4.so: 87/87 imports verified, input=False, NEEDED=['libgui.so', 'libbinder.so', 'libutils.so', 'libnativewindow.so', 'libc++.so', 'libbinder_ndk.so', 'libdl.so', 'libc.so'], 4/16 KiB OK sha256=58f707af3ba8a1019c2b449b58b9553318a185d990adcee33dfc2d58ee20d05e
fps-overlay: API 30 checked 122 imports ['LIBBINDER_NDK', 'LIBC', 'LIBC_P'], NEEDED=['libdl.so', 'libbinder_ndk.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
target/m6/aarch64-linux-android/release/fps-overlay bytes=1314184 sha256=8a44b63e7c146009283eea008c1624838723eb8c642c2d2cb6d27095d19bd823
== readelf -d target/m6/compat
  0x0000000000000001 (NEEDED)     Shared library: [libdl.so]
  0x0000000000000001 (NEEDED)     Shared library: [libz.so]
  0x0000000000000001 (NEEDED)     Shared library: [libc.so]
-rwx------. 1 u0_a316 u0_a316 51K Dec 28 00:56 target/m6/compat
== readelf -d target/m6/qpr2-compat
  0x0000000000000001 (NEEDED)     Shared library: [libdl.so]
  0x0000000000000001 (NEEDED)     Shared library: [libz.so]
  0x0000000000000001 (NEEDED)     Shared library: [libc.so]
-rwx------. 1 u0_a316 u0_a316 50K Dec 28 00:56 target/m6/qpr2-compat
API 36 private link fixtures verified. Runtime qualification remains pending.
API 31 libfps_listener_v1.so: 20 imports verified, 4/16 KiB OK sha256=5b26497e10cce831af3908db37bf42c95d48ff97cb488ecf1ac6fd6b14d5a834
API 32 libfps_listener_v1.so: 20 imports verified, 4/16 KiB OK sha256=89cef30fb331de81098c5db55faacfa15d26bbe2f08f1eca0255a6c915a25c26
30 factory.so: 42 imports, 0 expected SDK 36 gaps, no input, 4/16 KiB OK sha256=036740eeff5451466a2fe2db5aaef6a33859b2942bf1f89b83e8902e32d7234d
compat-factory: API 30 checked 45 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
30 libfps_android11_v4.so: 114 imports, 7 expected SDK 36 gaps, no input, 4/16 KiB OK sha256=9cac88da37e311b1aa2e4c798667ceab65be281bf834ab7d2b2fb30fd3de6e23
compat-draw: API 30 checked 45 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 30 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 30 checked 15 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 30 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 30 checked 23 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 30 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 30 checked 24 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 30 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 30 checked 25 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
M6g target/m6/draw/30 manifest sha256=1c8e6e86ff62e739b1d31260c0debd0f02bfd1cfb244b5254d82f7c1cd188998
31 factory.so: 47 imports, 0 expected SDK 36 gaps, no input, 4/16 KiB OK sha256=b3af37bd16edcaf4255b528bcb44dc58e63f25e28cb8a99704103d762b5b17b8
compat-factory: API 30 checked 45 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
31 libfps_android12_v4.so: 119 imports, 6 expected SDK 36 gaps, no input, 4/16 KiB OK sha256=b2f7d512e9b55efbdafaf9c3c2a1b0fadd68a8ef2a3d35c24d6014b8dbb41e54
compat-draw: API 30 checked 45 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 30 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 30 checked 15 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 30 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 30 checked 23 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 30 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 30 checked 24 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 30 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 30 checked 25 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
M6g target/m6/draw/31 manifest sha256=cceefc73defa652008635c64d0847b90b008d1bc123d4594707c145774590299
32 factory.so: 47 imports, 0 expected SDK 36 gaps, no input, 4/16 KiB OK sha256=edb01dfdd9f2ff5665176e906d548ac1c20fa15e09a14854b628b0b47a81c4c4
compat-factory: API 30 checked 45 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
32 libfps_android12l_v4.so: 120 imports, 7 expected SDK 36 gaps, no input, 4/16 KiB OK sha256=9a20167dfc399dae2c8cadc152b0a610859212f3276a2cd60ebe75e415baaf02
compat-draw: API 30 checked 45 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 30 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 30 checked 15 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 30 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 30 checked 23 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 30 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 30 checked 24 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 30 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 30 checked 25 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
M6g target/m6/draw/32 manifest sha256=97f838e80c671a4e24c6879a66241614c3406c69fa9dddcb27d450782cca6fb1
37.0 factory.so: 49 imports, 0 expected SDK 36 gaps, no input, 4/16 KiB OK sha256=3a14ac077d5d7749ebfcf3b3ca4fbbd2518aca7d889d7d4144d0d8338d934bea
compat-factory: API 33 checked 45 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
37.0 libfps_android17_v4.so: 89 imports, 2 expected SDK 36 gaps, no input, 4/16 KiB OK sha256=1768e0a4b49ff2af33a63d223ab3515fea73a7f4474cd13f6e1104cd98a9b97c
compat-draw: API 33 checked 45 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 33 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 33 checked 14 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 33 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 33 checked 22 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 33 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 33 checked 23 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 33 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 33 checked 24 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
M6f target/m6/draw/37.0 manifest sha256=a6d0f3607f8d296ec6bb05aa6875d4dfcca0c80c89533ed55d8c5143eaff9071
37.2 factory.so: 50 imports, 2 expected SDK 36 gaps, no input, 4/16 KiB OK sha256=3c77d24877449d974cca1a56b62097a5b69a415a7d00ae58e9ca566001810ef7
compat-factory: API 33 checked 45 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
37.2 libfps_android17_qpr2_v4.so: 90 imports, 4 expected SDK 36 gaps, no input, 4/16 KiB OK sha256=c99fc5341e847b1f6c68adb1d97bb8ead8f8f0bef61c3ed1c3afd664991aadd7
compat-draw: API 33 checked 45 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 33 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 33 checked 14 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 33 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 33 checked 22 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 33 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 33 checked 23 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 33 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 33 checked 24 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
M6f target/m6/draw/37.2 manifest sha256=6807bcd0a1e3b1429684aeda018118281810dc8caa12b0009adf860ad75ba6d0
libfps_android13_v4.so: 106/110 imports verified; 4 expected absent from link fixtures, input=False, NEEDED=['libgui.so', 'libbinder.so', 'libutils.so', 'libnativewindow.so', 'libc++.so', 'libdl.so', 'libc.so'], 4/16 KiB OK sha256=c67142f0697c8c470f462e4d2844149028ac55da10a82f11e4ee9d2f34592b6f
libfps_android14_v4.so: 90/91 imports verified; 1 expected absent from link fixtures, input=False, NEEDED=['libgui.so', 'libbinder.so', 'libutils.so', 'libnativewindow.so', 'libc++.so', 'libbinder_ndk.so', 'libdl.so', 'libc.so'], 4/16 KiB OK sha256=d06fa3d62a3784d85790ef77ba38c00546781df07aad07a4c4f8305bc683f2b1
libfps_android15_v4.so: 91/91 imports verified, input=False, NEEDED=['libgui.so', 'libbinder.so', 'libutils.so', 'libnativewindow.so', 'libc++.so', 'libbinder_ndk.so', 'libdl.so', 'libc.so'], 4/16 KiB OK sha256=0fa53a8eeedab8eac9cc64a0927d11047bd7792b4ba2e8fe7bddc16701878817
PASS 1 SDK 36.0 libfps_full_v4.so: 189 imports, 0 expected SDK 36 gaps, 4/16 KiB OK sha256=67ad6539886f829a7f13559e3a1611d026bee05a7348234ae3d6d0caa5359710
PASS 2 SDK 36.0 libfps_draw_v4.so: 70 imports, 0 expected SDK 36 gaps, 4/16 KiB OK sha256=73a1009f9ff4bf8caf2ef53b2ec6d1898f6fccb065d14de35d48134aea5e5ad0
PASS 4 SDK 36.1 libfps_qpr2_v4.so: 87 imports, 0 expected SDK 36 gaps, 4/16 KiB OK sha256=58f707af3ba8a1019c2b449b58b9553318a185d990adcee33dfc2d58ee20d05e
PASS 8 SDK 35 libfps_android15_v4.so: 91 imports, 0 expected SDK 36 gaps, 4/16 KiB OK sha256=0fa53a8eeedab8eac9cc64a0927d11047bd7792b4ba2e8fe7bddc16701878817
PASS 16 SDK 34 libfps_android14_v4.so: 91 imports, 1 expected SDK 36 gaps, 4/16 KiB OK sha256=d06fa3d62a3784d85790ef77ba38c00546781df07aad07a4c4f8305bc683f2b1
PASS 32 SDK 33 libfps_android13_v4.so: 110 imports, 4 expected SDK 36 gaps, 4/16 KiB OK sha256=c67142f0697c8c470f462e4d2844149028ac55da10a82f11e4ee9d2f34592b6f
PASS 64 SDK 37.0 libfps_android17_v4.so: 89 imports, 2 expected SDK 36 gaps, 4/16 KiB OK sha256=1768e0a4b49ff2af33a63d223ab3515fea73a7f4474cd13f6e1104cd98a9b97c
PASS 128 SDK 37.2 libfps_android17_qpr2_v4.so: 90 imports, 4 expected SDK 36 gaps, 4/16 KiB OK sha256=c99fc5341e847b1f6c68adb1d97bb8ead8f8f0bef61c3ed1c3afd664991aadd7
PASS 256 SDK 30 libfps_android11_v4.so: 114 imports, 7 expected SDK 36 gaps, 4/16 KiB OK sha256=9cac88da37e311b1aa2e4c798667ceab65be281bf834ab7d2b2fb30fd3de6e23
PASS 512 SDK 31 libfps_android12_v4.so: 119 imports, 6 expected SDK 36 gaps, 4/16 KiB OK sha256=b2f7d512e9b55efbdafaf9c3c2a1b0fadd68a8ef2a3d35c24d6014b8dbb41e54
PASS 1024 SDK 32 libfps_android12l_v4.so: 120 imports, 7 expected SDK 36 gaps, 4/16 KiB OK sha256=9a20167dfc399dae2c8cadc152b0a610859212f3276a2cd60ebe75e415baaf02
PASS 2048 SDK 31 libfps_listener_v1.so: 20 imports, 0 expected SDK 36 gaps, 4/16 KiB OK sha256=5b26497e10cce831af3908db37bf42c95d48ff97cb488ecf1ac6fd6b14d5a834
PASS 4096 SDK 32 libfps_listener_v1.so: 20 imports, 0 expected SDK 36 gaps, 4/16 KiB OK sha256=89cef30fb331de81098c5db55faacfa15d26bbe2f08f1eca0255a6c915a25c26
launcher: API 30 checked 122 imports ['LIBBINDER_NDK', 'LIBC', 'LIBC_P'], NEEDED=['libdl.so', 'libbinder_ndk.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
fps-overlay: API 30 checked 122 imports ['LIBBINDER_NDK', 'LIBC', 'LIBC_P'], NEEDED=['libdl.so', 'libbinder_ndk.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
fps-overlay bytes=1908760 sha256=72e6ead393ff6ecdec1d3e41bf2cb3e29b2058da1107fee1095e8aafafb6eb6d
inventory.json bytes=70823 sha256=1b763f4e109b5d5440f5b1d481fe15b44a329417bd390838821a02a7c44cff96
   1 SDK 36.0 full     profile-or-experimental imports=189 fixtureGaps=0
   2 SDK 36.0 draw     profile-or-experimental imports=70 fixtureGaps=0
   4 SDK 36.1 draw     experimental            imports=87 fixtureGaps=0
   8 SDK 35   draw     offline                 imports=91 fixtureGaps=0
  16 SDK 34   draw     offline                 imports=91 fixtureGaps=1
  32 SDK 33   draw     offline                 imports=110 fixtureGaps=4
  64 SDK 37.0 draw     offline                 imports=89 fixtureGaps=2
 128 SDK 37.2 draw     offline                 imports=90 fixtureGaps=4
 256 SDK 30   draw     offline                 imports=114 fixtureGaps=7
 512 SDK 31   draw     offline                 imports=119 fixtureGaps=6
1024 SDK 32   draw     offline                 imports=120 fixtureGaps=7
2048 SDK 31   listener offline                 imports=20 fixtureGaps=0
4096 SDK 32   listener offline                 imports=20 fixtureGaps=0
PASS FPSPACK2 candidate and matching FPSPACK1 rollback; no qualification
/data/data/com.termux/files/home/fps-overlay/target/m6m/dev/target/m6
exit=0
$ sh target/m6m/dev/scripts/build_terminal.sh
   Compiling libc v0.2.191
   Compiling fps-overlay v0.1.0 (/data/data/com.termux/files/home/fps-overlay/target/m6m/dev)
    Finished `release` profile [optimized] target(s) in 8.27s
fps-overlay: API 30 checked 111 imports ['LIBBINDER_NDK', 'LIBC'], NEEDED=['libdl.so', 'libbinder_ndk.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
terminal build: target/m6/terminal/aarch64-linux-android/release/fps-overlay
exit=0
$ python3 -B -S target/m6m/dev/scripts/m6j_package.py --check
launcher: API 30 checked 122 imports ['LIBBINDER_NDK', 'LIBC', 'LIBC_P'], NEEDED=['libdl.so', 'libbinder_ndk.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
fps-overlay: API 30 checked 122 imports ['LIBBINDER_NDK', 'LIBC', 'LIBC_P'], NEEDED=['libdl.so', 'libbinder_ndk.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
fps-overlay bytes=1908760 sha256=72e6ead393ff6ecdec1d3e41bf2cb3e29b2058da1107fee1095e8aafafb6eb6d
inventory.json bytes=70823 sha256=1b763f4e109b5d5440f5b1d481fe15b44a329417bd390838821a02a7c44cff96
   1 SDK 36.0 full     profile-or-experimental imports=189 fixtureGaps=0
   2 SDK 36.0 draw     profile-or-experimental imports=70 fixtureGaps=0
   4 SDK 36.1 draw     experimental            imports=87 fixtureGaps=0
   8 SDK 35   draw     offline                 imports=91 fixtureGaps=0
  16 SDK 34   draw     offline                 imports=91 fixtureGaps=1
  32 SDK 33   draw     offline                 imports=110 fixtureGaps=4
  64 SDK 37.0 draw     offline                 imports=89 fixtureGaps=2
 128 SDK 37.2 draw     offline                 imports=90 fixtureGaps=4
 256 SDK 30   draw     offline                 imports=114 fixtureGaps=7
 512 SDK 31   draw     offline                 imports=119 fixtureGaps=6
1024 SDK 32   draw     offline                 imports=120 fixtureGaps=7
2048 SDK 31   listener offline                 imports=20 fixtureGaps=0
4096 SDK 32   listener offline                 imports=20 fixtureGaps=0
PASS FPSPACK2 byte comparison and matching FPSPACK1 rollback; no qualification
exit=0
$ python3 -B -S target/m6m/dev/tests/m6j_bundle.py
PASS v1 to v2: complete inventory, eligible mask 7, offline mask 8184
PASS index: index digest mismatch
PASS payload: index digest mismatch
PASS digest: index digest mismatch
PASS payload hash: payload digest mismatch
PASS padding hash: index digest mismatch
PASS padding: nonzero v2 padding
PASS truncated: invalid footer
PASS trailing byte: unexpected trailing bytes
PASS missing listener: incomplete v2 inventory
PASS version: invalid footer
PASS empty: invalid entry count
PASS capacity: invalid entry count
PASS duplicate: duplicate backend
PASS unknown: wrong v2 module ID or ABI
PASS composite: wrong v2 module ID or ABI
PASS graphics ABI: wrong v2 module ID or ABI
PASS listener ABI: wrong v2 module ID or ABI
PASS misaligned: invalid payload range
PASS overlap: invalid payload range
PASS overflow: invalid payload range
PASS listener SDK swap: wrong v2 module ELF
PASS class: invalid backend ELF
PASS dependency: wrong v2 module ELF
PASS SONAME: wrong v2 module ELF
PASS query: wrong v2 module ELF
PASS sparse oversize file: invalid package size
SKIP M5g launcher: qualified package absent
PASS rejected stages preserved v2; rollback restored v1 and its report; no extraction
exit=0
```

</details>

### Output failures and passive CLI

Each test runs locally without graphics or Binder startup. The readerless
pipe returns EPIPE, the saturated nonblocking pipe EAGAIN, and the capped
file EFBIG. A normal blocking pipe with an open but stalled reader is not
covered by this write-error handling.

```text
$ python3 -B -S tests/m6m_output.py target/m6m/dev/target/m6/aarch64-linux-android/release/fps-overlay target/m6m/dev/target/m6/terminal/aarch64-linux-android/release/fps-overlay
target/m6m/dev/target/m6/aarch64-linux-android/release/fps-overlay --help exit=1 fps-overlay: stdout: Broken pipe (os error 32)
target/m6m/dev/target/m6/aarch64-linux-android/release/fps-overlay --compat exit=1 fps-overlay: stdout: Broken pipe (os error 32)
PASS both streams failed: exit=1; argument error with failed stderr: exit=2
target/m6m/dev/target/m6/aarch64-linux-android/release/fps-overlay --help exit=1 fps-overlay: stdout: Try again (os error 11)
target/m6m/dev/target/m6/aarch64-linux-android/release/fps-overlay --compat exit=1 fps-overlay: stdout: Try again (os error 11)
PASS both streams failed: exit=1; argument error with failed stderr: exit=2
target/m6m/dev/target/m6/aarch64-linux-android/release/fps-overlay --help exit=1 fps-overlay: stdout: File too large (os error 27)
target/m6m/dev/target/m6/aarch64-linux-android/release/fps-overlay --compat exit=1 fps-overlay: stdout: File too large (os error 27)
PASS both streams failed: exit=1; argument error with failed stderr: exit=2
target/m6m/dev/target/m6/terminal/aarch64-linux-android/release/fps-overlay --help exit=1 fps-overlay: stdout: Broken pipe (os error 32)
PASS both streams failed: exit=1; argument error with failed stderr: exit=2
target/m6m/dev/target/m6/terminal/aarch64-linux-android/release/fps-overlay --help exit=1 fps-overlay: stdout: Try again (os error 11)
PASS both streams failed: exit=1; argument error with failed stderr: exit=2
target/m6m/dev/target/m6/terminal/aarch64-linux-android/release/fps-overlay --help exit=1 fps-overlay: stdout: File too large (os error 27)
PASS both streams failed: exit=1; argument error with failed stderr: exit=2
exit=0
$ python3 -B -S tests/m6m_output.py target/m6m/dev/target/m6/candidate/fps-overlay target/m6m/dev/target/m6/terminal/aarch64-linux-android/release/fps-overlay
target/m6m/dev/target/m6/candidate/fps-overlay --help exit=1 fps-overlay: stdout: Broken pipe (os error 32)
target/m6m/dev/target/m6/candidate/fps-overlay --compat exit=1 fps-overlay: stdout: Broken pipe (os error 32)
PASS both streams failed: exit=1; argument error with failed stderr: exit=2
target/m6m/dev/target/m6/candidate/fps-overlay --help exit=1 fps-overlay: stdout: Try again (os error 11)
target/m6m/dev/target/m6/candidate/fps-overlay --compat exit=1 fps-overlay: stdout: Try again (os error 11)
PASS both streams failed: exit=1; argument error with failed stderr: exit=2
target/m6m/dev/target/m6/candidate/fps-overlay --help exit=1 fps-overlay: stdout: File too large (os error 27)
target/m6m/dev/target/m6/candidate/fps-overlay --compat exit=1 fps-overlay: stdout: File too large (os error 27)
PASS both streams failed: exit=1; argument error with failed stderr: exit=2
target/m6m/dev/target/m6/terminal/aarch64-linux-android/release/fps-overlay --help exit=1 fps-overlay: stdout: Broken pipe (os error 32)
PASS both streams failed: exit=1; argument error with failed stderr: exit=2
target/m6m/dev/target/m6/terminal/aarch64-linux-android/release/fps-overlay --help exit=1 fps-overlay: stdout: Try again (os error 11)
PASS both streams failed: exit=1; argument error with failed stderr: exit=2
target/m6m/dev/target/m6/terminal/aarch64-linux-android/release/fps-overlay --help exit=1 fps-overlay: stdout: File too large (os error 27)
PASS both streams failed: exit=1; argument error with failed stderr: exit=2
exit=0
$ python3 -B -S tests/m6b_passive.py target/m6m/dev/target/m6/candidate/fps-overlay target/m6m/dev/target/m6/terminal/aarch64-linux-android/release/fps-overlay
PASS SDK 36: --layer-fps refused without lock, child process or Binder activity
PASS /data/data/com.termux/files/home/fps-overlay/target/m6m/dev/target/m6/candidate/fps-overlay: --help, -h, --compat (v2 package read-only, no extraction), no Binder or graphics activity
PASS SDK 36: --layer-fps refused without lock, child process or Binder activity
PASS /data/data/com.termux/files/home/fps-overlay/target/m6m/dev/target/m6/terminal/aarch64-linux-android/release/fps-overlay: --help, -h, --compat (terminal rejected --compat), no Binder or graphics activity
exit=0
```

### Infinix harness checks

The first run overlapped local package tests on this same phone. The idle
check saw two processes named fps-overlay, neither the staged overlay PID
16904 nor its probe PID 16909. Recheck after the other commands finished;
run the live checks alone. The second attempt confirmed EPIPE cleanup and
the normal restart, then shell UID 2000 was denied named FIFO creation.
The Rust test above exercises a real FIFO as the Termux UID. Use a directory
and an oversized file in the shell harness. Both failed runs cleaned staging.

<details>
<summary>Transcript 13 · 344 lines</summary>

```text
$ adb -s emulator-5554 shell 'dumpsys window policy | grep "^ *inputRestricted="'
      inputRestricted=false
exit=0
$ python3 -B -S tests/m6m_device.py --serial emulator-5554 target/m6m/dev/target/m6/candidate/fps-overlay target/m6m/dev/target/m6/terminal/aarch64-linux-android/release/fps-overlay
ANDROID_SERIAL=emulator-5554
$ adb get-serialno
emulator-5554
exit=0
$ adb shell 'getprop ro.build.fingerprint'
Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys
exit=0
$ adb shell id
uid=2000(shell) gid=2000(shell) groups=2000(shell),1004(input),1007(log),1011(adb),1015(sdcard_rw),1028(sdcard_r),1078(ext_data_rw),1079(ext_obb_rw),3001(net_bt_admin),3002(net_bt),3003(inet),3006(net_bw_stats),3009(readproc),3011(uhid),3012(readtracefs) context=u:r:shell:s0
exit=0
$ adb shell getenforce
Enforcing
exit=0
$ adb shell 'getprop ro.product.cpu.abi'
arm64-v8a
exit=0
$ adb shell 'getprop ro.build.version.sdk'
36
exit=0
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
$ adb shell 'getconf PAGE_SIZE'
4096
exit=0
$ adb shell 'dumpsys power | grep "^  mWakefulness="'
  mWakefulness=Awake
exit=0
$ adb shell 'wm size'
Physical size: 1224x2720
exit=0
$ adb shell 'wm density'
Physical density: 480
Override density: 356
exit=0
$ adb shell 'dumpsys window policy | grep "^ *inputRestricted="'
      inputRestricted=false
exit=0
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'set -o pipefail; dumpsys SurfaceFlinger --list | awk '"'"'NF {seen=1} /fps_overlay|fps_probe_|fps_underly/ {found=1} END {print seen+0, found+0}'"'"''
1 0
exit=0
$ adb shell 'set -o pipefail; dumpsys input | awk '"'"'/^  RecentQueue:/ {seen=1} /fps_overlay|fps_probe_|fps_underly/ {found=1} END {print seen+0, found+0}'"'"''
1 0
exit=0
$ adb shell 'mkdir -m 700 /data/local/tmp/m6m.6b8073d1'
exit=0
$ adb push target/m6m/dev/target/m6/candidate/fps-overlay /data/local/tmp/m6m.6b8073d1/fps-overlay
target/m6m/dev/target/m6/candidate/fps-overlay: 1 file pushed, 0 skipped. 223.5 MB/s (1908760 bytes in 0.008s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m6m.6b8073d1/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6m.6b8073d1/fps-overlay'
72e6ead393ff6ecdec1d3e41bf2cb3e29b2058da1107fee1095e8aafafb6eb6d  /data/local/tmp/m6m.6b8073d1/fps-overlay
exit=0
$ adb push target/m6m/dev/target/m6/terminal/aarch64-linux-android/release/fps-overlay /data/local/tmp/m6m.6b8073d1/terminal
target/m6m/dev/target/m6/terminal/aarch64-linux-android/release/fps-overlay: 1 file pushed, 0 skipped. 118.5 MB/s (858040 bytes in 0.007s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m6m.6b8073d1/terminal'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6m.6b8073d1/terminal'
beb2b069890db3a12ce87ca9f7d7520b8a5fc3d88e6642898b72e5fad61b8110  /data/local/tmp/m6m.6b8073d1/terminal
exit=0
$ adb shell 'set -o pipefail; /data/local/tmp/m6m.6b8073d1/fps-overlay --verbose --state /data/local/tmp/m6m.6b8073d1/state --hold-secs 3 --x 61.25 --y 330.5 2>/data/local/tmp/m6m.6b8073d1/stderr | sed '"'"'/^event loop hold=/q'"'"''
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=full pid=16909 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=16904 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
state missing/corrupt; using default (40,300)
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=circle buffer=125x125 pos=(61.25,330.5)
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=317 (children=Some([317]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=317 (stats reset)
FPS callback registered task=317 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=3s input=true
exit=1
$ adb shell 'cat /data/local/tmp/m6m.6b8073d1/stderr'
fps-overlay: stdout: Broken pipe (os error 32)
exit=0
$ adb shell 'pidof fps-overlay'
16982 16995
exit=0
$ adb shell 'rm -f /data/local/tmp/m6m.6b8073d1/fps-overlay /data/local/tmp/m6m.6b8073d1/terminal /data/local/tmp/m6m.6b8073d1/state /data/local/tmp/m6m.6b8073d1/fifo /data/local/tmp/m6m.6b8073d1/stderr /data/local/tmp/m6m.6b8073d1/capped'
exit=0
$ adb shell 'rmdir /data/local/tmp/m6m.6b8073d1'
exit=0
Traceback (most recent call last):
  File "/data/data/com.termux/files/home/fps-overlay/tests/m6m_device.py", line 104, in <module>
    main()
    ~~~~^^
  File "/data/data/com.termux/files/home/fps-overlay/tests/m6m_device.py", line 95, in main
    exercise(directory)
    ~~~~~~~~^^^^^^^^^^^
  File "/data/data/com.termux/files/home/fps-overlay/tests/m6m_device.py", line 45, in exercise
    full(closed_pipe(live + ' --x 61.25 --y 330.5', 'event loop hold=', error))
         ~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/data/data/com.termux/files/home/fps-overlay/tests/m6m_device.py", line 32, in closed_pipe
    idle()
    ~~~~^^
  File "/data/data/com.termux/files/home/fps-overlay/tests/m6m_device.py", line 15, in idle
    assert not shell('pidof fps-overlay', expect=1)
               ~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/data/data/com.termux/files/home/fps-overlay/tests/m5c_device.py", line 45, in shell
    return adb('shell', command, **kw)
  File "/data/data/com.termux/files/home/fps-overlay/tests/m5c_device.py", line 40, in adb
    assert result.returncode == expect, result.stdout
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: 16982 16995

exit=1
$ adb -s emulator-5554 shell pidof fps-overlay
exit=1
$ adb -s emulator-5554 shell ps -p 16904,16909,16982,16995 -o UID,PID,NAME
  UID   PID NAME
exit=1
$ python3 -B -S tests/m6m_device.py --serial emulator-5554 target/m6m/dev/target/m6/candidate/fps-overlay target/m6m/dev/target/m6/terminal/aarch64-linux-android/release/fps-overlay
ANDROID_SERIAL=emulator-5554
$ adb get-serialno
emulator-5554
exit=0
$ adb shell 'getprop ro.build.fingerprint'
Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys
exit=0
$ adb shell id
uid=2000(shell) gid=2000(shell) groups=2000(shell),1004(input),1007(log),1011(adb),1015(sdcard_rw),1028(sdcard_r),1078(ext_data_rw),1079(ext_obb_rw),3001(net_bt_admin),3002(net_bt),3003(inet),3006(net_bw_stats),3009(readproc),3011(uhid),3012(readtracefs) context=u:r:shell:s0
exit=0
$ adb shell getenforce
Enforcing
exit=0
$ adb shell 'getprop ro.product.cpu.abi'
arm64-v8a
exit=0
$ adb shell 'getprop ro.build.version.sdk'
36
exit=0
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
$ adb shell 'getconf PAGE_SIZE'
4096
exit=0
$ adb shell 'dumpsys power | grep "^  mWakefulness="'
  mWakefulness=Awake
exit=0
$ adb shell 'wm size'
Physical size: 1224x2720
exit=0
$ adb shell 'wm density'
Physical density: 480
Override density: 356
exit=0
$ adb shell 'dumpsys window policy | grep "^ *inputRestricted="'
      inputRestricted=false
exit=0
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'set -o pipefail; dumpsys SurfaceFlinger --list | awk '"'"'NF {seen=1} /fps_overlay|fps_probe_|fps_underly/ {found=1} END {print seen+0, found+0}'"'"''
1 0
exit=0
$ adb shell 'set -o pipefail; dumpsys input | awk '"'"'/^  RecentQueue:/ {seen=1} /fps_overlay|fps_probe_|fps_underly/ {found=1} END {print seen+0, found+0}'"'"''
1 0
exit=0
$ adb shell 'mkdir -m 700 /data/local/tmp/m6m.24142fe2'
exit=0
$ adb push target/m6m/dev/target/m6/candidate/fps-overlay /data/local/tmp/m6m.24142fe2/fps-overlay
target/m6m/dev/target/m6/candidate/fps-overlay: 1 file pushed, 0 skipped. 104.5 MB/s (1908760 bytes in 0.017s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m6m.24142fe2/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6m.24142fe2/fps-overlay'
72e6ead393ff6ecdec1d3e41bf2cb3e29b2058da1107fee1095e8aafafb6eb6d  /data/local/tmp/m6m.24142fe2/fps-overlay
exit=0
$ adb push target/m6m/dev/target/m6/terminal/aarch64-linux-android/release/fps-overlay /data/local/tmp/m6m.24142fe2/terminal
target/m6m/dev/target/m6/terminal/aarch64-linux-android/release/fps-overlay: 1 file pushed, 0 skipped. 96.0 MB/s (858040 bytes in 0.009s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m6m.24142fe2/terminal'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6m.24142fe2/terminal'
beb2b069890db3a12ce87ca9f7d7520b8a5fc3d88e6642898b72e5fad61b8110  /data/local/tmp/m6m.24142fe2/terminal
exit=0
$ adb shell 'set -o pipefail; /data/local/tmp/m6m.24142fe2/fps-overlay --verbose --state /data/local/tmp/m6m.24142fe2/state --hold-secs 3 --x 61.25 --y 330.5 2>/data/local/tmp/m6m.24142fe2/stderr | sed '"'"'/^event loop hold=/q'"'"''
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=full pid=17510 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=17508 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
state missing/corrupt; using default (40,300)
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=circle buffer=125x125 pos=(61.25,330.5)
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=317 (children=Some([317]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=317 (stats reset)
FPS callback registered task=317 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=3s input=true
exit=1
$ adb shell 'cat /data/local/tmp/m6m.24142fe2/stderr'
fps-overlay: stdout: Broken pipe (os error 32)
exit=0
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'set -o pipefail; dumpsys SurfaceFlinger --list | awk '"'"'NF {seen=1} /fps_overlay|fps_probe_|fps_underly/ {found=1} END {print seen+0, found+0}'"'"''
1 0
exit=0
$ adb shell 'set -o pipefail; dumpsys input | awk '"'"'/^  RecentQueue:/ {seen=1} /fps_overlay|fps_probe_|fps_underly/ {found=1} END {print seen+0, found+0}'"'"''
1 0
exit=0
$ adb shell 'cat /data/local/tmp/m6m.24142fe2/state'
61.25 330.5
exit=0
$ adb shell '/data/local/tmp/m6m.24142fe2/fps-overlay --verbose --state /data/local/tmp/m6m.24142fe2/state --hold-secs 3'
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=full pid=17570 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=17567 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
state loaded (61.25,330.5)
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=circle buffer=125x125 pos=(61.25,330.5)
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=317 (children=Some([317]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=317 (stats reset)
FPS callback registered task=317 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=3s input=true
measurement source=window_manager metric=task_fps state=active
live fps task=317 fps=38 samples=1 avg=38 min=38 max=38
measurement source=window_manager metric=task_fps state=unavailable reason=focus lost; waiting for next task
live unavailable: focus lost; waiting for next task
FPS callback unregistered task=317 generation=1
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=2 (stats reset)
FPS callback registered task=2 generation=2; waiting for first sample
measurement source=window_manager metric=task_fps state=active
live fps task=2 fps=103 samples=1 avg=103 min=103 max=103
live fps task=2 fps=120 samples=2 avg=112 min=103 max=120
live fps task=2 fps=111 samples=3 avg=111 min=103 max=120
live fps task=2 fps=58 samples=4 avg=98 min=58 max=120
live fps task=2 fps=120 samples=5 avg=102 min=58 max=120
loop done presented=9 skipped=0 wakeups=17
state saved on exit (61.25,330.5)
FPS callback unregistered task=2 generation=2
stack listener unregistered
exiting cleanly pos=(61.25,330.5)
exit=0
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'set -o pipefail; dumpsys SurfaceFlinger --list | awk '"'"'NF {seen=1} /fps_overlay|fps_probe_|fps_underly/ {found=1} END {print seen+0, found+0}'"'"''
1 0
exit=0
$ adb shell 'set -o pipefail; dumpsys input | awk '"'"'/^  RecentQueue:/ {seen=1} /fps_overlay|fps_probe_|fps_underly/ {found=1} END {print seen+0, found+0}'"'"''
1 0
exit=0
$ adb shell 'set -o pipefail; /data/local/tmp/m6m.24142fe2/terminal --terminal --hold-secs 2 2>/data/local/tmp/m6m.24142fe2/stderr | sed '"'"'/^fps-overlay terminal pid=/q'"'"''
presentation mode=terminal downgrade=none
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=2 (children=Some([2]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=2 (stats reset)
FPS callback registered task=2 generation=1; waiting for first sample
fps-overlay terminal pid=17631 binderPoolStarts=1
exit=1
$ adb shell 'cat /data/local/tmp/m6m.24142fe2/stderr'
fps-overlay: stdout: Broken pipe (os error 32)
exit=0
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'set -o pipefail; dumpsys SurfaceFlinger --list | awk '"'"'NF {seen=1} /fps_overlay|fps_probe_|fps_underly/ {found=1} END {print seen+0, found+0}'"'"''
1 0
exit=0
$ adb shell 'set -o pipefail; dumpsys input | awk '"'"'/^  RecentQueue:/ {seen=1} /fps_overlay|fps_probe_|fps_underly/ {found=1} END {print seen+0, found+0}'"'"''
1 0
exit=0
$ adb shell 'ulimit -f 0 && /data/local/tmp/m6m.24142fe2/fps-overlay --help >/data/local/tmp/m6m.24142fe2/capped'
fps-overlay: stdout: File too large (os error 27)
exit=1
$ adb shell 'mkfifo /data/local/tmp/m6m.24142fe2/fifo'
mkfifo: /data/local/tmp/m6m.24142fe2/fifo: Permission denied
exit=1
$ adb shell 'rm -f /data/local/tmp/m6m.24142fe2/fps-overlay /data/local/tmp/m6m.24142fe2/terminal /data/local/tmp/m6m.24142fe2/state /data/local/tmp/m6m.24142fe2/fifo /data/local/tmp/m6m.24142fe2/stderr /data/local/tmp/m6m.24142fe2/capped'
exit=0
$ adb shell 'rmdir /data/local/tmp/m6m.24142fe2'
exit=0
Traceback (most recent call last):
  File "/data/data/com.termux/files/home/fps-overlay/tests/m6m_device.py", line 104, in <module>
    main()
    ~~~~^^
  File "/data/data/com.termux/files/home/fps-overlay/tests/m6m_device.py", line 95, in main
    exercise(directory)
    ~~~~~~~~^^^^^^^^^^^
  File "/data/data/com.termux/files/home/fps-overlay/tests/m6m_device.py", line 63, in exercise
    shell('mkfifo ' + fifo)
    ~~~~~^^^^^^^^^^^^^^^^^^
  File "/data/data/com.termux/files/home/fps-overlay/tests/m5c_device.py", line 45, in shell
    return adb('shell', command, **kw)
  File "/data/data/com.termux/files/home/fps-overlay/tests/m5c_device.py", line 40, in adb
    assert result.returncode == expect, result.stdout
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: mkfifo: /data/local/tmp/m6m.24142fe2/fifo: Permission denied

exit=1
$ adb -s emulator-5554 shell 'ulimit -f 4 && cat /proc/self/limits | grep "Max file size"'
Max file size             2048                 2048                 bytes
exit=0
$ adb -s emulator-5554 shell 'dumpsys power | grep mWakefulness='
  mWakefulness=Awake
exit=0
$ adb -s emulator-5554 shell 'command -v head'
/system/bin/head
exit=0
```

</details>

### Infinix final development smoke

Close the consumer after verified full attachment and after terminal startup.
Also cap a live log at 2048 bytes after calibrating startup length. The partial
last line in the capped file has no newline before the adb helper prints exit=0.
Each failed output returns 1; the two full runs preserve their new positions.
Check both Android services for stale entries, and check registration and
unregistration pairs on the successful restart. The failed sessions cannot
print their own unregister messages after stdout fails. No app switch, rotation
or settings change was requested by this harness.

<details>
<summary>Transcript 14 · 289 lines</summary>

```text
$ python3 -B -S tests/m6m_device.py --serial emulator-5554 target/m6m/dev/target/m6/candidate/fps-overlay target/m6m/dev/target/m6/terminal/aarch64-linux-android/release/fps-overlay
ANDROID_SERIAL=emulator-5554
$ adb get-serialno
emulator-5554
exit=0
$ adb shell 'getprop ro.build.fingerprint'
Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys
exit=0
$ adb shell id
uid=2000(shell) gid=2000(shell) groups=2000(shell),1004(input),1007(log),1011(adb),1015(sdcard_rw),1028(sdcard_r),1078(ext_data_rw),1079(ext_obb_rw),3001(net_bt_admin),3002(net_bt),3003(inet),3006(net_bw_stats),3009(readproc),3011(uhid),3012(readtracefs) context=u:r:shell:s0
exit=0
$ adb shell getenforce
Enforcing
exit=0
$ adb shell 'getprop ro.product.cpu.abi'
arm64-v8a
exit=0
$ adb shell 'getprop ro.build.version.sdk'
36
exit=0
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
$ adb shell 'getconf PAGE_SIZE'
4096
exit=0
$ adb shell 'dumpsys power | grep "^  mWakefulness="'
  mWakefulness=Awake
exit=0
$ adb shell 'wm size'
Physical size: 1224x2720
exit=0
$ adb shell 'wm density'
Physical density: 480
Override density: 356
exit=0
$ adb shell 'dumpsys window policy | grep "^ *inputRestricted="'
      inputRestricted=false
exit=0
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'set -o pipefail; dumpsys SurfaceFlinger --list | awk '"'"'NF {seen=1} /fps_overlay|fps_probe_|fps_underly/ {found=1} END {print seen+0, found+0}'"'"''
1 0
exit=0
$ adb shell 'set -o pipefail; dumpsys input | awk '"'"'/^  RecentQueue:/ {seen=1} /fps_overlay|fps_probe_|fps_underly/ {found=1} END {print seen+0, found+0}'"'"''
1 0
exit=0
$ adb shell 'mkdir -m 700 /data/local/tmp/m6m.fb7d1374'
exit=0
$ adb push target/m6m/dev/target/m6/candidate/fps-overlay /data/local/tmp/m6m.fb7d1374/fps-overlay
target/m6m/dev/target/m6/candidate/fps-overlay: 1 file pushed, 0 skipped. 97.6 MB/s (1908760 bytes in 0.019s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m6m.fb7d1374/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6m.fb7d1374/fps-overlay'
72e6ead393ff6ecdec1d3e41bf2cb3e29b2058da1107fee1095e8aafafb6eb6d  /data/local/tmp/m6m.fb7d1374/fps-overlay
exit=0
$ adb push target/m6m/dev/target/m6/terminal/aarch64-linux-android/release/fps-overlay /data/local/tmp/m6m.fb7d1374/terminal
target/m6m/dev/target/m6/terminal/aarch64-linux-android/release/fps-overlay: 1 file pushed, 0 skipped. 98.5 MB/s (858040 bytes in 0.008s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m6m.fb7d1374/terminal'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6m.fb7d1374/terminal'
beb2b069890db3a12ce87ca9f7d7520b8a5fc3d88e6642898b72e5fad61b8110  /data/local/tmp/m6m.fb7d1374/terminal
exit=0
$ adb shell 'set -o pipefail; /data/local/tmp/m6m.fb7d1374/fps-overlay --verbose --state /data/local/tmp/m6m.fb7d1374/state --hold-secs 3 --x 61.25 --y 330.5 2>/data/local/tmp/m6m.fb7d1374/stderr | sed '"'"'/^event loop hold=/q'"'"''
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=full pid=18077 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=18075 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
state missing/corrupt; using default (40,300)
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=circle buffer=125x125 pos=(61.25,330.5)
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=317 (children=Some([317]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=317 (stats reset)
FPS callback registered task=317 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=3s input=true
exit=1
$ adb shell 'cat /data/local/tmp/m6m.fb7d1374/stderr'
fps-overlay: stdout: Broken pipe (os error 32)
exit=0
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'set -o pipefail; dumpsys SurfaceFlinger --list | awk '"'"'NF {seen=1} /fps_overlay|fps_probe_|fps_underly/ {found=1} END {print seen+0, found+0}'"'"''
1 0
exit=0
$ adb shell 'set -o pipefail; dumpsys input | awk '"'"'/^  RecentQueue:/ {seen=1} /fps_overlay|fps_probe_|fps_underly/ {found=1} END {print seen+0, found+0}'"'"''
1 0
exit=0
$ adb shell 'cat /data/local/tmp/m6m.fb7d1374/state'
61.25 330.5
exit=0
$ adb shell '/data/local/tmp/m6m.fb7d1374/fps-overlay --verbose --state /data/local/tmp/m6m.fb7d1374/state --hold-secs 3'
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=full pid=18132 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=18129 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
state loaded (61.25,330.5)
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=circle buffer=125x125 pos=(61.25,330.5)
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=2 (children=Some([2]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=2 (stats reset)
FPS callback registered task=2 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=3s input=true
measurement source=window_manager metric=task_fps state=active
live fps task=2 fps=113 samples=1 avg=113 min=113 max=113
live fps task=2 fps=120 samples=2 avg=116 min=113 max=120
measurement source=window_manager metric=task_fps state=unavailable reason=focus lost; waiting for next task
live unavailable: focus lost; waiting for next task
FPS callback unregistered task=2 generation=1
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=379 (stats reset)
FPS callback registered task=379 generation=2; waiting for first sample
measurement source=window_manager metric=task_fps state=active
live fps task=379 fps=108 samples=1 avg=108 min=108 max=108
live fps task=379 fps=93 samples=2 avg=100 min=93 max=108
loop done presented=8 skipped=0 wakeups=15
state saved on exit (61.25,330.5)
FPS callback unregistered task=379 generation=2
stack listener unregistered
exiting cleanly pos=(61.25,330.5)
exit=0
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'set -o pipefail; dumpsys SurfaceFlinger --list | awk '"'"'NF {seen=1} /fps_overlay|fps_probe_|fps_underly/ {found=1} END {print seen+0, found+0}'"'"''
1 0
exit=0
$ adb shell 'set -o pipefail; dumpsys input | awk '"'"'/^  RecentQueue:/ {seen=1} /fps_overlay|fps_probe_|fps_underly/ {found=1} END {print seen+0, found+0}'"'"''
1 0
exit=0
$ adb shell 'ulimit -f 4 && cat /proc/self/limits | grep "Max file size"'
Max file size             2048                 2048                 bytes
exit=0
$ adb shell 'printf '"'"'%751s'"'"' '"'"''"'"' >/data/local/tmp/m6m.fb7d1374/capped'
exit=0
$ adb shell 'ulimit -f 4 && /data/local/tmp/m6m.fb7d1374/fps-overlay --verbose --state /data/local/tmp/m6m.fb7d1374/state --hold-secs 3 --x 63.25 --y 331.5 >>/data/local/tmp/m6m.fb7d1374/capped'
fps-overlay: stdout: File too large (os error 27)
exit=1
$ adb shell 'cat /data/local/tmp/m6m.fb7d1374/capped'
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=full pid=18246 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=18245 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
state loaded (61.25,330.5)
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=circle buffer=125x125 pos=(63.25,331.5)
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=379 (children=Some([379]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=379 (stats reset)
FPS callback registered task=379 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=3s input=true
measurement souexit=0
$ adb shell 'wc -c </data/local/tmp/m6m.fb7d1374/capped'
2048
exit=0
$ adb shell 'cat /data/local/tmp/m6m.fb7d1374/state'
63.25 331.5
exit=0
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'set -o pipefail; dumpsys SurfaceFlinger --list | awk '"'"'NF {seen=1} /fps_overlay|fps_probe_|fps_underly/ {found=1} END {print seen+0, found+0}'"'"''
1 0
exit=0
$ adb shell 'set -o pipefail; dumpsys input | awk '"'"'/^  RecentQueue:/ {seen=1} /fps_overlay|fps_probe_|fps_underly/ {found=1} END {print seen+0, found+0}'"'"''
1 0
exit=0
$ adb shell 'set -o pipefail; /data/local/tmp/m6m.fb7d1374/terminal --terminal --hold-secs 2 2>/data/local/tmp/m6m.fb7d1374/stderr | sed '"'"'/^fps-overlay terminal pid=/q'"'"''
presentation mode=terminal downgrade=none
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=379 (children=Some([379]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=379 (stats reset)
FPS callback registered task=379 generation=1; waiting for first sample
fps-overlay terminal pid=18311 binderPoolStarts=1
exit=1
$ adb shell 'cat /data/local/tmp/m6m.fb7d1374/stderr'
fps-overlay: stdout: Broken pipe (os error 32)
exit=0
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'set -o pipefail; dumpsys SurfaceFlinger --list | awk '"'"'NF {seen=1} /fps_overlay|fps_probe_|fps_underly/ {found=1} END {print seen+0, found+0}'"'"''
1 0
exit=0
$ adb shell 'set -o pipefail; dumpsys input | awk '"'"'/^  RecentQueue:/ {seen=1} /fps_overlay|fps_probe_|fps_underly/ {found=1} END {print seen+0, found+0}'"'"''
1 0
exit=0
$ adb shell 'mkdir /data/local/tmp/m6m.fb7d1374/nonregular'
exit=0
$ adb shell 'printf '"'"'10 20%252s'"'"' '"'"''"'"' >/data/local/tmp/m6m.fb7d1374/state'
exit=0
$ adb shell 'timeout -s KILL 10 /data/local/tmp/m6m.fb7d1374/fps-overlay --state /data/local/tmp/m6m.fb7d1374/nonregular --synthetic --hold-secs 1'
measurement source=none metric=none state=synthetic
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=18358 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
state missing/corrupt; using default (40,300)
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=circle buffer=125x125 pos=(40,300)
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=1s input=true
loop done presented=2 skipped=0 wakeups=1
WARN state save failed: state path is not a regular file
exiting cleanly pos=(40,300)
exit=0
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'set -o pipefail; dumpsys SurfaceFlinger --list | awk '"'"'NF {seen=1} /fps_overlay|fps_probe_|fps_underly/ {found=1} END {print seen+0, found+0}'"'"''
1 0
exit=0
$ adb shell 'set -o pipefail; dumpsys input | awk '"'"'/^  RecentQueue:/ {seen=1} /fps_overlay|fps_probe_|fps_underly/ {found=1} END {print seen+0, found+0}'"'"''
1 0
exit=0
$ adb shell 'timeout -s KILL 10 /data/local/tmp/m6m.fb7d1374/fps-overlay --state /data/local/tmp/m6m.fb7d1374/state --synthetic --hold-secs 1'
measurement source=none metric=none state=synthetic
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=18426 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
state missing/corrupt; using default (40,300)
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=circle buffer=125x125 pos=(40,300)
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=1s input=true
loop done presented=2 skipped=0 wakeups=1
state saved on exit (40,300)
exiting cleanly pos=(40,300)
exit=0
$ adb shell 'cat /data/local/tmp/m6m.fb7d1374/state'
40 300
exit=0
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'set -o pipefail; dumpsys SurfaceFlinger --list | awk '"'"'NF {seen=1} /fps_overlay|fps_probe_|fps_underly/ {found=1} END {print seen+0, found+0}'"'"''
1 0
exit=0
$ adb shell 'set -o pipefail; dumpsys input | awk '"'"'/^  RecentQueue:/ {seen=1} /fps_overlay|fps_probe_|fps_underly/ {found=1} END {print seen+0, found+0}'"'"''
1 0
exit=0
$ adb shell 'rmdir /data/local/tmp/m6m.fb7d1374/nonregular'
exit=0
$ adb shell 'rm -f /data/local/tmp/m6m.fb7d1374/fps-overlay /data/local/tmp/m6m.fb7d1374/terminal /data/local/tmp/m6m.fb7d1374/state /data/local/tmp/m6m.fb7d1374/stderr /data/local/tmp/m6m.fb7d1374/capped'
exit=0
$ adb shell 'rmdir /data/local/tmp/m6m.fb7d1374'
exit=0
PASS M6m full/terminal pipe closure, position restore, callback cleanup, capped log and invalid state
exit=0
```

</details>

### Release and installation after M6m

The first two target/m6 hashes match the prior M6k v2 and v1 files; the three
target/m6m/dev paths are development artifacts. No replacement or restart.

```text
$ python3 -B -S scripts/release.py --check
PASS fps-overlay-0.1.0-m6k-arm64: M6k executable, matching v1 rollback, inventory and checksums
ea3ac30b894b332566f19f049e761021773757fc4b52e1f81126de932e2db30f  fps-overlay-0.1.0-m6k-arm64.zip
Release: /data/data/com.termux/files/home/fps-overlay/target/releases/fps-overlay-0.1.0-m6k-arm64
exit=0
$ sha256sum target/m6/candidate/fps-overlay target/m6/aarch64-linux-android/release/fps-overlay target/m6m/dev/target/m6/aarch64-linux-android/release/fps-overlay target/m6m/dev/target/m6/candidate/fps-overlay target/m6m/dev/target/m6/terminal/aarch64-linux-android/release/fps-overlay
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  target/m6/candidate/fps-overlay
726a17639f889441214ed1f78ec4346b2a6b73535b9668b499d8bddc54f7428a  target/m6/aarch64-linux-android/release/fps-overlay
8a44b63e7c146009283eea008c1624838723eb8c642c2d2cb6d27095d19bd823  target/m6m/dev/target/m6/aarch64-linux-android/release/fps-overlay
72e6ead393ff6ecdec1d3e41bf2cb3e29b2058da1107fee1095e8aafafb6eb6d  target/m6m/dev/target/m6/candidate/fps-overlay
beb2b069890db3a12ce87ca9f7d7520b8a5fc3d88e6642898b72e5fad61b8110  target/m6m/dev/target/m6/terminal/aarch64-linux-android/release/fps-overlay
exit=0
$ adb -s emulator-5554 shell sha256sum /data/local/tmp/fps-overlay /data/local/tmp/fps_overlay.sh
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/fps-overlay
2da707160c607b743adfdb282ed63faa79398d9dca0e0b4a7572d257548025f1  /data/local/tmp/fps_overlay.sh
exit=0
$ ANDROID_SERIAL=emulator-5554 scripts/run_adb.sh --status
not running
exit=1
$ adb -s emulator-5554 shell 'test ! -d /data/local/tmp/m6m.6b8073d1 && test ! -d /data/local/tmp/m6m.24142fe2 && test ! -d /data/local/tmp/m6m.fb7d1374'
exit=0
```

### Exact ENOSPC writer error

The real capped log exercises EFBIG. For ENOSPC, a local CLI-only strace
experiment was stopped by the Android syscall filter (SIGSYS). The final
fixture instead substitutes a failing writer in a disposable compilation of
the output module. This verifies one write attempt, one stop request and one
diagnostic across 100 messages. No actual filesystem was filled.

<details>
<summary>Transcript 15 · 60 lines</summary>

```text
$ python3 -B -S - <<'PY'
from pathlib import Path
import subprocess, tempfile
for path in ('target/m6m/dev/target/m6/candidate/fps-overlay', 'target/m6m/dev/target/m6/terminal/aarch64-linux-android/release/fps-overlay'):
    with tempfile.TemporaryDirectory(dir='target/m6m') as work:
        log = Path(work) / 'cli.trace'
        cmd = ['strace','-qq','-o',log,'-e','trace=write','-e','inject=write:error=ENOSPC:when=1','--',path,'--help']
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
        trace = log.read_text()
        print(path, 'rc=', r.returncode, r.stderr.strip())
        print(trace, end='')
        assert r.returncode == 1 and not r.stdout and r.stderr.count('stdout:') == 1
        assert '(os error 28)' in r.stderr and 'ENOSPC' in trace and 'write(1,' in trace
PY
target/m6m/dev/target/m6/candidate/fps-overlay rc= -31 strace: Failed to tamper with process 20251: unexpectedly got no error (return value 0x1, error 0)
write(1, "usage: fps-overlay [--compat | -"..., 278) = 1 (INJECTED)
--- SIGSYS {si_signo=SIGSYS, si_code=SYS_SECCOMP, si_call_addr=0x73bd9c1688, si_syscall=65535, si_arch=AUDIT_ARCH_AARCH64} ---
--- SIGSYS {si_signo=SIGSYS, si_code=SYS_SECCOMP, si_call_addr=0x73bd9c1688, si_syscall=65535, si_arch=AUDIT_ARCH_AARCH64} ---
+++ killed by SIGSYS +++
Traceback (most recent call last):
  File "<stdin>", line 11, in <module>
AssertionError
exit=1
$ python3 -B -S - <<'PY'
from pathlib import Path
import subprocess, tempfile
source = Path('src/output.rs').read_text()
assert source.count('io::stdout().lock()') == 1
# Replace only the sink in a disposable compilation. No changes to storage limits.
with tempfile.TemporaryDirectory(dir='target/m6m') as work:
    root = Path(work)
    (root/'output.rs').write_text(source.replace('io::stdout().lock()', 'crate::Full'))
    (root/'main.rs').write_text('''
#[macro_use] mod output;
use std::{io, sync::atomic::{AtomicUsize, Ordering::SeqCst}};
static WRITES: AtomicUsize = AtomicUsize::new(0);
static STOPS: AtomicUsize = AtomicUsize::new(0);
fn request_stop() { STOPS.fetch_add(1, SeqCst); }
struct Full;
impl io::Write for Full {
    fn write(&mut self, _b: &[u8]) -> io::Result<usize> {
        WRITES.fetch_add(1, SeqCst);
        Err(io::Error::from_raw_os_error(28))
    }
    fn flush(&mut self) -> io::Result<()> { Ok(()) }
}
fn main() -> std::process::ExitCode {
    for i in 0..100 { log_line!("sample {i}"); }
    assert_eq!(STOPS.load(SeqCst), 1);
    assert_eq!(WRITES.load(SeqCst), 1);
    output::status()
}
''')
    subprocess.run(['rustc','--edition=2021','-C','panic=abort',root/'main.rs','-o',root/'probe'],check=True)
    r = subprocess.run([root/'probe'],capture_output=True,text=True,timeout=5)
    print('stdout ENOSPC fixture: rc=',r.returncode,r.stderr.strip())
    assert r.returncode == 1 and not r.stdout and r.stderr.count('stdout:') == 1 and '(os error 28)' in r.stderr
PY
stdout ENOSPC fixture: rc= 1 fps-overlay: stdout: No space left on device (os error 28)
exit=0
```

</details>

<details>
<summary>Earlier checks of the intermediate temporary-worker version</summary>

These runs preceded the change to event-loop reaping. The final Rust results
are under Rust regressions above.

```text
$ rustfmt --edition 2021 --check src/output.rs src/dumpsys/command.rs
exit=0
$ cargo test --offline --locked --target-dir target/m6m/state --target aarch64-linux-android
   Compiling fps-overlay v0.1.0 (/data/data/com.termux/files/home/fps-overlay)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 4.36s
     Running unittests src/main.rs (target/m6m/state/aarch64-linux-android/debug/deps/fps_overlay-c7f87e9423e6a9df)

running 127 tests
test binder::surface_flinger::tests::death_fixture ... ignored, use tests/m6d_listener.py: requires the isolated native fixture
test binder::surface_flinger::tests::native_fixture ... ignored, use tests/m6d_listener.py: requires the isolated native fixture
test backend::tests::qualification_is_exact_and_experiments_stop_at_sdk_boundary ... ok
test binder::surface_flinger::tests::supervised_fixture ... ignored, use tests/m6j_listener.py: checked local fixture, no platform service
test backend::probe::tests::unknown_exit_status_stops_selection ... ok
test binder::tests::bounded_status_and_truncated_focus_replies ... ok
test binder::tests::focused_child_selection ... ok
test binder::surface_flinger::tests::rejects_bad_tables_and_unsupported_devices_before_service_lookup ... ok
test binder::tests::focus_and_window_attach_only_to_their_own_services ... ok
test binder::tests::exception_outcome_mapping ... ok
test binder::tests::parcel_bounds_reject_impossible_or_misaligned_offsets ... ok
test binder::tests::parse_child_tasks_structured ... ok
test binder::tests::missing_live_helpers_disable_the_client ... ok
test binder::tests::unavailable_binder_keeps_focus_fallback_and_disables_transactions ... ok
test dispatcher::tests::removal_distinguishes_other_identifiers_from_renamed_layers ... ok
test binder::tests::fps_callback_owns_immutable_userdata_until_last_reference ... ok
test binder::tests::parse_child_tasks_rejects_structural_garbage ... ok
test dispatcher::tests::versioned_dispatcher_requires_both_live_lists_and_one_exact_owner ... ok
test dumpsys::command::tests::externally_reaped_pid_is_no_longer_ours_to_signal ... ok
test dumpsys::command::tests::delayed_exit_releases_the_caller_then_the_worker_reaps ... ok
test dumpsys::tests::captured_markers_are_independent ... ok
test dumpsys::tests::malformed_or_conflicting_evidence_invalidates_the_snapshot ... ok
test dispatcher::tests::require_one_matching_window_and_responsive_channel ... ok
test dumpsys::tests::rejects_wrong_or_unattributed_display ... ok
test dumpsys::command::tests::reject_overflow_instead_of_parsing_a_valid_prefix ... ok
test dumpsys::tests::never_returns_a_partial_or_denied_result ... ok
test fps::fmt_tests::fps_stats_and_focus_reset ... ok
test dumpsys::tests::stack_and_root_task_dumps_keep_the_resumed_child ... ok
test dumpsys::tests::simultaneous_resumes_need_a_unique_focused_leaf ... ok
test fps::fmt_tests::half_up_ties ... ok
test fps::fmt_tests::integer_rounding ... ok
test input::replay::both_finished_formats_survive_short_writes ... ok
test input::replay::dispatch_and_consumer_message_contracts ... ok
test input::replay::do_not_guess_the_wire_or_change_bases_mid_gesture ... ok
test input::replay::raw_rotations_follow_the_selected_wire ... ok
test input::tests::ack_layout ... ok
test input::tests::ack_queue_retains_packets_until_whole_send_succeeds ... ok
test input::replay::malformed_secondary_pointer_cannot_pin_a_layout ... ok
test input::tests::ack_queue_survives_real_seqpacket_backpressure ... ok
test input::tests::backpressure_cannot_extend_deadline_or_grow_queue ... ok
test input::tests::golden_landscape ... ok
test input::tests::golden_portrait ... ok
test input::tests::golden_reverse_landscape ... ok
test input::tests::multi_pointer_selection ... ok
test input::tests::rejects_duplicate_ids_and_unsupported_fixed_body ... ok
test input::replay::motion_lengths_counts_and_actions ... ok
test input::tests::aosp_pointer_base_168 ... ok
test input::tests::rejects_nonfinite_coords ... ok
test input::tests::rejects_truncated_and_nonmotion ... ok
test input::tests::validate_every_pointer_and_action_on_both_layouts ... ok
test layer::identity::tests::a_second_buffer_needs_no_window_metadata_to_be_ambiguous ... ok
test layer::identity::tests::blast_focus_is_on_child_below_leaf_task ... ok
test backend::probe::tests::failed_full_trial_requires_removal_after_death_before_retry ... ok
test layer::identity::tests::exact_name_is_not_identity ... ok
test input::tests::rejects_incomplete_records_and_invalid_pointer_counts ... ok
test layer::identity::tests::require_unique_identity_and_primary_focus_across_entire_snapshot ... ok
test layer::identity::tests::reject_overlay_system_hidden_or_unfocused_content ... ok
test layer::tests::bracketed_latency_requires_stable_layer_and_unbroken_evidence ... ok
test layer::timing::tests::fence_endpoints_count_latches_across_variable_refresh_once ... ok
test layer::timing::tests::idle_expires_anchor_and_stale_pending_transitions ... ok
test layer::timing::tests::replacement_invalid_gaps_and_unstable_fields_cannot_make_endpoints ... ok
test layer::timing::tests::no_fence_evidence_no_sample_even_at_regular_intervals ... ok
test layer::timing::tests::require_one_complete_well_formed_history ... ok
test layer::timing::tests::ring_wrap_retains_a_unique_pivot_and_stable_ready_values ... ok
test layer_metric_is_explicit_and_cannot_be_hidden_or_simulated ... ok
measurement source=window_manager metric=task_fps state=waiting reason=focus
WARN stack listener Security; focus poller active (500ms)
live seed task=42 (children=Some([42]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=42 (stats reset)
FPS callback registered task=42 generation=1; waiting for first sample
measurement source=window_manager metric=task_fps state=unavailable reason=no reliable focus source
live unavailable: no reliable focus source
FPS callback unregistered task=42 generation=1
measurement source=window_manager metric=task_fps state=unavailable reason=focus service disconnected
live unavailable: focus service disconnected
live seed task=42 (children=Some([42]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=42 (stats reset)
FPS callback registered task=42 generation=2; waiting for first sample
measurement source=window_manager metric=task_fps state=unavailable reason=no reliable focus source
live unavailable: no reliable focus source
FPS callback unregistered task=42 generation=2
live seed task=42 (children=Some([42]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=42 (stats reset)
FPS callback registered task=42 generation=3; waiting for first sample
FPS callback unregistered task=42 generation=3
test live::tests::denied_optional_sources_are_latched_across_reconnects ... ok
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=42 (children=Some([42]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=42 (stats reset)
FPS callback registered task=42 generation=1; waiting for first sample
measurement source=window_manager metric=task_fps state=unavailable reason=FPS unregister failed; retry in 2s
live unavailable: FPS unregister failed; retry in 2s
FPS callback unregistered task=42 generation=1
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=7 (stats reset)
FPS callback registered task=7 generation=2; waiting for first sample
FPS callback unregistered task=7 generation=2
stack listener unregistered
test live::tests::failed_unregister_retains_ownership_but_rejects_samples_until_retry ... ok
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=42 (children=Some([42]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=42 (stats reset)
FPS callback registered task=42 generation=1; waiting for first sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
FPS callback unregistered task=42 generation=1
stack listener unregistered
test live::tests::idle_expires_current_value_only_and_rejects_stale_or_invalid_timestamps ... ok
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=7 (stats reset)
FPS callback registered task=7 generation=1; waiting for first sample
measurement source=window_manager metric=task_fps state=unavailable reason=focus service disconnected
live unavailable: focus service disconnected
FPS callback unregistered task=7 generation=1
stack listener unregistered
stack listener registered epoch=2
live seed task=42 (children=None dumpsys_resumed=Some(42) dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=42 (stats reset)
FPS callback registered task=42 generation=2; waiting for first sample
FPS callback unregistered task=42 generation=2
stack listener unregistered
test live::tests::late_dump_cannot_override_new_focus_or_a_reconnected_session ... ok
test backend::probe::tests::an_open_writer_cannot_block_or_certify_a_reply_after_exit ... ok
measurement source=sf_latency metric=layer_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=42 (children=Some([42]) dumpsys_resumed=None dumpsys_root=None)
measurement source=sf_latency metric=layer_fps state=waiting reason=checking layer
live layer FPS task=42 generation=1 unavailable: checking layer
measurement source=sf_latency metric=layer_fps state=unavailable reason=waiting for two verified presentation timestamps
live layer FPS unavailable: waiting for two verified presentation timestamps
measurement source=sf_latency metric=layer_fps state=active
measurement source=sf_latency metric=layer_fps state=unavailable reason=waiting for two verified presentation timestamps
live layer FPS unavailable: waiting for two verified presentation timestamps
measurement source=sf_latency metric=layer_fps state=active
measurement source=sf_latency metric=layer_fps state=unavailable reason=timeout
live layer FPS unavailable: timeout
measurement source=sf_latency metric=layer_fps state=waiting reason=checking layer
live layer FPS task=7 generation=2 unavailable: checking layer
live layer FPS task=42 generation=3 unavailable: checking layer
measurement source=sf_latency metric=layer_fps state=unavailable reason=waiting for two verified presentation timestamps
live layer FPS unavailable: waiting for two verified presentation timestamps
measurement source=sf_latency metric=layer_fps state=active
measurement source=sf_latency metric=layer_fps state=unavailable reason=idle or no fresh verified presentation interval
live layer FPS unavailable: idle or no fresh verified presentation interval
measurement source=sf_latency metric=layer_fps state=unavailable reason=SurfaceFlinger dump permission denied
live layer FPS unavailable: SurfaceFlinger dump permission denied
stack listener unregistered
test live::tests::layer_readings_never_cross_layer_or_focus_generations ... ok
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=42 (children=Some([42]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=unavailable reason=FPS registration failed; re-seed in 2s
live unavailable: FPS registration failed; re-seed in 2s
FPS callback unregistered task=42 generation=1
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=7 (stats reset)
FPS callback registered task=7 generation=2; waiting for first sample
FPS callback unregistered task=7 generation=2
stack listener unregistered
test live::tests::malformed_registration_is_retired_before_retarget_and_shutdown_is_idempotent ... ok
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=42 (stats reset)
FPS callback registered task=42 generation=1; waiting for first sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=focus service disconnected
live unavailable: focus service disconnected
FPS callback unregistered task=42 generation=1
stack listener unregistered
stack listener registered epoch=2
live seed task=42 (children=Some([42]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=42 (stats reset)
FPS callback registered task=42 generation=2; waiting for first sample
measurement source=window_manager metric=task_fps state=active
FPS callback unregistered task=42 generation=2
stack listener unregistered
test live::tests::measurement_requires_both_focus_and_a_current_sample ... ok
measurement source=window_manager metric=task_fps state=waiting reason=focus
WARN stack listener Failed(-38); focus poller active (500ms)
live seed task=2 (children=None dumpsys_resumed=Some(2) dumpsys_root=Some(1))
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=2 (stats reset)
FPS callback registered task=2 generation=1; waiting for first sample
live seed task=7 (children=None dumpsys_resumed=Some(7) dumpsys_root=Some(1))
FPS callback unregistered task=2 generation=1
live focus task=7 (stats reset)
FPS callback registered task=7 generation=2; waiting for first sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=no reliable focus source
live unavailable: no reliable focus source
FPS callback unregistered task=7 generation=2
test live::tests::missing_optional_methods_use_polling_and_clear_lost_focus ... ok
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=42 (children=Some([42]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=42 (stats reset)
FPS callback registered task=42 generation=1; waiting for first sample
measurement source=window_manager metric=task_fps state=active
FPS callback unregistered task=42 generation=1
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=7 (stats reset)
FPS callback registered task=7 generation=2; waiting for first sample
measurement source=window_manager metric=task_fps state=active
FPS callback unregistered task=7 generation=2
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=42 (stats reset)
FPS callback registered task=42 generation=3; waiting for first sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=focus lost; waiting for next task
live unavailable: focus lost; waiting for next task
FPS callback unregistered task=42 generation=3
stack listener unregistered
measurement source=none metric=task_fps state=unavailable reason=missing protocol
live unavailable: missing protocol
stack listener registered epoch=1
live seed task=2 (children=None dumpsys_resumed=Some(2) dumpsys_root=Some(1))
focus task=2 (FPS unavailable)
focus task=7 (FPS unavailable)
stack listener unregistered
test live::tests::delayed_fps_samples_cannot_cross_registrations ... ok
test live::tests::missing_provider_keeps_listener_and_asynchronous_dump_independent ... ok
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
measurement source=window_manager metric=task_fps state=unavailable reason=no reliable focus source
live unavailable: no reliable focus source
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=42 (stats reset)
FPS callback registered task=42 generation=1; waiting for first sample
measurement source=window_manager metric=task_fps state=unavailable reason=FPS unregister failed; retry in 2s
live unavailable: FPS unregister failed; retry in 2s
FPS callback unregistered task=42 generation=1
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=8 (stats reset)
FPS callback registered task=8 generation=2; waiting for first sample
FPS callback unregistered task=8 generation=2
stack listener unregistered
test live::tests::new_listener_gain_during_removal_backoff_survives_without_snapshot_access ... ok
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=42 (children=Some([42]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=unavailable reason=registerTaskFpsCallback permission denied
live unavailable: registerTaskFpsCallback permission denied
focus task=7 (FPS unavailable)
stack listener unregistered
stack listener registered epoch=2
live seed task=42 (children=Some([42]) dumpsys_resumed=None dumpsys_root=None)
focus task=42 (FPS unavailable)
stack listener unregistered
test live::tests::permanent_denial_does_not_retry_on_timer_focus_or_service_death ... ok
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=42 (children=Some([42]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=42 (stats reset)
FPS callback registered task=42 generation=1; waiting for first sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=FPS service disconnected
live unavailable: FPS service disconnected
measurement source=replay metric=task_fps state=waiting reason=focus
measurement source=replay metric=task_fps state=waiting reason=first sample
live focus task=42 (stats reset)
FPS callback registered task=42 generation=2; waiting for first sample
measurement source=replay metric=task_fps state=active
FPS callback unregistered task=42 generation=2
stack listener unregistered
test live::tests::provider_recovers_without_tearing_down_focus_or_accepting_an_old_source ... ok
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
measurement source=window_manager metric=task_fps state=unavailable reason=FPS service disconnected
live unavailable: FPS service disconnected
measurement source=window_manager metric=task_fps state=waiting reason=focus
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
measurement source=window_manager metric=task_fps state=unavailable reason=no reliable focus source
live unavailable: no reliable focus source
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=42 (stats reset)
FPS callback registered task=42 generation=1; waiting for first sample
measurement source=window_manager metric=task_fps state=unavailable reason=FPS unregister failed; retry in 2s
live unavailable: FPS unregister failed; retry in 2s
FPS callback unregistered task=42 generation=1
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=7 (stats reset)
FPS callback registered task=7 generation=2; waiting for first sample
FPS callback unregistered task=7 generation=2
measurement source=window_manager metric=task_fps state=unavailable reason=stale task; re-seed in 2s
live seed task=7 (children=None dumpsys_resumed=Some(7) dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=7 (stats reset)
FPS callback registered task=7 generation=1; waiting for first sample
FPS callback unregistered task=7 generation=1
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=42 (children=Some([42]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live unavailable: stale task; re-seed in 2s
measurement source=window_manager metric=task_fps state=unavailable reason=no reliable focus source
live focus task=42 (stats reset)
stack listener unregistered
FPS callback registered task=42 generation=1; waiting for first sample
measurement source=window_manager metric=task_fps state=unavailable reason=unregisterTaskFpsCallback permission denied
live unavailable: unregisterTaskFpsCallback permission denied
focus task=42 (FPS unavailable)
stack listener unregistered
live unavailable: no reliable focus source
stack listener unregistered
test live::tests::provider_retry_does_not_accept_a_pre_restart_snapshot ... ok
test live::tests::removal_denial_permanently_disables_only_the_provider ... ok
test live::tests::listener_gain_that_triggered_failed_removal_is_retried_without_a_snapshot ... ok
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=7 (stats reset)
FPS callback registered task=7 generation=1; waiting for first sample
measurement source=window_manager metric=task_fps state=unavailable reason=no reliable focus source
live unavailable: no reliable focus source
FPS callback unregistered task=7 generation=1
stack listener unregistered
test live::tests::superseded_dump_latches_permission_denial_but_not_task ... ok
measurement source=window_manager metric=task_fps state=waiting reason=focus
live seed task=7 (children=None dumpsys_resumed=Some(7) dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=7 (stats reset)
FPS callback registered task=7 generation=1; waiting for first sample
measurement source=window_manager metric=task_fps state=unavailable reason=no reliable focus source
live unavailable: no reliable focus source
FPS callback unregistered task=7 generation=1
stack listener registered epoch=3
live seed task=42 (children=Some([42]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=42 (stats reset)
FPS callback registered task=42 generation=2; waiting for first sample
FPS callback unregistered task=42 generation=2
stack listener unregistered
test live::tests::transient_focus_lookup_miss_polls_during_backoff_then_subscribes ... ok
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=42 (children=Some([42]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=42 (stats reset)
FPS callback registered task=42 generation=1; waiting for first sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=focus service disconnected
live unavailable: focus service disconnected
FPS callback unregistered task=42 generation=1
stack listener unregistered
measurement source=window_manager metric=task_fps state=unavailable reason=no reliable focus source
live unavailable: no reliable focus source
stack listener registered epoch=8
live seed task=42 (children=Some([42]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=42 (stats reset)
FPS callback registered task=42 generation=2; waiting for first sample
measurement source=window_manager metric=task_fps state=active
FPS callback unregistered task=42 generation=2
stack listener unregistered
test live::tests::service_death_bounds_backoff_and_invalidates_all_old_events ... ok
test backend::probe::tests::timeout_and_cancellation_kill_reap_and_check_input_even_after_stdout_eof ... ok
test model::tests::multi_pointer_active_only ... ok
test model::tests::clamp_edges ... ok
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=42 (children=Some([42]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=unavailable reason=stale task; re-seed in 2s
live unavailable: stale task; re-seed in 2s
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=42 (stats reset)
FPS callback registered task=42 generation=2; waiting for first sample
FPS callback unregistered task=42 generation=2
stack listener unregistered
test live::tests::stale_task_reseeds_and_retries_same_focus_after_backoff ... ok
measurement source=none metric=task_fps state=unavailable reason=unsupported SDK
measurement source=none metric=task_fps state=unavailable reason=SurfaceFlinger listener not enabled
test live::tests::unavailable_and_unbundled_sources_do_not_start_a_live_session ... ok
test model::tests::rotation_recovers_overlay_without_a_touch ... ok
test model::tests::nonfinite_state_rejected_and_clamped ... ok
test model::tests::slop_boundary ... ok
test model::tests::slop_diagonal_exact ... ok
test model::tests::state_does_not_wait_for_a_fifo_writer_or_replace_the_fifo ... ok
test backend::probe::tests::exact_reply_and_successful_exit_must_agree_with_candidate ... ok
test model::tests::tap_without_drag ... ok
test layer::identity::tests::reject_damage_and_unbounded_or_inconsistent_trees ... ok
test registry::tests::source_does_not_depend_on_graphics_or_guess_at_a_neighbor ... ok
test render::tests::circle_corners_transparent_center_opaque ... ok
test render::tests::premultiplied_alpha_scales_rgb ... ok
test terminal_cli ... ok
test tests::cli_edge_cases_exit2 ... ok
test tests::cli_help_is_flag_token_not_value ... ok
test tests::cli_rejects_nonfinite_and_huge_hold ... ok
test tests::cli_spec_flags ... ok
test tests::cli_verbose_flag ... ok
test tests::fps_color_rgba_byte_order ... ok
test tests::passive_cli_needs_no_loaded_shim ... ok
test tests::poll_timeout_exact_not_capped ... ok
test tests::pollhup_on_socketpair_peer_close ... ok
test tests::synthetic_timer_ignores_expired_binder_timers ... ok
test render::tests::pill_corners_transparent_center_opaque ... ok
test tests::wake_eventfd_is_valid ... ok
test tests::window_info_profile_table ... ok
test tests::wm_density_prefers_override ... ok
test touch::tests::down_after_rotation_validates_against_new_bounds_and_pins_layout ... ok
test touch::tests::mouse_and_pen_hover_neither_break_a_drag_nor_choose_its_layout ... ok
test touch::tests::seqpacket_drag_cancel_and_malformed_input ... ok
test touch::tests::timeline_gets_no_reply_and_invalid_dispatch_cancels_drag ... ok
test touch::tests::all_wires_keep_reply_order_and_receipt_time_across_backpressure ... ok
test model::tests::state_rejects_oversized_files_even_with_valid_prefixes ... ok
test model::tests::rejected_destination_removes_only_our_temp_file ... ok
test model::tests::state_does_not_follow_or_replace_symlinks ... ok
test dumpsys::command::tests::deadline_bounds_both_blocked_stdout_and_a_child_alive_after_eof ... ok
test model::tests::state_roundtrip_atomic ... ok
test layer::tests::worker_discards_history_after_retarget_and_stops_after_denial ... ok

test result: ok. 124 passed; 0 failed; 3 ignored; 0 measured; 0 filtered out; finished in 0.36s

exit=0
$ cargo test --offline --locked --no-default-features --target-dir target/m6m/terminal --target aarch64-linux-android
   Compiling libc v0.2.191
   Compiling fps-overlay v0.1.0 (/data/data/com.termux/files/home/fps-overlay)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 8.59s
     Running unittests src/main.rs (target/m6m/terminal/aarch64-linux-android/debug/deps/fps_overlay-186a0523ab924b53)

running 65 tests
test binder::surface_flinger::tests::death_fixture ... ignored, use tests/m6d_listener.py: requires the isolated native fixture
test binder::surface_flinger::tests::native_fixture ... ignored, use tests/m6d_listener.py: requires the isolated native fixture
test binder::surface_flinger::tests::supervised_fixture ... ignored, use tests/m6j_listener.py: checked local fixture, no platform service
test binder::tests::missing_live_helpers_disable_the_client ... ok
test binder::surface_flinger::tests::rejects_bad_tables_and_unsupported_devices_before_service_lookup ... ok
test binder::tests::focused_child_selection ... ok
test binder::tests::parcel_bounds_reject_impossible_or_misaligned_offsets ... ok
test binder::tests::fps_callback_owns_immutable_userdata_until_last_reference ... ok
test binder::tests::exception_outcome_mapping ... ok
test binder::tests::bounded_status_and_truncated_focus_replies ... ok
test binder::tests::focus_and_window_attach_only_to_their_own_services ... ok
test binder::tests::parse_child_tasks_rejects_structural_garbage ... ok
test binder::tests::parse_child_tasks_structured ... ok
test binder::tests::unavailable_binder_keeps_focus_fallback_and_disables_transactions ... ok
test dumpsys::tests::captured_markers_are_independent ... ok
test dumpsys::tests::rejects_wrong_or_unattributed_display ... ok
test dumpsys::tests::never_returns_a_partial_or_denied_result ... ok
test dumpsys::tests::malformed_or_conflicting_evidence_invalidates_the_snapshot ... ok
test dumpsys::tests::stack_and_root_task_dumps_keep_the_resumed_child ... ok
test dumpsys::tests::simultaneous_resumes_need_a_unique_focused_leaf ... ok
test fps::fmt_tests::fps_stats_and_focus_reset ... ok
test fps::fmt_tests::half_up_ties ... ok
test fps::fmt_tests::integer_rounding ... ok
test layer::identity::tests::blast_focus_is_on_child_below_leaf_task ... ok
test layer::identity::tests::a_second_buffer_needs_no_window_metadata_to_be_ambiguous ... ok
test layer::identity::tests::require_unique_identity_and_primary_focus_across_entire_snapshot ... ok
test layer::identity::tests::exact_name_is_not_identity ... ok
test dumpsys::command::tests::externally_reaped_pid_is_no_longer_ours_to_signal ... ok
test layer::identity::tests::reject_overlay_system_hidden_or_unfocused_content ... ok
test layer::timing::tests::fence_endpoints_count_latches_across_variable_refresh_once ... ok
test layer::tests::bracketed_latency_requires_stable_layer_and_unbroken_evidence ... ok
test layer::timing::tests::no_fence_evidence_no_sample_even_at_regular_intervals ... ok
test layer::timing::tests::idle_expires_anchor_and_stale_pending_transitions ... ok
test layer::timing::tests::require_one_complete_well_formed_history ... ok
test layer_metric_is_explicit_and_cannot_be_hidden_or_simulated ... ok
test layer::timing::tests::ring_wrap_retains_a_unique_pivot_and_stable_ready_values ... ok
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=42 (children=Some([42]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=42 (stats reset)
FPS callback registered task=42 generation=1; waiting for first sample
measurement source=window_manager metric=task_fps state=active
FPS callback unregistered task=42 generation=1
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=7 (stats reset)
FPS callback registered task=7 generation=2; waiting for first sample
measurement source=window_manager metric=task_fps state=active
FPS callback unregistered task=7 generation=2
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=42 (stats reset)
FPS callback registered task=42 generation=3; waiting for first sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=focus lost; waiting for next task
live unavailable: focus lost; waiting for next task
FPS callback unregistered task=42 generation=3
stack listener unregistered
test live::tests::delayed_fps_samples_cannot_cross_registrations ... ok
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=42 (children=Some([42]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=42 (stats reset)
FPS callback registered task=42 generation=1; waiting for first sample
measurement source=window_manager metric=task_fps state=unavailable reason=FPS unregister failed; retry in 2s
live unavailable: FPS unregister failed; retry in 2s
FPS callback unregistered task=42 generation=1
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=7 (stats reset)
FPS callback registered task=7 generation=2; waiting for first sample
FPS callback unregistered task=7 generation=2
stack listener unregistered
test live::tests::failed_unregister_retains_ownership_but_rejects_samples_until_retry ... ok
measurement source=window_manager metric=task_fps state=waiting reason=focus
WARN stack listener Security; focus poller active (500ms)
live seed task=42 (children=Some([42]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=42 (stats reset)
FPS callback registered task=42 generation=1; waiting for first sample
measurement source=window_manager metric=task_fps state=unavailable reason=no reliable focus source
live unavailable: no reliable focus source
FPS callback unregistered task=42 generation=1
measurement source=window_manager metric=task_fps state=unavailable reason=focus service disconnected
live unavailable: focus service disconnected
live seed task=42 (children=Some([42]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=42 (stats reset)
FPS callback registered task=42 generation=2; waiting for first sample
measurement source=window_manager metric=task_fps state=unavailable reason=no reliable focus source
live unavailable: no reliable focus source
FPS callback unregistered task=42 generation=2
live seed task=42 (children=Some([42]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=42 (stats reset)
FPS callback registered task=42 generation=3; waiting for first sample
FPS callback unregistered task=42 generation=3
test live::tests::denied_optional_sources_are_latched_across_reconnects ... ok
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=42 (children=Some([42]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=42 (stats reset)
FPS callback registered task=42 generation=1; waiting for first sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
FPS callback unregistered task=42 generation=1
stack listener unregistered
test live::tests::idle_expires_current_value_only_and_rejects_stale_or_invalid_timestamps ... ok
test dumpsys::command::tests::reject_overflow_instead_of_parsing_a_valid_prefix ... ok
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
measurement source=window_manager metric=task_fps state=unavailable reason=no reliable focus source
live unavailable: no reliable focus source
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=42 (stats reset)
FPS callback registered task=42 generation=1; waiting for first sample
measurement source=window_manager metric=task_fps state=unavailable reason=FPS unregister failed; retry in 2s
live unavailable: FPS unregister failed; retry in 2s
FPS callback unregistered task=42 generation=1
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=7 (stats reset)
FPS callback registered task=7 generation=2; waiting for first sample
FPS callback unregistered task=7 generation=2
measurement source=window_manager metric=task_fps state=unavailable reason=stale task; re-seed in 2s
live unavailable: stale task; re-seed in 2s
measurement source=window_manager metric=task_fps state=unavailable reason=no reliable focus source
live unavailable: no reliable focus source
stack listener unregistered
test live::tests::listener_gain_that_triggered_failed_removal_is_retried_without_a_snapshot ... ok
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=42 (children=Some([42]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=unavailable reason=FPS registration failed; re-seed in 2s
live unavailable: FPS registration failed; re-seed in 2s
FPS callback unregistered task=42 generation=1
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=7 (stats reset)
FPS callback registered task=7 generation=2; waiting for first sample
FPS callback unregistered task=7 generation=2
stack listener unregistered
test live::tests::malformed_registration_is_retired_before_retarget_and_shutdown_is_idempotent ... ok
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=42 (stats reset)
FPS callback registered task=42 generation=1; waiting for first sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=focus service disconnected
live unavailable: focus service disconnected
FPS callback unregistered task=42 generation=1
stack listener unregistered
stack listener registered epoch=2
live seed task=42 (children=Some([42]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=42 (stats reset)
FPS callback registered task=42 generation=2; waiting for first sample
measurement source=window_manager metric=task_fps state=active
FPS callback unregistered task=42 generation=2
stack listener unregistered
test live::tests::measurement_requires_both_focus_and_a_current_sample ... ok
measurement source=window_manager metric=task_fps state=waiting reason=focus
WARN stack listener Failed(-38); focus poller active (500ms)
live seed task=2 (children=None dumpsys_resumed=Some(2) dumpsys_root=Some(1))
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=2 (stats reset)
FPS callback registered task=2 generation=1; waiting for first sample
live seed task=7 (children=None dumpsys_resumed=Some(7) dumpsys_root=Some(1))
FPS callback unregistered task=2 generation=1
live focus task=7 (stats reset)
FPS callback registered task=7 generation=2; waiting for first sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=no reliable focus source
live unavailable: no reliable focus source
FPS callback unregistered task=7 generation=2
test live::tests::missing_optional_methods_use_polling_and_clear_lost_focus ... ok
measurement source=sf_latency metric=layer_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=42 (children=Some([42]) dumpsys_resumed=None dumpsys_root=None)
measurement source=sf_latency metric=layer_fps state=waiting reason=checking layer
live layer FPS task=42 generation=1 unavailable: checking layer
measurement source=sf_latency metric=layer_fps state=unavailable reason=waiting for two verified presentation timestamps
live layer FPS unavailable: waiting for two verified presentation timestamps
measurement source=sf_latency metric=layer_fps state=active
measurement source=sf_latency metric=layer_fps state=unavailable reason=waiting for two verified presentation timestamps
live layer FPS unavailable: waiting for two verified presentation timestamps
measurement source=sf_latency metric=layer_fps state=active
measurement source=sf_latency metric=layer_fps state=unavailable reason=timeout
live layer FPS unavailable: timeout
measurement source=sf_latency metric=layer_fps state=waiting reason=checking layer
live layer FPS task=7 generation=2 unavailable: checking layer
live layer FPS task=42 generation=3 unavailable: checking layer
measurement source=sf_latency metric=layer_fps state=unavailable reason=waiting for two verified presentation timestamps
live layer FPS unavailable: waiting for two verified presentation timestamps
measurement source=sf_latency metric=layer_fps state=active
measurement source=sf_latency metric=layer_fps state=unavailable reason=idle or no fresh verified presentation interval
live layer FPS unavailable: idle or no fresh verified presentation interval
test layer::timing::tests::replacement_invalid_gaps_and_unstable_fields_cannot_make_endpoints ... ok
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=7 (stats reset)
FPS callback registered task=7 generation=1; waiting for first sample
measurement source=window_manager metric=task_fps state=unavailable reason=focus service disconnected
live unavailable: focus service disconnected
FPS callback unregistered task=7 generation=1
stack listener unregistered
stack listener registered epoch=2
live seed task=42 (children=None dumpsys_resumed=Some(42) dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=42 (stats reset)
FPS callback registered task=42 generation=2; waiting for first sample
FPS callback unregistered task=42 generation=2
stack listener unregistered
measurement source=none metric=task_fps state=unavailable reason=missing protocol
live unavailable: missing protocol
stack listener registered epoch=1
live seed task=2 (children=None dumpsys_resumed=Some(2) dumpsys_root=Some(1))
focus task=2 (FPS unavailable)
focus task=7 (FPS unavailable)
stack listener unregistered
test live::tests::late_dump_cannot_override_new_focus_or_a_reconnected_session ... ok
measurement source=sf_latency metric=layer_fps state=unavailable reason=SurfaceFlinger dump permission denied
live layer FPS unavailable: SurfaceFlinger dump permission denied
stack listener unregistered
test live::tests::missing_provider_keeps_listener_and_asynchronous_dump_independent ... ok
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
measurement source=window_manager metric=task_fps state=unavailable reason=no reliable focus source
live unavailable: no reliable focus source
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=42 (stats reset)
FPS callback registered task=42 generation=1; waiting for first sample
measurement source=window_manager metric=task_fps state=unavailable reason=FPS unregister failed; retry in 2s
live unavailable: FPS unregister failed; retry in 2s
FPS callback unregistered task=42 generation=1
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=8 (stats reset)
FPS callback registered task=8 generation=2; waiting for first sample
FPS callback unregistered task=8 generation=2
stack listener unregistered
test live::tests::layer_readings_never_cross_layer_or_focus_generations ... ok
test live::tests::new_listener_gain_during_removal_backoff_survives_without_snapshot_access ... ok
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=42 (children=Some([42]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=unavailable reason=registerTaskFpsCallback permission denied
live unavailable: registerTaskFpsCallback permission denied
focus task=7 (FPS unavailable)
stack listener unregistered
stack listener registered epoch=2
live seed task=42 (children=Some([42]) dumpsys_resumed=None dumpsys_root=None)
focus task=42 (FPS unavailable)
stack listener unregistered
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=42 (children=Some([42]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=42 (stats reset)
FPS callback registered task=42 generation=1; waiting for first sample
measurement source=window_manager metric=task_fps state=unavailable reason=unregisterTaskFpsCallback permission denied
live unavailable: unregisterTaskFpsCallback permission denied
focus task=42 (FPS unavailable)
stack listener unregistered
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
measurement source=window_manager metric=task_fps state=unavailable reason=FPS service disconnected
live unavailable: FPS service disconnected
measurement source=window_manager metric=task_fps state=waiting reason=focus
live seed task=7 (children=None dumpsys_resumed=Some(7) dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=7 (stats reset)
FPS callback registered task=7 generation=1; waiting for first sample
FPS callback unregistered task=7 generation=1
stack listener unregistered
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=42 (children=Some([42]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=42 (stats reset)
FPS callback registered task=42 generation=1; waiting for first sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=FPS service disconnected
live unavailable: FPS service disconnected
measurement source=replay metric=task_fps state=waiting reason=focus
measurement source=replay metric=task_fps state=waiting reason=first sample
live focus task=42 (stats reset)
FPS callback registered task=42 generation=2; waiting for first sample
measurement source=replay metric=task_fps state=active
FPS callback unregistered task=42 generation=2
stack listener unregistered
test live::tests::permanent_denial_does_not_retry_on_timer_focus_or_service_death ... ok
test live::tests::removal_denial_permanently_disables_only_the_provider ... ok
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=42 (children=Some([42]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=42 (stats reset)
FPS callback registered task=42 generation=1; waiting for first sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=focus service disconnected
live unavailable: focus service disconnected
FPS callback unregistered task=42 generation=1
stack listener unregistered
measurement source=window_manager metric=task_fps state=unavailable reason=no reliable focus source
live unavailable: no reliable focus source
stack listener registered epoch=8
live seed task=42 (children=Some([42]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=42 (stats reset)
FPS callback registered task=42 generation=2; waiting for first sample
measurement source=window_manager metric=task_fps state=active
FPS callback unregistered task=42 generation=2
stack listener unregistered
test live::tests::provider_retry_does_not_accept_a_pre_restart_snapshot ... ok
test live::tests::provider_recovers_without_tearing_down_focus_or_accepting_an_old_source ... ok
test live::tests::service_death_bounds_backoff_and_invalidates_all_old_events ... ok
measurement source=none metric=task_fps state=unavailable reason=unsupported SDK
measurement source=none metric=task_fps state=unavailable reason=SurfaceFlinger listener not enabled
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=7 (stats reset)
FPS callback registered task=7 generation=1; waiting for first sample
measurement source=window_manager metric=task_fps state=unavailable reason=no reliable focus source
live unavailable: no reliable focus source
FPS callback unregistered task=7 generation=1
stack listener unregistered
test live::tests::unavailable_and_unbundled_sources_do_not_start_a_live_session ... ok
test live::tests::superseded_dump_latches_permission_denial_but_not_task ... ok
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=42 (children=Some([42]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=unavailable reason=stale task; re-seed in 2s
live unavailable: stale task; re-seed in 2s
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=42 (stats reset)
FPS callback registered task=42 generation=2; waiting for first sample
FPS callback unregistered task=42 generation=2
stack listener unregistered
measurement source=window_manager metric=task_fps state=waiting reason=focus
live seed task=7 (children=None dumpsys_resumed=Some(7) dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=7 (stats reset)
test registry::tests::source_does_not_depend_on_graphics_or_guess_at_a_neighbor ... FPS callback registered task=7 generation=1; waiting for first sample
okmeasurement source=window_manager metric=task_fps state=unavailable reason=no reliable focus source
live unavailable: no reliable focus source
FPS callback unregistered task=7 generation=1

test terminal_cli ... ok
test live::tests::stale_task_reseeds_and_retries_same_focus_after_backoff ... ok
stack listener registered epoch=3
live seed task=42 (children=Some([42]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=42 (stats reset)
FPS callback registered task=42 generation=2; waiting for first sample
FPS callback unregistered task=42 generation=2
stack listener unregistered
test live::tests::transient_focus_lookup_miss_polls_during_backoff_then_subscribes ... ok
test dumpsys::command::tests::delayed_exit_releases_the_caller_then_the_worker_reaps ... ok
test layer::identity::tests::reject_damage_and_unbounded_or_inconsistent_trees ... ok
test dumpsys::command::tests::deadline_bounds_both_blocked_stdout_and_a_child_alive_after_eof ... ok
test layer::tests::worker_discards_history_after_retarget_and_stops_after_denial ... ok

test result: ok. 62 passed; 0 failed; 3 ignored; 0 measured; 0 filtered out; finished in 0.27s

exit=0
$ python3 -B -S scripts/release.py --check
PASS fps-overlay-0.1.0-m6k-arm64: M6k executable, matching v1 rollback, inventory and checksums
ea3ac30b894b332566f19f049e761021773757fc4b52e1f81126de932e2db30f  fps-overlay-0.1.0-m6k-arm64.zip
Release: /data/data/com.termux/files/home/fps-overlay/target/releases/fps-overlay-0.1.0-m6k-arm64
exit=0
```

</details>
