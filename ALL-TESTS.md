<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# All tests (Windows Portable Suite)

Every test of the suite, by test folder: the test file, the test, how many cases a parametrized test runs, the time it took when that was 0.1 s or more, and what it checks (its docstring's first sentence, else its name). `tools/all_tests.py` writes this page from the tests, and CI fails when it is not the list of the tests as they are. The cases and the times are of one local pytest run of each folder (`tools/all_tests.py --run`), without the container and package setup each CI job has first; a test added since has none yet.

2324 test functions (2724 cases counting the parametrized ones) in 26 test folders, and 21 installer tests.

## Summary

| Test folder | Files | Tests | Time |
|---|---|---|---|
| [apps/benchmark](#appsbenchmark) | 9 | 92 |  |
| [apps/bios](#appsbios) | 7 | 68 | 2.3 s |
| [apps/datstat](#appsdatstat) | 6 | 48 | 7.0 s |
| [apps/hdcam](#appshdcam) | 10 | 101 | 4.7 s |
| [apps/hdcontrol](#appshdcontrol) | 13 | 123 | 7.7 s |
| [apps/loader](#appsloader) | 14 | 149 | 9.8 s |
| [apps/logwatch](#appslogwatch) | 7 | 77 |  |
| [apps/rplay](#appsrplay) | 19 | 206 | 17.5 s |
| [apps/sftp](#appssftp) | 6 | 39 | 3.5 s |
| [apps/smart](#appssmart) | 8 | 76 | 4.3 s |
| [apps/ssd](#appsssd) | 3 | 30 | 2.2 s |
| [apps/support](#appssupport) | 2 | 14 | 0.6 s |
| [apps/test](#appstest) | 7 | 68 | 2.7 s |
| [apps/upscale](#appsupscale) | 4 | 70 | 12.4 s |
| [core](#core) | 35 | 312 | 11.4 s |
| [dev/dash](#devdash) | 6 | 55 | 12.9 s |
| [dev/deps](#devdeps) | 7 | 94 | 4.0 s |
| [dev/improvements](#devimprovements) | 3 | 41 |  |
| [dev/itests](#devitests) | 1 | 15 | 0.3 s |
| [dev/nrt](#devnrt) | 5 | 153 | 530.5 s |
| [dev/shared](#devshared) | 1 | 27 | 0.3 s |
| [dev/sounds](#devsounds) | 2 | 22 | 0.9 s |
| [dev/textcheck](#devtextcheck) | 2 | 21 | 2.3 s |
| [dev/website](#devwebsite) | 2 | 31 | 4.4 s |
| [portal](#portal) | 7 | 101 | 17.1 s |
| [tools](#tools) | 44 | 291 | 182.7 s |
| **All** | | **2324** | **842 s** |

The pytest runs together take the time above. The rest of a local CI run is the setup of each job (a venv on Python 3.12 with the job's own packages, once per test folder) and the jobs that are not pytest: the installer tests, the repository's rules and the portal's zip. A push runs the jobs of what it changed, not all of them.

## Installer tests

`tools/installer-tests/`, one per app and the portal; CI runs the ones of what a push changed, side by side.

| Script | What it checks |
|---|---|
| `benchmark.ps1` | Exercise apps/benchmark/install.ps1. |
| `bios.ps1` | Exercise apps/bios/install.ps1. |
| `dash.ps1` | Exercise dev\dash\install.ps1, Nexus Dashboard on Windows. |
| `datstat.ps1` | Exercise apps/datstat/install.ps1. |
| `deps.ps1` | Exercise dev\deps\install.ps1, Nexus Dependencies on Windows. |
| `hdcam.ps1` | Exercise apps/hdcam/install.ps1. |
| `hdcontrol.ps1` | Exercise apps/hdcontrol/install.ps1. |
| `improvements.ps1` | Exercise dev\improvements\install.ps1, Nexus Improvements on Windows. |
| `loader.ps1` | Exercise apps/loader/install.ps1. |
| `logwatch.ps1` | Exercise apps/logwatch/install.ps1. |
| `nrt.ps1` | Exercise dev/nrt/install.ps1, Nexus Release Tool on Windows. |
| `portal.ps1` | Exercise portal/install.ps1. |
| `rplay.ps1` | Exercise apps/rplay/install.ps1. |
| `sftp.ps1` | Exercise apps/sftp/install.ps1. |
| `smart.ps1` | Exercise apps/smart/install.ps1. |
| `ssd.ps1` | Exercise apps/ssd/install.ps1. |
| `support.ps1` | Exercise apps/support/install.ps1. |
| `test.ps1` | Exercise apps/test/install.ps1. |
| `textcheck.ps1` | Exercise dev\textcheck\install.ps1, Nexus Text Check on Windows. |
| `upscale.ps1` | Exercise apps/upscale/install.ps1. |
| `website.ps1` | Exercise dev\website\install.ps1, Nexus Website on Windows. |

## apps/benchmark

92 tests in 9 files.

| File | Test | Cases | Time | What it checks |
|---|---|---|---|---|
| `test_games.py` | `test_a_gog_game_comes_before_steams` |  |  | A gog game comes before steams. |
| `test_games.py` | `test_the_game_is_installed_in_one_of_steams_libraries` |  |  | The game is installed in one of steams libraries. |
| `test_games.py` | `test_values_are_written_once` |  |  | Values are written once. |
| `test_games.py` | `test_a_result_and_its_frame_times` |  |  | A result and its frame times. |
| `test_games.py` | `test_the_profile_is_found_by_its_title` |  |  | The profile is found by its title. |
| `test_games.py` | `test_every_game_gets_the_same_size_and_keeps_its_refresh_rate` |  |  | Every game gets the same size and keeps its refresh rate. |
| `test_games.py` | `test_an_addition_to_a_game_is_no_game` |  |  | An addition to a game is no game. |
| `test_games.py` | `test_the_agreed_settings_are_written_with_their_place_in_a_list` |  |  | The agreed settings are written with their place in a list. |
| `test_games.py` | `test_settings_without_an_agreed_value_are_refused` |  |  | Settings without an agreed value are refused. |
| `test_games.py` | `test_a_run_folder_is_counted_when_it_comes_and_when_it_ends` |  |  | A run folder is counted when it comes and when it ends. |
| `test_games.py` | `test_far_crys_settings_are_written_and_the_rest_stays` |  |  | Far crys settings are written and the rest stays. |
| `test_games.py` | `test_the_report_is_read` |  |  | The report is read. |
| `test_games.py` | `test_ubisoft_connect_installs_and_starts_it` |  |  | Ubisoft connect installs and starts it. |
| `test_hand.py` | `test_the_sound_repeats_until_somebody_is_there` |  |  | The sound repeats until somebody is there. |
| `test_hand.py` | `test_the_steps_are_numbered` |  |  | The steps are numbered. |
| `test_hand.py` | `test_a_process_is_found_and_ended` |  |  | A process is found and ended. |
| `test_keys.py` | `test_every_key_of_a_profile_has_a_code` |  |  | Every key of a profile has a code. |
| `test_keys.py` | `test_a_press_is_a_down_and_an_up` |  |  | A press is a down and an up. |
| `test_keys.py` | `test_keys_that_go_together_are_released_the_other_way_around` |  |  | Keys that go together are released the other way around. |
| `test_keys.py` | `test_a_click_lands_on_the_same_spot_of_any_screen` |  |  | A click lands on the same spot of any screen. |
| `test_keys.py` | `test_the_nudge_moves_the_pointer_and_presses_nothing` |  |  | The nudge moves the pointer and presses nothing. |
| `test_keys.py` | `test_a_key_is_held_before_its_release` |  |  | Without the hold, Shadow of the Tomb Raider on Windows missed the Down key. |
| `test_main_window.py` | `test_the_window_opens_with_the_suites_header` |  |  | The window opens with the suites header. |
| `test_main_window.py` | `test_the_window_fits_the_handhelds_screen` |  |  | The window fits the handhelds screen. |
| `test_main_window.py` | `test_b_goes_back_and_view_exits` |  |  | The suite's buttons: B goes back (with nowhere to go, nothing happens) and View exits the app. |
| `test_main_window.py` | `test_a_whole_series_from_the_games_to_the_results` |  |  | A whole series from the games to the results. |
| `test_main_window.py` | `test_a_series_that_stopped_goes_on` |  |  | A series that stopped goes on. |
| `test_main_window.py` | `test_a_new_series_leaves_the_one_that_stopped` |  |  | A new series leaves the one that stopped. |
| `test_main_window.py` | `test_a_game_that_is_not_there_says_how_to_get_it` |  |  | A game that is not there says how to get it. |
| `test_main_window.py` | `test_your_hand_and_the_stop` |  |  | Your hand and the stop. |
| `test_main_window.py` | `test_the_sound_goes_on_until_the_run_starts` |  |  | The sound goes on until the run starts. |
| `test_main_window.py` | `test_compare_takes_the_two_newest_or_the_two_chosen` |  |  | Compare takes the two newest or the two chosen. |
| `test_main_window.py` | `test_without_a_pair_there_is_nothing_to_share` |  |  | Without a pair there is nothing to share. |
| `test_main_window.py` | `test_a_series_is_deleted_after_a_question` |  |  | A series is deleted after a question. |
| `test_main_window.py` | `test_a_series_the_app_was_closed_in_is_told` |  |  | A series the app was closed in is told. |
| `test_main_window.py` | `test_a_series_the_app_was_closed_in_has_no_restart` |  |  | A series the app was closed in has no restart. |
| `test_main_window.py` | `test_version_is_the_single_source` |  |  | Version is the single source. |
| `test_main_window.py` | `test_icons_are_beside_the_package` |  |  | Icons are beside the package. |
| `test_numbers.py` | `test_frame_times_and_their_lows` |  |  | Frame times and their lows. |
| `test_numbers.py` | `test_a_difference_is_clear_only_when_the_runs_do_not_overlap` |  |  | A difference is clear only when the runs do not overlap. |
| `test_numbers.py` | `test_the_readings_of_a_run` |  |  | The readings of a run. |
| `test_numbers.py` | `test_two_series_beside_each_other` |  |  | Two series beside each other. |
| `test_numbers.py` | `test_series_on_the_disk` |  |  | Series on the disk. |
| `test_numbers.py` | `test_a_series_of_version_0_1_0_stays_whole` |  |  | It has four runs that count, and says only in a note that the first one warmed up. |
| `test_numbers.py` | `test_the_handhelds_mode_and_what_is_not_right` |  |  | The handhelds mode and what is not right. |
| `test_numbers.py` | `test_windows_answers_without_an_administrator` |  |  | Windows answers without an administrator. |
| `test_restarts.py` | `test_an_event_in_our_words` |  |  | An event in our words. |
| `test_restarts.py` | `test_the_file_beside_the_series` |  |  | The file beside the series. |
| `test_restarts.py` | `test_without_an_event_the_file_says_so` |  |  | Without an event the file says so. |
| `test_restarts.py` | `test_the_real_question_is_understood` |  |  | The real question is understood. |
| `test_run.py` | `test_a_series_runs_six_times_and_five_count` |  |  | A series runs six times and five count. |
| `test_run.py` | `test_the_agreed_settings_are_written_first` |  |  | The agreed settings are written first. |
| `test_run.py` | `test_a_run_with_other_settings_stops_the_series` |  |  | A run with other settings stops the series. |
| `test_run.py` | `test_a_handheld_that_changes_stops_the_series` |  |  | A handheld that changes stops the series. |
| `test_run.py` | `test_a_battery_that_is_almost_empty_stops_it` |  |  | A battery that is almost empty stops it. |
| `test_run.py` | `test_a_run_the_keys_do_not_start_is_started_by_hand` |  |  | A run the keys do not start is started by hand. |
| `test_run.py` | `test_a_later_run_has_steps_of_its_own` |  |  | A later run has steps of its own. |
| `test_run.py` | `test_stop_after_the_run_and_go_on` |  |  | Stop after the run and go on. |
| `test_run.py` | `test_stop_now_ends_the_game` |  |  | Stop now ends the game. |
| `test_run.py` | `test_a_run_that_hangs_ends_the_game_and_the_series_goes_on` |  |  | A run that hangs ends the game and the series goes on. |
| `test_run.py` | `test_what_stops_a_series_before_the_game_starts` |  |  | What stops a series before the game starts. |
| `test_run.py` | `test_an_error_of_our_own_is_told_too` |  |  | An error of our own is told too. |
| `test_run.py` | `test_keys_lost_while_the_game_stands_still_do_no_harm` |  |  | Keys lost while the game stands still do no harm. |
| `test_run.py` | `test_the_menu_is_seen_whichever_row_is_chosen` |  |  | The menu is seen whichever row is chosen. |
| `test_run.py` | `test_a_handheld_without_amds_driver_has_no_watts` |  |  | A handheld without amds driver has no watts. |
| `test_run.py` | `test_cyberpunk_writes_a_folder_per_run` |  |  | Cyberpunk writes a folder per run. |
| `test_run.py` | `test_a_run_with_upscaling_stops_the_series` |  |  | A run with upscaling stops the series. |
| `test_run.py` | `test_each_key_waits_for_its_screen_and_none_is_lost` |  |  | Each key waits for its screen and none is lost. |
| `test_run.py` | `test_a_screen_that_does_not_come_asks_for_a_hand` |  |  | A screen that does not come asks for a hand. |
| `test_run.py` | `test_far_cry_has_its_average_only` |  |  | Far cry has its average only. |
| `test_run.py` | `test_a_start_that_ubisoft_connect_loses_is_done_once_more` |  |  | A start that ubisoft connect loses is done once more. |
| `test_run.py` | `test_a_series_that_was_busy_can_go_on` |  |  | A series that was busy can go on. |
| `test_run.py` | `test_a_settings_key_the_game_has_not_written_yet` |  |  | A settings key the game has not written yet. |
| `test_scores.py` | `test_steel_nomad_runs_six_times_and_five_count` |  |  | Steel nomad runs six times and five count. |
| `test_scores.py` | `test_geekbench_gives_its_score_and_keeps_its_key_secret` |  |  | Geekbench gives its score and keeps its key secret. |
| `test_scores.py` | `test_geekbench_without_the_internet` |  |  | Geekbench without the internet. |
| `test_scores.py` | `test_without_its_button_the_series_waits_for_a_hand` |  |  | 3DMark shows Steel Nomad Light first, or speaks a language of its own. |
| `test_scores.py` | `test_steel_nomad_light_does_not_count` |  |  | Steel nomad light does not count. |
| `test_scores.py` | `test_a_test_that_fails_says_why` |  |  | A test that fails says why. |
| `test_scores.py` | `test_a_test_that_leaves_no_result` |  |  | A test that leaves no result. |
| `test_scores.py` | `test_a_test_that_stands_still_is_ended` |  |  | A test that stands still is ended. |
| `test_scores.py` | `test_a_new_version_does_not_go_on_with_an_old_series` |  |  | A new version does not go on with an old series. |
| `test_scores.py` | `test_the_window_shows_the_scores` |  |  | The window shows the scores. |
| `test_scores.py` | `test_a_test_that_is_not_there_says_where_to_get_it` |  |  | A test that is not there says where to get it. |
| `test_scores.py` | `test_the_button_of_steel_nomad_and_not_of_light` |  |  | The button of steel nomad and not of light. |
| `test_scores.py` | `test_where_the_tests_come_from` |  |  | Where the tests come from. |
| `test_scores.py` | `test_the_readings_are_those_of_the_gpu_at_work` |  |  | The readings are those of the gpu at work. |
| `test_scores.py` | `test_windows_gives_a_version_and_a_family` |  |  | Windows gives a version and a family. |
| `test_scores.py` | `test_windows_reads_the_button` |  |  | The real text recognition, on a picture of our own that looks like 3DMark's first page. |
| `test_scores.py` | `test_logwatch_and_the_disk_see_a_series_as_a_games` |  |  | Logwatch and the disk see a series as a games. |
| `test_screen.py` | `test_every_mark_has_its_picture_and_is_only_seen_where_it_is` |  |  | Every mark has its picture and is only seen where it is. |
| `test_screen.py` | `test_a_menu_that_sways_is_seen_too` |  |  | A menu that sways is seen too. |

## apps/bios

68 tests in 7 files, 2.3 s in a local run.

| File | Test | Cases | Time | What it checks |
|---|---|---|---|---|
| `test_bios.py` | `test_a_flash_image` |  |  | A flash image. |
| `test_bios.py` | `test_a_makers_update_in_its_zip` |  |  | The largest file in the zip is the image; ASUS's marker names the version, not the SMBIOS template. |
| `test_bios.py` | `test_amis_template_is_no_version` |  |  | A file's SMBIOS table is AMI's template until the BIOS boots: its "5.35" of 12/12/2012 is not the version. |
| `test_bios.py` | `test_what_is_not_a_bios_file` |  |  | What is not a bios file. |
| `test_bios.py` | `test_the_browser_finds_asus_numbered_files` |  |  | The browser finds asus numbered files. |
| `test_bios.py` | `test_which_value_a_setting_shows` |  |  | The device's variable, else the file's stored one, else the default. |
| `test_bios.py` | `test_conditions_follow_the_values` |  |  | Conditions follow the values. |
| `test_bios.py` | `test_a_value_without_a_variable_makes_a_condition_unknown` |  |  | A value without a variable makes a condition unknown. |
| `test_bios.py` | `test_hidden_and_unlinked_forms` |  |  | Hidden and unlinked forms. |
| `test_bios.py` | `test_value_text` |  |  | Value text. |
| `test_bios.py` | `test_the_marker_is_found_in_the_image` |  |  | The marker is found in the image. |
| `test_device.py` | `test_identity` |  |  | Identity. |
| `test_device.py` | `test_personal_data_is_never_read` | 19 | 0.1 s | Personal data is never read. |
| `test_device.py` | `test_the_settings_are_read` | 10 |  | The settings are read. |
| `test_device.py` | `test_what_the_elevated_copy_reads` |  |  | What the elevated copy reads. |
| `test_device.py` | `test_the_elevated_copy_refuses_another_request` |  |  | The elevated copy refuses another request. |
| `test_device.py` | `test_the_elevated_copy_without_the_right` |  |  | The elevated copy without the right. |
| `test_device.py` | `test_reading_the_settings` |  |  | The window's side: the request written, the elevated copy run (here in this process), the result read and both files removed; a private variable is never asked for. |
| `test_device.py` | `test_what_each_outcome_says` |  |  | What each outcome says. |
| `test_device.py` | `test_the_elevated_command_from_the_checkout` |  |  | The elevated command from the checkout. |
| `test_device.py` | `test_the_elevated_command_of_the_installed_program` |  |  | The elevated command of the installed program. |
| `test_device.py` | `test_the_entry_point_runs_the_elevated_copy` |  |  | The entry point runs the elevated copy. |
| `test_device.py` | `test_the_system_firmware_is_the_esrt_entry_of_type_1` |  |  | The system firmware is the esrt entry of type 1. |
| `test_device.py` | `test_the_installed_bios_is_found_in_the_driver_store` |  |  | Windows keeps the BIOS it installed (owner, 01-11-2026): the firmware package of the system firmware at the version that runs, in either of an INF's encodings; other packages and versions are passed over. |
| `test_device.py` | `test_the_newest_bios_from_asus` |  |  | The newest bios from asus. |
| `test_firmware.py` | `test_volumes_and_nested_files` |  |  | Volumes and nested files. |
| `test_firmware.py` | `test_setup_module_is_unpacked` |  |  | Setup module is unpacked. |
| `test_firmware.py` | `test_variable_takes_the_last_entry_of_its_chain` |  |  | Variable takes the last entry of its chain. |
| `test_firmware.py` | `test_defaults_come_from_std_defaults` |  |  | Defaults come from std defaults. |
| `test_firmware.py` | `test_guid_store_index` |  |  | Guid store index. |
| `test_firmware.py` | `test_invalid_entries_are_skipped` |  |  | Invalid entries are skipped. |
| `test_firmware.py` | `test_a_chain_that_loops_ends` |  |  | A chain that loops ends. |
| `test_firmware.py` | `test_not_a_bios_image` |  |  | Not a bios image. |
| `test_hii.py` | `test_packages_are_found_among_other_bytes` |  |  | Packages are found among other bytes. |
| `test_hii.py` | `test_form_set_header_and_varstore` |  |  | Form set header and varstore. |
| `test_hii.py` | `test_questions` |  |  | Questions. |
| `test_hii.py` | `test_conditions_are_kept_in_postfix_order` |  |  | Conditions are kept in postfix order. |
| `test_hii.py` | `test_string_blocks` |  |  | String blocks. |
| `test_hii.py` | `test_module_without_forms` |  |  | Module without forms. |
| `test_hii.py` | `test_amis_placeholder_string_reads_as_none` |  |  | AMI's string 2, "Can't add string": a line the BIOS fills in while it runs, or a blank spacer (owner, 01-11-2026: the words showed between the Save & Exit rows). |
| `test_main_window.py` | `test_the_window_opens_with_the_suites_header` |  | 0.1 s | The window opens with the suites header. |
| `test_main_window.py` | `test_the_window_fits_the_handhelds_screen` |  |  | The window fits the handhelds screen. |
| `test_main_window.py` | `test_b_goes_back_and_view_exits` |  |  | The suite's buttons: B goes back (with nowhere to go, nothing happens) and View exits the app. |
| `test_main_window.py` | `test_nothing_is_read_before_a_asks` |  | 0.1 s | Nothing is read before a asks. |
| `test_main_window.py` | `test_a_file_is_picked_and_read` |  | 0.1 s | A file is picked and read. |
| `test_main_window.py` | `test_a_file_that_is_no_bios` |  | 0.1 s | A file that is no bios. |
| `test_main_window.py` | `test_the_setup_screens` |  | 0.2 s | The setup screens. |
| `test_main_window.py` | `test_y_shows_what_the_bios_hides` |  | 0.1 s | Y shows what the bios hides. |
| `test_main_window.py` | `test_this_devices_own_bios_is_read` |  | 0.1 s | A on the BIOS file card: the BIOS Windows installed on this device, no download (owner, 01-11-2026); then A picks another file, and X is gone. |
| `test_main_window.py` | `test_without_a_copy_the_card_says_so_and_x_picks_a_file` |  | 0.1 s | Without a copy the card says so and x picks a file. |
| `test_main_window.py` | `test_the_card_says_whether_the_bios_is_up_to_date` |  | 0.1 s | A on This device: the version, and on an ASUS device the newest BIOS from ASUS's site (owner, 01-11-2026). |
| `test_main_window.py` | `test_this_device` |  | 0.1 s | A reads the BIOS version; without a file that is all. |
| `test_main_window.py` | `test_another_version_is_said` |  | 0.1 s | Another version is said. |
| `test_main_window.py` | `test_a_declined_prompt_is_said` |  | 0.1 s | A declined prompt is said. |
| `test_main_window.py` | `test_version_is_the_single_source` |  |  | Version is the single source. |
| `test_main_window.py` | `test_icons_are_beside_the_package` |  |  | Icons are beside the package. |
| `test_main_window.py` | `test_the_suffixes_are_the_files` |  |  | The suffixes are the files. |
| `test_panes.py` | `test_the_first_and_last_rows_show_the_lists_ends` |  |  | The first and last rows show the lists ends. |
| `test_panes.py` | `test_the_first_row_stays_in_view_under_a_tall_subtitle` |  |  | The first row stays in view under a tall subtitle. |
| `test_panes.py` | `test_a_long_subtitle_wraps_and_the_line_keeps_its_height` |  |  | A long subtitle wraps and the line keeps its height. |
| `test_screens.py` | `test_the_pages` |  |  | The pages. |
| `test_screens.py` | `test_a_long_title_is_cut_at_a_word` |  |  | A long title is cut at a word. |
| `test_screens.py` | `test_a_menus_lines` |  |  | A menus lines. |
| `test_screens.py` | `test_hidden_lines_only_when_asked` |  |  | Hidden lines only when asked. |
| `test_screens.py` | `test_everything_about_a_setting` |  |  | Everything about a setting. |
| `test_screens.py` | `test_a_setting_without_a_value` |  |  | A setting without a value. |
| `test_screens.py` | `test_a_link_without_a_name_takes_its_menus` |  |  | A link the BIOS names while it runs (its prompt AMI's placeholder, read as ""): named by the menu it opens. |
| `test_screens.py` | `test_the_pci_page_says_what_it_is` |  |  | AMI's page for a boot out of PCI resources is in every file: said not to be an error (owner, 01-11-2026). |

## apps/datstat

48 tests in 6 files, 7.0 s in a local run.

| File | Test | Cases | Time | What it checks |
|---|---|---|---|---|
| `test_content.py` | `test_the_history_and_its_picture_search` |  |  | The history and its picture search. |
| `test_content.py` | `test_no_console_pictures_ship` |  |  | No console pictures ship. |
| `test_content.py` | `test_the_region_tables_are_square_and_their_text` |  |  | The region tables are square and their text. |
| `test_content.py` | `test_every_shipped_system_software_file_loads` |  |  | Every shipped system software file loads. |
| `test_content.py` | `test_the_three_shapes_and_bad_files` |  |  | The three shapes and bad files. |
| `test_content.py` | `test_the_text_of_an_entry` |  |  | The text of an entry. |
| `test_content.py` | `test_the_tiles` |  |  | The tiles. |
| `test_main_window.py` | `test_the_window_opens_with_the_suites_header` |  | 0.3 s | The window opens with the suites header. |
| `test_main_window.py` | `test_the_window_fits_the_handhelds_screen` |  | 0.1 s | The window fits the handhelds screen. |
| `test_main_window.py` | `test_the_tiles_and_their_pane` |  | 0.2 s | The tiles and their pane. |
| `test_main_window.py` | `test_the_quiz_is_played_with_the_controller` |  | 0.3 s | The quiz is played with the controller. |
| `test_main_window.py` | `test_a_perfect_round_earns_a_trophy_and_the_next_round` |  | 0.3 s | A perfect round earns a trophy and the next round. |
| `test_main_window.py` | `test_the_quick_quiz_saves_nothing` |  | 0.3 s | The quick quiz saves nothing. |
| `test_main_window.py` | `test_the_history_opens_pictures` |  | 0.3 s | The history opens pictures. |
| `test_main_window.py` | `test_the_versions_and_region_codes_are_read_in_their_text` |  | 0.2 s | The versions and region codes are read in their text. |
| `test_main_window.py` | `test_the_news_loads_off_the_windows_thread` |  | 0.2 s | The news loads off the windows thread. |
| `test_main_window.py` | `test_the_news_says_why_it_failed` |  | 0.3 s | The news says why it failed. |
| `test_main_window.py` | `test_the_scores_are_cleared_on_a_second_press` |  | 0.3 s | The scores are cleared on a second press. |
| `test_main_window.py` | `test_a_second_press_runs_out` |  | 0.3 s | A second press runs out. |
| `test_main_window.py` | `test_the_app_in_steam_and_out_again` |  | 0.6 s | The app in steam and out again. |
| `test_main_window.py` | `test_a_steam_change_that_fails_says_why` |  | 0.6 s | A steam change that fails says why. |
| `test_main_window.py` | `test_view_while_steam_changes_asks_first` |  | 0.6 s | View while steam changes asks first. |
| `test_main_window.py` | `test_b_goes_back_and_view_exits` |  | 0.2 s | The suite's buttons: B goes back (with nowhere to go, nothing happens) and View exits the app. |
| `test_main_window.py` | `test_version_is_the_single_source` |  |  | Version is the single source. |
| `test_main_window.py` | `test_icons_are_beside_the_package` |  |  | Icons are beside the package. |
| `test_news.py` | `test_the_feed_parses` |  |  | The feed parses. |
| `test_news.py` | `test_cleaning_and_dates` |  |  | Cleaning and dates. |
| `test_news.py` | `test_only_playstation_links_are_allowed` | 9 |  | Only playstation links are allowed. |
| `test_news.py` | `test_errors_are_sentences` |  |  | Errors are sentences. |
| `test_news.py` | `test_the_pages_rows` |  |  | The pages rows. |
| `test_quiz.py` | `test_the_shipped_questions_are_complete_and_answerable` |  |  | The shipped questions are complete and answerable. |
| `test_quiz.py` | `test_matching_categories` |  |  | Matching categories. |
| `test_quiz.py` | `test_a_round_scores_and_keeps_time` |  |  | A round scores and keeps time. |
| `test_quiz.py` | `test_skip_pause_and_running_out_of_time` |  |  | Skip pause and running out of time. |
| `test_quiz.py` | `test_a_category_runs_out_of_questions` |  |  | A category runs out of questions. |
| `test_quiz.py` | `test_a_perfect_round_then_the_next_and_the_results` |  |  | A perfect round then the next and the results. |
| `test_quiz.py` | `test_the_quick_quiz_is_short_and_not_saved` |  |  | The quick quiz is short and not saved. |
| `test_quiz.py` | `test_the_review_by_percentage` | 8 |  | The review by percentage. |
| `test_scores.py` | `test_rounds_add_scores_and_perfect_rounds_trophies` |  |  | Rounds add scores and perfect rounds trophies. |
| `test_scores.py` | `test_a_damaged_or_missing_file_is_an_empty_store` |  |  | A damaged or missing file is an empty store. |
| `test_scores.py` | `test_the_scores_are_in_the_suites_folder` |  |  | The scores are in the suites folder. |
| `test_scores.py` | `test_the_pages_lines` |  |  | The pages lines. |
| `test_scores.py` | `test_the_summary` |  |  | The summary. |
| `test_steam_shortcut.py` | `test_the_entry_of_a_release_and_of_the_checkout` |  |  | The entry of a release and of the checkout. |
| `test_steam_shortcut.py` | `test_recognizing_its_own` |  |  | Recognizing its own. |
| `test_steam_shortcut.py` | `test_add_update_and_remove_for_every_user` |  | 1.0 s | Add update and remove for every user. |
| `test_steam_shortcut.py` | `test_the_artwork_has_steams_sizes` |  | 0.4 s | The artwork has steams sizes. |
| `test_steam_shortcut.py` | `test_a_steam_without_users_is_refused` |  |  | A steam without users is refused. |

## apps/hdcam

101 tests in 10 files, 4.7 s in a local run.

| File | Test | Cases | Time | What it checks |
|---|---|---|---|---|
| `test_camera.py` | `test_ids_are_read_from_the_instance` |  |  | Ids are read from the instance. |
| `test_camera.py` | `test_speed_text` |  |  | Speed text. |
| `test_camera.py` | `test_a_boot_loader_without_a_driver` |  |  | A boot loader without a driver. |
| `test_camera.py` | `test_a_boot_loader_with_winusb` |  |  | A boot loader with winusb. |
| `test_camera.py` | `test_the_ready_camera_with_its_webcam_name` |  |  | The ready camera with its webcam name. |
| `test_camera.py` | `test_a_ready_camera_comes_first` |  |  | A ready camera comes first. |
| `test_camera.py` | `test_a_ps4_camera_behind_sonys_adapter` |  |  | A ps4 camera behind sonys adapter. |
| `test_camera.py` | `test_a_slow_port` |  |  | A slow port. |
| `test_camera.py` | `test_other_devices_are_left_out` |  |  | Other devices are left out. |
| `test_controls.py` | `test_the_range_and_the_default_are_the_cameras_own` |  |  | The range and the default are the cameras own. |
| `test_controls.py` | `test_the_answers_of_the_real_camera` |  |  | The answers of the real camera. |
| `test_controls.py` | `test_an_answer_without_a_range_is_no_setting` |  |  | An answer without a range is no setting. |
| `test_controls.py` | `test_only_what_the_camera_has_is_read` |  |  | Only what the camera has is read. |
| `test_controls.py` | `test_a_press_stays_on_a_step_within_the_range` |  |  | A press stays on a step within the range. |
| `test_controls.py` | `test_the_words_of_a_value` |  |  | The words of a value. |
| `test_controls.py` | `test_the_values_are_set_and_read_back` |  |  | The values are set and read back. |
| `test_controls.py` | `test_a_value_the_camera_refuses_is_named` |  |  | A value the camera refuses is named. |
| `test_controls.py` | `test_without_a_wish_nothing_is_written` |  |  | Without a wish nothing is written. |
| `test_controls.py` | `test_a_control_with_another_value` |  |  | A control with another value. |
| `test_controls.py` | `test_only_values_of_ours_come_out_of_the_settings` |  |  | Only values of ours come out of the settings. |
| `test_driver.py` | `test_only_the_boot_loader_is_bound` |  |  | Only the boot loader is bound. |
| `test_driver.py` | `test_the_elevated_copy_refuses_another_device` |  |  | The elevated copy refuses another device. |
| `test_driver.py` | `test_the_elevated_copy_reports_a_failure` |  |  | The elevated copy reports a failure. |
| `test_driver.py` | `test_the_elevated_command_from_the_checkout` |  |  | The elevated command from the checkout. |
| `test_driver.py` | `test_the_elevated_command_of_the_installed_program` |  |  | The elevated command of the installed program. |
| `test_driver.py` | `test_what_each_outcome_says` |  |  | What each outcome says. |
| `test_firmware.py` | `test_the_pinned_file_is_a_known_one` |  |  | The pinned file is a known one. |
| `test_firmware.py` | `test_download_stores_the_checked_file` |  |  | Download stores the checked file. |
| `test_firmware.py` | `test_download_refuses_another_file` |  |  | Download refuses another file. |
| `test_firmware.py` | `test_download_says_why_it_failed` |  |  | Download says why it failed. |
| `test_firmware.py` | `test_an_own_file_is_taken` |  |  | An own file is taken. |
| `test_firmware.py` | `test_what_cannot_be_the_firmware_is_refused` |  |  | What cannot be the firmware is refused. |
| `test_firmware.py` | `test_a_ps4_cameras_firmware_is_refused` |  |  | A ps4 cameras firmware is refused. |
| `test_firmware.py` | `test_a_missing_file_says_so` |  |  | A missing file says so. |
| `test_firmware.py` | `test_the_folder_is_the_suites` |  |  | The folder is the suites. |
| `test_loader.py` | `test_chunks_carry_their_offset` |  |  | Chunks carry their offset. |
| `test_loader.py` | `test_upload_sends_every_chunk_then_the_start` |  |  | Upload sends every chunk then the start. |
| `test_loader.py` | `test_a_start_left_unanswered_is_fine` |  |  | A start left unanswered is fine. |
| `test_loader.py` | `test_a_short_transfer_stops_the_upload` |  |  | A short transfer stops the upload. |
| `test_loader.py` | `test_an_empty_file_is_refused` |  |  | An empty file is refused. |
| `test_loader.py` | `test_bandwidth_patch` |  |  | Bandwidth patch. |
| `test_loader.py` | `test_bursts_default_to_full` |  |  | Bursts default to full. |
| `test_loader.py` | `test_load_waits_for_the_webcam` |  |  | Load waits for the webcam. |
| `test_loader.py` | `test_load_takes_a_camera_that_came_back_on_the_other_hub` |  |  | A USB 3 socket is a port on a USB 2 hub and one on a USB 3 hub: a camera not ready before counts. |
| `test_loader.py` | `test_load_says_when_the_camera_does_not_come_back` |  |  | Load says when the camera does not come back. |
| `test_loader.py` | `test_load_says_when_the_camera_cannot_be_opened` |  |  | Load says when the camera cannot be opened. |
| `test_main_window.py` | `test_the_window_opens_with_the_suites_header` |  | 0.1 s | The window opens with the suites header. |
| `test_main_window.py` | `test_the_window_fits_the_handhelds_screen` |  |  | The window fits the handhelds screen. |
| `test_main_window.py` | `test_b_goes_back_and_view_exits` |  |  | The suite's buttons: B goes back (with nowhere to go, nothing happens) and View exits the app. |
| `test_main_window.py` | `test_nothing_is_looked_for_before_a` |  | 0.1 s | Nothing is looked for before a. |
| `test_main_window.py` | `test_the_camera_from_boot_loader_to_webcam` |  | 0.1 s | A, A, A: found without a driver, Allow access (then found with WinUSB), loaded (a webcam). |
| `test_main_window.py` | `test_a_declined_prompt_says_so` |  | 0.1 s | A declined prompt says so. |
| `test_main_window.py` | `test_no_firmware_yet` |  | 0.1 s | No firmware yet. |
| `test_main_window.py` | `test_a_failed_load_says_why_after_looking_again` |  | 0.1 s | A failed load says why after looking again. |
| `test_main_window.py` | `test_a_slow_port_and_a_ps4_camera_are_named` |  | 0.1 s | A slow port and a ps4 camera are named. |
| `test_main_window.py` | `test_the_firmware_download` |  | 0.1 s | The firmware download. |
| `test_main_window.py` | `test_a_failed_download_says_why` |  | 0.1 s | A failed download says why. |
| `test_main_window.py` | `test_an_own_file_is_picked_in_the_browser` |  | 0.1 s | An own file is picked in the browser. |
| `test_main_window.py` | `test_b_in_the_browser_goes_up_then_out` |  | 0.1 s | B in the browser goes up then out. |
| `test_main_window.py` | `test_the_bandwidth_is_picked_and_used` |  | 0.1 s | The bandwidth is picked and used. |
| `test_main_window.py` | `test_version_is_the_single_source` |  |  | Version is the single source. |
| `test_main_window.py` | `test_icons_are_beside_the_package` |  |  | Icons are beside the package. |
| `test_main_window.py` | `test_a_ready_camera_found_later_is_kept_too` |  | 0.1 s | The camera loaded before the app opened: A looks, and the app keeps its picture; A again opens it anew. |
| `test_main_window.py` | `test_a_picture_that_cannot_be_set_says_so` |  | 0.1 s | A picture that cannot be set says so. |
| `test_main_window.py` | `test_view_asks_again_while_the_picture_is_kept` |  | 0.1 s | View asks again while the picture is kept. |
| `test_main_window.py` | `test_the_picture_waits_for_a_webcam` |  | 0.1 s | The picture waits for a webcam. |
| `test_main_window.py` | `test_the_picture_starts_full_screen_changes_mode_and_b_ends_it` |  | 0.1 s | The picture starts full screen changes mode and b ends it. |
| `test_main_window.py` | `test_the_full_screen_legend_fits_the_handhelds_screen` |  | 0.1 s | Ten entries in the window's width, recording or not, in color or black and white. |
| `test_main_window.py` | `test_a_failed_picture_stays_full_screen_so_another_mode_can_be_tried` |  | 0.1 s | A failed picture stays full screen so another mode can be tried. |
| `test_main_window.py` | `test_a_screenshot_is_what_shows` |  | 0.1 s | A screenshot is what shows. |
| `test_main_window.py` | `test_zoom_pan_and_black_and_white` |  | 0.2 s | Zoom pan and black and white. |
| `test_main_window.py` | `test_a_recording_of_what_shows` |  | 0.1 s | A recording of what shows. |
| `test_main_window.py` | `test_b_while_recording_keeps_the_video` |  | 0.1 s | B while recording keeps the video. |
| `test_main_window.py` | `test_view_asks_again_while_recording` |  | 0.1 s | View asks again while recording. |
| `test_main_window.py` | `test_the_settings_are_under_the_live_picture` |  |  | The settings are under the live picture. |
| `test_main_window.py` | `test_a_tap_on_the_plus_and_between_them` |  |  | A tap on the plus and between them. |
| `test_main_window.py` | `test_your_values_come_back_after_a_replug` |  |  | Your values come back after a replug. |
| `test_main_window.py` | `test_a_value_the_camera_refuses_is_not_kept` |  |  | A value the camera refuses is not kept. |
| `test_main_window.py` | `test_the_settings_fit_the_handhelds_screen` |  |  | The settings fit the handhelds screen. |
| `test_main_window.py` | `test_the_settings_need_the_cameras_picture_first` |  |  | The settings need the cameras picture first. |
| `test_modes.py` | `test_each_size_once_one_camera_first_the_largest_first` |  |  | Each size once one camera first the largest first. |
| `test_modes.py` | `test_the_modes_without_a_picture_are_left_out` |  |  | The modes without a picture are left out. |
| `test_modes.py` | `test_labels` |  |  | Labels. |
| `test_modes.py` | `test_the_chosen_mode_else_the_first` |  |  | The chosen mode else the first. |
| `test_picture.py` | `test_auto_exposure_is_set_and_read_back` |  |  | Auto exposure is set and read back. |
| `test_picture.py` | `test_a_camera_that_is_waking_is_asked_again` |  |  | It may answer with its old mode while it wakes (the owner's Ally X, 01-11-2026). |
| `test_picture.py` | `test_a_camera_that_keeps_its_exposure_is_let_go` |  |  | A camera that keeps its exposure is let go. |
| `test_picture.py` | `test_the_request_is_the_size_the_driver_expects` |  |  | KSPROPERTY_CAMERACONTROL_S is 40 bytes on 64-bit Windows: 36 gave ERROR_INSUFFICIENT_BUFFER. |
| `test_picture.py` | `test_a_property_is_read_set_and_described` |  |  | A property is read set and described. |
| `test_picture.py` | `test_a_driver_that_was_closed_says_the_webcam_is_gone` |  |  | A driver that was closed says the webcam is gone. |
| `test_preview.py` | `test_the_zoom_steps_and_stops_at_its_ends` |  |  | The zoom steps and stops at its ends. |
| `test_preview.py` | `test_the_zoomed_part_moves_within_the_picture` |  |  | The zoomed part moves within the picture. |
| `test_preview.py` | `test_the_area_that_shows` |  |  | The area that shows. |
| `test_preview.py` | `test_shown_cuts_and_grays` |  |  | Shown cuts and grays. |
| `test_preview.py` | `test_a_drag_is_a_part_of_the_picture_drawn` |  |  | A drag is a part of the picture drawn. |
| `test_preview.py` | `test_a_camera_that_stops_sending_is_told` |  |  | Never a picture is another mode; a picture that stalls is a camera to start again. |
| `test_record.py` | `test_a_new_file_is_named_after_the_app_and_the_time` |  |  | A new file is named after the app and the time. |
| `test_record.py` | `test_the_folders_are_the_users_pictures_and_videos` |  |  | The folders are the users pictures and videos. |
| `test_record.py` | `test_a_screenshot_is_a_png_in_a_new_folder` |  |  | A screenshot is a png in a new folder. |
| `test_record.py` | `test_a_screenshot_that_cannot_be_written_says_so` |  |  | A screenshot that cannot be written says so. |
| `test_record.py` | `test_a_recording_is_written_and_reads_back` |  | 1.7 s | A recording is written and reads back. |

## apps/hdcontrol

123 tests in 13 files, 7.7 s in a local run.

| File | Test | Cases | Time | What it checks |
|---|---|---|---|---|
| `test_battery.py` | `test_modules` | 7 |  | Modules. |
| `test_battery.py` | `test_colour` | 5 |  | Colour. |
| `test_battery.py` | `test_charging_fills_the_modules_one_after_another` |  |  | Charging fills the modules one after another. |
| `test_battery.py` | `test_on_its_battery_the_level_stays` |  | 0.1 s | On its battery the level stays. |
| `test_battery.py` | `test_not_known_is_an_empty_outline` |  |  | Not known is an empty outline. |
| `test_controller.py` | `test_the_owners_edge_on_usb` |  |  | The owners edge on usb. |
| `test_controller.py` | `test_usb_first_then_bluetooth_and_other_devices_left_out` |  |  | Usb first then bluetooth and other devices left out. |
| `test_controller.py` | `test_an_older_hidapi_without_the_bus_tells_bluetooth_by_its_path` |  |  | An older hidapi without the bus tells bluetooth by its path. |
| `test_controller.py` | `test_hidapi_failing_finds_nothing` |  |  | Hidapi failing finds nothing. |
| `test_controller.py` | `test_the_owners_firmware_report` |  |  | The owners firmware report. |
| `test_controller.py` | `test_a_short_firmware_report_is_an_error` |  |  | A short firmware report is an error. |
| `test_controller.py` | `test_the_programs_that_talk_to_the_controller` |  |  | The programs that talk to the controller. |
| `test_controller.py` | `test_the_process_list_reads_on_windows` |  |  | Windows' own list: this test's Python is in it. |
| `test_drawing.py` | `test_paints_and_lights_parts` | 2 | 0.2 s | Paints and lights parts. |
| `test_drawing.py` | `test_the_back_buttons_only_on_the_edge` |  | 0.1 s | The back buttons only on the edge. |
| `test_drawing.py` | `test_a_pressed_button_lights_and_lets_go` |  | 0.1 s | A pressed button lights and lets go. |
| `test_drawing.py` | `test_a_pressed_face_button_takes_its_own_colour` |  | 0.1 s | A pressed face button takes its own colour. |
| `test_drawing.py` | `test_a_pulled_trigger_fills_and_a_pushed_stick_lights` |  | 0.1 s | A pulled trigger fills and a pushed stick lights. |
| `test_drawing.py` | `test_the_light_bar_shows_its_colour` |  | 0.1 s | The light bar shows its colour. |
| `test_drawing.py` | `test_an_unknown_part_is_an_error` |  |  | An unknown part is an error. |
| `test_drawing.py` | `test_the_cable_comes_down_into_the_port_and_stays_a_moment` |  |  | The cable comes down into the port and stays a moment. |
| `test_drawing.py` | `test_animations_run_only_while_needed` |  |  | Animations run only while needed. |
| `test_drawing.py` | `test_the_dpad_is_white_with_black_borders_and_gaps` |  | 0.1 s | The dpad is white with black borders and gaps. |
| `test_drawing.py` | `test_each_part_is_named_where_it_is_drawn` | 13 |  | Each part is named where it is drawn. |
| `test_drawing.py` | `test_the_plain_dualsense_has_no_fn_or_back_buttons` |  |  | The plain dualsense has no fn or back buttons. |
| `test_drawing.py` | `test_a_tap_names_the_part` |  |  | A handheld has no mouse to hover with: a tap on a part names it, a tap beside the parts says nothing. |
| `test_editor.py` | `test_untouched_it_gives_back_what_it_was_opened_with` |  |  | Untouched it gives back what it was opened with. |
| `test_editor.py` | `test_steps_come_back_as_settings` |  |  | Steps come back as settings. |
| `test_editor.py` | `test_values_go_round` |  |  | Values go round. |
| `test_editor.py` | `test_the_back_buttons_are_no_targets` |  |  | The back buttons are no targets. |
| `test_editor.py` | `test_it_will_not_save_what_the_controller_cannot_hold` |  |  | It will not save what the controller cannot hold. |
| `test_editor.py` | `test_a_curve_the_list_does_not_know_shows_as_default` |  |  | As the dialog's list showed it: its first entry, which is what it then gave back. |
| `test_feedback.py` | `test_the_vibration_test_runs_left_then_right` |  |  | The vibration test runs left then right. |
| `test_feedback.py` | `test_the_light_bar_over_usb` |  |  | The light bar over usb. |
| `test_feedback.py` | `test_the_light_bar_over_bluetooth_with_its_crc` |  |  | The light bar over bluetooth with its crc. |
| `test_feedback.py` | `test_the_motors_over_usb_with_the_first_flag` |  |  | A DualSense before firmware 0x0215: the compatible vibration in valid flag 0, the left motor at byte 3 of the common part, the right one at byte 2, each the magnitude's high byte. |
| `test_feedback.py` | `test_the_motors_with_the_second_flag_and_over_bluetooth` |  |  | The motors with the second flag and over bluetooth. |
| `test_feedback.py` | `test_which_flag_as_hid_playstation_chooses_it` | 5 |  | Which flag as hid playstation chooses it. |
| `test_feedback.py` | `test_parse_colour` | 5 |  | Parse colour. |
| `test_firmware.py` | `test_latest_reads_sonys_list` |  |  | Latest reads sonys list. |
| `test_firmware.py` | `test_latest_says_when_the_list_is_unusable` | 3 |  | Latest says when the list is unusable. |
| `test_firmware.py` | `test_latest_says_when_the_server_cannot_be_reached` |  |  | Latest says when the server cannot be reached. |
| `test_firmware.py` | `test_header` |  |  | Header. |
| `test_firmware.py` | `test_header_refuses_other_files` |  |  | Header refuses other files. |
| `test_firmware.py` | `test_problem_accepts_the_newer_image` |  |  | Problem accepts the newer image. |
| `test_firmware.py` | `test_problem_refuses` | 5 |  | Problem refuses. |
| `test_firmware.py` | `test_known_images_by_sha256` |  |  | Known images by sha256. |
| `test_firmware.py` | `test_download_checks_and_keeps_the_image` |  |  | Download checks and keeps the image. |
| `test_firmware.py` | `test_download_refuses_another_version` |  |  | Download refuses another version. |
| `test_firmware.py` | `test_download_says_when_it_fails` |  |  | Download says when it fails. |
| `test_firmware.py` | `test_the_folder_is_the_apps_own_in_the_suites` |  |  | The app's own folder in the suite's, under %LOCALAPPDATA%, the profiles' backups beside it. |
| `test_hiddevice.py` | `test_the_feature_sizes_of_the_owners_edge` |  |  | The feature sizes of the owners edge. |
| `test_hiddevice.py` | `test_opened_with_the_sizes_windows_keeps` |  |  | Opened with the sizes windows keeps. |
| `test_hiddevice.py` | `test_a_feature_report_is_read_into_the_longest_buffer_and_cut_to_its_size` |  |  | A feature report is read into the longest buffer and cut to its size. |
| `test_hiddevice.py` | `test_a_feature_report_is_padded_to_its_size` |  |  | A feature report is padded to its size. |
| `test_hiddevice.py` | `test_hidapis_errors_are_oserrors_without_the_path` |  |  | Hidapis errors are oserrors without the path. |
| `test_hiddevice.py` | `test_a_device_that_cannot_be_opened_says_why` |  |  | A device that cannot be opened says why. |
| `test_hiddevice.py` | `test_input_reports_without_blocking_and_output_reports` |  |  | Input reports without blocking and output reports. |
| `test_hiddevice.py` | `test_without_hidapi_nothing_is_found` |  |  | The window looks every second: without the hid module it finds no controller, and says nothing worse. |
| `test_inputs.py` | `test_the_owners_edge_at_rest` |  |  | The owners edge at rest. |
| `test_inputs.py` | `test_every_button_and_the_hat` |  |  | Every button and the hat. |
| `test_inputs.py` | `test_sticks_and_triggers` |  |  | Sticks and triggers. |
| `test_inputs.py` | `test_bluetooth_has_one_byte_more_in_front` |  |  | Bluetooth has one byte more in front. |
| `test_inputs.py` | `test_other_reports_are_skipped` |  |  | Other reports are skipped. |
| `test_inputs.py` | `test_the_reader_gives_the_newest_reading_and_the_battery` |  |  | The reader gives the newest reading and the battery. |
| `test_inputs.py` | `test_over_bluetooth_the_reader_asks_for_the_full_reports_first` |  |  | The calibration report read once, as Linux's driver and Steam do: the controller then sends report 0x31. |
| `test_inputs.py` | `test_the_battery_as_hid_playstation_reads_it` | 9 |  | The battery as hid playstation reads it. |
| `test_inputs.py` | `test_a_short_report_has_no_battery` |  |  | A short report has no battery. |
| `test_inputs.py` | `test_the_edges_active_profile` |  |  | Byte 49 of the USB report, as the owner's Edge sent it (23-10-2026): 0x1c on Fn + Triangle, 0x2c on Square. |
| `test_main.py` | `test_info_describes_the_edge` |  |  | Info describes the edge. |
| `test_main.py` | `test_info_says_what_could_not_be_read` |  |  | Info says what could not be read. |
| `test_main.py` | `test_info_without_a_controller` |  |  | Info without a controller. |
| `test_main_window.py` | `test_the_window_opens_with_the_suites_header` |  | 0.2 s | The window opens with the suites header. |
| `test_main_window.py` | `test_the_window_fits_the_handhelds_screen` |  | 0.1 s | The window fits the handhelds screen. |
| `test_main_window.py` | `test_b_goes_back_and_view_exits` |  | 0.2 s | B goes back and view exits. |
| `test_main_window.py` | `test_version_is_the_single_source` |  |  | Version is the single source. |
| `test_main_window.py` | `test_icons_are_beside_the_package` |  |  | Icons are beside the package. |
| `test_main_window.py` | `test_without_a_controller_it_asks_to_connect_one` |  | 0.1 s | Without a controller it asks to connect one. |
| `test_main_window.py` | `test_nothing_is_read_before_a_then_the_controller_shows` |  | 0.1 s | Nothing is read before a then the controller shows. |
| `test_main_window.py` | `test_lb_and_rb_choose_between_controllers` |  | 0.1 s | Lb and rb choose between controllers. |
| `test_main_window.py` | `test_the_update_asks_first_runs_off_the_windows_thread_and_backs_up_the_profiles` |  | 0.4 s | The update asks first runs off the windows thread and backs up the profiles. |
| `test_main_window.py` | `test_the_question_runs_out_after_five_seconds` |  | 0.2 s | The question runs out after five seconds. |
| `test_main_window.py` | `test_no_update_while_steam_runs_or_over_bluetooth_or_when_up_to_date` |  | 0.3 s | No update while steam runs or over bluetooth or when up to date. |
| `test_main_window.py` | `test_a_file_of_your_own_is_picked_in_the_browser_and_checked` |  | 0.1 s | A file of your own is picked in the browser and checked. |
| `test_main_window.py` | `test_the_test_lights_the_drawing_and_keeps_the_buttons_until_b_is_held` |  | 0.2 s | The test lights the drawing and keeps the buttons until b is held. |
| `test_main_window.py` | `test_vibration_and_light_bar_get_their_reports` |  | 2.4 s | Vibration and light bar get their reports. |
| `test_main_window.py` | `test_the_edges_profiles_created_edited_and_cleared` |  | 0.8 s | The edges profiles created edited and cleared. |
| `test_main_window.py` | `test_the_editor_and_the_name_go_back_without_saving` |  | 0.2 s | The editor and the name go back without saving. |
| `test_main_window.py` | `test_profiles_over_bluetooth_are_read_but_not_changed` |  | 0.1 s | Profiles over bluetooth are read but not changed. |
| `test_main_window.py` | `test_the_settings_change_with_a` |  | 0.1 s | The settings change with a. |
| `test_main_window.py` | `test_the_check_at_start_asks_once_a_day` |  | 0.2 s | The check at start asks once a day. |
| `test_main_window.py` | `test_a_controller_that_cannot_be_read_says_why` |  | 0.1 s | A controller that cannot be read says why. |
| `test_profiles.py` | `test_the_owners_default_profile` |  |  | The owners default profile. |
| `test_profiles.py` | `test_an_empty_slot` |  |  | An empty slot. |
| `test_profiles.py` | `test_a_profile_with_curves_triggers_and_remapped_buttons` |  |  | A profile with curves triggers and remapped buttons. |
| `test_profiles.py` | `test_a_changed_byte_fails_the_checksum` |  |  | A changed byte fails the checksum. |
| `test_profiles.py` | `test_read_asks_for_the_twelve_reports_in_order` |  |  | Read asks for the twelve reports in order. |
| `test_profiles.py` | `test_backup_keeps_the_reports` |  |  | Backup keeps the reports. |
| `test_profiles.py` | `test_backup_path` |  |  | Backup path. |
| `test_profiles.py` | `test_changed_parts` |  |  | Changed parts. |
| `test_profiles.py` | `test_settings_of_the_default_profile_keep_its_curve_points` |  |  | Settings of the default profile keep its curve points. |
| `test_profiles.py` | `test_the_owners_write_test_as_built_by_the_app` |  |  | The reports the owner's Edge took on 23-10-2026: the default profile renamed "Write test" in Fn + Square, with the per-report CRCs the test script printed. |
| `test_profiles.py` | `test_build_puts_every_setting_in_and_keeps_the_rest` |  |  | Build puts every setting in and keeps the rest. |
| `test_profiles.py` | `test_curve_points_follow_the_tables` |  |  | Curve points follow the tables. |
| `test_profiles.py` | `test_build_refuses_what_the_controller_cannot_hold` |  |  | Build refuses what the controller cannot hold. |
| `test_profiles.py` | `test_write_reads_back_and_clear_empties` |  |  | Write reads back and clear empties. |
| `test_profiles.py` | `test_the_default_profile_is_never_written_or_cleared` |  |  | The default profile is never written or cleared. |
| `test_profiles.py` | `test_a_write_the_controller_does_not_keep_is_an_error` |  |  | A write the controller does not keep is an error. |
| `test_specs.py` | `test_every_fact_has_an_official_source` |  |  | Every fact has an official source. |
| `test_specs.py` | `test_the_edges_facts_as_sony_gives_them` |  |  | The edges facts as sony gives them. |
| `test_specs.py` | `test_no_facts_for_the_plain_dualsense_without_a_source` |  |  | No facts for the plain dualsense without a source. |
| `test_specs.py` | `test_the_parts_out_of_the_drawing` |  |  | The parts out of the drawing. |
| `test_specs.py` | `test_the_sheet_numbers_its_sources` |  |  | The sheet numbers its sources. |
| `test_specs.py` | `test_the_sheet_of_a_model_without_facts_says_so` |  |  | The sheet of a model without facts says so. |
| `test_updater.py` | `test_sends_header_image_verify_and_finalize_in_57_byte_pieces` |  |  | Sends header image verify and finalize in 57 byte pieces. |
| `test_updater.py` | `test_waits_while_busy_and_asks_again` |  |  | Waits while busy and asks again. |
| `test_updater.py` | `test_a_start_answered_with_retry_goes_on_as_dualsense_updater_rs_does` |  |  | A start answered with retry goes on as dualsense updater rs does. |
| `test_updater.py` | `test_stops_at_an_error_and_never_finalizes` | 6 |  | Stops at an error and never finalizes. |
| `test_updater.py` | `test_stops_when_the_controller_stays_busy` |  |  | Stops when the controller stays busy. |
| `test_updater.py` | `test_a_status_for_another_step_is_an_error` |  |  | A status for another step is an error. |
| `test_updater.py` | `test_a_controller_that_leaves_is_an_error` |  |  | A controller that leaves is an error. |
| `test_updater.py` | `test_a_controller_that_restarts_at_finalize_is_fine` |  |  | A controller that restarts at finalize is fine. |
| `test_updater.py` | `test_refuses_an_image_shorter_than_its_header` |  |  | Refuses an image shorter than its header. |

## apps/loader

149 tests in 14 files, 9.8 s in a local run.

| File | Test | Cases | Time | What it checks |
|---|---|---|---|---|
| `test_crypto.py` | `test_decrypt_pfs_matches_reference_implementation` |  |  | Decrypt pfs matches reference implementation. |
| `test_crypto.py` | `test_aes_cbc_decrypt_copies_partial_tail` |  |  | Aes cbc decrypt copies partial tail. |
| `test_crypto.py` | `test_pfs_gen_crypto_key_layout` |  |  | Pfs gen crypto key layout. |
| `test_crypto.py` | `test_rsa_pkcs1v15_roundtrip` | 2 |  | Rsa pkcs1v15 roundtrip. |
| `test_crypto.py` | `test_rsa_invalid_padding_returns_none` |  |  | Rsa invalid padding returns none. |
| `test_engine.py` | `test_every_engine_says_what_the_window_needs` |  |  | Every engine says what the window needs. |
| `test_engine.py` | `test_the_games_of_the_folder_the_card_and_the_memory_stick` |  | 0.1 s | The games of the folder the card and the memory stick. |
| `test_engine.py` | `test_the_games_folder_is_made` |  |  | The games folder is made. |
| `test_engine.py` | `test_the_command_is_the_game_alone_and_full_screen` |  |  | The command is the game alone and full screen. |
| `test_engine.py` | `test_removal_never_takes_a_game_folder_or_another_game` |  |  | Removal never takes a game folder or another game. |
| `test_engine.py` | `test_the_saves_are_counted` |  |  | The saves are counted. |
| `test_main_window.py` | `test_a_game_starts_with_its_helper_and_is_recent_after` |  | 0.2 s | A game starts with its helper and is recent after. |
| `test_main_window.py` | `test_the_settings_are_written_before_the_game` |  | 0.1 s | The settings are written before the game. |
| `test_main_window.py` | `test_a_game_that_stops_at_once_says_so` |  | 0.1 s | A game that stops at once says so. |
| `test_main_window.py` | `test_the_emulator_is_installed_first` |  | 0.1 s | The emulator is installed first. |
| `test_main_window.py` | `test_an_install_that_fails_starts_nothing` |  | 0.1 s | An install that fails starts nothing. |
| `test_main_window.py` | `test_what_keeps_a_game_from_starting` |  | 0.1 s | What keeps a game from starting. |
| `test_main_window.py` | `test_a_tile_shows_the_picture_or_the_title` |  | 0.1 s | A tile shows the picture or the title. |
| `test_main_window.py` | `test_the_pages` |  | 0.2 s | The pages. |
| `test_main_window.py` | `test_an_empty_tab_says_where_the_games_go` |  | 0.1 s | An empty tab says where the games go. |
| `test_main_window.py` | `test_the_details_and_remove_on_the_second_press` |  | 0.1 s | The details and remove on the second press. |
| `test_main_window.py` | `test_play_from_the_details` |  | 0.1 s | Play from the details. |
| `test_main_window.py` | `test_the_emulators_page` |  | 0.1 s | The emulators page. |
| `test_main_window.py` | `test_nothing_is_removed_while_a_game_runs` |  | 0.1 s | Nothing is removed while a game runs. |
| `test_main_window.py` | `test_the_window_fits_the_handhelds_screen` |  | 0.2 s | The window fits the handhelds screen. |
| `test_main_window.py` | `test_the_window_opens_with_the_suites_header` |  | 0.1 s | The window opens with the suites header. |
| `test_main_window.py` | `test_view_exits_and_asks_while_busy` |  | 0.1 s | View exits and asks while busy. |
| `test_main_window.py` | `test_the_window_holds_no_sentences` |  | 0.1 s | Only names and numbers beside the symbols; the words are behind Info (owner, 27-12-2026). |
| `test_main_window.py` | `test_a_download_shows_how_far_it_is` |  | 0.1 s | A download shows how far it is. |
| `test_main_window.py` | `test_version_is_the_single_source` |  |  | Version is the single source. |
| `test_main_window.py` | `test_icons_are_beside_the_package` |  |  | Icons are beside the package. |
| `test_main_window.py` | `test_a_ps2_game_from_no_bios_to_its_title` |  | 0.1 s | The first look opens a system that has games; the BIOS is asked for before the download; PCSX2 brings the title. |
| `test_main_window.py` | `test_a_vita_game_is_installed_and_starts` |  | 0.2 s | A new game says so; A installs it and starts it; its install file goes on a second press and the game stays. |
| `test_main_window.py` | `test_a_ps3_game_that_cannot_start_says_why` |  | 0.1 s | A ps3 game that cannot start says why. |
| `test_main_window.py` | `test_a_ps4_package_is_unpacked_and_starts` |  | 0.2 s | A ps4 package is unpacked and starts. |
| `test_pkg.py` | `test_sanitize_file_name` |  |  | Sanitize file name. |
| `test_pkg.py` | `test_find_pfsc_offset_priorities` |  |  | Find pfsc offset priorities. |
| `test_pkg.py` | `test_decompress_pfsc_roundtrip` |  |  | Decompress pfsc roundtrip. |
| `test_pkg.py` | `test_pkg_header_parse_offsets` |  |  | Pkg header parse offsets. |
| `test_ppsspp_ini.py` | `test_a_new_file_holds_only_what_the_app_sets` |  |  | A new file holds only what the app sets. |
| `test_ppsspp_ini.py` | `test_only_its_own_line_changes` |  |  | Only its own line changes. |
| `test_ppsspp_ini.py` | `test_a_new_section_goes_at_the_end` |  |  | A new section goes at the end. |
| `test_ps2.py` | `test_system_cnf_and_the_serial` |  |  | System cnf and the serial. |
| `test_ps2.py` | `test_files_that_are_no_ps2_games` |  |  | Files that are no ps2 games. |
| `test_ps2.py` | `test_a_serial_is_cut_out_of_a_files_name` |  |  | A serial is cut out of a files name. |
| `test_ps2.py` | `test_the_titles_of_pcsx2s_catalog` |  |  | The titles of pcsx2s catalog. |
| `test_ps2.py` | `test_the_games_of_the_folder_and_the_card` |  |  | The games of the folder and the card. |
| `test_ps2.py` | `test_the_bios_is_asked_for_and_copied` |  |  | The bios is asked for and copied. |
| `test_ps2.py` | `test_the_bios_on_a_card` |  |  | The bios on a card. |
| `test_ps2.py` | `test_a_first_start_gets_pcsx2s_own_defaults` |  |  | A first start gets pcsx2s own defaults. |
| `test_ps2.py` | `test_the_resolution_is_3x_unless_the_user_chose_another` |  |  | The resolution is 3x unless the user chose another. |
| `test_ps2.py` | `test_what_the_user_set_stays` |  |  | What the user set stays. |
| `test_ps2.py` | `test_the_command_and_the_saves` |  |  | The command and the saves. |
| `test_ps3.py` | `test_the_games_and_the_packages_that_wait` |  | 0.1 s | The games and the packages that wait. |
| `test_ps3.py` | `test_real_packages` |  |  | The heads of three real packages: a game, its update and an add-on. |
| `test_ps3.py` | `test_the_games_own_pictures` |  |  | The games own pictures. |
| `test_ps3.py` | `test_the_firmware` |  | 0.1 s | The firmware. |
| `test_ps3.py` | `test_firmware_that_is_none` |  |  | Firmware that is none. |
| `test_ps3.py` | `test_the_installed_firmware` | 4 | 0.1 s | The installed firmware. |
| `test_ps3.py` | `test_a_disc_game_without_its_sfb` |  |  | A disc game without its sfb. |
| `test_ps3.py` | `test_a_package_is_installed_after_its_license` |  | 0.1 s | A package is installed after its license. |
| `test_ps3.py` | `test_an_update_needs_its_game_and_is_installed_once` |  | 0.1 s | An update needs its game and is installed once. |
| `test_ps3.py` | `test_a_package_that_rpcs3_does_not_take` |  |  | A package that rpcs3 does not take. |
| `test_ps3.py` | `test_a_package_in_parts_goes_as_one` |  |  | A package in parts goes as one. |
| `test_ps3.py` | `test_what_removing_leaves` |  |  | What removing leaves. |
| `test_ps3.py` | `test_the_saves_are_counted` |  |  | The saves are counted. |
| `test_ps3.py` | `test_the_settings` |  |  | The settings. |
| `test_ps3.py` | `test_what_the_user_set_stays` |  |  | What the user set stays. |
| `test_ps4.py` | `test_the_games_and_the_packages_that_wait` |  | 0.2 s | The games and the packages that wait. |
| `test_ps4.py` | `test_the_pictures` |  | 0.1 s | The pictures. |
| `test_ps4.py` | `test_a_game_is_unpacked_and_starts` |  | 0.1 s | A game is unpacked and starts. |
| `test_ps4.py` | `test_an_update_goes_beside_its_game` |  | 0.1 s | An update goes beside its game. |
| `test_ps4.py` | `test_an_update_waits_for_its_game` |  | 0.2 s | An update waits for its game. |
| `test_ps4.py` | `test_a_game_that_comes_after_its_update` |  | 0.1 s | An update that was unpacked alone does not hide its game's package, and that package is no leftover. |
| `test_ps4.py` | `test_a_game_with_its_update_in_one_package` |  | 0.1 s | A game with its update in one package. |
| `test_ps4.py` | `test_a_damaged_package_leaves_nothing` |  | 0.1 s | A damaged package leaves nothing. |
| `test_ps4.py` | `test_a_failed_update_keeps_the_old_one` |  | 0.1 s | A failed update keeps the old one. |
| `test_ps4.py` | `test_a_folder_in_the_way_and_a_full_disk` |  |  | A folder in the way and a full disk. |
| `test_ps4.py` | `test_which_version_is_newer` | 5 |  | Which version is newer. |
| `test_ps4.py` | `test_the_system_modules` |  |  | The system modules. |
| `test_ps4.py` | `test_the_saves_are_counted` |  |  | The saves are counted. |
| `test_ps4.py` | `test_the_quit_hotkeys` |  |  | The quit hotkeys. |
| `test_ps4.py` | `test_older_saves_are_the_users_to_move` |  |  | shadPS4 asks what to do with the saves of an older version only when there are some. |
| `test_ps4.py` | `test_its_quit_question_is_answered` |  |  | Its quit question is answered. |
| `test_ps4.py` | `test_the_runtime` |  |  | The runtime. |
| `test_psp_games.py` | `test_param_sfo_is_read` |  |  | Param sfo is read. |
| `test_psp_games.py` | `test_ppsspps_memory_stick_is_in_its_folder` |  |  | Ppsspps memory stick is in its folder. |
| `test_psp_games.py` | `test_an_iso_is_read` |  |  | An iso is read. |
| `test_psp_games.py` | `test_a_cso_holds_the_same_iso` |  |  | A cso holds the same iso. |
| `test_psp_games.py` | `test_a_cso_with_an_alignment` |  |  | A cso with an alignment. |
| `test_psp_games.py` | `test_files_that_are_no_psp_games` |  |  | Files that are no psp games. |
| `test_psp_games.py` | `test_a_chd_is_listed_under_its_name` |  |  | A chd is listed under its name. |
| `test_psp_games.py` | `test_a_memory_stick_game_and_an_update` |  |  | A memory stick game and an update. |
| `test_psp_games.py` | `test_a_title_with_line_breaks` |  |  | A title with line breaks. |
| `test_psp_games.py` | `test_the_memory_stick_games` |  |  | The memory stick games. |
| `test_psp_games.py` | `test_scan_finds_games_sorted_once_and_not_too_deep` |  | 0.1 s | Scan finds games sorted once and not too deep. |
| `test_psp_games.py` | `test_the_games_own_pictures` |  |  | The games own pictures. |
| `test_psp_games.py` | `test_a_pbp_part_by_name` |  |  | A pbp part by name. |
| `test_release.py` | `test_the_pins` |  |  | The pins. |
| `test_release.py` | `test_install_and_its_record` |  |  | Install and its record. |
| `test_release.py` | `test_an_installed_txt_would_move_the_memory_stick_and_goes` |  |  | An installed txt would move the memory stick and goes. |
| `test_release.py` | `test_a_download_that_is_not_the_pinned_release_is_refused` |  |  | A download that is not the pinned release is refused. |
| `test_release.py` | `test_a_failed_download_says_why` |  |  | A failed download says why. |
| `test_release.py` | `test_an_archive_that_is_no_zip_or_leaves_its_folder_is_refused` |  |  | An archive that is no zip or leaves its folder is refused. |
| `test_release.py` | `test_remove_keeps_what_the_player_made` |  |  | Remove keeps what the player made. |
| `test_release.py` | `test_a_newer_release_is_unpacked_over_the_older` |  | 0.1 s | A newer release is unpacked over the older. |
| `test_release.py` | `test_pcsx2_from_its_7z_in_portable_mode_and_removed` |  | 0.2 s | Pcsx2 from its 7z in portable mode and removed. |
| `test_release.py` | `test_an_emulator_that_replaced_itself` |  |  | An emulator that replaced itself. |
| `test_release.py` | `test_running_looks_for_this_folders_emulator` |  |  | Running looks for this folders emulator. |
| `test_release.py` | `test_the_real_release` | 6 |  | The real release. (Skipped here.) |
| `test_shelf.py` | `test_the_list_and_the_play_time_come_back` |  |  | The list and the play time come back. |
| `test_shelf.py` | `test_a_broken_file_is_no_games` |  |  | A broken file is no games. |
| `test_shelf.py` | `test_when_and_how_long` |  |  | When and how long. |
| `test_vita.py` | `test_the_games_in_the_storage_and_those_that_wait` |  | 0.1 s | The games in the storage and those that wait. |
| `test_vita.py` | `test_a_package_that_does_not_name_its_game` |  |  | A package that does not name its game. |
| `test_vita.py` | `test_the_games_own_pictures` |  |  | The games own pictures. |
| `test_vita.py` | `test_what_a_game_needs` |  |  | What a game needs. |
| `test_vita.py` | `test_the_firmware_goes_first_and_once` |  | 0.1 s | The firmware goes first and once. |
| `test_vita.py` | `test_firmware_that_is_none` |  |  | Firmware that is none. |
| `test_vita.py` | `test_a_game_is_installed_and_no_longer_waits` |  |  | A game is installed and no longer waits. |
| `test_vita.py` | `test_an_update_is_installed_once_and_starts_nothing` |  | 0.1 s | An update is installed once and starts nothing. |
| `test_vita.py` | `test_a_package_takes_the_copied_key` |  |  | A package takes the copied key. |
| `test_vita.py` | `test_what_vita3k_does_not_take` |  |  | What vita3k does not take. |
| `test_vita.py` | `test_vita3k_is_closed_once_its_window_shows` | 3 | 0.6 s | Vita3k is closed once its window shows. |
| `test_vita.py` | `test_the_settings` |  |  | The settings. |
| `test_vita.py` | `test_what_the_user_set_stays` |  |  | What the user set stays. |
| `test_vita.py` | `test_the_saves_are_counted` |  |  | The saves are counted. |
| `test_vita.py` | `test_the_library_window_is_minimized_once_the_game_shows` |  | 1.8 s | The library window is minimized once the game shows. |
| `test_watch.py` | `test_it_follows_a_process_to_its_exit_code` |  | 0.4 s | It follows a process to its exit code. |
| `test_watch.py` | `test_the_buttons_end_a_game_that_does_not_close` |  | 0.4 s | The buttons end a game that does not close. |
| `test_watch.py` | `test_a_game_that_is_gone_already` |  | 0.1 s | A game that is gone already. |
| `test_watch.py` | `test_what_it_does_not_know` |  |  | What it does not know. |
| `test_watch.py` | `test_the_program_has_the_helper` |  |  | The program has the helper. |
| `test_xbox360.py` | `test_a_disc_image_at_each_place` | 5 | 0.2 s | A disc image at each place. |
| `test_xbox360.py` | `test_what_is_no_game` |  |  | What is no game. |
| `test_xbox360.py` | `test_the_title_id_of_an_xex` |  |  | The title id of an xex. |
| `test_xbox360.py` | `test_the_games_of_the_folder_and_the_card` |  |  | The games of the folder and the card. |
| `test_xbox360.py` | `test_a_value_is_set_in_place` |  |  | A value is set in place. |
| `test_xbox360.py` | `test_a_settings_file_that_cannot_be_read_is_not_replaced` |  |  | A settings file that cannot be read is not replaced. |
| `test_xbox360.py` | `test_bytes_that_are_no_utf8_stay` |  |  | Bytes that are no utf8 stay. |
| `test_xbox360.py` | `test_the_account_as_xenia_reads_it` |  |  | The account as xenia reads it. |
| `test_xbox360.py` | `test_the_header_as_xenia_writes_it` |  |  | The header as xenia writes it. |
| `test_xbox360.py` | `test_a_first_start_gets_a_profile` |  |  | A first start gets a profile. |
| `test_xbox360.py` | `test_the_users_own_profile_stays` |  | 0.1 s | The users own profile stays. |
| `test_xbox360.py` | `test_the_runtime_is_asked_for` |  |  | The runtime is asked for. |
| `test_xbox360.py` | `test_the_command` |  |  | The command. |
| `test_xbox360.py` | `test_xenia_closes_when_its_game_has_quit` |  |  | Xenia closes when its game has quit. |
| `test_xbox360.py` | `test_removal_leaves_the_updates_and_add_ons` |  |  | Removal leaves the updates and add ons. |
| `test_xbox360.py` | `test_the_saves_are_counted` |  | 0.1 s | The saves are counted. |

## apps/logwatch

77 tests in 7 files.

| File | Test | Cases | Time | What it checks |
|---|---|---|---|---|
| `test_background.py` | `test_it_does_what_it_is_told` |  |  | It does what it is told. |
| `test_background.py` | `test_a_full_disk_is_tried_again_later` |  |  | A full disk is tried again later. |
| `test_background.py` | `test_when_windows_ends_it_makes_no_step_more` |  |  | When windows ends it makes no step more. |
| `test_background.py` | `test_the_watchdog_counts_looks_without_a_step` |  |  | The watchdog counts looks without a step. |
| `test_background.py` | `test_from_the_checkout_it_gets_no_shortcut` |  |  | From the checkout it gets no shortcut. |
| `test_background.py` | `test_the_message_is_for_what_is_new` |  |  | The message is for what is new. |
| `test_background.py` | `test_a_game_is_never_disturbed` |  |  | A game is never disturbed. |
| `test_background.py` | `test_the_message_is_drawn` |  |  | The message is drawn. |
| `test_background.py` | `test_the_real_one_starts_records_and_stops` |  |  | Under a name of its own, so a recorder that runs on this machine is left alone. |
| `test_main_window.py` | `test_it_fits_the_screen_on_every_card` |  |  | It fits the screen on every card. |
| `test_main_window.py` | `test_the_findings_once_with_their_times` |  |  | The findings once with their times. |
| `test_main_window.py` | `test_a_search_groups_filters_and_counts` |  |  | A search groups filters and counts. |
| `test_main_window.py` | `test_nothing_that_was_searched_is_in_the_log` |  |  | Nothing that was searched is in the log. |
| `test_main_window.py` | `test_a_line_is_left_out_and_recorded_again` |  |  | A line is left out and recorded again. |
| `test_main_window.py` | `test_the_recorder_goes_on_and_off` |  |  | The recorder goes on and off. |
| `test_main_window.py` | `test_the_settings_are_what_the_recorder_reads` |  |  | The settings are what the recorder reads. |
| `test_main_window.py` | `test_purge_asks_and_works_without_a_recorder` |  |  | Purge asks and works without a recorder. |
| `test_main_window.py` | `test_the_name_the_version_and_the_icons` |  |  | The name the version and the icons. |
| `test_programs.py` | `test_3dmark_gets_its_day_and_its_reason` |  |  | 3dmark gets its day and its reason. |
| `test_programs.py` | `test_the_last_lines_of_a_game_that_failed` |  |  | The last lines of a game that failed. |
| `test_programs.py` | `test_what_did_not_fail_is_not_read` |  |  | What did not fail is not read. |
| `test_programs.py` | `test_an_installer_that_failed` |  |  | An installer that failed. |
| `test_programs.py` | `test_the_folders_are_there_without_the_stores` |  |  | The folders are there without the stores. |
| `test_recorder.py` | `test_each_source_has_its_turn` |  |  | Each source has its turn. |
| `test_recorder.py` | `test_the_first_lines_say_what_changed_and_what_was_cut_off` |  |  | The first lines say what changed and what was cut off. |
| `test_recorder.py` | `test_without_full_only_what_went_wrong_is_kept` |  |  | Without full only what went wrong is kept. |
| `test_recorder.py` | `test_a_changed_setting_works_at_once` |  |  | A changed setting works at once. |
| `test_recorder.py` | `test_a_source_that_fails_says_so_once_and_the_others_go_on` |  |  | A source that fails says so once and the others go on. |
| `test_recorder.py` | `test_a_benchmark_series_gets_the_lightest_state` |  |  | A benchmark series gets the lightest state. |
| `test_recorder.py` | `test_a_message_only_for_news` |  |  | A message only for news. |
| `test_recorder.py` | `test_an_ignored_line_is_not_recorded_and_counted` |  |  | An ignored line is not recorded and counted. |
| `test_recorder.py` | `test_what_the_disk_does_not_take_waits` |  |  | What the disk does not take waits. |
| `test_recorder.py` | `test_an_index_that_fails_is_made_later` |  |  | An index that fails is made later. |
| `test_recorder.py` | `test_a_list_that_is_not_ours_ignores_nothing` |  |  | A list that is not ours ignores nothing. |
| `test_recorder.py` | `test_purge_and_what_is_too_old` |  |  | Purge and what is too old. |
| `test_recorder.py` | `test_a_broken_state_is_no_reason_to_stop` |  |  | A broken state is no reason to stop. |
| `test_recorder.py` | `test_the_options_take_only_what_they_know` |  |  | The options take only what they know. |
| `test_recorder.py` | `test_the_recorder_needs_no_qt` |  |  | The recorder runs all the time: Qt would cost memory for nothing. |
| `test_recorder.py` | `test_what_fails_is_told_to_the_programs_logs` |  |  | What fails is told to the programs logs. |
| `test_recorder.py` | `test_a_line_from_before_version_0_3_0_is_still_read` |  |  | A line from before version 0 3 0 is still read. |
| `test_sources.py` | `test_an_apps_lines_get_the_tags_and_its_own_name` |  |  | An apps lines get the tags and its own name. |
| `test_sources.py` | `test_the_form_with_the_tags_and_the_older_one_in_one_file` |  |  | The form with the tags and the older one in one file. |
| `test_sources.py` | `test_a_log_that_turned_over_loses_nothing` |  |  | A log that turned over loses nothing. |
| `test_sources.py` | `test_the_log_of_the_portal_counts_and_a_crash_file_does_not` |  |  | The log of the portal counts and a crash file does not. |
| `test_sources.py` | `test_what_an_emulator_says_went_wrong` |  |  | What an emulator says went wrong. |
| `test_sources.py` | `test_an_emulator_that_repeats_itself_does_not_flood` |  |  | An emulator that repeats itself does not flood. |
| `test_sources.py` | `test_a_crash_of_a_program_names_the_file` |  |  | A crash of a program names the file. |
| `test_sources.py` | `test_the_events_with_a_finding` |  |  | The events with a finding. |
| `test_sources.py` | `test_a_network_that_was_gone_counts_only_while_awake` |  |  | A network that was gone counts only while awake. |
| `test_sources.py` | `test_what_is_no_event_is_left_out` |  |  | What is no event is left out. |
| `test_sources.py` | `test_the_question_for_windows_is_whole` |  |  | The question for windows is whole. |
| `test_sources.py` | `test_the_same_event_does_not_come_twice_after_a_restart` |  |  | The same event does not come twice after a restart. |
| `test_sources.py` | `test_a_crash_report_counts_once_and_has_its_own_time` |  |  | A crash report counts once and has its own time. |
| `test_sources.py` | `test_a_connection_is_a_line_when_it_opens_and_when_it_is_gone` |  |  | A connection is a line when it opens and when it is gone. |
| `test_sources.py` | `test_a_line_of_the_counters_has_every_column` |  |  | A line of the counters has every column. |
| `test_sources.py` | `test_windows_answers` |  |  | Windows answers. |
| `test_sources.py` | `test_an_error_of_powershell_without_its_command` |  |  | The labels are in Windows' language, so none of them is read. |
| `test_sources.py` | `test_of_powershell_only_the_errors_are_asked` |  |  | Of powershell only the errors are asked. |
| `test_store.py` | `test_a_line_comes_back_as_it_went` |  |  | A line comes back as it went. |
| `test_store.py` | `test_a_search_finds_a_part_of_a_word_the_newest_first` |  |  | A search finds a part of a word the newest first. |
| `test_store.py` | `test_short_words_signs_and_quotes_are_looked_for_too` |  |  | Short words signs and quotes are looked for too. |
| `test_store.py` | `test_the_filters` |  |  | The filters. |
| `test_store.py` | `test_the_totals_the_findings_and_the_last_lines` |  |  | The totals the findings and the last lines. |
| `test_store.py` | `test_the_same_line_counts_over_the_days` |  |  | The same line counts over the days. |
| `test_store.py` | `test_a_line_that_was_cut_off_does_not_spoil_the_next` |  |  | A line that was cut off does not spoil the next. |
| `test_store.py` | `test_a_write_that_fails_leaves_nothing` |  |  | A write that fails leaves nothing. |
| `test_store.py` | `test_the_index_catches_up_and_a_broken_one_is_made_again` |  |  | The index catches up and a broken one is made again. |
| `test_store.py` | `test_a_reader_changes_nothing` |  |  | A reader changes nothing. |
| `test_store.py` | `test_old_days_go_and_today_stays` |  |  | Old days go and today stays. |
| `test_windows.py` | `test_which_window_is_in_front_is_told_once` |  |  | Which window is in front is told once. |
| `test_windows.py` | `test_only_a_message_has_its_words` |  |  | Only a message has its words. |
| `test_windows.py` | `test_a_program_that_hangs` |  |  | A program that hangs. |
| `test_windows.py` | `test_how_a_program_ended` |  |  | How a program ended. |
| `test_windows.py` | `test_the_devices_of_one_look_are_one_line_and_no_finding` |  |  | The devices of one look are one line and no finding. |
| `test_windows.py` | `test_the_screen_and_the_sound` |  |  | The screen and the sound. |
| `test_windows.py` | `test_two_windows_that_fight_do_not_fill_the_log` |  |  | Two windows that fight do not fill the log. |
| `test_windows.py` | `test_the_real_windows_can_be_asked_twice` |  |  | The source is opened again after each change of the settings. |

## apps/rplay

206 tests in 19 files, 17.5 s in a local run.

| File | Test | Cases | Time | What it checks |
|---|---|---|---|---|
| `test_consoles.py` | `test_store_round_trip_and_mode` |  |  | Store round trip and mode. |
| `test_consoles.py` | `test_a_file_with_console_links_stream_settings_loads` |  |  | Console Link keeps its stream settings in the same entry; this app reads past them. |
| `test_consoles.py` | `test_put_replaces_the_same_console` |  |  | Put replaces the same console. |
| `test_consoles.py` | `test_remove` |  |  | Remove. |
| `test_consoles.py` | `test_a_broken_file_or_entry_is_skipped` |  |  | A broken file or entry is skipped. |
| `test_consoles.py` | `test_key_falls_back_to_the_mac` |  |  | Key falls back to the mac. |
| `test_consoles.py` | `test_account_id_forms` | 3 |  | Account id forms. |
| `test_consoles.py` | `test_bad_account_ids` | 6 |  | Bad account ids. |
| `test_consoles.py` | `test_account_id_round_trip` |  |  | Account id round trip. |
| `test_consoles.py` | `test_pins` |  |  | Pins. |
| `test_discovery.py` | `test_srch_packets_are_the_references` |  |  | Srch packets are the references. |
| `test_discovery.py` | `test_wakeup_packet_carries_the_key_as_a_number` |  |  | Wakeup packet carries the key as a number. |
| `test_discovery.py` | `test_wakeup_needs_a_usable_key` | 3 |  | Wakeup needs a usable key. |
| `test_discovery.py` | `test_parse_standby_ps5` |  |  | Parse standby ps5. |
| `test_discovery.py` | `test_parse_ready_ps4` |  |  | Parse ready ps4. |
| `test_discovery.py` | `test_target_from_system_version` | 6 |  | Target from system version. |
| `test_discovery.py` | `test_search_finds_a_ps5_through_its_own_port` |  | 0.5 s | Search finds a ps5 through its own port. |
| `test_discovery.py` | `test_search_finds_a_ps4_in_rest_mode` |  | 0.5 s | Search finds a ps4 in rest mode. |
| `test_discovery.py` | `test_search_finds_a_ps5_when_nothing_listens_at_the_ps4_port` |  | 0.5 s | The PS4 search at one address comes back as "port unreachable", which Windows hands to the next recvfrom as WSAECONNRESET: the search goes on and still hears the PS5. |
| `test_discovery.py` | `test_search_with_nobody_there_returns_nothing` |  | 0.3 s | Search with nobody there returns nothing. |
| `test_discovery.py` | `test_wake_sends_the_packet_to_the_console` |  |  | Wake sends the packet to the console. |
| `test_discovery.py` | `test_software_version_of_a_ps4` |  |  | Software version of a ps4. |
| `test_gamepad.py` | `test_idle` |  |  | Idle. |
| `test_gamepad.py` | `test_buttons_as_the_reference_maps_them` | 19 | 0.1 s | Buttons as the reference maps them. |
| `test_gamepad.py` | `test_axes` |  |  | Axes. |
| `test_gamepad.py` | `test_several_controllers_combine` |  |  | Several controllers combine. |
| `test_gamepad.py` | `test_touchpad_scaled_to_the_console` | 2 |  | Touchpad scaled to the console. |
| `test_gamepad.py` | `test_touch_ids_as_the_reference_gives_them` |  |  | Touch ids as the reference gives them. |
| `test_gamepad.py` | `test_reader_sends_each_change_once` |  | 0.3 s | Reader sends each change once. |
| `test_gamepad.py` | `test_a_controller_that_comes_later_and_one_that_goes_while_held` |  |  | A controller that comes later and one that goes while held. |
| `test_gamepad.py` | `test_without_sdl_the_log_says_so` |  |  | Without sdl the log says so. |
| `test_gamepad.py` | `test_motion_as_the_reference_feeds_it` |  |  | Motion as the reference feeds it. |
| `test_gamepad.py` | `test_motion_of_the_first_controller_that_moves` |  |  | Motion of the first controller that moves. |
| `test_gamepad.py` | `test_reader_passes_the_motion_on` |  |  | Reader passes the motion on. |
| `test_gamepad.py` | `test_without_the_core_no_motion` |  | 0.1 s | Without the core no motion. |
| `test_gamepad.py` | `test_motion_reset_makes_the_current_position_the_rest` |  |  | Motion reset makes the current position the rest. |
| `test_gamepad.py` | `test_reader_drives_the_controllers` |  |  | Reader drives the controllers. |
| `test_gamepad.py` | `test_reader_resets_the_motion` |  |  | Reader resets the motion. |
| `test_gamepad.py` | `test_steams_virtual_controller_only_when_alone` |  |  | Steams virtual controller only when alone. |
| `test_gamepad.py` | `test_steams_ignore_list_is_undone` |  |  | Steams ignore list is undone. |
| `test_gamepad.py` | `test_a_missing_library_is_a_gamepad_error` |  |  | A missing library is a gamepad error. |
| `test_gamepad.py` | `test_sdl_is_beside_the_program_or_where_the_binaries_are_fetched` |  |  | Sdl is beside the program or where the binaries are fetched. |
| `test_gamepad.py` | `test_real_sdl_opens_and_closes` |  |  | Real sdl opens and closes. (Skipped here.) |
| `test_gamepad.py` | `test_player_experiment_keeps_the_second_controller_apart` |  |  | Player experiment keeps the second controller apart. |
| `test_history.py` | `test_store_adds_up_per_console_and_game` |  |  | Store adds up per console and game. |
| `test_history.py` | `test_store_skips_a_broken_entry` |  |  | Store skips a broken entry. |
| `test_history.py` | `test_duration` |  |  | Duration. |
| `test_history.py` | `test_tracker_credits_the_time_between_answers` |  |  | Tracker credits the time between answers. |
| `test_history.py` | `test_tracker_runs_beside_the_stream` |  |  | Tracker runs beside the stream. |
| `test_history.py` | `test_watch_stream_keeps_the_history` |  |  | Watch stream keeps the history. |
| `test_main_window.py` | `test_the_window_opens_with_the_suites_header` |  | 0.2 s | The window opens with the suites header. |
| `test_main_window.py` | `test_the_window_fits_the_handhelds_screen` |  | 0.1 s | The window fits the handhelds screen. |
| `test_main_window.py` | `test_nothing_runs_before_it_is_asked_for` |  | 0.1 s | Nothing runs before it is asked for. |
| `test_main_window.py` | `test_x_searches_and_a_chooses_a_console_for_registering` |  | 0.1 s | X searches and a chooses a console for registering. |
| `test_main_window.py` | `test_a_on_a_registered_console_goes_to_it_on_my_consoles` |  | 0.1 s | A on a registered console goes to it on my consoles. |
| `test_main_window.py` | `test_a_search_at_one_address_keeps_the_others` |  | 0.2 s | A search at one address keeps the others. |
| `test_main_window.py` | `test_the_address_page_keeps_the_address` |  | 0.1 s | The address page keeps the address. |
| `test_main_window.py` | `test_registering_with_the_sign_in_and_the_pin` |  | 0.2 s | Registering with the sign in and the pin. |
| `test_main_window.py` | `test_register_says_what_is_missing` |  | 0.1 s | Register says what is missing. |
| `test_main_window.py` | `test_a_plays_until_the_quit_chord` |  | 0.1 s | A plays until the quit chord. |
| `test_main_window.py` | `test_a_console_that_does_not_wake_is_said_and_the_window_closes` |  | 0.2 s | A console that does not wake is said and the window closes. |
| `test_main_window.py` | `test_the_console_page_wakes_tests_and_rests` |  | 0.3 s | The console page wakes tests and rests. |
| `test_main_window.py` | `test_the_stream_settings_step_and_are_kept` |  | 0.2 s | The stream settings step and are kept. |
| `test_main_window.py` | `test_a_second_press_runs_out` |  | 0.1 s | A second press runs out. |
| `test_main_window.py` | `test_remove_on_a_second_press` |  | 0.1 s | Remove on a second press. |
| `test_main_window.py` | `test_the_login_passcode_page` |  | 0.1 s | The login passcode page. |
| `test_main_window.py` | `test_the_steam_entry_is_added_and_taken_out` |  | 0.2 s | The steam entry is added and taken out. |
| `test_main_window.py` | `test_without_steam_the_row_says_so` |  | 0.1 s | Without steam the row says so. |
| `test_main_window.py` | `test_history_lists_the_games_and_clears_on_a_second_press` |  | 0.1 s | History lists the games and clears on a second press. |
| `test_main_window.py` | `test_a_search_moves_a_registered_console_to_its_new_address` |  | 0.2 s | A search moves a registered console to its new address. |
| `test_main_window.py` | `test_personal_details_shown_from_settings_and_never_in_the_log` |  | 0.1 s | Personal details shown from settings and never in the log. |
| `test_main_window.py` | `test_b_goes_back_and_view_exits` |  | 0.1 s | The suite's buttons: B goes back (with nowhere to go, nothing happens) and View exits the app. |
| `test_main_window.py` | `test_jobs_against_the_fake_console` |  | 1.2 s | jobs.py end to end: registration, a test session and rest mode against the fake console on localhost. |
| `test_main_window.py` | `test_version_is_the_single_source` |  |  | Version is the single source. |
| `test_main_window.py` | `test_icons_are_beside_the_package` |  |  | Icons are beside the package. |
| `test_native.py` | `test_gkcrypt` |  |  | Gkcrypt. (Not run here: it needs the built native module, which CI's native job tests.) |
| `test_native.py` | `test_ecdh` |  |  | Ecdh. (Not run here: it needs the built native module, which CI's native job tests.) |
| `test_native.py` | `test_ecdh_both_sides_agree_and_bad_keys` |  |  | Ecdh both sides agree and bad keys. (Not run here: it needs the built native module, which CI's native job tests.) |
| `test_native.py` | `test_packet_mac_and_verify` |  |  | Packet mac and verify. (Not run here: it needs the built native module, which CI's native job tests.) |
| `test_native.py` | `test_av_parse` |  |  | Av parse. (Not run here: it needs the built native module, which CI's native job tests.) |
| `test_native.py` | `test_av_parse_refuses_short_and_unknown` |  |  | Av parse refuses short and unknown. (Not run here: it needs the built native module, which CI's native job tests.) |
| `test_native.py` | `test_congestion_and_key_state` |  |  | Congestion and key state. (Not run here: it needs the built native module, which CI's native job tests.) |
| `test_native.py` | `test_handshake_messages` |  |  | Handshake messages. (Not run here: it needs the built native module, which CI's native job tests.) |
| `test_native.py` | `test_data_and_ack` |  |  | Data and ack. (Not run here: it needs the built native module, which CI's native job tests.) |
| `test_native.py` | `test_v7_header` |  |  | V7 header. (Not run here: it needs the built native module, which CI's native job tests.) |
| `test_native.py` | `test_fec` |  |  | Fec. (Not run here: it needs the built native module, which CI's native job tests.) |
| `test_native.py` | `test_audio_decoder` |  |  | Audio decoder. (Not run here: it needs the built native module, which CI's native job tests.) |
| `test_native.py` | `test_decoder` |  |  | Decoder. (Not run here: it needs the built native module, which CI's native job tests.) |
| `test_native.py` | `test_orientation_tracker_matches_reference` |  |  | The tracker as the module gives it, against the reference's orientation.c (orientation_vectors.json). (Not run here: it needs the built native module, which CI's native job tests.) |
| `test_native.py` | `test_decoder_on_the_gpu_or_says_why` |  |  | Asked for the GPU, the decoder opens D3D11VA (else DXVA2) or runs in software and says why. (Not run here: it needs the built native module, which CI's native job tests.) |
| `test_play.py` | `test_view_lb_and_rb_held_quit_once` |  |  | View lb and rb held quit once. |
| `test_play.py` | `test_a_shorter_hold_or_two_buttons_or_two_controllers_do_not_quit` |  |  | A shorter hold or two buttons or two controllers do not quit. |
| `test_play.py` | `test_the_window_says_what_happens_until_the_first_picture` |  |  | The window says what happens until the first picture. |
| `test_play.py` | `test_the_quit_chord_and_escape_close_it` |  |  | The quit chord and escape close it. |
| `test_play.py` | `test_a_touch_held_closes_it_a_short_one_does_not` |  | 0.5 s | A touch held closes it a short one does not. |
| `test_play.py` | `test_the_entry_runs_the_programs_direct_start` |  |  | The entry runs the programs direct start. |
| `test_play.py` | `test_the_job_writes_the_entry_with_its_art_and_takes_it_out` |  | 0.7 s | The job writes the entry with its art and takes it out. |
| `test_play.py` | `test_steam_that_does_not_close_changes_nothing` |  | 0.3 s | Steam that does not close changes nothing. |
| `test_play.py` | `test_find_console_by_key_name_or_address` |  |  | Find console by key name or address. |
| `test_play.py` | `test_the_direct_start_streams_until_the_window_closes` |  | 0.1 s | The direct start streams until the window closes. |
| `test_play.py` | `test_the_direct_start_of_a_console_not_registered_says_so` |  |  | The direct start of a console not registered says so. |
| `test_privacy.py` | `test_account_id_keeps_its_last_4` | 4 |  | Account id keeps its last 4. |
| `test_privacy.py` | `test_address_keeps_its_last_part` | 4 |  | Address keeps its last part. |
| `test_privacy.py` | `test_masker_hides_what_it_knows` |  |  | Masker hides what it knows. |
| `test_privacy.py` | `test_masker_hides_by_shape` |  |  | Masker hides by shape. |
| `test_privacy.py` | `test_name_mask_hides_the_length` |  |  | Name mask hides the length. |
| `test_psn.py` | `test_login_url_is_the_references` |  |  | Login url is the references. |
| `test_psn.py` | `test_code_from_the_pasted_address` |  |  | Code from the pasted address. |
| `test_psn.py` | `test_account_id_from_psn` |  | 0.5 s | Account id from psn. |
| `test_psn.py` | `test_used_or_old_code` |  | 0.5 s | Used or old code. |
| `test_psn.py` | `test_answer_without_account_id` |  | 0.5 s | Answer without account id. |
| `test_psn.py` | `test_psn_unreachable` |  | 2.0 s | Psn unreachable. |
| `test_psn.py` | `test_job` |  | 0.5 s | Job. |
| `test_regist.py` | `test_register_with_the_console` | 3 |  | Register with the console. |
| `test_regist.py` | `test_wrong_pin_is_reported` |  |  | Wrong pin is reported. |
| `test_regist.py` | `test_wrong_account_is_reported` |  |  | Wrong account is reported. |
| `test_regist.py` | `test_no_console_at_the_address` |  |  | No console at the address. |
| `test_regist.py` | `test_payload_layout` |  |  | Payload layout. |
| `test_regist.py` | `test_request_header_is_the_references` |  |  | Request header is the references. |
| `test_regist.py` | `test_answer_without_keys_is_refused` |  |  | Answer without keys is refused. |
| `test_regist.py` | `test_account_id_must_have_8_bytes` |  |  | Account id must have 8 bytes. |
| `test_rpcrypt.py` | `test_session_crypto_matches_reference` | 15 | 0.1 s | Session crypto matches reference. |
| `test_rpcrypt.py` | `test_regist_crypto_matches_reference` | 15 |  | Regist crypto matches reference. |
| `test_rpcrypt.py` | `test_the_vectors_cover_every_known_target` |  |  | The vectors cover every known target. |
| `test_rpcrypt.py` | `test_decrypt_undoes_encrypt_for_any_length` | 6 |  | Decrypt undoes encrypt for any length. |
| `test_rpcrypt.py` | `test_each_counter_gives_its_own_keystream` |  |  | Each counter gives its own keystream. |
| `test_rpcrypt.py` | `test_hmac_key_per_target` |  |  | Hmac key per target. |
| `test_rpcrypt.py` | `test_table_sizes` |  |  | Table sizes. |
| `test_rpcrypt.py` | `test_regist_key_offset_is_checked` |  |  | Regist key offset is checked. |
| `test_rpcrypt.py` | `test_bright_ambassador_uses_the_whole_nonce_range` |  |  | Bright ambassador uses the whole nonce range. |
| `test_senkusha.py` | `test_messages_match_reference` | 7 |  | Messages match reference. |
| `test_senkusha.py` | `test_console_answers_decode` |  |  | Console answers decode. |
| `test_senkusha.py` | `test_rtt_for_the_launch_spec` |  |  | Rtt for the launch spec. |
| `test_senkusha.py` | `test_full_run` |  |  | Full run. (Skipped here.) |
| `test_senkusha.py` | `test_mtu_search_finds_the_limits` |  |  | Mtu search finds the limits. (Skipped here.) |
| `test_senkusha.py` | `test_no_pongs` |  |  | No pongs. (Skipped here.) |
| `test_senkusha.py` | `test_no_client_mtu_answer` |  |  | No client mtu answer. (Skipped here.) |
| `test_senkusha.py` | `test_nothing_on_the_port` |  |  | Nothing on the port. (Skipped here.) |
| `test_session.py` | `test_session_starts_and_answers_heartbeats` | 2 | 0.5 s | Session starts and answers heartbeats. |
| `test_session.py` | `test_version_mismatch_is_retried_with_the_consoles_version` |  | 0.1 s | Version mismatch is retried with the consoles version. |
| `test_session.py` | `test_login_passcode_is_sent_when_asked` |  | 0.1 s | Login passcode is sent when asked. |
| `test_session.py` | `test_login_passcode_missing` |  |  | Login passcode missing. |
| `test_session.py` | `test_wrong_login_passcode` |  | 0.1 s | Wrong login passcode. |
| `test_session.py` | `test_unusual_session_id_gets_a_made_up_one` |  |  | Unusual session id gets a made up one. |
| `test_session.py` | `test_invalid_session_id_from_a_ps4` |  | 0.1 s | Recorded from the owner's PS4 Pro: the length byte, then the text InvalidSessionId. |
| `test_session.py` | `test_goto_bed_reaches_the_console` |  | 0.3 s | Goto bed reaches the console. |
| `test_session.py` | `test_no_console` |  | 2.0 s | No console. |
| `test_session.py` | `test_frame_layout` |  |  | Frame layout. |
| `test_sound.py` | `test_reads_in_order_and_whole_samples` |  |  | Reads in order and whole samples. |
| `test_sound.py` | `test_empty_gives_silence_of_at_most_10_ms` |  |  | Empty gives silence of at most 10 ms. |
| `test_sound.py` | `test_piling_up_drops_the_oldest` |  |  | Piling up drops the oldest. |
| `test_sound.py` | `test_device_reads_the_buffer` |  |  | Device reads the buffer. |
| `test_sound.py` | `test_player_without_an_audio_output` |  |  | Player without an audio output. |
| `test_sound.py` | `test_audio_delay_holds_the_sound_back` |  |  | Audio delay holds the sound back. |
| `test_sound.py` | `test_player_takes_the_settings` |  |  | Player takes the settings. |
| `test_stream.py` | `test_messages_match_reference` | 8 |  | Messages match reference. |
| `test_stream.py` | `test_console_messages_decode` |  |  | Console messages decode. |
| `test_stream.py` | `test_bad_protobuf_is_refused` |  |  | Bad protobuf is refused. |
| `test_stream.py` | `test_launch_spec_and_big_match_reference` | 3 |  | Launch spec and big match reference. |
| `test_stream.py` | `test_missing_native_core_says_what_to_do` |  |  | Missing native core says what to do. |
| `test_stream.py` | `test_a_core_without_decoder_is_noted` |  |  | A core without decoder is noted. |
| `test_stream.py` | `test_stream_connects_runs_and_closes` | 2 |  | Stream connects runs and closes. (Skipped here.) |
| `test_stream.py` | `test_controller_buttons_reach_the_console` |  |  | Controller buttons reach the console. (Skipped here.) |
| `test_stream.py` | `test_shoulders_right_stick_and_touchpad_reach_the_console` |  |  | Shoulders right stick and touchpad reach the console. (Skipped here.) |
| `test_stream.py` | `test_player_experiment_options` | 3 |  | Player experiment options. |
| `test_stream.py` | `test_player_experiment_marked_sends_the_second_controller_apart` |  |  | Player experiment marked sends the second controller apart. (Skipped here.) |
| `test_stream.py` | `test_player_experiment_packed_sends_two_states_in_one_packet` |  |  | Player experiment packed sends two states in one packet. (Skipped here.) |
| `test_stream.py` | `test_low_latency_opens_the_decoder_in_low_delay_mode` |  |  | Low latency opens the decoder in low delay mode. (Skipped here.) |
| `test_stream.py` | `test_rumble_and_pad_info_go_to_the_controllers` |  |  | Rumble and pad info go to the controllers. (Skipped here.) |
| `test_stream.py` | `test_motion_reaches_the_console` |  |  | Motion reaches the console. (Skipped here.) |
| `test_stream.py` | `test_lost_units_come_from_fec` |  |  | Lost units come from fec. (Skipped here.) |
| `test_stream.py` | `test_lost_frames_are_reported_to_the_console_and_a_key_frame_asked_for` |  |  | Lost frames are reported to the console and a key frame asked for. (Skipped here.) |
| `test_stream.py` | `test_late_and_lost_video_packets_are_counted_apart` |  |  | Late and lost video packets are counted apart. (Skipped here.) |
| `test_stream.py` | `test_simulated_loss_drops_video_packets_on_purpose` |  |  | Simulated loss drops video packets on purpose. (Skipped here.) |
| `test_stream.py` | `test_streaminfo_before_bang_is_kept` |  |  | Streaminfo before bang is kept. (Skipped here.) |
| `test_stream.py` | `test_wrong_signature_is_only_noted` |  |  | Wrong signature is only noted. (Skipped here.) |
| `test_stream.py` | `test_big_split_over_packets` |  |  | Big split over packets. (Skipped here.) |
| `test_stream.py` | `test_console_refuses_the_version` |  |  | Console refuses the version. (Skipped here.) |
| `test_stream.py` | `test_console_ends_the_stream` |  |  | Console ends the stream. (Skipped here.) |
| `test_stream.py` | `test_no_answer_on_the_stream_port` |  |  | No answer on the stream port. (Skipped here.) |
| `test_stream.py` | `test_stream_job_runs_session_and_stream` |  |  | jobs.test_stream end to end: the control connection (fake_console.py) and the stream (fake_stream.py). (Skipped here.) |
| `test_stream_options.py` | `test_defaults_are_the_presets` |  |  | Defaults are the presets. |
| `test_stream_options.py` | `test_chosen_values_and_the_ps4_limit` |  |  | Chosen values and the ps4 limit. |
| `test_stream_options.py` | `test_json_keeps_what_is_valid` |  |  | Json keeps what is valid. |
| `test_stream_options.py` | `test_kept_with_the_console` |  |  | Kept with the console. |
| `test_stream_options.py` | `test_the_stream_asks_for_the_settings` |  |  | The stream asks for the settings. |
| `test_stream_stats.py` | `test_new_files_by_time_and_only_the_newest_kept` |  |  | New files by time and only the newest kept. |
| `test_stream_stats.py` | `test_folder_is_the_apps_own` |  |  | Folder is the apps own. |
| `test_stream_stats.py` | `test_windows_figures_name_the_processor_load_and_the_apps_threads` |  | 0.4 s | GetSystemTimes and the Toolhelp snapshot: the line has the load of all cores and the app's busy thread. |
| `test_stream_stats.py` | `test_processor_figures` |  |  | Processor figures. |
| `test_stream_stats.py` | `test_disk_figures_and_line` |  |  | Disk figures and line. |
| `test_stream_stats.py` | `test_processor_line` |  |  | Processor line. |
| `test_stream_stats.py` | `test_the_line_per_second` |  |  | The line per second. |
| `test_stream_stats.py` | `test_recorder_writes_a_header_and_a_line_per_second` |  |  | Recorder writes a header and a line per second. |
| `test_stream_view.py` | `test_colours_planes_and_orientation` | 2 |  | Colours planes and orientation. (Skipped here.) |
| `test_stream_view.py` | `test_full_range_bt601` |  |  | Full range bt601. (Skipped here.) |
| `test_stream_view.py` | `test_wide_picture_is_letterboxed` |  |  | Wide picture is letterboxed. (Skipped here.) |
| `test_stream_view.py` | `test_letterbox_arithmetic` |  |  | Letterbox arithmetic. |
| `test_stream_view.py` | `test_window_takes_pictures_and_ends_the_stream_on_close` |  |  | Window takes pictures and ends the stream on close. |
| `test_stream_view.py` | `test_pointer_hides_over_a_still_picture_and_comes_back_when_moved` |  |  | Pointer hides over a still picture and comes back when moved. |
| `test_video.py` | `test_planes_of_both_formats` |  |  | Planes of both formats. |
| `test_video.py` | `test_wrong_sizes_and_formats_are_refused` |  |  | Wrong sizes and formats are refused. |
| `test_video.py` | `test_matrix_follows_the_stream_or_the_size` |  |  | Matrix follows the stream or the size. |
| `test_video.py` | `test_limited_range_black_white_and_grey` | 3 |  | Limited range black white and grey. |
| `test_video.py` | `test_primaries_of_bt709` |  |  | Primaries of bt709. |
| `test_video.py` | `test_slot_keeps_only_the_newest` |  |  | Slot keeps only the newest. |

## apps/sftp

39 tests in 6 files, 3.5 s in a local run.

| File | Test | Cases | Time | What it checks |
|---|---|---|---|---|
| `test_connection.py` | `test_the_password_rules_are_the_bc250_apps` |  |  | The password rules are the bc250 apps. |
| `test_connection.py` | `test_the_fingerprint_is_ssh_s` |  |  | The fingerprint is ssh s. |
| `test_connection.py` | `test_a_trusted_key_is_kept_in_known_hosts` |  |  | A trusted key is kept in known hosts. |
| `test_connection.py` | `test_the_fields_are_checked_before_connecting` | 3 |  | The fields are checked before connecting. |
| `test_connection.py` | `test_the_home_is_bazzites` |  |  | The home is bazzites. |
| `test_connection.py` | `test_sshd_is_started_and_its_state_read` |  |  | Sshd is started and its state read. |
| `test_connection.py` | `test_a_refused_command_says_why` |  |  | A refused command says why. |
| `test_folders.py` | `test_sizes_read_as_the_bc250_apps_auto` |  |  | Sizes read as the bc250 apps auto. |
| `test_folders.py` | `test_the_servers_folder_lists_folders_first_without_the_hidden` |  |  | The servers folder lists folders first without the hidden. |
| `test_folders.py` | `test_the_servers_paths_are_shown_from_the_home_and_b_stops_there` |  |  | The servers paths are shown from the home and b stops there. |
| `test_folders.py` | `test_this_device_starts_at_the_places_and_lists_every_file` |  |  | This device starts at the places and lists every file. |
| `test_folders.py` | `test_the_downloads_folder_and_the_keys` |  |  | The downloads folder and the keys. |
| `test_main_window.py` | `test_the_window_opens_with_the_suites_header` |  | 0.2 s | The window opens with the suites header. |
| `test_main_window.py` | `test_the_window_fits_the_handhelds_screen` |  | 0.1 s | The window fits the handhelds screen. |
| `test_main_window.py` | `test_b_goes_back_and_view_exits` |  | 0.1 s | The suite's buttons: B goes back (with nowhere to go, nothing happens) and View exits the app, on a second press while a transfer waits. |
| `test_main_window.py` | `test_the_fields_are_kept_and_the_password_never_saved` |  | 0.2 s | The fields are kept and the password never saved. |
| `test_main_window.py` | `test_x_says_what_is_missing_before_connecting` |  | 0.1 s | X says what is missing before connecting. |
| `test_main_window.py` | `test_x_connects_and_the_servers_files_are_listed_from_the_home` |  | 0.5 s | X connects and the servers files are listed from the home. |
| `test_main_window.py` | `test_a_new_servers_key_is_shown_then_trusted_on_x_again` |  | 0.3 s | A new servers key is shown then trusted on x again. |
| `test_main_window.py` | `test_a_download_goes_to_this_devices_folder` |  | 0.3 s | A download goes to this devices folder. |
| `test_main_window.py` | `test_y_deletes_on_a_second_press` |  | 0.3 s | Y deletes on a second press. |
| `test_main_window.py` | `test_the_ssh_server_card_reads_and_stops_sshd` |  | 0.3 s | The ssh server card reads and stops sshd. |
| `test_main_window.py` | `test_the_settings_step_and_the_log_is_read_in_the_app` |  | 0.1 s | The settings step and the log is read in the app. |
| `test_main_window.py` | `test_nothing_moves_before_connecting` |  | 0.1 s | Nothing moves before connecting. |
| `test_main_window.py` | `test_version_is_the_single_source` |  |  | Version is the single source. |
| `test_main_window.py` | `test_icons_are_beside_the_package` |  |  | Icons are beside the package. |
| `test_main_window.py` | `test_the_log_holds_no_host_user_name_or_path` |  | 0.2 s | The privacy rule (owner, 29-10-2026): a connection and a failed download log what happened, never where. |
| `test_servers.py` | `test_servers_are_remembered_newest_first` |  |  | Servers are remembered newest first. |
| `test_servers.py` | `test_a_label_and_what_cannot_be_read` |  |  | A label and what cannot be read. |
| `test_servers.py` | `test_a_setting_steps_through_its_values` |  |  | A setting steps through its values. |
| `test_transfer_queue.py` | `test_jobs_run_one_after_the_other` |  | 0.1 s | Jobs run one after the other. |
| `test_transfer_queue.py` | `test_a_failed_job_is_tried_again` |  | 0.1 s | A failed job is tried again. |
| `test_transfer_queue.py` | `test_nothing_moves_without_a_connection` |  |  | Nothing moves without a connection. |
| `test_transfer_queue.py` | `test_the_speed_reads_for_a_person` |  |  | The speed reads for a person. |
| `test_transfers.py` | `test_a_folder_goes_up_and_down_again` |  |  | A folder goes up and down again. |
| `test_transfers.py` | `test_a_file_that_is_there_is_skipped_when_asked` |  |  | A file that is there is skipped when asked. |
| `test_transfers.py` | `test_a_download_keeps_the_servers_time` |  |  | A download keeps the servers time. |
| `test_transfers.py` | `test_a_name_windows_refuses_is_made_safe` |  |  | A name windows refuses is made safe. |
| `test_transfers.py` | `test_deleting_on_both_sides` |  |  | Deleting on both sides. |

## apps/smart

76 tests in 8 files, 4.3 s in a local run.

| File | Test | Cases | Time | What it checks |
|---|---|---|---|---|
| `test_autostart.py` | `test_the_shortcut_starts_the_program_minimized` |  |  | The shortcut starts the program minimized. |
| `test_autostart.py` | `test_only_the_installed_program_starts_with_windows` |  |  | Only the installed program starts with windows. |
| `test_autostart.py` | `test_the_startup_folder_is_the_users` |  |  | The startup folder is the users. |
| `test_frames.py` | `test_everything_without_a_previous_frame` |  |  | Everything without a previous frame. |
| `test_frames.py` | `test_nothing_when_equal` |  |  | Nothing when equal. |
| `test_frames.py` | `test_one_pixel` |  |  | One pixel. |
| `test_frames.py` | `test_near_rows_share_a_rectangle` |  |  | Near rows share a rectangle. |
| `test_frames.py` | `test_far_rows_get_their_own` |  |  | Far rows get their own. |
| `test_frames.py` | `test_the_rectangles_cover_every_change` |  |  | The rectangles cover every change. |
| `test_link.py` | `test_resets_then_connects_and_sends_only_changes` |  | 0.1 s | Resets then connects and sends only changes. |
| `test_link.py` | `test_stop_without_switching_off` |  |  | Stop without switching off. |
| `test_link.py` | `test_no_screen` |  |  | No screen. |
| `test_link.py` | `test_a_port_another_program_holds` |  |  | A port another program holds. |
| `test_link.py` | `test_a_port_that_cannot_be_opened_is_an_error` |  |  | A port that cannot be opened is an error. |
| `test_link.py` | `test_unplugged_screen_is_reset_and_drawn_again` |  | 0.1 s | Unplugged screen is reset and drawn again. |
| `test_main_window.py` | `test_the_window_opens_with_the_suites_header` |  | 0.2 s | The window opens with the suites header. |
| `test_main_window.py` | `test_the_window_fits_the_handhelds_screen` |  | 0.1 s | The window fits the handhelds screen. |
| `test_main_window.py` | `test_the_picture_goes_to_the_screen_at_its_size_and_turned` |  | 0.1 s | The picture goes to the screen at its size and turned. |
| `test_main_window.py` | `test_the_serial_number_is_never_shown_or_logged` |  | 0.1 s | The serial number is never shown or logged. |
| `test_main_window.py` | `test_brightness_steps_and_stops_at_its_ends` |  | 0.2 s | Brightness steps and stops at its ends. |
| `test_main_window.py` | `test_the_backlight_switches_off_and_on` |  | 0.1 s | The backlight switches off and on. |
| `test_main_window.py` | `test_the_picture_and_the_report_are_saved_without_a_dialog` |  | 0.1 s | The picture and the report are saved without a dialog. |
| `test_main_window.py` | `test_a_value_is_put_on_and_taken_off` |  | 0.2 s | A value is put on and taken off. |
| `test_main_window.py` | `test_the_look_steps_and_the_theme_comes_back_with_x` |  | 0.2 s | The look steps and the theme comes back with x. |
| `test_main_window.py` | `test_the_header_text_on_its_own_page` |  | 0.2 s | The header text on its own page. |
| `test_main_window.py` | `test_a_background_picture_is_picked_with_the_controller` |  | 0.2 s | A background picture is picked with the controller. |
| `test_main_window.py` | `test_the_weather_is_found_used_and_fetched_only_when_shown` |  | 0.3 s | The weather is found used and fetched only when shown. |
| `test_main_window.py` | `test_the_weather_says_when_open_meteo_is_unavailable` |  | 0.2 s | The weather says when open meteo is unavailable. |
| `test_main_window.py` | `test_start_with_windows_needs_the_installed_app` |  | 0.2 s | Start with windows needs the installed app. |
| `test_main_window.py` | `test_the_log_is_read_in_the_pane` |  | 0.1 s | The log is read in the pane. |
| `test_main_window.py` | `test_b_goes_back_and_view_asks_while_connected` |  | 0.1 s | B goes back and view asks while connected. |
| `test_main_window.py` | `test_closing_ends_the_link_and_darkens_the_screen_when_so_set` |  | 0.2 s | Closing ends the link and darkens the screen when so set. |
| `test_main_window.py` | `test_the_clock_steps` |  | 0.1 s | The clock steps. |
| `test_main_window.py` | `test_version_is_the_single_source` |  |  | Version is the single source. |
| `test_main_window.py` | `test_icons_are_beside_the_package` |  |  | Icons are beside the package. |
| `test_main_window.py` | `test_the_preview_is_as_large_as_the_room_beside_the_panes` |  | 0.1 s | Standing, it is as high as the body and two thirds as wide; lying down, at most PREVIEW_WIDEST wide, so the panes keep their room (owner, 02-11-2026: the fixed square left a standing picture small). |
| `test_render.py` | `test_tiles_in_the_screens_order` |  |  | Tiles in the screens order. |
| `test_render.py` | `test_every_tile_with_missing_values` |  |  | Every tile with missing values. |
| `test_render.py` | `test_power_memory_and_battery` |  |  | Power memory and battery. |
| `test_render.py` | `test_a_battery_running_low_turns_orange_then_red` | 4 |  | A battery running low turns orange then red. |
| `test_render.py` | `test_the_default_header_is_the_handhelds_family` |  |  | The default header is the handhelds family. |
| `test_render.py` | `test_draw_and_turn` |  |  | Draw and turn. |
| `test_render.py` | `test_rgb565_little_endian` |  |  | Rgb565 little endian. |
| `test_render.py` | `test_rgb565_of_an_odd_width_has_no_padding` |  |  | Rgb565 of an odd width has no padding. |
| `test_render.py` | `test_temperature_tiles` |  |  | Temperature tiles. |
| `test_render.py` | `test_weather_tile` |  |  | Weather tile. |
| `test_render.py` | `test_every_weather_icon_is_drawn` | 14 | 0.1 s | Every weather icon is drawn. |
| `test_render.py` | `test_clock_with_its_offset_in_summer_and_winter` |  |  | Clock with its offset in summer and winter. |
| `test_render.py` | `test_clock_in_12_hours_and_the_date` |  |  | Clock in 12 hours and the date. |
| `test_render.py` | `test_offsets_with_minutes_and_west_of_utc` |  |  | Offsets with minutes and west of utc. |
| `test_render.py` | `test_the_date_goes_under_the_time` |  |  | The date goes under the time. |
| `test_render.py` | `test_own_colors` |  |  | Own colors. |
| `test_render.py` | `test_report_has_every_value` |  |  | Report has every value. |
| `test_render.py` | `test_every_theme_and_a_picture` |  |  | Every theme and a picture. |
| `test_render.py` | `test_a_long_header_text_leaves_room_for_the_time` |  |  | A long header text leaves room for the time. |
| `test_screen.py` | `test_command_packs_four_10_bit_values` |  |  | Command packs four 10 bit values. |
| `test_screen.py` | `test_brightness_runs_from_255_darkest_to_0_brightest` | 5 |  | Brightness runs from 255 darkest to 0 brightest. |
| `test_screen.py` | `test_orientation_command_names_the_screen_size` |  |  | Orientation command names the screen size. |
| `test_screen.py` | `test_hello_tells_the_model` | 5 |  | Hello tells the model. |
| `test_screen.py` | `test_start_sets_portrait_and_switches_on` |  |  | Start sets portrait and switches on. |
| `test_screen.py` | `test_draw_sends_the_command_and_the_pixels_apart` |  |  | Draw sends the command and the pixels apart. |
| `test_screen.py` | `test_reset_floods_the_command_byte` |  |  | Reset floods the command byte. |
| `test_screen.py` | `test_find_by_usb_id_with_its_com_port` |  |  | Find by usb id with its com port. |
| `test_screen.py` | `test_find_nothing` |  |  | Find nothing. |
| `test_screen.py` | `test_a_port_another_program_holds_is_in_use` |  |  | A port another program holds is in use. |
| `test_values.py` | `test_every_value` |  |  | Every value. |
| `test_values.py` | `test_the_gpu_load_is_amds_or_else_windows_own` |  |  | The gpu load is amds or else windows own. |
| `test_values.py` | `test_one_adapter` |  |  | One adapter. |
| `test_values.py` | `test_nothing_reported` |  |  | Nothing reported. |
| `test_values.py` | `test_values_reads_and_lists_the_adapters` |  |  | Values reads and lists the adapters. |
| `test_values.py` | `test_windows_answers` |  | 0.4 s | The counters open by their English names on this Windows, and the memory is read. |
| `test_weather.py` | `test_search` |  |  | Search. |
| `test_weather.py` | `test_current` |  |  | Current. |
| `test_weather.py` | `test_icons` | 13 |  | Icons. |
| `test_weather.py` | `test_place_round_trip` |  |  | Place round trip. |
| `test_weather.py` | `test_fetch_failures_say_what_happened` | 4 |  | Fetch failures say what happened. |

## apps/ssd

30 tests in 3 files, 2.2 s in a local run.

| File | Test | Cases | Time | What it checks |
|---|---|---|---|---|
| `test_drives.py` | `test_an_nvme_drive_gives_its_health_log_and_version` |  |  | An nvme drive gives its health log and version. |
| `test_drives.py` | `test_health_stops_at_0_and_the_warnings_are_named` |  |  | Health stops at 0 and the warnings are named. |
| `test_drives.py` | `test_an_nvme_drive_without_its_log_says_so` |  |  | An nvme drive without its log says so. |
| `test_drives.py` | `test_the_port_that_holds_the_drive_back` |  |  | The port that holds the drive back. |
| `test_drives.py` | `test_drives_without_smart_show_their_specs` | 5 |  | Drives without smart show their specs. |
| `test_drives.py` | `test_the_card_readers_link_is_the_readers` |  |  | The card readers link is the readers. |
| `test_drives.py` | `test_a_virtual_drive_is_left_out_and_the_drives_are_in_their_order` |  |  | A virtual drive is left out and the drives are in their order. |
| `test_drives.py` | `test_an_answer_that_is_not_json_says_so` |  |  | An answer that is not json says so. |
| `test_drives.py` | `test_the_query_is_one_powershell_query_and_never_asks_for_a_serial` |  |  | The query is one powershell query and never asks for a serial. |
| `test_drives.py` | `test_nvme_version_and_sizes` |  |  | Nvme version and sizes. |
| `test_drives.py` | `test_this_computers_drives` |  | 1.3 s | Windows' own answers on this computer: no administrator needed, every drive with a model. |
| `test_main_window.py` | `test_the_window_opens_with_the_suites_header` |  | 0.1 s | The window opens with the suites header. |
| `test_main_window.py` | `test_a_card_for_each_drive_and_the_nvme_drives_values` |  |  | A card for each drive and the nvme drives values. |
| `test_main_window.py` | `test_the_memory_card_shows_its_specs_and_why` |  | 0.1 s | The memory card shows its specs and why. |
| `test_main_window.py` | `test_a_problem_a_used_up_drive_and_the_port_that_holds_it_back` |  | 0.1 s | A problem a used up drive and the port that holds it back. |
| `test_main_window.py` | `test_x_measures_the_drive_in_its_folder` |  |  | X measures the drive in its folder. |
| `test_main_window.py` | `test_a_failed_speed_test_says_why` |  | 0.1 s | A failed speed test says why. |
| `test_main_window.py` | `test_a_drive_without_a_drive_letter_cannot_be_measured` |  |  | A drive without a drive letter cannot be measured. |
| `test_main_window.py` | `test_y_reads_again_and_keeps_the_drive_shown` |  |  | Y reads again and keeps the drive shown. |
| `test_main_window.py` | `test_no_drive_and_a_failed_read` |  |  | No drive and a failed read. |
| `test_main_window.py` | `test_rb_saves_a_screenshot_that_explorer_shows` |  | 0.1 s | Rb saves a screenshot that explorer shows. |
| `test_main_window.py` | `test_the_window_fits_the_handhelds_screen` |  |  | The window fits the handhelds screen. |
| `test_main_window.py` | `test_b_goes_back_and_view_exits` |  |  | The suite's buttons: B goes back (with nowhere to go, nothing happens) and View exits the app. |
| `test_main_window.py` | `test_version_is_the_single_source` |  |  | Version is the single source. |
| `test_main_window.py` | `test_icons_are_beside_the_package` |  |  | Icons are beside the package. |
| `test_speedtest.py` | `test_the_file_goes_in_the_apps_folder_else_at_the_drives_root` |  |  | The file goes in the apps folder else at the drives root. |
| `test_speedtest.py` | `test_it_measures_and_leaves_nothing_behind` |  |  | It measures and leaves nothing behind. |
| `test_speedtest.py` | `test_a_slow_drive_stops_at_the_limit` |  |  | A slow drive stops at the limit. |
| `test_speedtest.py` | `test_not_enough_free_space_says_so` |  |  | Not enough free space says so. |
| `test_speedtest.py` | `test_off_windows_it_says_so` |  |  | Off windows it says so. (Skipped here.) |

## apps/support

14 tests in 2 files, 0.6 s in a local run.

| File | Test | Cases | Time | What it checks |
|---|---|---|---|---|
| `test_checks.py` | `test_the_portals_apps_and_records` |  |  | The portals apps and records. |
| `test_checks.py` | `test_each_apps_state` |  |  | Each apps state. |
| `test_checks.py` | `test_the_tools_for_the_installed_apps` |  |  | Missing when an installed app needs it, Not installed when they only use it, Not needed when none uses it, Unsupported build before Available. |
| `test_checks.py` | `test_tar_with_and_without_liblzma` |  |  | Tar with and without liblzma. |
| `test_checks.py` | `test_the_visual_cpp_runtime` |  |  | The visual cpp runtime. |
| `test_checks.py` | `test_windows_its_restart_and_its_newest_update` |  |  | Windows its restart and its newest update. |
| `test_main_window.py` | `test_the_window_opens_with_the_suites_header` |  | 0.1 s | The window opens with the suites header. |
| `test_main_window.py` | `test_the_window_fits_the_handhelds_screen` |  |  | The window fits the handhelds screen. |
| `test_main_window.py` | `test_the_cards_and_panes_say_what_was_found` |  | 0.1 s | The cards and panes say what was found. |
| `test_main_window.py` | `test_a_restart_waits_and_y_checks_again` |  | 0.1 s | A restart waits and y checks again. |
| `test_main_window.py` | `test_a_check_that_fails_says_so` |  |  | A check that fails says so. |
| `test_main_window.py` | `test_b_goes_back_and_view_exits` |  |  | The suite's buttons: B goes back (with nowhere to go, nothing happens) and View exits the app. |
| `test_main_window.py` | `test_version_is_the_single_source` |  |  | Version is the single source. |
| `test_main_window.py` | `test_icons_are_beside_the_package` |  |  | Icons are beside the package. |

## apps/test

68 tests in 7 files, 2.7 s in a local run.

| File | Test | Cases | Time | What it checks |
|---|---|---|---|---|
| `test_back_buttons.py` | `test_the_reports` | 6 |  | The reports. |
| `test_back_buttons.py` | `test_the_command_center_reports` | 7 |  | The command center reports. |
| `test_back_buttons.py` | `test_nothing_to_find_off_windows` |  |  | Nothing to find off windows. |
| `test_back_buttons.py` | `test_windows_answers` |  |  | Windows answers. |
| `test_controller.py` | `test_buttons_light_while_held_and_stay_answered` |  |  | Buttons light while held and stay answered. |
| `test_controller.py` | `test_sticks_and_triggers` |  |  | Sticks and triggers. |
| `test_controller.py` | `test_nothing_counts_before_the_start_and_a_new_start_resets` |  |  | Nothing counts before the start and a new start resets. |
| `test_controller.py` | `test_holding_b_finishes` |  |  | Holding b finishes. |
| `test_controller.py` | `test_it_says_where_the_back_buttons_come_from` |  |  | It says where the back buttons come from. |
| `test_controller.py` | `test_finish_and_the_pads_name` |  |  | finish() ends a running test (B held, Escape, or a tap on the legend's "B Hold to finish"); the pane has no pill of its own (owner, 29-10-2026: every action in the row at the bottom). |
| `test_device.py` | `test_the_ally_as_windows_reported_it` |  |  | The ally as windows reported it. |
| `test_device.py` | `test_lists_of_several` |  |  | Lists of several. |
| `test_device.py` | `test_what_windows_did_not_answer_is_left_out` |  |  | What windows did not answer is left out. |
| `test_device.py` | `test_the_battery` | 5 |  | The battery. |
| `test_device.py` | `test_read_runs_the_query_in_powershell` |  |  | Read runs the query in powershell. |
| `test_device.py` | `test_the_hardware_card` |  |  | The hardware card. |
| `test_device.py` | `test_the_connected_card_shows_the_dock` |  |  | The connected card shows the dock. |
| `test_device.py` | `test_undocked_nothing_is_connected` |  |  | Undocked nothing is connected. |
| `test_device.py` | `test_a_plugged_in_device_by_its_best_name` | 4 |  | A plugged in device by its best name. |
| `test_device.py` | `test_device_managers_problems_of_built_in_devices` |  |  | Device managers problems of built in devices. |
| `test_device.py` | `test_a_network_adapters_state` | 7 |  | A network adapters state. |
| `test_device.py` | `test_a_loop_of_parents_ends` |  |  | A loop of parents ends. |
| `test_device.py` | `test_read_counts_the_touch_points` |  |  | Read counts the touch points. |
| `test_lights.py` | `test_a_color_on_both_sticks_and_on_one` |  |  | A color on both sticks and on one. |
| `test_lights.py` | `test_none_found_and_the_window_not_in_front` |  |  | None found and the window not in front. |
| `test_main_window.py` | `test_nothing_is_read_before_a` |  | 0.1 s | Nothing is read before a. |
| `test_main_window.py` | `test_the_device_is_read_and_shown` |  | 0.1 s | The device is read and shown. |
| `test_main_window.py` | `test_read_again_and_a_failed_read` |  | 0.1 s | Read again and a failed read. |
| `test_main_window.py` | `test_x_saves_the_report` |  | 0.1 s | X saves the report. |
| `test_main_window.py` | `test_the_controller_test_has_every_button_until_b_is_held` |  |  | The controller test has every button until b is held. |
| `test_main_window.py` | `test_the_cards_show_their_panes` |  | 0.1 s | The cards show their panes. |
| `test_main_window.py` | `test_a_long_value_wraps_and_leaves_the_cards_their_width` |  | 0.1 s | A long value wraps and leaves the cards their width. |
| `test_main_window.py` | `test_the_version_is_the_apps` |  |  | The version is the apps. |
| `test_main_window.py` | `test_one_read_fills_the_device_hardware_and_connected_cards` |  | 0.1 s | One read fills the device hardware and connected cards. |
| `test_main_window.py` | `test_nothing_plugged_in_says_so` |  | 0.1 s | Nothing plugged in says so. |
| `test_main_window.py` | `test_the_header_has_the_date` |  |  | The header has the date. |
| `test_main_window.py` | `test_the_network_is_measured_on_a_and_saved_with_x` |  | 0.1 s | The network is measured on a and saved with x. |
| `test_main_window.py` | `test_a_failed_download_and_a_failed_measurement` |  | 0.2 s | A failed download and a failed measurement. |
| `test_main_window.py` | `test_the_window_fits_the_allys_screen` |  |  | The window fits the allys screen. |
| `test_main_window.py` | `test_the_back_buttons_light_one_chip` |  | 0.1 s | The back buttons light one chip. |
| `test_main_window.py` | `test_the_command_center_button_lights_command_or_armoury` |  | 0.7 s | The command center button lights command or armoury. |
| `test_main_window.py` | `test_without_the_asus_channel_there_is_no_back_buttons_chip` |  |  | Without the asus channel there is no back buttons chip. |
| `test_main_window.py` | `test_the_window_fits_a_smaller_screen` |  |  | The window fits a smaller screen. |
| `test_main_window.py` | `test_read_while_a_read_runs_says_so` |  | 0.1 s | Read and Test are never grayed out (owner, 29-10-2026): pressed again while they run, the pane says so. |
| `test_main_window.py` | `test_the_stick_lights_are_part_of_the_controller_test` |  | 0.1 s | The LED test is in the controller test (owner, 29-10-2026), not a popup on Y: while it runs A, B, X and Y light both sticks in their color and a stick lights its own ring; the end gives the lights back. |
| `test_main_window.py` | `test_no_lights_says_how_to_switch_them_on` |  |  | No lights says how to switch them on. |
| `test_main_window.py` | `test_lights_switched_off_or_behind_another_window_say_so` |  | 0.1 s | Lights switched off or behind another window say so. |
| `test_main_window.py` | `test_b_on_a_card_does_nothing_and_no_pane_holds_a_pill` |  | 0.1 s | The suite's buttons (owner, 29-10-2026): B goes back, and on a card there is nowhere to go; every action is in the row at the bottom, A Read and A Test too, so no pane holds a pill, and a tap on the legend's A acts. |
| `test_main_window.py` | `test_a_tap_on_hold_to_finish_ends_the_button_test` |  |  | The Finish pill is gone (owner, 29-10-2026: every action in the row at the bottom): during the test the legend says "B Hold to finish", and a finger's tap on it ends the test; the controller's buttons stay the test's. |
| `test_network.py` | `test_the_ally_as_measured` |  |  | The ally as measured. |
| `test_network.py` | `test_the_band` | 4 |  | The band. |
| `test_network.py` | `test_without_wifi_and_without_a_plan_setting` |  |  | Without wifi and without a plan setting. |
| `test_network.py` | `test_nothing_else_downloading_and_an_unknown_frequency` |  |  | Nothing else downloading and an unknown frequency. |
| `test_network.py` | `test_a_query_that_failed_leaves_its_rows_out` |  |  | A query that failed leaves its rows out. |
| `test_network.py` | `test_a_failed_download` |  |  | A failed download. |
| `test_network.py` | `test_a_download_over_each_adapter` |  |  | A download over each adapter. |
| `test_network.py` | `test_two_wired_adapters_and_one_that_failed` |  |  | Two wired adapters and one that failed. |
| `test_network.py` | `test_https_goes_out_from_the_adapters_address` |  |  | Https goes out from the adapters address. |
| `test_network.py` | `test_it_says_what_it_does` |  |  | It says what it does. |
| `test_network.py` | `test_the_query` |  |  | The query. |
| `test_network.py` | `test_the_timed_download_stops_after_its_seconds` |  |  | The timed download stops after its seconds. |
| `test_network.py` | `test_the_power_row` | 3 |  | The power row. |
| `test_network.py` | `test_windows_answers` |  |  | Windows answers. |
| `test_temps.py` | `test_the_header_text` | 3 |  | The header text. |
| `test_temps.py` | `test_nothing_to_read_off_windows` |  |  | Nothing to read off windows. |
| `test_temps.py` | `test_windows_answers` |  |  | Windows answers. |
| `test_temps.py` | `test_the_second_line_has_the_power_draw_and_the_refresh_rate` | 3 |  | The second line has the power draw and the refresh rate. |
| `test_temps.py` | `test_the_power_draw_is_adls_asic_power` |  |  | The power draw is adls asic power. |

## apps/upscale

70 tests in 4 files, 12.4 s in a local run.

| File | Test | Cases | Time | What it checks |
|---|---|---|---|---|
| `test_acquire.py` | `test_the_newest_2_x_release_and_the_3_x_this_app_does_not_take` |  | 0.1 s | The newest 2 x release and the 3 x this app does not take. |
| `test_acquire.py` | `test_the_fallback_release_is_read_by_its_tag` |  |  | The fallback release is read by its tag. |
| `test_acquire.py` | `test_a_failed_lookup_says_why` |  |  | A failed lookup says why. |
| `test_acquire.py` | `test_the_update_status_texts` |  |  | The update status texts. |
| `test_acquire.py` | `test_a_download_is_checked` |  |  | A download is checked. |
| `test_acquire.py` | `test_the_pins_are_read_as_helixsr_setup_ps1_writes_them` |  |  | The pins are read as helixsr setup ps1 writes them. |
| `test_acquire.py` | `test_python_numpy_and_the_compiler_unpack_as_the_script_lays_them_out` |  |  | Python numpy and the compiler unpack as the script lays them out. |
| `test_acquire.py` | `test_needed_pins_leave_out_what_is_here` |  |  | Needed pins leave out what is here. |
| `test_acquire.py` | `test_find_dlss_takes_only_the_pinned_build` |  |  | Find dlss takes only the pinned build. |
| `test_acquire.py` | `test_get_helixsr_2_downloads_checks_and_builds` |  | 0.3 s | Get helixsr 2 downloads checks and builds. |
| `test_acquire.py` | `test_a_second_run_reuses_the_download_and_the_prerequisites` |  | 0.5 s | A second run reuses the download and the prerequisites. |
| `test_acquire.py` | `test_a_1_x_release_builds_in_its_own_folder_without_no_fg` |  | 0.2 s | A 1 x release builds in its own folder without no fg. |
| `test_acquire.py` | `test_a_local_dlss_dll_is_used_and_kept` |  | 0.3 s | A local dlss dll is used and kept. |
| `test_acquire.py` | `test_a_failing_build_and_a_build_without_the_network` |  | 0.5 s | A failing build and a build without the network. |
| `test_acquire.py` | `test_a_damaged_download_and_an_unsupported_major` |  |  | A damaged download and an unsupported major. |
| `test_acquire.py` | `test_cancel_stops_it` |  |  | Cancel stops it. |
| `test_acquire.py` | `test_the_newest_built_release_in_the_work_folder` |  |  | The newest built release in the work folder. |
| `test_backend.py` | `test_import_from_a_folder_takes_only_helixsrs_files` |  |  | Import from a folder takes only helixsrs files. |
| `test_backend.py` | `test_import_from_the_zip_and_what_is_still_missing` |  |  | Import from the zip and what is still missing. |
| `test_backend.py` | `test_import_refuses_a_folder_without_helixsr` |  |  | Import refuses a folder without helixsr. |
| `test_backend.py` | `test_a_one_file_dll_drops_network_files_of_an_older_build` |  |  | A one file dll drops network files of an older build. |
| `test_backend.py` | `test_the_version_from_each_readme_and_else_from_the_dll` |  |  | The version from each readme and else from the dll. |
| `test_backend.py` | `test_payload_folder_is_helixsr_fsrfg_from_2_0` |  |  | Payload folder is helixsr fsrfg from 2 0. |
| `test_backend.py` | `test_the_games_dll_is_found_deep_and_the_helixsr_folder_is_not` |  |  | The games dll is found deep and the helixsr folder is not. |
| `test_backend.py` | `test_deploy_keeps_the_original_and_go_back_restores_it` |  |  | Deploy keeps the original and go back restores it. |
| `test_backend.py` | `test_a_newer_build_over_an_older_keeps_the_real_original` |  | 0.1 s | A newer build over an older keeps the real original. |
| `test_backend.py` | `test_go_back_refuses_a_dll_that_is_not_helixsr` |  |  | Go back refuses a dll that is not helixsr. |
| `test_backend.py` | `test_deploy_refuses_without_a_built_payload` |  |  | Deploy refuses without a built payload. |
| `test_backend.py` | `test_the_games_own_dll_back_after_an_update_shows` |  |  | The games own dll back after an update shows. |
| `test_backend.py` | `test_the_folder_with_a_second_upscaler_and_its_removal` |  | 0.1 s | The folder with a second upscaler and its removal. |
| `test_backend.py` | `test_the_snippet_names_the_folder_as_windows_writes_it` |  |  | The snippet names the folder as windows writes it. |
| `test_backend.py` | `test_optiscaler_beside_the_exe_and_back` |  | 0.1 s | Optiscaler beside the exe and back. |
| `test_backend.py` | `test_optiscaler_needs_a_payload_that_has_it` |  |  | Optiscaler needs a payload that has it. |
| `test_backend.py` | `test_the_payload_takes_optiscaler_from_a_1_8_release` |  |  | The payload takes optiscaler from a 1 8 release. |
| `test_backend.py` | `test_the_ini_round_trip_keeps_comments_and_unknown_keys` |  |  | The ini round trip keeps comments and unknown keys. |
| `test_backend.py` | `test_keys_new_in_1_8_are_written_only_when_set` |  |  | Keys new in 1 8 are written only when set. |
| `test_backend.py` | `test_a_2_0_ini_keeps_its_own_sections` |  |  | A 2 0 ini keeps its own sections. |
| `test_backend.py` | `test_validation_and_the_fields_a_version_ignores` |  |  | Validation and the fields a version ignores. |
| `test_backend.py` | `test_the_store_and_the_states` |  | 0.1 s | The store and the states. |
| `test_backend.py` | `test_the_store_survives_a_broken_file` |  |  | The store survives a broken file. |
| `test_backend.py` | `test_steams_libraries_from_libraryfolders_vdf` |  | 0.1 s | Steams libraries from libraryfolders vdf. |
| `test_backend.py` | `test_a_running_game_and_its_steam_address` |  |  | A running game and its steam address. |
| `test_backend.py` | `test_the_game_name_inside_and_outside_a_library` |  |  | The game name inside and outside a library. |
| `test_backend.py` | `test_targets_prefer_the_upscaler_dll_per_folder` |  |  | Targets prefer the upscaler dll per folder. |
| `test_ini_settings.py` | `test_every_field_has_one_row_with_valid_values` |  |  | Every field has one row with valid values. |
| `test_ini_settings.py` | `test_a_step_goes_round_and_a_value_by_hand_steps_on` |  |  | A step goes round and a value by hand steps on. |
| `test_ini_settings.py` | `test_how_a_value_shows` |  |  | How a value shows. |
| `test_ini_settings.py` | `test_the_rows_follow_the_version` |  |  | The rows follow the version. |
| `test_main_window.py` | `test_the_window_opens_with_the_suites_header` |  | 0.5 s | The window opens with the suites header. |
| `test_main_window.py` | `test_the_window_fits_the_handhelds_screen` |  | 0.4 s | The window fits the handhelds screen. |
| `test_main_window.py` | `test_b_goes_back_and_view_exits` |  | 0.4 s | B goes back and view exits. |
| `test_main_window.py` | `test_get_helixsr_builds_and_imports_the_payload` |  | 0.5 s | Get helixsr builds and imports the payload. |
| `test_main_window.py` | `test_a_current_payload_is_built_again_on_a_second_press` |  | 0.5 s | A current payload is built again on a second press. |
| `test_main_window.py` | `test_a_failed_build_says_why_and_view_asks_first_meanwhile` |  | 0.4 s | A failed build says why and view asks first meanwhile. |
| `test_main_window.py` | `test_the_version_to_get_and_a_newer_release` |  | 0.4 s | The version to get and a newer release. |
| `test_main_window.py` | `test_nvidias_dll_found_in_steam_and_chosen` |  | 0.4 s | Nvidias dll found in steam and chosen. |
| `test_main_window.py` | `test_import_takes_a_release_folder_in_the_browser` |  | 0.4 s | Import takes a release folder in the browser. |
| `test_main_window.py` | `test_the_games_with_fsr_come_first` |  | 0.4 s | The games with fsr come first. |
| `test_main_window.py` | `test_run_with_helixsr_asks_once_then_puts_it_in_and_starts_steam` |  | 0.4 s | Run with helixsr asks once then puts it in and starts steam. |
| `test_main_window.py` | `test_go_back_on_a_second_press` |  | 0.7 s | Go back on a second press. |
| `test_main_window.py` | `test_nothing_changes_while_the_game_runs_or_before_helixsr_is_built` |  | 0.8 s | Nothing changes while the game runs or before helixsr is built. |
| `test_main_window.py` | `test_a_folder_added_in_the_browser_and_taken_off` |  | 0.6 s | A folder added in the browser and taken off. |
| `test_main_window.py` | `test_the_optiscaler_page_puts_helixsr_and_optiscaler_in` |  | 0.5 s | The optiscaler page puts helixsr and optiscaler in. |
| `test_main_window.py` | `test_update_older_games_and_forget` |  | 0.5 s | Update older games and forget. |
| `test_main_window.py` | `test_a_setting_is_saved_as_the_payloads_helixsr_ini_and_applied_to_a_game` |  | 0.5 s | A setting is saved as the payloads helixsr ini and applied to a game. |
| `test_main_window.py` | `test_a_step_skips_a_value_that_would_make_the_file_invalid` |  | 0.4 s | A step skips a value that would make the file invalid. |
| `test_main_window.py` | `test_the_whole_log_is_read_in_the_pane` |  | 0.4 s | The whole log is read in the pane. |
| `test_main_window.py` | `test_without_steam_the_list_says_how_to_add_a_game` |  | 0.1 s | Without steam the list says how to add a game. |
| `test_main_window.py` | `test_version_is_the_single_source` |  |  | Version is the single source. |
| `test_main_window.py` | `test_icons_are_beside_the_package` |  |  | Icons are beside the package. |

## core

312 tests in 35 files, 11.4 s in a local run.

| File | Test | Cases | Time | What it checks |
|---|---|---|---|---|
| `test_app_help.py` | `test_create_app_sets_names_and_current` |  |  | Create app sets names and current. |
| `test_app_help.py` | `test_org_only_when_declared` |  |  | Org only when declared. |
| `test_app_help.py` | `test_help_view` |  |  | Help view. |
| `test_app_settings.py` | `test_a_bare_qsettings_is_an_ini_file_on_windows` |  |  | A bare qsettings is an ini file on windows. |
| `test_appinfo.py` | `test_defaults` |  |  | Defaults. |
| `test_appinfo.py` | `test_existing_settings_names_are_kept` |  |  | Existing settings names are kept. |
| `test_applog.py` | `test_the_file_and_its_lines` |  |  | The file and its lines. |
| `test_applog.py` | `test_a_suites_app_logs_in_the_suites_folder` |  |  | The Windows Portable Suite's apps name their suite: %LOCALAPPDATA%\windows-portable-suite\<app id>; an app that names none (the BC250 suite's) keeps ~/.local/share/<app id>, on Windows too. |
| `test_applog.py` | `test_an_uncaught_error_is_logged` |  |  | An uncaught error is logged. |
| `test_applog.py` | `test_without_a_folder_the_log_goes_to_stderr` |  |  | Without a folder the log goes to stderr. |
| `test_applog.py` | `test_a_private_log_masks_the_users_folders` |  |  | private=True (the Windows Portable Suite's apps, owner 29-10-2026): no user name in a line. |
| `test_applog.py` | `test_the_kinds_and_what_is_said_once` |  |  | The kinds and what is said once. |
| `test_applog.py` | `test_the_first_line_of_an_app_is_its_start` |  |  | The first line of an app is its start. |
| `test_applog.py` | `test_an_error_that_repeats_is_counted` |  |  | An error that repeats is counted. |
| `test_applog.py` | `test_a_full_file_turns_over_and_one_that_is_open_elsewhere_grows_on` |  |  | A full file turns over and one that is open elsewhere grows on. |
| `test_applog.py` | `test_an_error_in_a_thread_is_logged` |  |  | An error in a thread is logged. |
| `test_applog.py` | `test_a_crash_of_the_run_before_is_in_the_log` |  |  | What faulthandler left in a crash file, and the file taken away; END is the last line of a normal run. |
| `test_browse.py` | `test_the_places_are_the_usual_folders_then_the_drives` |  |  | The places are the usual folders then the drives. |
| `test_browse.py` | `test_a_folder_lists_its_folders_by_name_without_the_hidden` |  |  | A folder lists its folders by name without the hidden. |
| `test_browse.py` | `test_files_of_the_asked_kinds_are_picked` |  |  | Files of the asked kinds are picked. |
| `test_browse.py` | `test_a_folder_that_cannot_be_read_is_empty` |  |  | A folder that cannot be read is empty. |
| `test_browse.py` | `test_the_drives_are_there` |  |  | The drives are there. |
| `test_browse.py` | `test_an_empty_card_slot_is_no_drive` |  |  | A card reader or an SD slot without a card keeps its drive letter, and Windows raises when asked about it (WinError 1005 on this PC's E: and F:); it is left out of the drives rather than ending the app. |
| `test_browse.py` | `test_a_browser_opens_where_it_was_left` |  |  | Owner, 29-10-2026: the folder chosen last is where the next browser opens, while it is there. |
| `test_chip.py` | `test_the_cpu_load_is_the_busy_part_since_the_last_read` |  |  | The cpu load is the busy part since the last read. |
| `test_chip.py` | `test_the_gpu_load_is_adls_activity_and_zero_counts` |  |  | The gpu load is adls activity and zero counts. |
| `test_chip.py` | `test_the_header_parts` | 3 |  | The header parts. |
| `test_chip.py` | `test_windows_answers` |  |  | Windows answers. |
| `test_covers.py` | `test_the_key_for_the_whole_suite` |  |  | The key for the whole suite. |
| `test_covers.py` | `test_the_key_dialog` |  |  | The key dialog. |
| `test_covers.py` | `test_names_and_titles` |  |  | Names and titles. |
| `test_covers.py` | `test_the_exact_name_else_the_first_found` |  |  | The exact name else the first found. |
| `test_covers.py` | `test_the_picture_with_the_highest_score_of_the_kinds_kept` |  |  | The picture with the highest score of the kinds kept. |
| `test_covers.py` | `test_pictures_are_kept_and_not_asked_for_again` |  |  | Pictures are kept and not asked for again. |
| `test_covers.py` | `test_only_the_kinds_asked_for` |  |  | Only the kinds asked for. |
| `test_covers.py` | `test_a_game_with_no_pictures_is_not_asked_for_again` |  |  | A game with no pictures is not asked for again. |
| `test_covers.py` | `test_no_lookup_after_a_refused_key_or_no_network` | 3 |  | No lookup after a refused key or no network. |
| `test_covers.py` | `test_a_picture_that_does_not_download_is_asked_for_again` |  |  | A picture that does not download is asked for again. |
| `test_covers.py` | `test_the_pictures_fitted_to_steams_sizes` |  | 0.4 s | The pictures fitted to steams sizes. |
| `test_drives.py` | `test_removable_drives_are_the_mount_points_under_the_media_folders` |  |  | udisks mounts a drive at /run/media/<user>/<drive>, Bazzite's media-automount at /run/media/system/<drive> (media-automount links to it): each mount point once, a plain folder never, a missing root skipped. |
| `test_drives.py` | `test_game_folders_are_made_and_found` |  |  | Game folders are made and found. |
| `test_gamepad.py` | `test_the_buttons_the_window_acts_on` |  |  | The buttons the window acts on. |
| `test_gamepad.py` | `test_a_held_direction_repeats` |  |  | A held direction repeats. |
| `test_gamepad.py` | `test_the_left_stick_moves_the_right_stick_does_not` |  |  | The left stick moves the right stick does not. |
| `test_gamepad.py` | `test_every_control_as_it_is` |  |  | For the controller test: buttons pressed and let go, the sticks from -1 to 1, the triggers from 0 to 1. |
| `test_gamepad.py` | `test_rt_pulled_is_one_press` |  |  | RT is the portal's Steam (owner, 30-10-2026): past halfway it is pressed, once, until it is let go (under 0.3). |
| `test_gamepad.py` | `test_lt_pulled_is_one_press_of_its_own` |  |  | LT is the portal's Screen (owner, 31-10-2026), pressed as RT is, each trigger on its own. |
| `test_gamepad.py` | `test_an_unplugged_pad_stops_a_held_direction` |  |  | An unplugged pad stops a held direction. |
| `test_gamepad.py` | `test_stick_direction` |  |  | Stick direction. |
| `test_gamepad.py` | `test_without_pygame_or_a_controller` |  |  | Without pygame or a controller. |
| `test_gamepad.py` | `test_sdl_reads_the_pad_over_xinput_not_raw_input` |  |  | Over Windows' raw input the Ally's pad gave SDL its triggers alone, not one button (05-11-2026): the reader sets SDL_JOYSTICK_RAWINPUT=0 before SDL starts, and a value set by hand stays. |
| `test_gone.py` | `test_the_desktop_message_names_the_file_and_what_to_do` |  |  | The desktop message names the file and what to do. |
| `test_heat.py` | `test_above_the_limit_for_half_a_minute_warns_once_then_every_five_minutes` |  |  | The owner's limit (02-11-2026): above 90° for 30 s in a row, then at most every 5 minutes while it runs hot. |
| `test_heat.py` | `test_a_short_spike_or_the_limit_itself_does_not_warn` |  |  | A short spike or the limit itself does not warn. |
| `test_heat.py` | `test_the_gpu_counts_as_the_cpu_does_and_no_read_is_no_warning` |  |  | The gpu counts as the cpu does and no read is no warning. |
| `test_heat.py` | `test_cooling_down_starts_the_half_minute_again_but_not_the_five_minutes` |  |  | Cooling down starts the half minute again but not the five minutes. |
| `test_heat.py` | `test_the_note_when_the_game_ends` |  |  | The note when the game ends. |
| `test_heat.py` | `test_the_guard_warns_on_the_screen_and_the_controller` |  |  | A banner over the game and three short rumbles (owner, 02-11-2026); the chip read every 2 s. |
| `test_heat.py` | `test_a_sensor_or_a_banner_that_fails_never_stops_the_game` |  |  | A sensor or a banner that fails never stops the game. |
| `test_heat.py` | `test_the_banner_shows_on_every_screen_without_the_focus` |  |  | On top of the game, taking neither the focus nor a press, at the top of each screen; down after its time. |
| `test_heat.py` | `test_play_run_watches_the_chip_and_notes_it_when_the_game_ends` |  |  | Play run watches the chip and notes it when the game ends. |
| `test_instance.py` | `test_server_name_is_per_app_and_user` |  |  | Server name is per app and user. |
| `test_instance.py` | `test_nobody_running` |  |  | Nobody running. |
| `test_instance.py` | `test_forward_reaches_listener` |  |  | Forward reaches listener. (Skipped here.) |
| `test_instance.py` | `test_second_launch_raises_the_window` |  |  | Second launch raises the window. (Skipped here.) |
| `test_instance.py` | `test_launch_without_arguments_sends_the_plain_show_request` |  |  | Launch without arguments sends the plain show request. |
| `test_instance.py` | `test_second_launch_hands_over_its_arguments` |  |  | Second launch hands over its arguments. (Skipped here.) |
| `test_instance.py` | `test_arguments_without_a_handler_or_malformed_only_show` |  |  | Arguments without a handler or malformed only show. (Skipped here.) |
| `test_instance.py` | `test_a_lock_file_left_behind_does_not_count` |  |  | The file of an app that ended names a number Windows gave to another python.exe since: the app starts. |
| `test_instance.py` | `test_the_lock_goes_with_the_app_and_a_running_one_keeps_it` |  | 0.4 s | The lock goes with the app and a running one keeps it. |
| `test_instance.py` | `test_first_launch_takes_the_lock` |  |  | First launch takes the lock. |
| `test_instance.py` | `test_launch_during_startup_waits_instead_of_opening_a_second_window` |  |  | Launch during startup waits instead of opening a second window. (Skipped here.) |
| `test_keep.py` | `test_every_row_starts_as_delete_and_a_turns_it_to_keep_and_back` |  |  | Every row starts as delete and a turns it to keep and back. |
| `test_keep.py` | `test_rows_say_the_mark_what_it_is_and_the_size` |  |  | Rows say the mark what it is and the size. |
| `test_keep.py` | `test_sizes_read_as_a_person_reads_them` |  |  | Sizes read as a person reads them. |
| `test_keep.py` | `test_a_missing_path_has_no_size` |  |  | A missing path has no size. |
| `test_keep.py` | `test_delete_takes_files_and_folders_read_only_ones_too` |  |  | Delete takes files and folders read only ones too. |
| `test_keep_dialog.py` | `test_the_rows_and_their_marks` |  |  | The rows and their marks. |
| `test_lists.py` | `test_rows_marks_and_signals` |  |  | Rows marks and signals. |
| `test_parity.py` | `test_renders_like_app` | 18 |  | Renders like app. (Skipped here.) |
| `test_parity.py` | `test_set_button_active_like_governor` |  |  | Set button active like governor. (Skipped here.) |
| `test_parity.py` | `test_palette_matches_every_copy` |  |  | Palette matches every copy. (Skipped here.) |
| `test_platform.py` | `test_terminal_command_plain_keeps_window_open` |  |  | Terminal command plain keeps window open. |
| `test_platform.py` | `test_terminal_command_exit_file_covers_whole_command` |  |  | Terminal command exit file covers whole command. |
| `test_platform.py` | `test_terminal_command_on_error_pauses_only_after_a_failure` |  |  | keep_open="on_error" (owner, 26-10-2026): the window of a command that ended well closes by itself, one with an error waits for Enter; the exit file gets the status either way. |
| `test_platform.py` | `test_on_error_runs_the_pause_only_on_a_failure` | 3 | 0.2 s | On error runs the pause only on a failure. |
| `test_platform.py` | `test_exit_file_gets_the_status` | 3 | 0.2 s | Exit file gets the status. |
| `test_platform.py` | `test_no_terminal_raises` |  |  | No terminal raises. |
| `test_platform.py` | `test_terminal_preference_and_argv` |  |  | Terminal preference and argv. |
| `test_platform.py` | `test_expand_and_xdg` |  |  | Expand and xdg. |
| `test_platform.py` | `test_the_suites_folders_on_windows` |  |  | The suites folders on windows. |
| `test_platform.py` | `test_the_old_folders_stay_where_they_were_on_windows` |  |  | Bazzite SFTP's Windows executable keeps its settings and data in ~/.config and ~/.local/share. |
| `test_platform.py` | `test_the_suites_folders_on_linux` |  |  | The suites folders on linux. |
| `test_platform.py` | `test_a_long_user_name_stays_within_the_path_budget` |  | 0.3 s | Windows' 260 characters (long paths are off on most machines): the suite folder under a 20-character user name, with a venv holding PyQt6's deepest file, stays under PATH_BUDGET. |
| `test_platform.py` | `test_open_path_on_windows` |  |  | Open path on windows. |
| `test_platform.py` | `test_open_path_elsewhere_is_xdg_open` |  |  | Open path elsewhere is xdg open. |
| `test_platform.py` | `test_show_in_folder` |  |  | A saved screenshot shows itself (owner, 06-11-2026): Explorer with the file selected on Windows; elsewhere the file manager over D-Bus, else the folder with xdg-open. |
| `test_platform.py` | `test_powershell_command` |  |  | Powershell command. |
| `test_platform.py` | `test_powershell_argv_carries_the_script_encoded` |  |  | Powershell argv carries the script encoded. |
| `test_platform.py` | `test_launch_in_terminal_on_windows_opens_powershell` |  |  | Launch in terminal on windows opens powershell. |
| `test_platform.py` | `test_a_shortcut_is_windows` |  |  | A shortcut is windows. |
| `test_platform.py` | `test_powershell_reports_the_status` | 5 | 2.1 s | The last program's exit code, 1 for PowerShell's own error, in the exit file (a quote in its path too). |
| `test_platform.py` | `test_make_shortcut_writes_a_link` |  | 0.5 s | Make shortcut writes a link. |
| `test_platform.py` | `test_private_writes_the_users_folders_by_their_variable` |  |  | The privacy rule (owner, 29-10-2026: a folder on the screen showed the user's name): the user's folders as %LOCALAPPDATA%, %APPDATA% and %USERPROFILE% on Windows, ~ elsewhere, wherever they are in the text. |
| `test_platform.py` | `test_steam_starts_outside_the_apps_bundle` |  |  | A frozen app's DLL directory and PATH point at its _internal folder, and a program it starts inherits both (the owner's Ally, 30-10-2026: Steam started by a game manager never ran): taken away while Steam or an emulator starts, put back after. |
| `test_platform.py` | `test_a_started_program_never_sees_the_controller_readers_sdl_variables` |  |  | SDL_VIDEODRIVER=dummy, the app's controller reader's, kept Steam (SDL3) from making its login window, so it never signed in (the owner's Ally, 30-10-2026): gone while Steam or an emulator starts, in a release and from the checkout, and back for the app's own reader after. |
| `test_platform.py` | `test_a_program_started_outside_the_bundle_misses_its_dlls` |  | 0.1 s | Windows itself: a child process finds a DLL by name in its parent's DLL directory, and not when it starts within outside_bundle(). |
| `test_platform.py` | `test_the_touch_keyboard_is_windows_only_and_needs_its_host` |  |  | R3's touch keyboard (owner, 31-10-2026): elsewhere, or on a Windows without TabTip.exe, an OSError that says why; the host is started with Windows' shell. |
| `test_platform.py` | `test_a_window_and_its_monitor_as_windows_has_them` |  |  | window_rect, monitor_rect and fill_monitor, as WindowManager places a window, and built_in_screens, the device's own screen by its connection (owner, 07-11-2026): Windows' own answers; elsewhere an OSError that says why. |
| `test_play.py` | `test_view_lb_and_rb_held_close_the_emulator` |  |  | One way out of every game (owner, 30-10-2026): View, LB and RB held together for two seconds ask the emulator's windows to close; a shorter hold does nothing of ours. |
| `test_play.py` | `test_view_and_menu_alone_are_left_to_the_system` |  |  | View and Menu are Windows' and Steam's guide button (owner, 30-10-2026: they opened their overlays over the game, whose focus they took): held, they close nothing; the play mode's chord is View, LB and RB. |
| `test_play.py` | `test_an_emulator_that_does_not_close_is_ended` |  |  | An emulator that does not close is ended. |
| `test_play.py` | `test_an_unplugged_pad_lets_go_of_the_buttons` |  |  | An unplugged pad lets go of the buttons. |
| `test_play.py` | `test_without_a_controller_reader_the_game_still_runs` |  |  | Without a controller reader the game still runs. |
| `test_play.py` | `test_the_launcher_of_a_release_and_of_the_checkout` |  |  | A release's shortcut starts the app's own program with --play; from the checkout, its run.ps1 in a hidden PowerShell window (Steam cannot set PYTHONPATH). |
| `test_play.py` | `test_close_windows_closes_a_real_window` |  | 0.3 s | WM_CLOSE to the windows of a process and its children: a Tk window (as an emulator's) closes as on Alt+F4. |
| `test_play.py` | `test_an_emulator_that_asks_before_it_quits_is_answered` |  |  | shadPS4 asks "Are you sure you want to quit?" after a close (the owner's Ally, 30-10-2026): a second later, while it still runs, Enter answers it, once; it then ends as on its own Quit. |
| `test_play.py` | `test_only_the_main_window_is_closed` |  | 0.8 s | Steam's overlay has windows in the game's process: a close goes to the main window alone, not to a tool window beside it (as the overlay's). |
| `test_play.py` | `test_a_game_no_longer_there_is_missing` |  |  | A game renamed, moved or deleted after it was put in Steam (owner, 01-11-2026): the play mode shows core's gone screen instead of starting the emulator. |
| `test_play.py` | `test_a_notice_says_the_game_closes_before_it_is_closed` |  |  | Owner, 05-11-2026: show that the game is being quit. |
| `test_play.py` | `test_a_notice_that_cannot_show_never_stops_the_close` |  |  | A notice that cannot show never stops the close. |
| `test_play.py` | `test_the_emulators_windows_are_seen_to_every_half_second_until_the_quit` |  |  | What an emulator's windows need while the game runs (owner, 05-11-2026: Vita3K's library window minimized): windows() every WINDOWS_EVERY seconds with its process, what it says it did logged once, never after the quit. |
| `test_play.py` | `test_windows_that_fail_let_the_game_run` |  |  | Windows that fail let the game run. |
| `test_portable.py` | `test_the_sizes_follow_the_screen` |  |  | The mock-up is 1280 x 720: the Ally's screen at 150 % is that, a TV at 125 % is 1536 x 864 (1.2 times). |
| `test_portable.py` | `test_a_focused_card_is_raised_with_an_amber_edge_and_glow` |  | 0.1 s | A focused card is raised with an amber edge and glow. |
| `test_portable.py` | `test_a_focused_pill_is_dimmed` |  |  | A focused pill is dimmed. |
| `test_portable.py` | `test_the_d_pad_moves_to_the_nearest_one` |  |  | The d pad moves to the nearest one. |
| `test_portable.py` | `test_nearest_goes_straight_before_sideways` |  |  | Nearest goes straight before sideways. |
| `test_portable.py` | `test_a_and_b_and_a_pages_own_buttons` |  |  | A and b and a pages own buttons. |
| `test_portable.py` | `test_the_controller_counts_only_while_the_window_is_active` |  |  | The controller counts only while the window is active. |
| `test_portable.py` | `test_the_keyboard_and_touch` |  |  | The keyboard and touch. |
| `test_portable.py` | `test_the_legend_has_no_amber_glyph` |  |  | A, the amber one, is on the page's main pill; the legend shows the buttons that have none. |
| `test_portable.py` | `test_a_tap_on_a_legend_entry_does_what_its_button_does` |  |  | The bottom row is for actions (owner, 29-10-2026): an entry tapped runs the window's handler for its button, B its back, and the same entries set again leave the row as it is (a page refreshes while it downloads). |
| `test_portable.py` | `test_an_icon_pill_shows_its_focus_in_amber` |  |  | Dimmed as a pill is, it was hard to see which icon was active (owner, 29-10-2026): with the focus, the ring and the sign are amber. |
| `test_portable.py` | `test_tabs_step_round_and_tell_their_change` |  |  | The portal's tabs are core's (29-10-2026, for a page's parts too): LB and RB step round, a tap selects, the selected one is amber. |
| `test_portable.py` | `test_the_header` |  |  | The header. |
| `test_portable.py` | `test_every_pill_is_the_same` |  |  | One kind of pill everywhere (owner, 29-10-2026): amber with dark text, the glyph's letter amber on dark, the same height and minimum width with a button or without one (touch only); disabled it is gray. |
| `test_portable.py` | `test_hover_dims_a_pill_as_the_focus_does` |  |  | Hover dims a pill as the focus does. |
| `test_portable.py` | `test_a_row_is_a_row_and_pills_sit_at_the_bottom_right` |  |  | A row is a row and pills sit at the bottom right. |
| `test_portable.py` | `test_the_pane_with_the_focus_reads_as_one_with_its_card` |  |  | Where you are (owner, 29-10-2026): the focus in a pane gives it the amber edge and glow, and its card keeps the edge without the glow; back on the cards, the pane is plain again. |
| `test_portable.py` | `test_a_switch_inside_a_switch_leaves_one_page_visible` |  |  | The text of one pane on another (owner, 29-10-2026, seen in PCSX2 Manager and PPSSPP Manager): a switch away from the page with the focus hands the focus to a card, whose own pane is switched to in that moment, inside the first switch; QStackedLayout then left both pages visible, the see-through one over the other. |
| `test_portable.py` | `test_the_info_pill_shows_its_text_over_the_window` |  |  | More text than fits goes behind an "i" (owner, 28-10-2026): Menu or a tap opens it, A, B, Menu or Escape closes it, and the focus goes back where it was. |
| `test_portable.py` | `test_glass_lets_a_wallpaper_shine_through` |  |  | A window with a wallpaper makes its cards and panes see-through (owner, 28-10-2026); a focused card stays solid, so its amber glow does not tint it, and an InfoPopup's panel stays solid to read. |
| `test_portable.py` | `test_a_pinned_scale_is_kept_by_a_window` |  |  | A pinned scale is kept by a window. |
| `test_portable.py` | `test_the_wallpaper_is_the_suites` |  |  | Every window of a suite shows the wallpaper unless the suite switched it off (owner, 29-10-2026: "available throughout the suite"); a window of no suite shows none. |
| `test_portable.py` | `test_the_focused_row_is_raised_with_an_amber_edge` |  |  | In a list the row with the focus stands out (owner, 29-10-2026): lighter, with the amber edge. |
| `test_portable.py` | `test_a_pane_in_a_stack_glows_on_the_stack` |  |  | The stack is as big as its pane: on the pane, the glow would be cut off at the stack's edges. |
| `test_portable.py` | `test_a_glyph_paints_a_circle_not_a_square` |  |  | On the Ally a QLabel's stylesheet border-radius showed a black square (owner, 29-10-2026): Glyph paints its circle itself, so its corners stay clear. |
| `test_portable.py` | `test_a_popup_holds_pills_and_keeps_the_focus` |  |  | A popup with controls (owner, 29-10-2026): the d-pad moves between its pills and Close only, A presses the focused one, B closes it and the focus goes back. |
| `test_portable.py` | `test_a_long_popup_text_scrolls` |  |  | A long information text was cut off (owner, 29-10-2026): the popup's text is at most part of the window high (owner, 30-10-2026: 0.7 of it and 900 wide, since half by 640 was cramped), the panel inside the window, and the d-pad's up and down scroll it. |
| `test_portable.py` | `test_a_popup_text_is_as_high_as_it_needs` | 2 | 0.1 s | The text box stayed four lines high with the window's room to spare (owner's Ally, 30-10-2026: Your games' information, whose "[PS4] <title>" a label's measure took for HTML): a text shows whole when it fits in 0.7 of the window, and a short one has no scroll bar. |
| `test_portable.py` | `test_a_popup_legend_names_its_actions` |  |  | A popup legend names its actions. |
| `test_portable.py` | `test_a_card_shows_a_red_dot_for_an_update` |  |  | The portal's tile of an app with an update shows a red dot (owner, 29-10-2026). |
| `test_portable.py` | `test_two_lines_of_a_card_100_high_are_not_cut_off` |  |  | The managers' cards are 100 high in a column 460 wide: a line of text that wraps keeps its second line whole, a g or a p included (owner, 01-11-2026: cut off at the bottom). |
| `test_portable.py` | `test_the_suite_sound_switch` |  |  | The suite sound switch. |
| `test_portable.py` | `test_the_light_icon_is_drawn_as_the_info_icon` |  |  | The light icon is drawn as the info icon. |
| `test_portable.py` | `test_closing_a_popup_gives_the_focus_back_before_it_hides` |  |  | Hidden while a pill in it had the focus, Qt handed the focus to the first card, which showed its own pane. |
| `test_portable.py` | `test_b_goes_back_view_exits_and_menu_shows_the_information` |  |  | Every window's buttons (owner, 29-10-2026: "Close" on B was not clear): B in a pane goes back to its card and does nothing on a card; View is Exit; Menu opens the information icon of the pane that shows (and closes it again). |
| `test_portable.py` | `test_the_focus_stays_in_the_pane_until_b` |  |  | Working in a pane, the d-pad stays in it (owner, 29-10-2026: at the top or bottom of a list the focus jumped back to the cards); only B goes back to the card. |
| `test_portable.py` | `test_the_wallpaper_dropped_in_the_suites_folder_and_its_transparency` |  | 0.2 s | Which wallpaper (owner, 30-10-2026): a picture in the suite's wallpaper folder that follows PICTURE_RULES, kept for every app of the suite; the suite's own while none is chosen or the chosen one is gone; the transparency in %, SHADE's while none is set. |
| `test_portable.py` | `test_a_full_screen_window_is_never_taller_than_its_screen` |  |  | Wrapped text makes Qt take the layout's minimum height at the window's narrowest width, and a stack's from its hidden pages too: without the screen sizing the window, the portal was 1920 x 1099 on a 1080p TV (owner, 31-10-2026). |
| `test_portable.py` | `test_the_screen_an_app_was_moved_to_is_kept_for_the_suite` |  |  | Moved to another screen, the suite's apps open there from then on, while there is one (owner, 31-10-2026), kept as the device's own screen or another one and named so, never by a screen's name (owner, 07-11-2026: hardware changes): the device's own is the one Windows reports built in, else the main display. |
| `test_portable.py` | `test_on_a_screen_of_another_size_the_app_starts_again_once_free` |  |  | On a screen of another size the app starts again once free. |
| `test_portable.py` | `test_a_full_screen_window_is_put_back_on_its_monitor` |  |  | Moved or resized from outside (a display switch, a title bar), the window goes back on Windows' rectangle of its monitor, as WindowManager does, and full screen to Qt again; at most FIT_TRIES times in a row, afresh once the screens change (owner, 07-11-2026: the portal's bottom row cut off on the TV). |
| `test_portable.py` | `test_a_full_screen_window_takes_its_height_from_the_screen_not_its_content` |  |  | Qt holds a window that is not full screen to its layout's height for its width: after a move from outside the portal was 1536 x 888 on a 1536 x 864 TV (owner, 07-11-2026). |
| `test_portable.py` | `test_a_screen_that_changes_size_under_the_window_starts_the_app_again` |  |  | Its own screen made another size (a display switch, another resolution or scaling): Qt's screenChanged says nothing, so the window follows its screen's size and starts again sized for it. |
| `test_portable.py` | `test_the_restart_waits_for_this_app_then_starts_its_command_again` |  |  | The restart waits for this app then starts its command again. |
| `test_portable.py` | `test_an_app_started_again_takes_the_front` |  |  | Started again on another screen (RESTARTED), the window takes the front as the controller starts: the one before allowed it (allow_foreground before the restart), and the controller counts in the active window only (owner, 05-11-2026: the portal did not answer it after Play on the TV). |
| `test_portable.py` | `test_the_legend_shows_a_keyboard_shortcut_as_key_caps` |  |  | A keyboard shortcut at the legend's left (owner, 31-10-2026: "with icons, not a long line of text"): what it does, then its keys as key caps, "+" and "/" written between them; the same again builds nothing new. |
| `test_portable.py` | `test_r3_shows_windows_touch_keyboard` |  |  | R3 (owner, 31-10-2026): Windows' touch keyboard, its host started first when it does not answer, asked again until it opens; when it cannot, a popup says why. |
| `test_portable.py` | `test_a_pane_says_with_a_symbol_and_the_words_are_behind_info` |  |  | No sentences in a window (owner, 27-12-2026): the status first, then what the pane is about, then its text. |
| `test_portable.py` | `test_a_problem_opens_a_box_by_itself` |  |  | A problem opens a box by itself. |
| `test_portable.py` | `test_a_button_works_through_the_box_of_a_problem` |  |  | The words name the button that helps (the X button picks a file): it closes the box and acts; A only closes it. |
| `test_portable.py` | `test_a_card_has_a_symbol_and_its_state` |  |  | A card has a symbol and its state. |
| `test_portable.py` | `test_every_symbol_draws` |  |  | Every symbol draws. |
| `test_power.py` | `test_the_status` |  |  | The status. |
| `test_power.py` | `test_the_text` |  |  | The text. |
| `test_power.py` | `test_off_windows_there_is_none` |  |  | Off windows there is none. |
| `test_power.py` | `test_the_status_clock` |  |  | The header's date and time after the battery (owner, 28-10-2026): "Monday 27/10/2026", "17:04". |
| `test_power.py` | `test_the_status_clock_with_the_portals_settings` |  |  | Seconds, 12 hours with AM and PM, and the zone: Amsterdam time (CET, CEST from the last Sunday of March to the last Sunday of October, at 01:00 UTC) or UTC, its name after the time (owner, 06-11-2026). |
| `test_renamed.py` | `test_a_game_is_its_code_else_its_size` |  |  | A game is its code else its size. |
| `test_renamed.py` | `test_the_games_in_steam_are_kept_and_the_ones_no_longer_in_steam_forgotten` |  |  | The games in steam are kept and the ones no longer in steam forgotten. |
| `test_renamed.py` | `test_a_game_found_again_takes_the_mark_when_it_is_the_only_match` |  |  | A game found again takes the mark when it is the only match. |
| `test_sensors.py` | `test_values_from_a_bc250` |  | 0.1 s | Values from a bc250. |
| `test_sensors.py` | `test_cpu_load_over_two_readings` |  | 0.1 s | Cpu load over two readings. |
| `test_sensors.py` | `test_gpu_load_needs_the_governors_patch` | 5 | 0.3 s | Gpu load needs the governors patch. |
| `test_sensors.py` | `test_gpu_load_wrong_table_format` |  | 0.1 s | Gpu load wrong table format. |
| `test_sensors.py` | `test_network_and_disk_rates` |  | 0.1 s | Network and disk rates. |
| `test_sensors.py` | `test_counters_that_go_back_give_none` |  | 0.1 s | Counters that go back give none. |
| `test_sensors.py` | `test_fastest_fan_first_and_unlabelled_fans` |  | 0.1 s | Fastest fan first and unlabelled fans. |
| `test_sensors.py` | `test_power_average_when_there_is_no_power_input` |  | 0.1 s | Power average when there is no power input. |
| `test_sensors.py` | `test_governor_errors_give_none` |  | 0.1 s | Governor errors give none. |
| `test_sensors.py` | `test_missing_sources_give_none` |  | 0.1 s | Missing sources give none. |
| `test_sensors.py` | `test_garbage_is_ignored` |  | 0.1 s | Garbage is ignored. |
| `test_sensors.py` | `test_one_network_interface` |  | 0.1 s | One network interface. |
| `test_settings.py` | `test_native_file_matches_old_location` |  |  | Native file matches old location. |
| `test_settings.py` | `test_ini_and_org_override` |  |  | Ini and org override. |
| `test_settings.py` | `test_geometry_round_trip` |  |  | Geometry round trip. |
| `test_settings.py` | `test_store_types_and_change_signal` |  |  | Store types and change signal. |
| `test_settings_page.py` | `test_the_boxes_the_values_and_a_change` |  |  | The boxes the values and a change. |
| `test_settings_page.py` | `test_a_value_the_app_does_not_offer_is_shown_as_it_is` |  |  | A value the app does not offer is shown as it is. |
| `test_settings_page.py` | `test_nothing_is_written_while_the_emulator_runs_or_the_file_refuses` |  |  | Nothing is written while the emulator runs or the file refuses. |
| `test_settings_page.py` | `test_the_window_holds_the_page` |  |  | The window holds the page. |
| `test_sharing.py` | `test_private_things_get_a_word` |  |  | Private things get a word. |
| `test_sharing.py` | `test_what_a_developer_needs_stays` |  |  | What a developer needs stays. |
| `test_sharing.py` | `test_a_name_that_tells_nothing_stays` |  |  | A name that tells nothing stays. |
| `test_sound.py` | `test_the_volume_bazzite_remembers` |  |  | A line per stream, the volume and mute as JSON; a space in an application's name is a backslash and an s. |
| `test_sound.py` | `test_the_state_home` |  |  | The state home. |
| `test_sound.py` | `test_the_words` |  |  | The words. |
| `test_sound.py` | `test_unmute_without_a_stream_playing` |  |  | No stream of the emulator plays: a silent one is opened under its name (WirePlumber gives it the remembered mute), unmuted with pactl, and WirePlumber's stored value read back (the way proved on the board, 24-10-2026: 2 s from muted to stored unmuted). |
| `test_sound.py` | `test_unmute_the_stream_that_plays` |  |  | Unmute the stream that plays. |
| `test_sound.py` | `test_unmute_says_what_went_wrong` |  |  | Unmute says what went wrong. |
| `test_sound_output.py` | `test_the_default_output_is_read_by_its_kind_never_its_name` |  |  | Windows' own answer on Windows (a runner may have no sound output, None, or no sound service, an OSError that says so); elsewhere an OSError that says why (owner, 07-11-2026: the kind, PC speakers or Other screen, never a device's name). |
| `test_sound_output.py` | `test_each_kind_has_the_suites_name` |  |  | Each kind has the suites name. |
| `test_steam.py` | `test_the_binary_format_by_hand` |  |  | The binary format by hand. |
| `test_steam.py` | `test_the_entry_and_its_appid` |  |  | The entry and its appid. |
| `test_steam.py` | `test_the_shortcut_icon_is_the_png_beside_a_webp_icon` |  |  | The shortcut icon is the png beside a webp icon. |
| `test_steam.py` | `test_several_shortcuts_in_one_write` |  |  | Several shortcuts in one write. |
| `test_steam.py` | `test_update_keeps_the_play_time_and_remove_takes_the_artwork` |  |  | Update keeps the play time and remove takes the artwork. |
| `test_steam.py` | `test_a_shortcut_of_another_program_taken_out_takes_its_artwork` |  |  | A shortcut made before a game manager's play mode starts the emulator itself, so its number is another's than the change that takes it out (30-10-2026): the artwork under the number it has goes. |
| `test_steam.py` | `test_a_rename_keeps_artwork_whose_number_is_taken_again` |  |  | Two shortcuts that swap names: each number is in use after the change, so no artwork goes. |
| `test_steam.py` | `test_no_users_and_a_damaged_file` |  |  | No users and a damaged file. |
| `test_steam.py` | `test_find_steam` |  |  | Find steam. |
| `test_steam.py` | `test_closed_for_a_change_and_started_again` |  |  | Closed for a change and started again. |
| `test_steam.py` | `test_steam_that_does_not_close_changes_nothing` |  |  | Steam that does not close changes nothing. |
| `test_steam.py` | `test_steam_running_reads_process_names` |  |  | Steam running reads process names. |
| `test_steam.py` | `test_game_mode` |  |  | Game mode. |
| `test_steam.py` | `test_linux_closes_steam_with_its_own_command` |  |  | Linux closes steam with its own command. |
| `test_steam.py` | `test_steam_on_windows` |  |  | Windows (the Windows Portable Suite's PCSX2 Manager, 29-10-2026): Steam's folder from its registry key, its own steam.exe to close and start it, steam.exe in the process list. |
| `test_steam.py` | `test_installed_is_steams_program` |  |  | The portal's RT Steam shows only where Steam's program is (owner, 30-10-2026). |
| `test_steam.py` | `test_steams_folder_has_its_name_as_on_the_disk` |  |  | The registry names Steam's folder in lower case, and a steam.exe started by that name never signed in (the owner's Ally, 30-10-2026): the folder as it is on the disk, also where the key is missing. |
| `test_steam.py` | `test_windows_process_list_finds_this_python` |  |  | Windows process list finds this python. |
| `test_steam.py` | `test_a_shortcut_is_started_by_its_game_id` |  |  | A game started from its manager goes through Steam (owner, 29-10-2026): steam://rungameid/ with the shortcut's appid in the high half. |
| `test_steam.py` | `test_on_windows_a_steam_not_running_is_started_plainly_first` |  |  | A steam:// address as Steam's first command never signed in (the owner's Ally, 30-10-2026): a Steam that does not run is started as a plain steam.exe, and the address follows once it is signed in; a running one gets it at once. |
| `test_steam.py` | `test_signed_in_reads_the_registry_without_failing` |  |  | Signed in reads the registry without failing. |
| `test_steam_art.py` | `test_steams_sizes_and_the_icon_as_logo` |  | 0.4 s | Steams sizes and the icon as logo. |
| `test_steam_art.py` | `test_a_webp_icon_is_the_logo_as_png` |  | 0.3 s | Steam's grid files are PNG: an app's WebP icon goes in as PNG, the same picture. |
| `test_steam_art.py` | `test_the_background_takes_the_icons_colour` |  | 0.6 s | The background takes the icons colour. |
| `test_steam_art.py` | `test_a_long_title_fits` |  | 0.3 s | A long title fits. |
| `test_steam_art.py` | `test_without_the_icon` |  | 0.3 s | Without the icon. |
| `test_text.py` | `test_fmt_numbered_and_reordered` |  |  | Fmt numbered and reordered. |
| `test_text.py` | `test_fmt_single_pass_and_out_of_range` |  |  | Fmt single pass and out of range. |
| `test_text.py` | `test_fill_only_known_names` |  |  | Fill only known names. |
| `test_text.py` | `test_fill_single_pass` |  |  | Fill single pass. |
| `test_text.py` | `test_plain_tooltip_escapes` |  |  | Plain tooltip escapes. |
| `test_text.py` | `test_window_title` |  |  | Window title. |
| `test_theme.py` | `test_the_default_is_gunmetal` |  |  | The default is gunmetal. |
| `test_theme.py` | `test_a_chosen_theme_is_kept` |  |  | A chosen theme is kept. |
| `test_theme.py` | `test_an_unknown_theme_is_the_default` |  |  | An unknown theme is the default. |
| `test_theme.py` | `test_three_themes` |  |  | Three themes. |
| `test_theme.py` | `test_the_file_follows_xdg_config_home` |  |  | The file follows xdg config home. |
| `test_theme.py` | `test_apply_theme` | 3 | 0.1 s | Apply theme. |
| `test_theme.py` | `test_surface_style` |  |  | Surface style. |
| `test_theme.py` | `test_muted_lies_between_text_and_window` | 3 |  | Muted lies between text and window. |
| `test_theme.py` | `test_hover_focus_and_chosen_borders_are_silver` |  |  | Every border under the mouse, with the focus or on the chosen tab is silver (owner, 05-11-2026), a darker silver on the light theme, never the accent; a theme without an outline of its own (Nexus's) keeps its accent. |
| `test_updates.py` | `test_repo_slug` |  |  | Repo slug. |
| `test_updates.py` | `test_version_tuple` |  |  | Version tuple. |
| `test_updates.py` | `test_latest_without_prefix_uses_latest_endpoint` |  |  | Latest without prefix uses latest endpoint. |
| `test_updates.py` | `test_prefix_picks_this_apps_newest_release` |  |  | Prefix picks this apps newest release. |
| `test_updates.py` | `test_prefix_without_match` |  |  | Prefix without match. |
| `test_updates.py` | `test_prefix_follows_pages_until_found` |  |  | Prefix follows pages until found. |
| `test_updates.py` | `test_prefix_stops_at_the_last_page` |  |  | Prefix stops at the last page. |
| `test_updates.py` | `test_prefix_gives_up_after_max_pages` |  |  | Prefix gives up after max pages. |
| `test_updates.py` | `test_errors_never_raise` | 2 |  | Errors never raise. |
| `test_updates.py` | `test_unexpected_tag` |  |  | Unexpected tag. |
| `test_updates.py` | `test_status` | 4 |  | Status. |
| `test_updates.py` | `test_checker_runs_job_off_thread` |  |  | Checker runs job off thread. |
| `test_widgets.py` | `test_status_pill_colours` |  |  | The theme's surface; the state a colored left edge, the edge's color for neutral. |
| `test_widgets.py` | `test_status_text_colours` |  |  | Status text colours. |
| `test_widgets.py` | `test_metric_box` |  |  | Metric box. |
| `test_widgets.py` | `test_pill_is_a_metric_box_that_clicks` |  |  | A click, Enter or Space emits clicked; the silver outline under the mouse or the keyboard focus. |
| `test_widgets.py` | `test_a_pill_that_cannot_be_clicked_looks_muted` |  |  | Only a disabled pill's text is muted (a rule on the pill's own state would mute every pill: Qt ignores an ancestor's pseudo-state); enabled again, it is bright again. |
| `test_widgets.py` | `test_same_width_follows_the_widest` |  |  | Same width follows the widest. |
| `test_widgets.py` | `test_set_button_active_keeps_height` |  |  | Set button active keeps height. |
| `test_widgets.py` | `test_accent_button` |  |  | Accent button. |
| `test_widgets.py` | `test_terminal_follows_end_only_when_at_end` |  |  | Terminal follows end only when at end. |
| `test_widgets.py` | `test_text_dialog` |  |  | Text dialog. |
| `test_widgets.py` | `test_tooltip_follows_window_and_survives_its_deletion` |  |  | Tooltip follows window and survives its deletion. |
| `test_widgets.py` | `test_long_tooltip_wraps` |  |  | Long tooltip wraps. |
| `test_widgets.py` | `test_tooltip_border_is_the_outline` |  |  | Framed in the theme's outline, silver in the suite's themes, not the accent (owner, 07-11-2026); a theme without an outline of its own (Nexus's) keeps its accent. |
| `test_widgets.py` | `test_tooltip_never_covers_the_cursor` |  |  | Tooltip never covers the cursor. |
| `test_widgets.py` | `test_tooltip_lets_clicks_through` |  |  | Tooltip lets clicks through. |
| `test_widgets.py` | `test_item_view_tooltip_text` |  |  | Item view tooltip text. |
| `test_widgets.py` | `test_tab_tooltip_text` |  |  | A tab's tooltip (setTabToolTip) in the rounded style too (owner, 26-10-2026: the portal's tabs showed Qt's plain one); between the tabs the bar's own, or nothing. |
| `test_widgets.py` | `test_tooltip_filter_is_removed_when_the_app_quits` |  |  | Tooltip filter is removed when the app quits. |
| `test_widgets.py` | `test_tooltip_filter_is_removed_by_uninstall` |  |  | The test sessions' teardown (conftest.py): the app's filter off, so it sees no more events. |
| `test_widgets.py` | `test_manual_tooltip_uses_installed_instance` |  |  | Manual tooltip uses installed instance. |
| `test_widgets.py` | `test_app_header_layout` |  |  | Icon at 96 px spanning the title row (name, version, states, actions) and the second row. |
| `test_widgets.py` | `test_app_header_title_lines_up_with_the_second_row` |  |  | The title's text starts where the second row's does: no padding pushes it to the right. |
| `test_widgets.py` | `test_a_wrapped_labels_minimum_height_follows_its_width` |  |  | A plain wrapped QLabel reports one line as its minimum, whatever it wraps to; a WrappedLabel reports the lines it needs at its width (owner, 24-10-2026: the Settings tab squeezed under a three-line introduction). |
| `test_widgets.py` | `test_an_apps_own_theme` |  |  | An app that is not a suite's (Nexus Releases) draws the widgets with its own theme: the surfaces, the muted text and the accent follow set_theme(), and create_app(theme=) sets it (owner, 26-10-2026: a Nexus app takes Nexus's design). |
| `test_widgets.py` | `test_info_button_opens_its_text_below_it` |  |  | The info symbol (owner, 01-11-2026): a click opens the text in a popup that stays; links work in it. |
| `test_wifi.py` | `test_module_tables` |  |  | Module tables. (Skipped here.) |
| `test_wifi.py` | `test_no_adapter_on_the_board` |  |  | No adapter on the board. (Skipped here.) |
| `test_wifi.py` | `test_the_owners_stick_in_storage_mode` |  |  | The owners stick in storage mode. (Skipped here.) |
| `test_wifi.py` | `test_the_owners_stick_in_wifi_mode` |  |  | The owners stick in wifi mode. (Skipped here.) |
| `test_wifi.py` | `test_the_aic_stick_without_a_driver` |  |  | The aic stick without a driver. (Skipped here.) |
| `test_wifi.py` | `test_a_realtek_stick_on_the_kernels_driver` |  |  | A realtek stick on the kernels driver. (Skipped here.) |
| `test_wifi.py` | `test_a_driver_that_is_not_loaded` |  |  | A driver that is not loaded. (Skipped here.) |
| `test_wifi.py` | `test_missing_firmware_and_no_interface` |  |  | Missing firmware and no interface. (Skipped here.) |
| `test_wifi.py` | `test_rfkill` |  |  | Rfkill. (Skipped here.) |
| `test_wifi.py` | `test_a_stick_no_driver_claims` |  |  | A stick no driver claims. (Skipped here.) |
| `test_wifi.py` | `test_a_stick_in_its_driver_disk_mode` |  |  | A stick in its driver disk mode. (Skipped here.) |
| `test_wifi.py` | `test_an_intel_pcie_card` |  |  | An intel pcie card. (Skipped here.) |
| `test_wifi.py` | `test_link_and_band` |  |  | Link and band. (Skipped here.) |
| `test_wifi.py` | `test_runs_with_the_system_python_in_isolated_mode` |  |  | BC-250 Bazzite Test runs it as root with python3 -I -B and only the standard library: no Qt. (Skipped here.) |
| `test_xbox.py` | `test_an_app_is_added_once_beside_the_others` |  |  | An app is added once beside the others. |
| `test_xbox.py` | `test_an_app_is_removed_and_the_others_kept` |  |  | The portal's XBOX menu row takes the suite out again (owner, 30-10-2026): only its entry goes, the file backed up, the XBOX app closed while it changes; not there, nothing is written. |
| `test_xbox.py` | `test_the_first_app_makes_the_file` |  |  | No file yet (nothing added by hand), or an empty one: the shape the XBOX app writes. |
| `test_xbox.py` | `test_a_file_in_another_shape_is_never_written` | 3 |  | A file in another shape is never written. |
| `test_xbox.py` | `test_the_xbox_app_is_closed_while_the_file_changes_and_started_again` |  |  | The xbox app is closed while the file changes and started again. |
| `test_xbox.py` | `test_without_the_xbox_app` |  |  | Without the xbox app. |

## dev/dash

55 tests in 6 files, 12.9 s in a local run.

| File | Test | Cases | Time | What it checks |
|---|---|---|---|---|
| `test_bigview.py` | `test_the_scale_follows_the_height_as_the_portals` |  |  | The scale follows the height as the portals. |
| `test_icons.py` | `test_a_suite_with_category_icons_is_told_apart` |  |  | A suite with category icons is told apart. |
| `test_icons.py` | `test_whole_set_runs_first_then_each_size_in_order` |  |  | Whole set runs first then each size in order. |
| `test_icons.py` | `test_icon_names_match_the_nexus_tool` |  |  | Icon names match the nexus tool. |
| `test_icons.py` | `test_dialog_runs_the_conversions_and_shows_their_output` |  |  | Dialog runs the conversions and shows their output. |
| `test_icons.py` | `test_dialog_stops_at_the_first_failure` |  |  | Dialog stops at the first failure. |
| `test_icons.py` | `test_dialog_on_a_suite_without_category_icons_is_greyed_out` |  |  | Dialog on a suite without category icons is greyed out. |
| `test_icons.py` | `test_dialog_converts_real_images_in_a_copy_of_the_icons` |  | 0.6 s | The whole way, with the suite's own tool on a copy of its icons (PNG at every size) and the apps' copies. |
| `test_local.py` | `test_launch_targets` |  |  | Launch targets. |
| `test_local.py` | `test_changes_board_follows_the_manifest` |  |  | Changes board follows the manifest. |
| `test_local.py` | `test_portal_target` |  |  | Portal target. |
| `test_local.py` | `test_this_checkouts_portal` |  |  | This checkouts portal. |
| `test_local.py` | `test_docs_target` |  |  | Docs target. |
| `test_local.py` | `test_docs_target_on_the_network` |  |  | Docs target on the network. |
| `test_local.py` | `test_network_addresses_leave_out_loopback` |  |  | Network addresses leave out loopback. |
| `test_local.py` | `test_the_portal_is_the_first_icon_then_the_apps_then_the_wiki` |  | 0.1 s | The portal is the first icon then the apps then the wiki. |
| `test_local.py` | `test_a_click_runs_an_app_from_the_checkout` |  | 0.1 s | A click runs an app from the checkout. |
| `test_local.py` | `test_an_open_portal_is_warned_about_and_not_started_again` |  | 0.1 s | An open portal is warned about and not started again. |
| `test_local.py` | `test_a_wiki_is_served_and_opens_once_it_is_up` |  | 0.1 s | A wiki is served and opens once it is up. |
| `test_local.py` | `test_the_wiki_on_the_network` |  | 0.1 s | The wiki on the network. |
| `test_local.py` | `test_start_local_keeps_the_output_in_a_log` |  | 0.1 s | Start local keeps the output in a log. |
| `test_local.py` | `test_instance_running_sees_a_listening_app_and_does_not_disturb_it` |  |  | Instance running sees a listening app and does not disturb it. |
| `test_local.py` | `test_this_checkouts_suite_has_its_apps_and_wiki` |  | 0.2 s | This checkouts suite has its apps and wiki. |
| `test_main_window.py` | `test_the_icons_are_nexus_at_512_and_128_px` |  |  | The icons are nexus at 512 and 128 px. |
| `test_main_window.py` | `test_the_checkout_is_the_suite_with_its_development_apps` |  |  | The checkout is the suite with its development apps. |
| `test_main_window.py` | `test_the_window_lists_the_apps_then_the_suites_tools` |  | 0.2 s | The window lists the apps then the suites tools. |
| `test_main_window.py` | `test_an_app_without_run_ps1_is_off` |  | 0.1 s | An app starts with its run.ps1: one without it is off and says so. |
| `test_main_window.py` | `test_a_click_on_an_app_starts_it_and_says_so` |  | 0.2 s | A click on an app starts it and says so. |
| `test_main_window.py` | `test_a_click_on_a_tool_opens_its_dialog_on_the_suite` |  | 0.2 s | A click on a tool opens its dialog on the suite. |
| `test_main_window.py` | `test_a_checkout_without_tools_or_apps` |  | 0.1 s | A checkout without tools or apps. |
| `test_main_window.py` | `test_start_runs_the_apps_script_in_its_folder_with_a_log` |  | 0.4 s | The script really runs: PowerShell started without a console (DETACHED_PROCESS) quit at once with code 0. |
| `test_main_window.py` | `test_the_logs_are_in_the_dashboards_folder` |  |  | %LOCALAPPDATA%\nexus-dashboard. |
| `test_main_window.py` | `test_a_second_launch_opens_no_window` |  | 0.1 s | A double-click on the Desktop icon starts the app twice: the second launch hands over to the first. |
| `test_main_window.py` | `test_the_view_is_the_portals_big_picture` |  | 0.4 s | The view is the portals big picture. |
| `test_main_window.py` | `test_a_tile_is_as_high_as_what_its_tab_shows` |  | 0.5 s | A tile is as high as what its tab shows. |
| `test_main_window.py` | `test_a_name_has_one_line_on_its_tile` |  | 0.2 s | A name has one line on its tile. |
| `test_main_window.py` | `test_the_keys_move_the_focus_and_change_the_tab` |  | 0.2 s | The keys move the focus and change the tab. |
| `test_main_window.py` | `test_minimize_and_close_are_the_portals_symbols` |  | 0.4 s | Minimize and close are the portals symbols. |
| `test_main_window.py` | `test_a_short_name_drops_what_the_icon_says` |  |  | A short name drops what the icon says. |
| `test_replace.py` | `test_nobody_open` |  |  | Nobody open. |
| `test_replace.py` | `test_the_open_window_closes_when_asked_and_only_then` |  | 0.1 s | The open window closes when asked and only then. |
| `test_replace.py` | `test_a_dashboard_that_does_not_answer_is_ended` |  | 1.0 s | A dashboard that does not answer is ended. |
| `test_tours.py` | `test_every_program_of_the_manifest_once_in_its_order` |  |  | Every program of the manifest once in its order. |
| `test_tours.py` | `test_an_app_the_manifest_does_not_list_comes_after_with_its_own_name` |  |  | tools/app_tour.py also takes an app's folder under apps/: an app not pinned yet has a tour too. |
| `test_tours.py` | `test_the_commands_carry_the_options` |  |  | The commands carry the options. |
| `test_tours.py` | `test_a_size_other_than_1080p_is_passed_on_and_names_the_video` |  |  | --size goes to the scripts only for 1440p and 2160p, so an older checkout's scripts still run at 1080p; the video is then named as the scripts name it, -2160p before .mp4. |
| `test_tours.py` | `test_the_videos_go_to_the_folder_windows_knows` |  |  | Your Videos folder as Windows names it (a known folder, also when moved), never a path written in code. |
| `test_tours.py` | `test_bash_is_git_bash_found_through_git` |  |  | Never the bash on PATH, which is often WSL's: git's exec path <Git>/mingw64/libexec/git-core gives <Git>/bin/bash.exe. |
| `test_tours.py` | `test_without_git_bash_the_dialog_says_what_to_install` |  |  | Without git bash the dialog says what to install. |
| `test_tours.py` | `test_the_dialogs_record_at_the_chosen_size` |  | 0.7 s | The dialogs record at the chosen size. |
| `test_tours.py` | `test_the_apps_dialog_records_the_ticked_apps_one_after_another` |  | 0.3 s | The apps dialog records the ticked apps one after another. |
| `test_tours.py` | `test_a_failed_run_is_named_and_the_next_one_still_runs` |  | 0.7 s | A failed run is named and the next one still runs. |
| `test_tours.py` | `test_stop_ends_the_recording_and_what_it_started` |  | 4.6 s | Stop ends the script's job: also the program it started in the background, which taskkill /T does not find once its parent has ended. |
| `test_tours.py` | `test_the_portal_dialog_records_into_videos_with_the_wiki_copy_when_asked` |  | 0.3 s | The portal dialog records into videos with the wiki copy when asked. |
| `test_tours.py` | `test_a_checkout_without_the_tour_scripts_gets_the_dialog_grayed_out` |  |  | Without record-tour.sh the dialog says so and records nothing. |

## dev/deps

94 tests in 7 files, 4.0 s in a local run.

| File | Test | Cases | Time | What it checks |
|---|---|---|---|---|
| `test_catalog.py` | `test_the_app_lies_as_every_nexus_app` |  |  | The app lies as every nexus app. |
| `test_catalog.py` | `test_the_apps_are_the_portals` |  |  | The apps are the portals. |
| `test_catalog.py` | `test_every_requirement_is_there_and_described` |  |  | Every requirement is there and described. |
| `test_catalog.py` | `test_a_new_app_needs_no_entry` |  |  | An app with a package the catalog does not describe, and one the portal does not list yet. |
| `test_catalog.py` | `test_every_program_is_used_by_the_owners_it_names` |  | 0.3 s | Named in the owner's own code, by its file, its name or the word the code uses for it. |
| `test_catalog.py` | `test_what_each_owner_cannot_do_without` |  |  | What each owner cannot do without. |
| `test_catalog.py` | `test_the_runtimes_files_are_the_ones_game_loader_looks_for` |  |  | The runtimes files are the ones game loader looks for. |
| `test_dependencies.py` | `test_every_tool_names_its_need_and_root` |  |  | Every tool names its need and root. |
| `test_dependencies.py` | `test_the_sample_has_a_tool_of_every_probe` |  |  | The sample has a tool of every probe. |
| `test_dependencies.py` | `test_unknown_owner_and_need_are_catalog_errors` |  |  | Unknown owner and need are catalog errors. |
| `test_dependencies.py` | `test_installed_apps_are_the_ones_whose_launcher_exists` |  |  | A Windows app is a program that carries its Python packages inside: its environment is its program's folder. |
| `test_dependencies.py` | `test_any_launcher_of_an_app_will_do` |  |  | Any launcher of an app will do. |
| `test_dependencies.py` | `test_core_is_installed_with_any_app` |  |  | core has no launcher: the tools it runs are needed while any app is installed, and not without one. |
| `test_dependencies.py` | `test_an_owner_in_the_checkout_counts_while_its_file_is_there` |  |  | What working on the suite needs counts while the checkout has the file. |
| `test_dependencies.py` | `test_an_installed_program_has_the_versions_its_notices_name` |  |  | A Windows app carries its packages; the notices beside its program name each package with its version. |
| `test_dependencies.py` | `test_the_release_builds_notices_head_is_the_one_read` |  | 0.2 s | tools/build_release.py writes the head this reader takes: name, version, license in parentheses. |
| `test_dependencies.py` | `test_environment_versions_read_site_packages` |  |  | Environment versions read site packages. |
| `test_dependencies.py` | `test_packages_are_checked_in_each_app_environment` |  |  | A package of an app with its own venv is found there, not reported missing from the shared one. |
| `test_dependencies.py` | `test_packages_of_apps_that_are_not_installed_are_not_needed` |  |  | Packages of apps that are not installed are not needed. |
| `test_dependencies.py` | `test_package_version_that_misses_the_requirement_is_reported` |  |  | Package version that misses the requirement is reported. |
| `test_dependencies.py` | `test_package_checks_preserve_independent_results` |  |  | Package checks preserve independent results. |
| `test_dependencies.py` | `test_satisfies` | 10 |  | Satisfies. |
| `test_dependencies.py` | `test_tool_check_reports_path` |  |  | Tool check reports path. |
| `test_dependencies.py` | `test_a_program_is_found_on_path` |  |  | find_executable is Windows' own search of PATH; nothing else is searched. |
| `test_dependencies.py` | `test_a_program_is_found_where_its_download_is_unpacked` |  |  | Xenia's download is unpacked into the manager's folder, on no PATH: found at the catalog's location. |
| `test_dependencies.py` | `test_a_library_is_found_by_its_file` |  |  | The "path" probe: a file that is not a program, found at its location with %SystemRoot% filled in. |
| `test_dependencies.py` | `test_steam_is_found_in_the_folder_its_key_names` |  |  | Steam's folder comes from its own registry key, the user's only, as core finds it; else from the location. |
| `test_dependencies.py` | `test_the_registry_is_read_for_the_user_first_then_the_machine` |  |  | The registry is read for the user first then the machine. |
| `test_dependencies.py` | `test_either_build_will_do` |  |  | Either build will do. |
| `test_dependencies.py` | `test_latest_pypi_version_uses_project_json` |  |  | Latest pypi version uses project json. |
| `test_dependencies.py` | `test_bad_pypi_response_is_an_explicit_check_error` |  |  | Bad pypi response is an explicit check error. |
| `test_dependencies.py` | `test_known_vulnerabilities_merge_aliases_and_link_the_cve` |  |  | OSV.dev has a GHSA and a PYSEC entry for one CVE: shown once, under the CVE ID, linked to Snyk. |
| `test_dependencies.py` | `test_no_known_vulnerabilities` |  |  | No known vulnerabilities. |
| `test_dependencies.py` | `test_vulnerabilities_are_checked_once_per_installed_version` |  |  | Vulnerabilities are checked once per installed version. |
| `test_dependencies.py` | `test_a_failed_vulnerability_check_is_not_reported_as_clean` |  |  | A failed vulnerability check is not reported as clean. |
| `test_dependencies.py` | `test_too_old_only_when_a_newer_version_would_do` | 8 |  | Too old only when a newer version would do. |
| `test_dependencies.py` | `test_environment_needs_update` |  |  | Environment needs update. |
| `test_dependencies.py` | `test_above_cap_only_when_the_upper_bound_leaves_it_out` | 8 |  | Above cap only when the upper bound leaves it out. |
| `test_dependencies.py` | `test_capped_names_the_apps_whose_cap_leaves_the_latest_out` |  |  | Capped names the apps whose cap leaves the latest out. |
| `test_fixes.py` | `test_nothing_broken_needs_no_fix` |  |  | Nothing broken needs no fix. |
| `test_fixes.py` | `test_missing_and_outdated_packages_go_into_their_own_venv` |  |  | Missing and outdated packages go into their own venv. |
| `test_fixes.py` | `test_a_fix_the_app_does_not_accept_is_not_for_fix` |  |  | A vulnerability fixed only in a release above the app's specifier: pip cannot meet both (owner, 20-11-2026: "paramiko>=3.4,<5,>=5.0.0", no version found), so Fix leaves it and the card says the app comes first. |
| `test_fixes.py` | `test_a_package_an_installed_program_carries_is_no_step_and_its_app_release_brings_it` |  |  | An installed Windows app carries its packages in its program: no pip reaches them, a release of the app does. |
| `test_fixes.py` | `test_a_missing_tool_an_installed_app_needs_comes_from_winget_or_the_manual` |  |  | Fix installs a required tool with winget when the catalog names its package; else the app's manual says how. |
| `test_fixes.py` | `test_optional_tools_and_tools_of_apps_not_installed_stay_out` |  |  | Optional tools and tools of apps not installed stay out. |
| `test_fixes.py` | `test_an_empty_plan_is_false` |  |  | An empty plan is false. |
| `test_fixes.py` | `test_chosen_keeps_the_checked_packages` |  |  | Chosen keeps the checked packages. |
| `test_fixes.py` | `test_move_cap_runs_the_checkouts_tool_for_a_package_above_a_cap` |  |  | Move cap (owner, 04-12-2026): the checkout's tools/move_requirement.py, when a cap leaves the release out. |
| `test_fixes.py` | `test_the_hourly_check_says_what_needs_the_user` |  |  | The note of the hourly check (core's hourly.py): a line each, and a click opens the window, with Fix when Fix can help. |
| `test_hourly.py` | `test_all_well_says_nothing` |  | 0.3 s | All well says nothing. |
| `test_hourly.py` | `test_a_message_opens_the_window_with_fix` |  | 0.3 s | A message opens the window with fix. |
| `test_hourly.py` | `test_a_check_that_fails_says_nothing` |  | 0.3 s | A check that fails says nothing. |
| `test_hourly.py` | `test_one_check_per_app_and_user` |  |  | One check per app and user. |
| `test_hourly.py` | `test_the_shortcut_is_the_installers` |  |  | The shortcut is the installers. |
| `test_system.py` | `test_every_source_with_its_updates_and_its_step` |  |  | Every source with its updates and its step. |
| `test_system.py` | `test_everything_current` |  |  | Everything current. |
| `test_system.py` | `test_a_venv_left_on_an_older_python_says_so` |  |  | A newer Python replaced the venv's base: the venv runs it without the packages it had for the older. |
| `test_system.py` | `test_sources_this_machine_lacks_are_left_out` |  |  | Sources this machine lacks are left out. |
| `test_system.py` | `test_a_source_that_fails_says_why_and_offers_nothing` |  |  | A source that fails says why and offers nothing. |
| `test_system.py` | `test_the_parsers_keep_to_what_the_tools_print` |  |  | The parsers keep to what the tools print. |
| `test_system.py` | `test_major_versions_are_named` |  |  | Major versions are named. |
| `test_system.py` | `test_every_source_says_what_update_does` |  |  | Every source says what update does. |
| `test_system.py` | `test_winget_lists_the_suites_upgrades_and_upgrades_those` |  |  | winget answers in English whatever Windows' language, so its table reads the same everywhere. |
| `test_system.py` | `test_the_suites_packages_come_from_the_catalog` |  |  | The suites packages come from the catalog. |
| `test_system.py` | `test_winget_without_upgrades_or_packages` |  |  | Nothing to upgrade, or no package winget knows (its own exit code for that): a current card, no step. |
| `test_system.py` | `test_winget_that_fails_says_why` |  |  | Winget that fails says why. |
| `test_upstreams.py` | `test_an_emulator_in_step` |  |  | An emulator in step. |
| `test_upstreams.py` | `test_a_newer_build_can_be_moved_to` |  |  | A newer build can be moved to. |
| `test_upstreams.py` | `test_a_replaced_or_missing_file_is_a_problem` |  |  | A replaced or missing file is a problem. |
| `test_upstreams.py` | `test_what_could_not_be_asked_says_why` |  |  | What could not be asked says why. |
| `test_upstreams.py` | `test_every_emulator_of_game_loader_has_a_card` |  |  | Every emulator of game loader has a card. |
| `test_upstreams.py` | `test_a_refused_token_is_asked_again_without_it` |  |  | A refused token is asked again without it. |
| `test_upstreams.py` | `test_the_hourly_limit_says_how_to_get_more` |  |  | The hourly limit says how to get more. |
| `test_upstreams.py` | `test_the_cameras_firmware` |  |  | The cameras firmware. |
| `test_upstreams.py` | `test_helixsr_within_the_versions_the_app_sets_up` |  |  | Helixsr within the versions the app sets up. |
| `test_upstreams.py` | `test_ffmpeg_stays_on_its_branch` |  |  | Ffmpeg stays on its branch. |
| `test_upstreams.py` | `test_a_pin_that_cannot_be_asked_or_whose_app_is_not_here` |  |  | A pin that cannot be asked or whose app is not here. |
| `test_upstreams.py` | `test_the_hourly_check_says_each_news_once` |  |  | The hourly check says each news once. |
| `test_window.py` | `test_a_row_for_every_package_and_program` |  | 0.1 s | A row for every package and program. |
| `test_window.py` | `test_a_packages_symbol_and_version` |  | 0.1 s | A packages symbol and version. |
| `test_window.py` | `test_a_program_that_is_missing_and_one_nobody_needs` |  | 0.1 s | A program that is missing and one nobody needs. |
| `test_window.py` | `test_the_users_name_is_not_in_the_words` |  |  | The users name is not in the words. |
| `test_window.py` | `test_the_rows_of_this_pc_the_emulators_and_the_pins` |  | 0.1 s | The rows of this pc the emulators and the pins. |
| `test_window.py` | `test_checking_again_replaces_the_rows` |  | 0.1 s | Checking again replaces the rows. |
| `test_window.py` | `test_a_check_that_fails_leaves_the_window` |  | 0.1 s | A check that fails leaves the window. |
| `test_window.py` | `test_a_rows_button_asks_for_its_own_step` |  | 0.1 s | A rows button asks for its own step. |
| `test_window.py` | `test_a_release_above_the_apps_cap_can_be_taken` |  | 0.1 s | A release above the apps cap can be taken. |
| `test_window.py` | `test_fix_runs_the_plan_and_checks_again` |  | 0.2 s | Fix runs the plan and checks again. |
| `test_window.py` | `test_fix_is_offered_at_once_when_asked_for` |  | 0.1 s | Fix is offered at once when asked for. |
| `test_window.py` | `test_the_steps_stop_at_the_first_that_fails` |  | 0.1 s | The steps stop at the first that fails. |
| `test_window.py` | `test_the_question_names_every_command_and_has_a_box_per_package` |  |  | The question names every command and has a box per package. |
| `test_window.py` | `test_the_words_escape_what_comes_from_outside` |  |  | The words escape what comes from outside. |
| `test_window.py` | `test_the_window_fits_the_ally` |  | 0.1 s | The window fits the ally. |
| `test_window.py` | `test_a_second_launch_opens_no_window` |  | 0.1 s | A second launch opens no window. |

## dev/improvements

41 tests in 3 files.

| File | Test | Cases | Time | What it checks |
|---|---|---|---|---|
| `test_formatting.py` | `test_a_format_is_markdown_both_ways` |  |  | A format is markdown both ways. |
| `test_formatting.py` | `test_a_sign_that_is_only_a_sign_stays` |  |  | A sign that is only a sign stays. |
| `test_formatting.py` | `test_a_space_at_the_edge_stays_outside_the_signs` |  |  | A space at the edge stays outside the signs. |
| `test_main_window.py` | `test_the_app_reads_its_own_issues` |  |  | The app reads its own issues. |
| `test_main_window.py` | `test_the_lists_count_and_the_window_opens_on_the_open_issues` |  |  | The lists count and the window opens on the open issues. |
| `test_main_window.py` | `test_the_other_lists_have_only_the_apps_with_something_in_them` |  |  | The other lists have only the apps with something in them. |
| `test_main_window.py` | `test_closing_an_issue_asks_first` |  |  | Closing an issue asks first. |
| `test_main_window.py` | `test_opening_an_issue_again_does_not_ask` |  |  | Opening an issue again does not ask. |
| `test_main_window.py` | `test_checking_an_issue_moves_it_to_done_and_unchecking_brings_it_back` |  |  | Checking an issue moves it to done and unchecking brings it back. |
| `test_main_window.py` | `test_an_empty_list_shows_no_app` |  |  | An empty list shows no app. |
| `test_main_window.py` | `test_add_issue_opens_a_window_for_the_chosen_app` |  |  | Add issue opens a window for the chosen app. |
| `test_main_window.py` | `test_enter_saves_a_new_issue_and_shift_enter_starts_a_line` |  |  | Enter saves a new issue and shift enter starts a line. |
| `test_main_window.py` | `test_a_new_issue_for_another_app_is_shown_from_every_list` |  |  | A new issue for another app is shown from every list. |
| `test_main_window.py` | `test_close_adds_nothing` |  |  | Close adds nothing. |
| `test_main_window.py` | `test_a_new_issue_that_cannot_be_saved_stays_in_its_window` |  |  | A new issue that cannot be saved stays in its window. |
| `test_main_window.py` | `test_strikethrough_covers_the_whole_issue_or_the_chosen_words` |  |  | Strikethrough covers the whole issue or the chosen words. |
| `test_main_window.py` | `test_the_menu_formats_and_marks_as_done` |  |  | The menu formats and marks as done. |
| `test_main_window.py` | `test_the_open_issues_show_their_priority_and_the_other_lists_do_not` |  |  | The open issues show their priority and the other lists do not. |
| `test_main_window.py` | `test_dragging_an_issue_by_its_dots_changes_its_priority` |  |  | Dragging an issue by its dots changes its priority. |
| `test_main_window.py` | `test_esc_stops_a_drag` |  |  | Esc stops a drag. |
| `test_main_window.py` | `test_a_click_on_the_dots_moves_nothing` |  |  | A click on the dots moves nothing. |
| `test_main_window.py` | `test_the_menu_moves_an_issue` |  |  | The menu moves an issue. |
| `test_main_window.py` | `test_an_issue_is_edited_in_place` |  |  | An issue is edited in place. |
| `test_main_window.py` | `test_an_edit_is_saved_when_the_window_goes_on` |  |  | An edit is saved when the window goes on. |
| `test_main_window.py` | `test_a_note_opens_and_is_changed` |  |  | A note opens and is changed. |
| `test_main_window.py` | `test_an_issue_without_a_note_opens_to_type_one` |  |  | An issue without a note opens to type one. |
| `test_main_window.py` | `test_delete_asks_first` |  |  | Delete asks first. |
| `test_main_window.py` | `test_an_issue_deleted_elsewhere_says_so` |  |  | An issue deleted elsewhere says so. |
| `test_main_window.py` | `test_a_missing_file_says_so_and_refresh_reads_it_again` |  |  | A missing file says so and refresh reads it again. |
| `test_main_window.py` | `test_every_row_of_the_suites_own_issues_is_shown` |  |  | Every row of the suites own issues is shown. |
| `test_store.py` | `test_each_issue_is_in_one_list` |  |  | Each issue is in one list. |
| `test_store.py` | `test_writing_leaves_the_empty_values_out_and_no_other_file` |  |  | Writing leaves the empty values out and no other file. |
| `test_store.py` | `test_a_new_issue_takes_the_next_number_and_no_number_comes_back` |  |  | A new issue takes the next number and no number comes back. |
| `test_store.py` | `test_done_keeps_the_date_and_an_issue_to_copy_opens_as_one_to_copy` |  |  | Done keeps the date and an issue to copy opens as one to copy. |
| `test_store.py` | `test_moving_an_issue_leaves_the_other_lists_in_their_places` |  |  | Moving an issue leaves the other lists in their places. |
| `test_store.py` | `test_a_change_made_elsewhere_stays` |  |  | A change made elsewhere stays. |
| `test_store.py` | `test_an_issue_deleted_elsewhere_is_gone` |  |  | An issue deleted elsewhere is gone. |
| `test_store.py` | `test_a_file_that_holds_no_issues_is_a_value_error` |  |  | A file that holds no issues is a value error. |
| `test_store.py` | `test_the_suites_own_issues` |  |  | Each number once and below the next one, each app once, and a text in every issue. |
| `test_store.py` | `test_every_app_of_the_suite_has_a_place` |  |  | The portal, each app of portal/apps.toml and each development app are in the file, under the name they show. |
| `test_store.py` | `test_the_file_keeps_lf_on_windows` |  |  | The file keeps lf on windows. |

## dev/itests

15 tests in 1 files, 0.3 s in a local run.

| File | Test | Cases | Time | What it checks |
|---|---|---|---|---|
| `test_runner.py` | `test_discovery_excludes_the_helpers_and_takes_this_systems_kind` |  |  | Discovery excludes the helpers and takes this systems kind. |
| `test_runner.py` | `test_each_kind_of_script_has_its_runner` |  |  | Each kind of script has its runner. |
| `test_runner.py` | `test_the_suites_with_tests_for_this_system_are_listed` |  |  | A Bazzite suite has .sh tests (Linux), the Windows Portable Suite .ps1 tests (Windows). |
| `test_runner.py` | `test_runner_adds_homebrew_fakeroot_directory_to_path` |  |  | Runner adds homebrew fakeroot directory to path. |
| `test_runner.py` | `test_runner_process_can_find_fakeroot_from_homebrew` |  |  | Runner process can find fakeroot from homebrew. (Skipped here.) |
| `test_runner.py` | `test_runner_executes_selected_tests_in_order_and_continues_after_failure` |  |  | Runner executes selected tests in order and continues after failure. (Skipped here.) |
| `test_runner.py` | `test_runner_rejects_helpers_and_scripts_outside_the_tests_folder` |  |  | Runner rejects helpers and scripts outside the tests folder. |
| `test_runner.py` | `test_window_lists_the_suites_tests_and_remembers_the_suite` |  | 0.1 s | Window lists the suites tests and remembers the suite. |
| `test_runner.py` | `test_window_on_a_checkout_lists_the_suites_installer_tests` |  |  | Window on a checkout lists the suites installer tests. |
| `test_runner.py` | `test_a_checkout_without_tests_for_this_system_says_so` |  |  | A checkout without tests for this system says so. |
| `test_runner.py` | `test_window_shows_green_check_and_red_cross_at_row_end` |  |  | Window shows green check and red cross at row end. |
| `test_runner.py` | `test_window_keeps_previous_results_when_another_test_starts` |  |  | Window keeps previous results when another test starts. (Skipped here.) |
| `test_runner.py` | `test_cancel_stops_the_current_test_and_skips_queued_tests` |  |  | Cancel stops the current test and skips queued tests. (Skipped here.) |
| `test_runner.py` | `test_installer_creates_desktop_entries_and_uninstalls_only_them` |  |  | Installer creates desktop entries and uninstalls only them. (Skipped here.) |
| `test_runner.py` | `test_a_second_launch_opens_no_window` |  |  | A double-click on the Desktop icon starts the app twice: the second launch hands over to the first. |

## dev/nrt

153 tests in 5 files, 530.5 s in a local run.

| File | Test | Cases | Time | What it checks |
|---|---|---|---|---|
| `test_command_line.py` | `test_plain_drops_colours_and_progress_returns` |  |  | Plain drops colours and progress returns. |
| `test_command_line.py` | `test_the_commands_a_step_shows` |  |  | Retract's block: its commands without the comments; a # inside quotes is part of the command. |
| `test_command_line.py` | `test_commands_offered_go_on_the_line_not_run` |  |  | Commands offered go on the line not run. |
| `test_command_line.py` | `test_the_board_checks_go_to_a_terminal` |  |  | check-release.ps1 keeps the portal running until you close it, which the line cannot wait for. |
| `test_command_line.py` | `test_without_bash_it_says_so` |  |  | Without bash it says so. |
| `test_command_line.py` | `test_runs_in_the_checkout_and_streams_the_output` |  | 0.5 s | Runs in the checkout and streams the output. |
| `test_command_line.py` | `test_cd_carries_over_and_a_failure_shows_its_code` |  | 1.5 s | Cd carries over and a failure shows its code. |
| `test_command_line.py` | `test_nothing_waits_for_input` |  | 1.2 s | Input is closed and git asks nothing: a read ends at once, git commit without -m names the way out. |
| `test_command_line.py` | `test_stop_interrupts_the_command_and_what_it_started` |  | 0.6 s | Ctrl+C ends the command; a job it started in the background (which ignores Ctrl+C in a script) ends too. |
| `test_command_line.py` | `test_closing_the_window_ends_a_running_command` |  | 0.1 s | shutdown() with a command still running: nothing raises, and the command has ended. |
| `test_command_line.py` | `test_clear_empties_the_output` |  | 0.5 s | Clear empties the output. |
| `test_command_line.py` | `test_history_with_up_and_down_kept_in_the_settings` |  |  | History with up and down kept in the settings. |
| `test_command_line.py` | `test_run_now_runs_a_button_command` |  | 1.0 s | The window's git buttons: their command runs as if typed (in the history too), not while another runs; how it ended is kept, so a commit's message goes only when it passed. |
| `test_command_line.py` | `test_every_command_and_its_output_are_logged` |  | 1.0 s | Every command and its output are logged. |
| `test_command_line.py` | `test_the_logs_of_before_are_deleted` |  | 0.1 s | Commit starts a new log (owner, 15-12-2026): every command log goes, and no other file. |
| `test_flow.py` | `test_the_release_runs_on_github_through_release_yml` |  | 0.7 s | The release runs on github through release yml. |
| `test_flow.py` | `test_the_release_holds_the_changed_app_and_its_portal` |  | 1.4 s | The release holds the changed app and its portal. |
| `test_flow.py` | `test_nothing_changed_nothing_to_release` |  | 1.3 s | Nothing changed nothing to release. |
| `test_flow.py` | `test_a_portal_bump_with_nothing_else_is_nothing_to_release` |  | 3.3 s | Only the version and its Release entry moved since the tags (owner, 15-11-2026: Bump wrote portal 21.0.2 while 21.0.1 waited for its device test, and Start released it, a second portal of the same apps). |
| `test_flow.py` | `test_a_version_copy_that_moved_with_something_else_still_counts` |  | 2.0 s | A version copy that moved with something else still counts. |
| `test_flow.py` | `test_a_withdrawal_entry_is_no_release_of_the_app` |  | 1.3 s | Retract writes a Withdrawn: entry in the app's CHANGELOG: the app ships nothing new, its portal does. |
| `test_flow.py` | `test_start_writes_the_release_as_steps_one_and_two_would` |  | 1.8 s | Start writes the release as steps one and two would. |
| `test_flow.py` | `test_a_typed_version_overrides_the_suggestion` |  | 1.9 s | A typed version overrides the suggestion. |
| `test_flow.py` | `test_a_portal_typed_too_low_gets_what_ci_asks` |  | 1.9 s | A portal typed too low gets what ci asks. |
| `test_flow.py` | `test_wrong_versions_are_refused_before_anything_is_written` |  | 1.5 s | Wrong versions are refused before anything is written. |
| `test_flow.py` | `test_start_needs_a_clean_tree_at_the_last_push` |  | 1.5 s | Start needs a clean tree at the last push. |
| `test_flow.py` | `test_the_one_command_commits_pushes_and_starts_the_workflow` |  |  | The one command commits pushes and starts the workflow. |
| `test_flow.py` | `test_the_run_is_followed_stopped_and_resumed` |  |  | The run is followed stopped and resumed. |
| `test_flow.py` | `test_the_device_test_and_publish_work_on_the_portals_draft` |  | 0.8 s | The device test and publish work on the portals draft. |
| `test_flow.py` | `test_a_release_commit_whose_push_stopped_is_pushed_and_started` |  | 1.5 s | A release commit whose push stopped is pushed and started. |
| `test_flow.py` | `test_the_window_opens_on_the_nexus_release` |  | 7.7 s | The window opens on the nexus release. |
| `test_flow.py` | `test_the_suite_field_has_room_before_its_text_and_only_it` |  | 7.7 s | The suite field has room before its text and only it. |
| `test_flow.py` | `test_start_writes_the_release_and_runs_the_one_command` |  | 9.1 s | Start writes the release and runs the one command. |
| `test_flow.py` | `test_start_fetches_the_tags_and_main_first_and_goes_on` |  | 15.6 s | A portal is tagged on GitHub when it is published, and a release pins on main after it: neither is here until fetched (owner, 31-10-2026: Release 6.2.0 again after 6.2.0 was out; the Pin ... |
| `test_flow.py` | `test_fetch_tags_names_a_tag_here_that_git_will_not_move` |  | 2.7 s | A tag here on another commit than GitHub's: git refuses to move it ("would clobber existing tag"), and the message says which tag and what to do (owner, 03-11-2026: Start only said the fetch failed). |
| `test_flow.py` | `test_start_shows_why_the_fetch_failed` |  | 9.6 s | Start shows why the fetch failed. |
| `test_flow.py` | `test_catch_up_brings_in_mains_commits_under_this_checkouts` |  | 3.5 s | Catch up brings in mains commits under this checkouts. |
| `test_flow.py` | `test_a_version_only_offered_follows_the_next_offer` |  | 12.8 s | After the tags are read again the table offers anew; what the owner typed stays (owner, 31-10-2026: the old offer 5.3.0 stayed as if typed, and Start refused it). |
| `test_flow.py` | `test_changes_not_committed_make_commit_the_step_to_do` |  | 13.3 s | The steps in their order (owner, 30-10-2026: "exactly what has to be done in their logical sequence"): with changes in the tree, step 2 Commit is the one lit, and Start waits. |
| `test_flow.py` | `test_the_step_to_do_follows_the_release` |  |  | Every step in turn: pull, commit, push, CI, Start, the run, the device test and Publish, the pin commit. |
| `test_flow.py` | `test_a_failed_release_gets_its_fix_then_starts_again_on_it` |  |  | CI failed on the release commit (30-10-2026): the release is written and pushed, so its fix goes through Commit, Push and CI, then the run starts again on it; Start never writes it a second time. |
| `test_flow.py` | `test_a_failed_release_run_lasts_with_fixes_on_top` |  | 1.2 s | A failed release run lasts with fixes on top. |
| `test_flow.py` | `test_failed_ci_runs_again` |  | 10.4 s | CI failed for GitHub's own trouble (30-10-2026, Actions degraded): step 4 lights Run CI again, which starts the failed CI runs of HEAD again; a passed one and another commit's are left alone. |
| `test_flow.py` | `test_ci_state_reads_the_ci_runs_of_the_commit` |  |  | Ci state reads the ci runs of the commit. |
| `test_flow.py` | `test_the_release_run_lasts_until_other_work_is_committed` |  | 1.6 s | The release run lasts until other work is committed. |
| `test_flow.py` | `test_a_release_with_a_draft_to_test_lasts_with_other_work_on_top` |  | 1.9 s | Other work pushed before a portal draft's device test (owner, 04-11-2026): the release lasts until the draft is published or Not OK, so Start never replaces it. |
| `test_flow.py` | `test_a_portal_version_raised_after_a_published_release_is_the_next_release` |  | 1.3 s | The portal's version raised in a commit after its release was published (owner, 07-11-2026: NRT showed the release on GitHub done and offered the device test of wp-portal-v10.1.0, a draft no run had built): the run's own portal is out, so that release is over and Start new release is next; the draft is read at the run's commit. |
| `test_flow.py` | `test_a_push_git_has_not_fetched_lights_the_pull` |  | 8.5 s | The release's Pin ... |
| `test_flow.py` | `test_the_device_test_and_publish` |  | 10.2 s | The device test and publish. |
| `test_flow.py` | `test_the_portal_choice_holds_only_the_drafts` |  | 9.6 s | A tag published since the choice was filled leaves it (owner, 05-11-2026: the choice stayed on portal-v15.2.0, so Publish published it again): only the draft is left. |
| `test_flow.py` | `test_not_ok_is_the_runs_and_a_fix_goes_on_from_commit` |  |  | Not ok is the runs and a fix goes on from commit. |
| `test_flow.py` | `test_commit_offers_the_portal_bump_when_apps_toml_changed` |  | 23.7 s | apps.toml changed since the last portal release (an app added): the commit's manifest check would refuse the commit, so Commit offers the portal bump (owner, 02-11-2026) and writes it with its CHANGELOG entry on a yes; on a no nothing is committed and the output says why. |
| `test_flow.py` | `test_commit_starts_a_new_log` |  | 6.7 s | Commit starts a new log. |
| `test_flow.py` | `test_a_commit_that_fails_says_so_and_nrt_keeps_running` |  | 6.8 s | An error in Commit (30-11-2026: an apps.toml that did not read ended NRT on SIGABRT) commits nothing, and the Commands tab says the commit failed. |
| `test_flow.py` | `test_the_step_being_done_says_a_command_runs` |  | 8.1 s | While its command runs (owner, 05-11-2026: Push stayed lit for its two minutes of CI's jobs, which read as "push again"), the step to do has a teal edge and says what runs, and its pill rests. |
| `test_flow.py` | `test_a_run_asked_to_run_again_is_not_asked_twice` |  |  | A run asked to run again is not asked twice. |
| `test_flow.py` | `test_why_a_push_ended_badly` |  |  | Why a push ended badly. |
| `test_flow.py` | `test_a_failed_push_stays_on_its_step` |  | 15.6 s | A failed push stays on its step. |
| `test_flow.py` | `test_a_push_github_has_no_runs_of_yet_shows_no_old_failure` |  | 7.9 s | Right after a push, GitHub's newest runs are the commit's before: one that failed showed this push as failed until GitHub had started its runs (owner, 15-11-2026). |
| `test_flow.py` | `test_the_portal_video_check` |  | 0.2 s | tools/portal_tour.py --check: "" when the video is current or the suite has none, else why it waits. |
| `test_flow.py` | `test_the_website_check` |  | 0.3 s | Nexus Website's --check: "" when the website is up to date or the suite has no website app, else its lines. |
| `test_flow.py` | `test_githubs_time_of_a_release_is_its_ci_before_start_and_from_its_commit_to_the_end_of_its_run` |  | 1.5 s | Two releases in the checkout, each a commit on top of the one CI passed on; a failed run and a run on a tag are no releases; what the owner waited between CI and Start is not counted. |
| `test_flow.py` | `test_a_release_that_still_runs_counts_the_time_so_far_and_a_first_release_has_no_deviation` |  | 0.8 s | A release that still runs counts the time so far and a first release has no deviation. |
| `test_flow.py` | `test_times_and_deviations_in_words` |  |  | Times and deviations in words. |
| `test_flow.py` | `test_the_clock_runs_from_the_first_step_to_finished_and_stands_still_at_the_device_test_only` |  |  | Owner, 15-12-2026: "Timer should ONLY! |
| `test_flow.py` | `test_only_a_commit_or_a_push_starts_the_clock` |  | 7.1 s | The owner, 15-12-2026: the recording of the portal video started the clock before Commit was pressed. |
| `test_flow.py` | `test_a_push_with_nothing_to_release_ends_the_clock_once_github_is_done` |  |  | 15-12-2026: a push of development files only. |
| `test_flow.py` | `test_the_clock_does_not_mix_this_computers_clock_with_githubs` |  |  | 15-12-2026: the end came from GitHub's clock, 25 s behind this computer's, and the release showed 25 s short. |
| `test_flow.py` | `test_starting_the_release_does_not_start_the_clock_anew` |  |  | 15-12-2026: ten minutes into a release the header showed one. |
| `test_flow.py` | `test_the_page_shows_the_previous_release_the_current_one_and_the_deviation` |  | 7.1 s | Owner, 20-11-2026: opened for a new release, what is out is the Previous release, with GitHub's own time (its CI and its release run) while this tool did not time it; the Current release is a dash until its first step is pressed, then counts; the deviation and its banner are the current one against the previous, only when both were measured here (owner, 15-12-2026: GitHub's own time leaves out this computer and the waiting). |
| `test_flow.py` | `test_a_push_with_nothing_to_release_is_not_compared` |  | 6.6 s | Its time shows, and it is no release: nothing is written down and the deviation is a dash. |
| `test_flow.py` | `test_a_clock_left_running_is_kept_and_one_that_ended_or_is_old_is_not` |  | 6.7 s | A clock left running is kept and one that ended or is old is not. |
| `test_flow.py` | `test_the_times_are_read_through_the_windows_source` |  | 6.7 s | The build indicator asks with each look (check_times): the source runs off the GUI thread and its answer fills the boxes; a source that cannot reach GitHub leaves them as they were. |
| `test_flow.py` | `test_the_time_boxes_are_in_the_header_as_wide_as_its_pills` |  | 6.7 s | Owner, 11-12-2026: Previous release, Current release and Deviation on the header's row, after its pills. |
| `test_flow.py` | `test_the_steps_are_numbered_pills` |  | 9.9 s | Owner, 11-12-2026: "Just pills for the steps", in rows of five; no titles and no lines beside them. |
| `test_flow.py` | `test_the_ticker_is_a_box_under_the_pills_with_every_run_and_its_jobs` |  | 6.6 s | Owner, 11-12-2026: GitHub's runs at the bottom of the release tab, over its width, where they were one line under the header with the jobs in its tooltip. |
| `test_flow.py` | `test_the_tickers_text_is_copied_and_a_click_opens_nothing` |  | 6.6 s | Owner, 15-12-2026: a click opened GitHub, so the text of the box could not be copied. |
| `test_flow.py` | `test_start_follows_by_itself_when_this_window_saw_ci_pass` |  | 11.1 s | Owner, 20-11-2026: "If CI passes in NRT we autostart". |
| `test_flow.py` | `test_start_does_not_follow_by_itself_when_the_settings_say_so_or_another_commit_waited` |  | 7.7 s | Start does not follow by itself when the settings say so or another commit waited. |
| `test_flow.py` | `test_finished_is_green_only_while_nothing_runs_on_github` |  |  | Owner, 28-12-2026: the last pill, Open run, was lit during a release, which looked finished. |
| `test_flow.py` | `test_the_last_step_waits_until_github_runs_nothing_more` |  | 9.4 s | Owner, 20-11-2026: step 9 had its check while the wiki still ran on GitHub, git pull could be pressed while jobs still ran, and the tool said finished while git pull was still to press. |
| `test_flow.py` | `test_the_step_that_runs_is_blue_all_over` |  |  | Owner, 30-12-2026: the whole pill of the step that runs now is blue, one at a time, until Finished, which stays gray and then green. |
| `test_main.py` | `test_an_uncaught_error_is_shown_without_the_user_name` |  |  | An uncaught error is shown without the user name. |
| `test_main.py` | `test_an_error_while_the_box_shows_opens_no_second_box` |  |  | An error while the box shows opens no second box. |
| `test_main_window.py` | `test_every_widget_keeps_qts_window_method` |  | 5.8 s | An attribute named window on a widget hides QWidget.window(), which the suite's tooltip calls on the widget it is shown for: hovering the build indicator stopped the app that way. |
| `test_main_window.py` | `test_the_tray_icon_notifies` |  | 5.8 s | A notification comes from the tray icon (owner, 28-10-2026). |
| `test_main_window.py` | `test_tooltip_over_the_build_indicator` |  | 5.8 s | Tooltip over the build indicator. |
| `test_main_window.py` | `test_the_header_is_a_row_of_pills` |  | 6.0 s | Refresh, GitHub's build, its API requests left and GitHub status: pills as in the apps' headers, all as wide as the widest (owner, 20-10-2026). |
| `test_main_window.py` | `test_selection_is_a_teal_outline` |  | 5.8 s | A selected cell and the focused input field: a rounded outline in Nexus's teal on a transparent background, not the desktop's solid highlight (rendered: the cell's middle keeps the table's own background). |
| `test_main_window.py` | `test_a_second_launch_opens_no_window` |  | 0.1 s | A double-click on the Desktop icon starts the app twice: the second launch hands over to the first. |
| `test_main_window.py` | `test_the_settings_are_in_the_tools_folder` |  |  | %APPDATA%\nexus-release-tool\nexus-release-tool.ini, where the versions before it kept them too. |
| `test_main_window.py` | `test_one_output_tab` |  | 7.4 s | Commands, the command line with its output, is the one output tab after the steps (owner, 01-11-2026: the Logs tab was mostly empty): what a step writes shows there under a line that names the step, and Commands opens when the step that wrote is the tab open (not for Remove suite, whose lines come while you click). |
| `test_main_window.py` | `test_a_step_offers_its_commands` |  | 5.9 s | A step offers its commands. |
| `test_main_window.py` | `test_github_status_is_read_from_the_status_page` |  |  | Github status is read from the status page. |
| `test_main_window.py` | `test_github_status_is_a_pill_that_opens_the_status_page` |  | 5.7 s | Green while GitHub is up, red while githubstatus.com reports a problem, gray while not known; a click opens https://www.githubstatus.com/ (owner, 19-10-2026). |
| `test_main_window.py` | `test_claude_usage_counts_each_answer_once` |  |  | Today's tokens and the last 5 hours' from Claude Code's transcripts, subagents' included; an answer of several parts counts once, Claude Code's own notes (<synthetic>) and other lines not at all. |
| `test_main_window.py` | `test_claude_usage_is_a_pill_that_opens_the_usage_page` |  | 5.8 s | Claude today (the blue edge every neutral pill has, owner 26-10-2026), hidden without Claude Code; a click opens Claude's usage page. |
| `test_main_window.py` | `test_the_window_has_nexus_design` |  | 5.8 s | A Nexus app, not a suite's (owner, 26-10-2026): create_app() puts Nexus's theme on the application (ink, silver, teal: nexus/docs/stylesheets/nexus.css), the widgets draw with it, and the icon is the Nexus drawing. |
| `test_main_window.py` | `test_the_icons_are_the_nexus_drawing` |  |  | The app's icon and its menu icon are the Nexus drawing at 512 and 128 px, square. |
| `test_main_window.py` | `test_remove_suite_runs_check_release_remove_on_the_board` |  | 5.7 s | Remove suite (owner, 15-11-2026): check-release.ps1 remove in a terminal, on this computer. |
| `test_main_window.py` | `test_remove_suite_with_the_box_ticked_leaves_nothing` |  | 5.8 s | Remove suite left settings, history and results behind, and only a terminal could purge (owner, 13-12-2026, in the Bazzite suite): the box beside the button runs check-release.ps1 remove --purge. |
| `test_main_window.py` | `test_an_old_portal_video_holds_the_release` |  | 11.5 s | An orange banner with Record while the wiki's Portal Tour is older than the portal, and Start new release off until it is recorded (owner, 15-11-2026). |
| `test_main_window.py` | `test_the_website_banner_holds_no_release` |  | 18.5 s | An orange banner beside the video's while the website is behind, its reason in the tooltip (owner, 15-12-2026). |
| `test_main_window.py` | `test_a_banner_that_appears_gives_a_notification` |  |  | The website and the portal video that are behind are told by Windows too (owner, 30-12-2026), once and not at each refresh, and in one notification when both are. |
| `test_main_window.py` | `test_a_long_transcript_is_read_a_line_at_a_time` |  |  | A session's transcript of over a gigabyte filled the machine's memory (30-12-2026). |
| `test_plan.py` | `test_a_suites_tags_carry_its_prefix` |  | 1.7 s | The suite's TAG_PREFIX starts its tags: the apps' and the portal's, never core's; a tag without it is not the suite's. |
| `test_plan.py` | `test_units` |  | 1.6 s | Units. |
| `test_plan.py` | `test_versions` |  |  | Versions. |
| `test_plan.py` | `test_set_version_changes_a_copy_with_a_comment` |  | 1.6 s | Set version changes a copy with a comment. |
| `test_plan.py` | `test_set_version_changes_every_copy_but_tests` |  | 2.6 s | Set version changes every copy but tests. |
| `test_plan.py` | `test_amsterdam_time` | 5 |  | Amsterdam time. |
| `test_plan.py` | `test_changelog_entry` |  | 1.6 s | Changelog entry. |
| `test_plan.py` | `test_applying_a_release_again_keeps_one_entry` |  | 1.8 s | Apply after a check stopped the commit wrote "Release 1.3.0." a second time (owner, 28-10-2026): the same release replaces the newest entry, with the latest notes; another release, or another kind of entry, is added. |
| `test_plan.py` | `test_a_pushed_release_entry_stays` |  | 1.8 s | The portal release replaced the "Release 3.2.0. |
| `test_plan.py` | `test_pin_and_portal` |  | 2.7 s | Pin and portal. |
| `test_plan.py` | `test_ticker_shows_the_runs_of_the_push` |  | 2.9 s | The ticker shows every run of the newest push, the running ones first. |
| `test_plan.py` | `test_a_pushed_head_without_a_run_is_looked_at_again_soon` |  | 3.5 s | GitHub starts the CI of a push seconds after it (owner, 05-11-2026: CI ran on GitHub while the CI passes step said it had none, for 5 minutes): while the pushed HEAD has no run, the next look is in 10 s, not 5 minutes. |
| `test_plan.py` | `test_a_run_that_finishes_is_told_about` |  | 3.4 s | A run seen running that finishes gives a desktop notification, which names it. |
| `test_plan.py` | `test_git_button_commands` |  |  | Git button commands. |
| `test_plan.py` | `test_git_state` |  | 1.5 s | Git state. |
| `test_plan.py` | `test_window_get_up_to_date_counts_what_the_remote_has` |  | 8.2 s | Get up to date, the first step (owner, 28-10-2026: a push from the other machine only showed as a push that failed): its pill runs git pull, its line counts what the remote has that HEAD does not, and it is the step to do when GitHub's newest push on main is no commit here. |
| `test_plan.py` | `test_the_minimum_needs_no_second_bump_for_the_pins` |  | 3.4 s | The owner's case of 17-10-2026: the push with the apps' releases carried the portal bump; the next push, with their checksums pinned, was offered 1.13.1 (a patch over the last push). |
| `test_plan.py` | `test_withdrawal` |  | 2.6 s | Withdrawal. |
| `test_plan.py` | `test_needs_release_follows_what_ships` |  | 5.6 s | Needs release follows what ships. |
| `test_plan.py` | `test_core_and_manual_changes_count_for_the_apps_that_ship_them` |  | 2.8 s | Core and manual changes count for the apps that ship them. |
| `test_plan.py` | `test_core_bumped_with_its_change_needs_no_new_version` |  | 3.8 s | Core went to a new version with its change (released with some apps), and another app's release still carries it: that version already holds the change, so core offers itself as it is, not a higher one. |
| `test_plan.py` | `test_a_tag_before_the_bump_is_reported` |  | 3.6 s | A tag before the bump is reported. |
| `test_plan.py` | `test_window_warns_about_a_bad_tag` |  | 5.9 s | Window warns about a bad tag. |
| `test_plan.py` | `test_build_state_of_the_latest_push` |  |  | Build state of the latest push. |
| `test_plan.py` | `test_jobs_and_the_step_each_is_at` |  |  | Jobs and the step each is at. |
| `test_plan.py` | `test_window_ticker_shows_the_jobs_of_the_runs` |  | 4.0 s | Window ticker shows the jobs of the runs. |
| `test_plan.py` | `test_window_ticker_runs_a_failed_run_again` |  | 3.5 s | Run again in the ticker (owner, 06-11-2026): shown while a run of the newest push failed, it starts that run's failed jobs again; a run canceled for a later one of its workflow does not count. |
| `test_plan.py` | `test_fetch_runs_sends_the_etag` |  |  | Fetch runs sends the etag. |
| `test_plan.py` | `test_fetch_runs_follows_a_full_page_with_the_rest_of_heads_runs` |  |  | A release of 26 apps started 26 Release runs and as many index runs on its commit, so the page of 30 ended on that commit and the CI runs under them were never seen: the CI passes step never lit (owner, 04-11-2026). |
| `test_plan.py` | `test_github_token_from_the_environment_or_a_gh_login` |  |  | Github token from the environment or a gh login. |
| `test_plan.py` | `test_token_warning` |  |  | Token warning. |
| `test_plan.py` | `test_github_token_asked_once_while_checks_overlap` |  | 0.3 s | Github token asked once while checks overlap. |
| `test_plan.py` | `test_fetch_runs_signs_in_and_reports_the_limit` |  |  | Fetch runs signs in and reports the limit. |
| `test_plan.py` | `test_window_build_indicator_notifies_when_a_run_ends` |  | 6.4 s | Window build indicator notifies when a run ends. |
| `test_plan.py` | `test_title_names_the_checkouts_commit_and_date` |  | 3.6 s | The tool is never released, so its header names the checkout's commit and its time beside the version. |
| `test_plan.py` | `test_window_withdraws` |  | 6.8 s | Window withdraws. |
| `test_plan.py` | `test_the_kind_of_change_sets_the_level` |  |  | The kind of change sets the level. |
| `test_plan.py` | `test_an_added_entry_since_the_tag_asks_for_a_minor_release` |  | 3.4 s | An added entry since the tag asks for a minor release. |
| `test_plan.py` | `test_counted_from_the_last_tag_not_a_bump_already_made` |  | 5.0 s | VERSION bumped to 0.1.1 (not tagged) and then a feature: 0.2.0 from test-v0.1.0 comes first. |
| `test_plan.py` | `test_a_core_change_counts_for_the_apps_that_carry_it` |  | 2.5 s | A core change counts for the apps that carry it. |
| `test_plan.py` | `test_a_first_release_is_offered_as_it_is` |  | 3.1 s | A first release is offered as it is. |
| `test_plan.py` | `test_the_portal_counts_apps_toml_since_its_last_tag` |  | 2.8 s | An app added to apps.toml and pushed before the portal release: the minimum (as check_manifest) and the suggestion both count it against the last portal tag, not the last push. |
| `test_plan.py` | `test_the_suites_names_and_icons` |  |  | The suite by its portal's name, with its portal's icon; the folder's name and no icon without them. |
| `test_plan.py` | `test_the_git_questions_are_asked_once_or_side_by_side` |  | 2.9 s | load_units() reads the tags and the untracked files once, and asks each unit's two questions side by side; the window's step 1 reads its CHANGELOGs at the tags with one git cat-file (owner, 27-10-2026: the window was slow, some 20 ms per git process). |
| `test_plan.py` | `test_read_blobs_reads_each_file_or_none` |  | 1.1 s | Read blobs reads each file or none. |
| `test_plan.py` | `test_git_answers_are_utf8_on_every_system` |  | 1.9 s | git() reads git's output as UTF-8, whatever the locale: another encoding garbled a CHANGELOG's é and ×, so step 1 counted every entry of such a CHANGELOG as new since the tag. |
| `test_plan.py` | `test_git_takes_no_optional_locks` |  | 0.9 s | git() runs with GIT_OPTIONAL_LOCKS=0: the build pill's poll runs git status, which took .git/index.lock to refresh the index, and a poll during the Commands tab's git add -A or git commit made that fail. |
| `test_plan.py` | `test_push_brings_in_what_github_has_first` |  |  | The release's Pin ... |

## dev/shared

27 tests in 1 files, 0.3 s in a local run.

| File | Test | Cases | Time | What it checks |
|---|---|---|---|---|
| `test_exit_keys.py` | `test_escape_closes_the_window_from_the_widget_with_the_focus` |  |  | Escape closes the window from the widget with the focus. |
| `test_exit_keys.py` | `test_another_key_and_escape_with_a_modifier_do_nothing` |  |  | Another key and escape with a modifier do nothing. |
| `test_exit_keys.py` | `test_the_windows_own_escape_comes_first` |  |  | The windows own escape comes first. |
| `test_exit_keys.py` | `test_a_window_that_refuses_to_close_stays` |  |  | A window that refuses to close stays. |
| `test_exit_keys.py` | `test_a_dialog_a_menu_and_a_window_that_keeps_its_keys_are_left_alone` |  |  | A dialog a menu and a window that keeps its keys are left alone. |
| `test_exit_keys.py` | `test_a_dialog_keeps_qts_escape` |  |  | A dialog keeps qts escape. |
| `test_exit_keys.py` | `test_b_is_escape_for_the_app_with_the_focus` |  |  | B is escape for the app with the focus. |
| `test_exit_keys.py` | `test_b_without_the_focus_is_read_and_dropped` |  |  | B without the focus is read and dropped. |
| `test_exit_keys.py` | `test_b_right_after_the_focus_came_is_the_press_that_closed_another_app` |  |  | B right after the focus came is the press that closed another app. |
| `test_exit_keys.py` | `test_b_closes_a_dialog_before_the_window` |  |  | B closes a dialog before the window. |
| `test_exit_keys.py` | `test_without_a_controller_reader_there_is_escape_alone` |  |  | Without a controller reader there is escape alone. |
| `test_exit_keys.py` | `test_a_reader_that_fails_is_stopped_and_the_app_goes_on` |  |  | A reader that fails is stopped and the app goes on. |
| `test_exit_keys.py` | `test_stop_closes_the_reader` |  |  | Stop closes the reader. |
| `test_exit_keys.py` | `test_sdls_variables_do_not_stay_in_the_environment` |  | 0.1 s | What the app starts later (Steam, an emulator) must not inherit SDL's dummy video driver; a value that was there before (from the portal that started the app) stays as it was. |
| `test_exit_keys.py` | `test_sdl_starts_without_the_two_readers_that_keep_the_processor_busy` |  | 0.1 s | RAWINPUT and WGI took 12% of a core in every app with a controller (the owner's board, 20-12-2026). |
| `test_exit_keys.py` | `test_install_gives_the_app_its_exit_keys` |  |  | Install gives the app its exit keys. |
| `test_exit_keys.py` | `test_the_dpad_moves_the_focus_to_the_nearest_control` |  |  | The dpad moves the focus to the nearest control. |
| `test_exit_keys.py` | `test_a_held_direction_repeats_and_the_stick_moves_too` |  |  | A held direction repeats and the stick moves too. |
| `test_exit_keys.py` | `test_in_a_list_the_dpad_goes_through_the_rows_then_leaves_it` |  |  | In a list the dpad goes through the rows then leaves it. |
| `test_exit_keys.py` | `test_a_presses_a_button_and_checks_a_box` |  |  | A presses a button and checks a box. |
| `test_exit_keys.py` | `test_lb_and_rb_change_the_tab_and_pass_over_a_tab_that_acts` |  |  | Lb and rb change the tab and pass over a tab that acts. |
| `test_exit_keys.py` | `test_lb_and_rb_step_through_pages_that_are_pills` |  |  | A window without tabs opens its own pages (full/pages.py). |
| `test_exit_keys.py` | `test_the_touchpad_moves_the_pointer_and_clicks` |  |  | The touchpad moves the pointer and clicks. |
| `test_exit_keys.py` | `test_the_controller_does_nothing_without_the_focus_or_right_after_it_came` |  |  | The controller does nothing without the focus or right after it came. |
| `test_exit_keys.py` | `test_the_touchpads_mouse_sends_windows_mouse_input` |  |  | The moves of one report go as one input, a press and a release each as their own (SendInput's flags). |
| `test_exit_keys.py` | `test_a_mouse_windows_refused_stops_sending` |  |  | A mouse windows refused stops sending. |
| `test_exit_keys.py` | `test_off_windows_no_mouse_input_is_sent` |  |  | Off windows no mouse input is sent. |

## dev/sounds

22 tests in 2 files, 0.9 s in a local run.

| File | Test | Cases | Time | What it checks |
|---|---|---|---|---|
| `test_main_window.py` | `test_the_icons_are_nexus_at_512_and_128_px` |  |  | The icons are nexus at 512 and 128 px. |
| `test_main_window.py` | `test_the_window_starts_on_the_tick_and_plays_nothing_until_asked` |  |  | The window starts on the tick and plays nothing until asked. |
| `test_main_window.py` | `test_a_preset_sets_the_sliders_and_plays` |  |  | A preset sets the sliders and plays. |
| `test_main_window.py` | `test_a_slider_let_go_renders_the_custom_sound_and_plays_it` |  | 0.1 s | A slider let go renders the custom sound and plays it. |
| `test_main_window.py` | `test_the_try_buttons_play_when_the_focus_reaches_them_and_the_d_pad_moves_it` |  |  | The try buttons play when the focus reaches them and the d pad moves it. |
| `test_main_window.py` | `test_keep_awake_follows_the_box_and_is_remembered` |  |  | Keep awake follows the box and is remembered. |
| `test_main_window.py` | `test_the_sound_and_the_preset_are_remembered` |  |  | The sound and the preset are remembered. |
| `test_main_window.py` | `test_save_writes_the_wav_and_remembers_the_folder` |  | 0.1 s | Save writes the wav and remembers the folder. |
| `test_main_window.py` | `test_without_an_output_the_window_says_so` |  |  | Without an output the window says so. |
| `test_main_window.py` | `test_the_wave_view_draws_without_frames_and_with_them` |  |  | The wave view draws without frames and with them. |
| `test_main_window.py` | `test_the_real_player_plays_a_file_of_its_own_per_sound_and_cleans_up` |  | 0.3 s | QSoundEffect keeps a loaded file by its address: each render gets a file of its own, the one before goes. |
| `test_main_window.py` | `test_main_parses_version` |  |  | Main parses version. |
| `test_synth.py` | `test_every_preset_renders_to_its_length_with_its_peak_at_its_volume` |  | 0.1 s | Every preset renders to its length with its peak at its volume. |
| `test_synth.py` | `test_the_tick_is_the_demos_tick` |  |  | The default: a 1200 Hz sine, 50 ms, dying off with exp(-40 t), its peak at 80 %. |
| `test_synth.py` | `test_the_lead_in_is_silence_then_the_sound` |  |  | The lead in is silence then the sound. |
| `test_synth.py` | `test_more_tones_follow_each_an_interval_higher` |  |  | Two tones a fifth apart: the second has about 1.5 times the zero crossings of the first. |
| `test_synth.py` | `test_a_sweep_changes_the_pitch_over_the_tone` |  |  | A sweep changes the pitch over the tone. |
| `test_synth.py` | `test_every_waveform_renders_and_noise_has_no_phase` |  |  | Every waveform renders and noise has no phase. |
| `test_synth.py` | `test_zero_volume_or_zero_decay_still_render` |  |  | Zero volume or zero decay still render. |
| `test_synth.py` | `test_clamp_keeps_every_number_in_its_range_and_the_waveform_known` |  |  | Clamp keeps every number in its range and the waveform known. |
| `test_synth.py` | `test_values_round_trip_through_strings_as_the_settings_keep_them` |  |  | Values round trip through strings as the settings keep them. |
| `test_synth.py` | `test_write_wav_is_16_bit_mono_at_44100` |  |  | Write wav is 16 bit mono at 44100. |

## dev/textcheck

21 tests in 2 files, 2.3 s in a local run.

| File | Test | Cases | Time | What it checks |
|---|---|---|---|---|
| `test_main_window.py` | `test_the_header_is_nexus_with_the_pills` |  | 0.2 s | The header is nexus with the pills. |
| `test_main_window.py` | `test_the_pills_follow_the_server` |  | 0.1 s | The pills follow the server. |
| `test_main_window.py` | `test_without_podman_nothing_runs` |  | 0.1 s | Without podman nothing runs. |
| `test_main_window.py` | `test_before_the_download_the_window_says_its_size` |  | 0.1 s | Before the download the window says its size. |
| `test_main_window.py` | `test_check_all_fills_the_files_worst_first_and_a_file_shows_its_problems` |  | 0.2 s | Check all fills the files worst first and a file shows its problems. |
| `test_main_window.py` | `test_a_second_check_shows_its_first_files_problems_too` |  | 0.3 s | A second check shows its first files problems too. |
| `test_main_window.py` | `test_nothing_to_fix` |  | 0.2 s | Nothing to fix. |
| `test_main_window.py` | `test_only_a_path_in_the_checkout` |  | 0.2 s | Only a path in the checkout. |
| `test_main_window.py` | `test_a_failing_tool_says_why` |  | 0.2 s | A failing tool says why. |
| `test_main_window.py` | `test_a_broken_json_file_is_a_failure` |  | 0.2 s | A broken json file is a failure. |
| `test_main_window.py` | `test_start_and_stop_run_the_tools_server_and_look_again` |  | 0.3 s | Start and stop run the tools server and look again. |
| `test_main_window.py` | `test_a_server_that_does_not_start` |  | 0.2 s | A server that does not start. |
| `test_main_window.py` | `test_closing_during_a_check_ends_the_tool` |  | 0.1 s | Closing during a check ends the tool. |
| `test_results.py` | `test_the_files_come_in_the_tools_order_with_their_counts` |  |  | The files come in the tools order with their counts. |
| `test_results.py` | `test_a_file_the_table_left_out_comes_last_by_its_count` |  |  | A file the table left out comes last by its count. |
| `test_results.py` | `test_the_first_line_and_the_summary` |  |  | The first line and the summary. |
| `test_results.py` | `test_the_end_of_the_output_says_why_it_stopped` |  |  | The end of the output says why it stopped. |
| `test_results.py` | `test_a_problem_has_the_fields_of_the_tools_json` |  |  | The tool's Problem and this one stay alike: the --json file fills every field. |
| `test_results.py` | `test_without_podman_nothing_else_is_asked` |  |  | Without podman nothing else is asked. |
| `test_results.py` | `test_the_server_as_the_tool_sees_it` |  |  | The tool's own podman call and shared_server(), with podman replaced: no test runs podman. |
| `test_results.py` | `test_the_tool_takes_the_podman_in_wsl_when_this_machine_has_none` |  |  | On Windows podman lives in WSL. |

## dev/website

31 tests in 2 files, 4.4 s in a local run.

| File | Test | Cases | Time | What it checks |
|---|---|---|---|---|
| `test_article.py` | `test_every_app_and_category_has_its_line` |  |  | Every app and category has its line. |
| `test_article.py` | `test_missing_names_what_copy_md_lacks_and_what_it_has_too_many` |  |  | Missing names what copy md lacks and what it has too many. |
| `test_article.py` | `test_the_page_has_every_app_with_its_chapter_and_icon` |  |  | The page has every app with its chapter and icon. |
| `test_article.py` | `test_the_menu_and_the_buttons_are_as_on_the_other_suites_websites` |  |  | Home comes first in the menu, as the page you are on, and View on GitHub is the last button (owner, 27-12-2026). |
| `test_article.py` | `test_a_category_without_apps_is_left_out` |  |  | The portal has no tab for it. |
| `test_article.py` | `test_every_picture_of_the_page_goes_along` |  |  | Every picture of the page goes along. |
| `test_article.py` | `test_without_stills_the_page_still_builds` |  |  | Without stills the page still builds. |
| `test_article.py` | `test_the_page_is_about_this_suite_alone` |  |  | The app came from another suite: nothing of that suite is on the page, and no development app. |
| `test_article.py` | `test_the_license_and_the_disclaimer_are_the_readmes` |  |  | The license and the disclaimer are the readmes. |
| `test_article.py` | `test_a_readme_link_points_at_the_repository` |  |  | A readme link points at the repository. |
| `test_article.py` | `test_the_preview_is_one_file` |  | 0.1 s | The preview is one file. |
| `test_article.py` | `test_a_new_style_has_a_new_address` |  |  | A browser that has the old one must not keep it for the new page. |
| `test_article.py` | `test_publish_touches_only_the_articles_files` |  | 0.2 s | Publish touches only the articles files. |
| `test_article.py` | `test_text_goes_out_with_lf` |  |  | Text goes out with lf. |
| `test_article.py` | `test_the_publish_commands_end_with_the_push` | 2 |  | The publish commands end with the push. |
| `test_article.py` | `test_what_github_lacks` |  | 1.6 s | What github lacks. |
| `test_article.py` | `test_a_row_of_a_list_is_one_line` |  |  | Owner, 27-12-2026: a list's row never runs to a second line. |
| `test_main_window.py` | `test_a_row_for_every_app` |  | 0.1 s | A row for every app. |
| `test_main_window.py` | `test_current_stills_cannot_be_taken_again` |  | 0.2 s | Current stills cannot be taken again. |
| `test_main_window.py` | `test_export_never_takes_a_folder_that_is_there` |  |  | Export never takes a folder that is there. |
| `test_main_window.py` | `test_export_writes_into_a_git_checkout_itself` |  |  | A git checkout, as the website's: the article goes straight in, no dated folder. |
| `test_main_window.py` | `test_export_writes_the_article` |  |  | Export writes the article. |
| `test_main_window.py` | `test_publish_says_when_the_website_is_behind` |  | 0.7 s | Publish says when the website is behind. |
| `test_main_window.py` | `test_website_url_from_the_remote_or_the_cname` |  |  | Website url from the remote or the cname. |
| `test_main_window.py` | `test_the_globe_is_on_with_a_website` |  | 0.3 s | The globe is on with a website. |
| `test_main_window.py` | `test_only_this_suites_website_and_its_own_settings` |  | 0.3 s | It publishes only to its own suite's website, and keeps its folders under the suite's name in the settings file. |
| `test_main_window.py` | `test_each_suite_has_its_own_preview_file` |  | 0.1 s | Every suite's app has the same ID, so the preview is named after the suite. |
| `test_main_window.py` | `test_the_pencil_opens_copy_md` |  | 0.1 s | The pencil beside the line that names copy.md opens the file in the default editor. |
| `test_main_window.py` | `test_check_says_why_the_website_is_behind` |  | 0.1 s | python -m nexus_website --check, for Nexus Release Tool's banner: a line per reason and exit 1, or exit 0. |
| `test_main_window.py` | `test_the_folder_beside_the_checkout_is_found` |  | 0.3 s | The folder beside the checkout is found. |
| `test_main_window.py` | `test_the_window_fits_the_handhelds_screen` |  | 0.1 s | The window fits the handhelds screen. |

## portal

101 tests in 7 files, 17.1 s in a local run.

| File | Test | Cases | Time | What it checks |
|---|---|---|---|---|
| `test_clock.py` | `test_the_clock_is_kept_for_the_suite` |  |  | The clock is kept for the suite. |
| `test_clock.py` | `test_an_unknown_zone_is_amsterdam_time` |  |  | An unknown zone is amsterdam time. |
| `test_main_window.py` | `test_the_tabs_and_tiles_and_the_strip_for_the_focused_app` |  | 0.2 s | The tabs and tiles and the strip for the focused app. |
| `test_main_window.py` | `test_the_last_tab_is_remembered` |  | 0.2 s | The last tab is remembered. |
| `test_main_window.py` | `test_a_installs_the_app_through_its_installer_window` |  | 1.2 s | A installs the app through its installer window. |
| `test_main_window.py` | `test_a_failed_install_says_so_and_changes_nothing` |  | 1.2 s | A failed install says so and changes nothing. |
| `test_main_window.py` | `test_an_update_and_a_reinstall_are_offered_with_y` |  | 1.2 s | An update and a reinstall are offered with y. |
| `test_main_window.py` | `test_a_opens_an_installed_app_detached` |  | 0.1 s | A opens an installed app detached. |
| `test_main_window.py` | `test_rt_opens_game_loader_where_it_is_installed` |  | 0.1 s | RT Games: on every page while Game Loader is installed, by RT or a tap; without it no entry, and RT says why. |
| `test_main_window.py` | `test_rt_says_when_game_loader_does_not_start` |  | 0.1 s | Rt says when game loader does not start. |
| `test_main_window.py` | `test_without_game_loader_in_the_portal_rt_only_says_so` |  | 0.1 s | Without game loader in the portal rt only says so. |
| `test_main_window.py` | `test_steams_button_says_when_steam_does_not_open` |  | 0.1 s | Steams button says when steam does not open. |
| `test_main_window.py` | `test_the_settings_page_has_no_xbox_menu_row` |  | 0.1 s | The XBOX menu row is gone (owner, 07-11-2026: it was very slow, the XBOX app has to be ended and started again for each change); install.ps1 still offers it on a first install. |
| `test_main_window.py` | `test_the_operating_mode_page_on_the_ally_x` |  | 0.2 s | The ROG XBOX Ally X's operating mode (owner, 31-10-2026): a Settings row opens its page, a row per mode with its watts for the power source now; A sets the plan and the power mode; B goes back to Settings. |
| `test_main_window.py` | `test_the_operating_mode_helper_writes_the_watts` |  | 0.1 s | The helper (owner, 31-10-2026): installed from the Watt limits row with Windows' prompt, asked for the whole mode after the portal set its plan and power mode, its answer on the page. |
| `test_main_window.py` | `test_x_shows_the_details_and_remove_takes_a_second_press` |  | 1.2 s | X shows the details and remove takes a second press. |
| `test_main_window.py` | `test_b_goes_back_and_view_exits` |  | 0.2 s | The suite's buttons (owner, 29-10-2026: "Close" on B was not clear): B goes back from a page to the tiles, and on a tile does nothing; View (Exit) closes the portal after its question (owner, 05-11-2026), a tap on its entry too, and B is the question's No. |
| `test_main_window.py` | `test_the_portal_looks_for_its_update_again` |  | 0.2 s | Not only at the start (owner's roadmap, 04-11-2026): every hour, and when the portal is active again once the last check is a quarter of an hour old; a check again that fails keeps the update found before. |
| `test_main_window.py` | `test_a_portal_newer_than_the_newest_release_says_so` |  | 0.2 s | A draft on its device test (owner, 30-10-2026: "it says the latest update is 5.0.0 but the version is already 6.0.0"): the newest release is older than this portal, which is not published yet. |
| `test_main_window.py` | `test_the_suite_page_offers_the_portals_own_update_and_installs_it` |  | 0.2 s | The suite page offers the portals own update and installs it. |
| `test_main_window.py` | `test_the_banner_offers_the_portals_update_on_the_tiles` |  | 0.3 s | Owner, 01-11-2026: the portal's update was hidden on the Settings page. |
| `test_main_window.py` | `test_the_screens_as_windows_names_them` |  | 0.3 s | XBOX mode runs on Windows' main screen only and leaves the TV empty (found on the Ally, 05-11-2026): the Settings page's rows switch Windows' display setup as Win + P does and names them (owner, 07-11-2026: PC screen only, Duplicate, Extend, Second screen only), always shown (with the TV alone Windows sees one screen); a switch that does not start says so. |
| `test_main_window.py` | `test_the_screen_goes_back_to_the_handheld_after_the_portal` |  | 0.4 s | Owner, 07-11-2026: after exiting the portal or a restart the screen should be the handheld's again, it kept the last one set. |
| `test_main_window.py` | `test_every_controller_action_has_its_sound` |  | 0.2 s | A short sound on every controller action (owner, 05-11-2026), as the BC250 portal: the owner's blob.wav, off with the suite's Sound setting, none while the intro plays (its button only skips it) or the portal is not the active window. |
| `test_main_window.py` | `test_the_intro_says_a_portal_update_is_out` |  | 0.2 s | The banner on the intro when the update check answers while it plays (owner, 01-11-2026). |
| `test_main_window.py` | `test_the_suite_page_without_an_update` |  | 0.2 s | The suite page without an update. |
| `test_main_window.py` | `test_a_new_build_of_this_version_is_offered` |  | 0.2 s | A release built again under the same version (owner, 31-10-2026: the Ally kept the 6.4.0 draft the device test turned down, and the version alone never offered the 6.4.0 that replaced it): offered when its zip's sha256 is not the one this portal came from, or that one is not known; never from a checkout. |
| `test_main_window.py` | `test_the_strip_has_no_sentences` |  | 0.1 s | The pane under the tiles is the app's name and a symbol with at most a version (owner, 27-12-2026: no text but what is needed); every name of apps.toml fits one line at 1280 x 720. |
| `test_main_window.py` | `test_ps_line_and_launch_argv` |  |  | Ps line and launch argv. |
| `test_main_window.py` | `test_the_update_window_leaves_the_program_folder_before_the_installer_runs` |  |  | The update window leaves the program folder before the installer runs. |
| `test_main_window.py` | `test_the_intro_plays_at_the_start_and_any_button_skips_it` |  | 0.1 s | The intro plays at the start and any button skips it. |
| `test_main_window.py` | `test_the_intro_ends_by_itself` |  | 0.2 s | The intro ends by itself. |
| `test_main_window.py` | `test_the_intro_paints_every_phase_and_plays_its_sound` |  |  | The intro paints every phase and plays its sound. |
| `test_main_window.py` | `test_the_intro_ends_with_its_sound` |  |  | The intro ends with its sound. |
| `test_main_window.py` | `test_a_download_shows_how_far_it_is` |  | 0.7 s | A download shows how far it is. |
| `test_main_window.py` | `test_the_intro_covers_the_window_before_it_shows` |  | 0.1 s | The intro covers the window before it shows. |
| `test_main_window.py` | `test_a_tab_with_more_apps_than_a_page_has_pages` |  | 0.2 s | A ninth app in a tab (owner's roadmap, 04-11-2026: it was cut off): a second page, the marker under the tiles, the d-pad past the tiles' right or left edge turns the page, a tap on the marker turns it too. |
| `test_main_window.py` | `test_a_tab_that_fits_one_page_has_no_marker` |  | 0.1 s | A tab that fits one page has no marker. |
| `test_main_window.py` | `test_exit_during_a_download_asks_first` |  | 0.2 s | Exit during a download asks first. |
| `test_main_window.py` | `test_the_suite_page_switches_the_wallpaper` |  | 0.3 s | The suite page switches the wallpaper. |
| `test_main_window.py` | `test_a_wallpaper_dropped_in_the_folder_and_its_transparency` |  | 1.0 s | Which wallpaper (owner, 30-10-2026): only pictures dropped in the suite's wallpaper folder, by the rules; A steps Off, Built-in, then each one; the Transparency row steps the veil over it by 10 %, from 90 % to 0. |
| `test_main_window.py` | `test_portal_1_6_0s_wallpaper_switch_becomes_the_suites` |  | 0.3 s | Portal 1 6 0s wallpaper switch becomes the suites. |
| `test_main_window.py` | `test_a_tile_has_a_red_dot_only_while_an_update_is_out` |  | 0.2 s | A tile has a red dot only while an update is out. |
| `test_main_window.py` | `test_the_sound_is_on_again_after_windows_restarts` |  | 0.6 s | Sound: Off holds until Windows starts again (owner, 07-11-2026: "on reboot it should return to default"): kept for every start of the portal till then, On at the first start after it, also one switched off by a portal that did not keep the time. |
| `test_main_window.py` | `test_a_change_of_where_windows_plays_the_sound_is_said` |  | 0.1 s | Every change of Windows' default sound output is said in a Windows notification (owner, 07-11-2026: a TV switched to another input kept the sound; it moved to the handheld only when its screen turned off), by kind, never a device's name; the first read only notes it, and Core Audio without an answer changes nothing. |
| `test_main_window.py` | `test_the_suite_page_switches_the_sound` |  | 0.4 s | Suite settings: sound off (owner, 29-10-2026): the intro plays no sound at the next start. |
| `test_main_window.py` | `test_the_music_row_steps_through_off_built_in_and_your_own_tracks` |  | 0.6 s | The portal's background music (owner, 14-11-2026): the Music row under Sound picks the next of Off, Built-in (the portal's own track) and each sound file in the suite's music folder, which plays at once; the choice is kept. |
| `test_main_window.py` | `test_the_music_waits_for_the_intro_and_behind_another_window` |  | 0.1 s | The music starts when the intro is over, waits while another window has the focus (a game, an app) and plays on when the portal is back; it stops with the window. |
| `test_main_window.py` | `test_the_music_player_stays_silent_without_a_track` |  |  | The real player: no track, or one that is gone, makes no player and no error; pause and stop before play too. |
| `test_main_window.py` | `test_the_chip_is_read_through_cores_chip_and_closed_with_the_window` |  | 0.1 s | The CPU's and the GPU's load and temperature (owner, 30-10-2026): AMD's driver opened once, read each STATUS_MS, closed with the window. |
| `test_main_window.py` | `test_the_screen_row_moves_the_portal_to_the_next_screen` |  | 0.1 s | With a second screen (owner, 31-10-2026: a TV over the Ally), the Screen row moves the portal there; core's window starts it again, sized for it, once no download or install runs. |
| `test_main_window.py` | `test_the_screen_row_follows_a_move_by_the_keyboard` |  | 0.1 s | Moved by Win + Shift + an arrow to a screen of the same size, the portal does not start again: the Screen row says the screen it is on now (owner, 01-11-2026: moved back, it still named the other one), PC screen or Other screen, never a screen's name (owner, 07-11-2026). |
| `test_main_window.py` | `test_lt_moves_the_portal_with_a_second_screen` |  | 0.2 s | LT is the Screen row's A on every page (owner, 31-10-2026), in the legend with a second screen only, which then also shows the keyboard's Win + Shift + an arrow at its left, as key caps. |
| `test_main_window.py` | `test_the_settings_lie_in_columns` |  | 0.2 s | Owner, 06-11-2026 and 07-11-2026: the rows lay too close, the focused one's edge was cut off (also by the line under them). |
| `test_main_window.py` | `test_the_clock_rows_change_the_clock_at_the_top` |  | 0.2 s | Clock 24 or 12 hours, Seconds, Time zone CET (Amsterdam time) or UTC (owner, 06-11-2026): the time at the top follows at once, and the choice is kept for the next start. |
| `test_main_window.py` | `test_the_location_page_finds_a_place_and_its_weather_shows_at_the_top` |  | 0.4 s | Location (owner, 06-11-2026): part of the name, A searches Open-Meteo's places, A takes one; its weather symbol and temperature show before the date. |
| `test_main_window.py` | `test_a_search_without_a_connection_says_so` |  | 0.2 s | A search without a connection says so. |
| `test_main_window.py` | `test_the_tabs_line_starts_steam_xbox_armoury_crate_and_command_center` |  | 0.3 s | Owner, 07-11-2026: buttons on the categories' line start Steam, XBOX, XBOX mode or the desktop, Armoury Crate and Command Center, by a tap or the d-pad up from the tiles and A (what A does, with the name, in the legend); one that is not on the device says so. |
| `test_main_window.py` | `test_a_launchers_icon_is_its_apps_largest_plain_logo` |  |  | The Start menu's logo of the app, from its package's manifest: the largest size, on no plate where there is one; never the high-contrast or light-background ones. |
| `test_main_window.py` | `test_the_launchers_find_the_first_package_there` |  |  | The launchers find the first package there. |
| `test_main_window.py` | `test_the_tabs_line_fits_with_the_update_banner` |  | 0.1 s | Every category, the five icons, the count and the update banner on one line at 1280 x 720 (owner, 07-11-2026: the buttons as icons; the banner short again with the fifth, XBOX mode), none of them squeezed. |
| `test_main_window.py` | `test_dragging_the_top_moves_the_portal_to_the_other_screen` |  | 0.1 s | Owner, 07-11-2026: the portal dragged by its top to the other screen moves there, as LT does: let go on it (the mouse), or dragged toward it (a finger); a short drag is a tap, and with one screen the line says so. |
| `test_main_window.py` | `test_start_at_sign_in_is_turned_on_with_a_second_press` |  | 0.3 s | Owner, 07-11-2026: the portal can start at every sign-in, and the user acknowledges it: the Settings page's row says what it does on the first A and turns it on only with a second A within five seconds (a shortcut to the installed portal in the Startup folder); A turns it off; from the checkout it cannot. |
| `test_main_window.py` | `test_the_icons_of_a_tab_are_as_high` |  |  | Game Loader's own icon is square and the Gaming apps' is wide, which a card draws higher (owner, 26-12-2026): on one tab the icons are as high as the highest, so the names are on one line. |
| `test_manifest.py` | `test_the_shipped_manifest_parses_with_test_first` |  |  | The shipped manifest parses with test first. |
| `test_manifest.py` | `test_the_required_app_comes_first_and_the_asset_is_a_zip` |  |  | The required app comes first and the asset is a zip. |
| `test_manifest.py` | `test_a_tag_carries_the_suites_prefix_and_the_apps_key` |  |  | A tag carries the suites prefix and the apps key. |
| `test_manifest.py` | `test_there_is_no_development_tab` |  |  | There is no development tab. |
| `test_manifest.py` | `test_test_and_only_test_is_required` |  |  | Test and only test is required. |
| `test_manifest.py` | `test_bad_entries_are_refused` | 7 |  | Bad entries are refused. |
| `test_manifest.py` | `test_invalid_toml_and_an_empty_manifest_are_refused` |  |  | Invalid toml and an empty manifest are refused. |
| `test_operating_mode.py` | `test_the_ally_x_is_told_by_its_product_name` |  |  | The ally x is told by its product name. |
| `test_operating_mode.py` | `test_every_mode_is_a_plan_and_a_power_mode` |  |  | Every mode is a plan and a power mode. |
| `test_operating_mode.py` | `test_the_active_mode_is_read_from_the_plan_and_the_power_mode` |  |  | The active mode is read from the plan and the power mode. |
| `test_operating_mode.py` | `test_a_mode_sets_its_plan_and_its_power_mode` |  |  | A mode sets its plan and its power mode. |
| `test_operating_mode.py` | `test_the_watts_as_a_row_shows_them` |  |  | The watts as a row shows them. |
| `test_operating_mode.py` | `test_only_the_ally_x_gets_the_power_api` |  |  | Only the ally x gets the power api. |
| `test_operating_mode.py` | `test_a_guid_goes_both_ways` |  |  | A guid goes both ways. |
| `test_operating_mode.py` | `test_windows_power_api_reads_the_plan_and_the_power_mode` |  |  | Windows power api reads the plan and the power mode. |
| `test_operating_mode.py` | `test_the_helper_s_result_line` |  |  | The helper s result line. |
| `test_operating_mode.py` | `test_the_helper_is_asked_through_its_request_and_its_task` |  |  | The helper is asked through its request and its task. |
| `test_operating_mode.py` | `test_the_helper_s_table_is_the_portal_s` |  |  | The helper (PowerShell, as SYSTEM) has its own table, never the portal's word for the watts: the same values. |
| `test_operating_mode.py` | `test_the_helper_s_scripts_parse` |  | 0.5 s | The helper s scripts parse. |
| `test_portal_update.py` | `test_compare_names_the_changed_added_and_withdrawn_apps` |  |  | Compare names the changed added and withdrawn apps. |
| `test_portal_update.py` | `test_summary_and_details` |  |  | Summary and details. |
| `test_portal_update.py` | `test_check_reads_the_pins_at_the_release_tag` |  |  | Check reads the pins at the release tag. |
| `test_portal_update.py` | `test_check_without_a_release_or_a_readable_manifest` |  |  | Check without a release or a readable manifest. |
| `test_portal_update.py` | `test_running_build_reads_build_sha256_beside_the_program` |  |  | install.ps1 writes the sha256 of the zip the portal came from beside its program (owner, 31-10-2026). |
| `test_sources.py` | `test_expected_sha256` |  |  | Expected sha256. |
| `test_sources.py` | `test_a_release_is_downloaded_checked_with_sha256sums_and_unpacked` |  |  | A release is downloaded checked with sha256sums and unpacked. |
| `test_sources.py` | `test_the_pinned_sha256_is_used_and_a_wrong_one_leaves_nothing` |  |  | The pinned sha256 is used and a wrong one leaves nothing. |
| `test_sources.py` | `test_a_zip_that_points_outside_or_lacks_the_tag_folder_is_refused` |  |  | A zip that points outside or lacks the tag folder is refused. |
| `test_sources.py` | `test_prune_keeps_the_installed_release_and_forget_removes_it` |  |  | Prune keeps the installed release and forget removes it. |
| `test_sources.py` | `test_records` |  |  | Records. |
| `test_sources.py` | `test_is_installed_expands_the_detect_paths` |  |  | Is installed expands the detect paths. |
| `test_weather.py` | `test_a_search_lists_the_places_with_where_they_are` |  |  | A search lists the places with where they are. |
| `test_weather.py` | `test_a_bad_answer_is_the_callers` |  |  | A bad answer is the callers. |
| `test_weather.py` | `test_the_current_weather_and_its_text` |  |  | The current weather and its text. |
| `test_weather.py` | `test_a_symbol_per_weather_code` |  |  | A symbol per weather code. |
| `test_weather.py` | `test_the_suites_place_is_kept_and_taken_out` |  |  | The suites place is kept and taken out. |
| `test_weather.py` | `test_a_place_is_listed_once_and_at_most_five` |  |  | Owner, 06-11-2026: "Dubai" listed "Dubai, Uttar Pradesh, India" three times, and eight places did not fit the page. |

## tools

291 tests in 44 files, 182.7 s in a local run.

| File | Test | Cases | Time | What it checks |
|---|---|---|---|---|
| `test_all_tests.py` | `test_the_list_is_written_from_the_tests` |  | 0.1 s | The list is written from the tests. |
| `test_all_tests.py` | `test_the_cases_and_times_of_a_run_stay_until_the_next_one` |  |  | Written again without a run, the file keeps what a run gave it: only the tests themselves change it. |
| `test_all_tests.py` | `test_the_suites_list_is_its_tests` |  | 0.8 s | ALL-TESTS.md is what tools/all_tests.py writes from the tests now: run it after a test is added, renamed or removed (Nexus Release Tool's Commit does). |
| `test_apply_design.py` | `test_the_mock_is_written_into_the_stylesheet_and_emptied` |  |  | The mock is written into the stylesheet and emptied. |
| `test_apply_design.py` | `test_an_empty_or_missing_mock_changes_nothing` |  |  | An empty or missing mock changes nothing. |
| `test_apply_design.py` | `test_main_names_the_files_it_wrote` |  |  | Main names the files it wrote. |
| `test_build_release.py` | `test_an_app_gets_its_zip_checksum_and_notes` |  |  | An app gets its zip checksum and notes. |
| `test_build_release.py` | `test_the_portal_bundles_the_pinned_test_release` |  | 0.1 s | The portal bundles the pinned test release. |
| `test_build_release.py` | `test_a_stale_version_and_another_suites_tag_are_refused` |  |  | A stale version and another suites tag are refused. |
| `test_build_release.py` | `test_it_builds_on_windows_only` |  |  | It builds on windows only. |
| `test_build_release.py` | `test_a_one_folder_build_with_the_logo_and_core_fonts` |  |  | A one folder build with the logo and core fonts. |
| `test_build_release.py` | `test_the_package_and_exe_name_come_from_the_app` |  |  | The package and exe name come from the app. |
| `test_build_release.py` | `test_the_zip_unpacks_into_the_tag_in_the_same_order_with_the_same_times` |  |  | The zip unpacks into the tag in the same order with the same times. |
| `test_build_release.py` | `test_ffmpegs_notice_goes_with_its_libraries` |  |  | A program that carries FFmpeg's libraries (Qt Multimedia's) gets FFmpeg's notice, named by the library's own version; one without them gets none (owner, 01-11-2026). |
| `test_build_release.py` | `test_an_apps_pinned_binaries_are_checked_and_taken_from_their_zip` |  | 0.1 s | An apps pinned binaries are checked and taken from their zip. |
| `test_build_release.py` | `test_the_native_core_goes_in_as_a_hidden_import_at_the_apps_version` |  |  | The native core goes in as a hidden import at the apps version. |
| `test_build_windows_exe.py` | `test_asset_names_follow_app_id_and_version` |  |  | Asset names follow app id and version. |
| `test_build_windows_exe.py` | `test_launcher_calls_the_packages_main` |  |  | Launcher calls the packages main. |
| `test_build_windows_exe.py` | `test_pyinstaller_gets_one_windowed_exe_with_the_logo_and_core_fonts` |  |  | Pyinstaller gets one windowed exe with the logo and core fonts. |
| `test_build_windows_exe.py` | `test_an_app_without_a_windows_build_is_refused` |  |  | An app without a windows build is refused. |
| `test_build_windows_exe.py` | `test_bundled_distributions_follow_the_requirements_as_installed` |  | 0.1 s | Bundled distributions follow the requirements as installed. |
| `test_build_windows_exe.py` | `test_notices_hold_the_others_then_each_package_with_its_license` |  | 0.1 s | Notices hold the others then each package with its license. |
| `test_build_windows_exe.py` | `test_python_license_is_found_or_the_build_stops` |  |  | Python license is found or the build stops. |
| `test_cec_probe.py` | `test_describe_reads_the_branch_device_and_the_capability` |  |  | Describe reads the branch device and the capability. |
| `test_cec_probe.py` | `test_describe_without_tunneling_returns_nothing` |  |  | Describe without tunneling returns nothing. |
| `test_cec_probe.py` | `test_physical_address_from_the_hdmi_block` |  |  | Physical address from the hdmi block. |
| `test_cec_probe.py` | `test_ping_a_tv_that_answers` |  |  | Ping a tv that answers. |
| `test_cec_probe.py` | `test_ping_a_tv_that_does_not_answer` |  |  | Ping a tv that does not answer. |
| `test_cec_probe.py` | `test_ping_puts_the_registers_back` |  |  | Ping puts the registers back. |
| `test_cec_probe.py` | `test_ping_puts_the_registers_back_after_an_error` |  |  | Ping puts the registers back after an error. |
| `test_check_manifest.py` | `test_the_shipped_manifest_passes` |  | 0.4 s | The shipped manifest passes. |
| `test_check_manifest.py` | `test_bump_levels` |  |  | Bump levels. |
| `test_check_manifest.py` | `test_an_app_bump_needs_a_portal_bump_as_large` |  |  | An app bump needs a portal bump as large. |
| `test_check_manifest.py` | `test_a_change_waits_for_the_next_portal_release_while_the_version_is_the_last_ones` |  |  | A work commit that changes apps.toml (owner, 31-10-2026: shadPS4's summary) passes while portal/VERSION is still the last release's; the release commit then needs the bump. |
| `test_check_manifest.py` | `test_an_added_app_needs_a_minor_bump_and_a_checksum_a_patch` |  |  | An added app needs a minor bump and a checksum a patch. |
| `test_check_manifest.py` | `test_moving_back_to_an_older_release_is_refused` |  |  | Moving back to an older release is refused. |
| `test_check_manifest.py` | `test_the_latest_portal_tag_is_the_suites_by_version` |  |  | The latest portal tag is the suites by version. |
| `test_check_manifest.py` | `test_a_missing_tag_is_accepted_only_as_the_next_release` |  |  | A missing tag is accepted only as the next release. |
| `test_check_manifest.py` | `test_every_app_folder_is_listed` |  |  | Every app folder is listed. |
| `test_check_manifest.py` | `test_the_reference_reads_the_suites_files_at_the_base` |  |  | By the path git has for them: from the root in the suite's own repository, under the suite's folder where the suite is a folder of a repository (git rev-parse --show-prefix). |
| `test_check_manifest.py` | `test_an_earlier_portals_category_may_be_gone` |  |  | The last portal's apps.toml may name a category this portal no longer has: it still compares. |
| `test_check_prose.py` | `test_plain_sentences_have_no_findings` |  |  | Plain sentences have no findings. |
| `test_check_prose.py` | `test_each_kind_of_finding` |  |  | Each kind of finding. |
| `test_check_prose.py` | `test_a_name_or_a_command_before_a_colon_is_no_finding` |  |  | A name or a command before a colon is no finding. |
| `test_check_prose.py` | `test_code_links_headings_and_tables_are_not_sentences` |  |  | Code links headings and tables are not sentences. |
| `test_check_prose.py` | `test_window_text_in_python_but_no_docstrings_or_labels` |  |  | Window text in python but no docstrings or labels. |
| `test_check_prose.py` | `test_which_files_are_read` |  |  | Which files are read. |
| `test_check_prose.py` | `test_worst_first_and_worse_than_the_base` |  | 0.6 s | Worst first and worse than the base. |
| `test_check_release_ps1.py` | `test_a_release_is_installed_marked_as_a_test_and_removed_again` |  | 4.1 s | A release is installed marked as a test and removed again. |
| `test_check_release_ps1.py` | `test_a_release_that_does_not_match_its_checksum_is_not_installed` |  | 0.5 s | A release that does not match its checksum is not installed. |
| `test_check_release_ps1.py` | `test_your_own_install_is_saved_for_the_test_and_put_back` |  | 5.7 s | Your own install is saved for the test and put back. |
| `test_check_release_ps1.py` | `test_purge_only_goes_with_remove` |  | 0.4 s | Purge only goes with remove. |
| `test_check_release_ps1.py` | `test_a_test_on_a_computer_without_the_suite_and_remove` |  | 5.1 s | A test on a computer without the suite and remove. |
| `test_check_release_ps1.py` | `test_the_test_removes_itself_when_the_portal_closes` |  | 6.5 s | The test removes itself when the portal closes. |
| `test_check_release_ps1.py` | `test_a_test_over_your_own_install_puts_it_back_with_its_records` |  | 7.0 s | A test over your own install puts it back with its records. |
| `test_check_release_ps1.py` | `test_a_mark_or_a_save_that_no_longer_names_the_entry_is_no_test` |  | 13.2 s | A mark or a save that no longer names the entry is no test. |
| `test_check_release_ps1.py` | `test_remove_keeps_the_settings_and_purge_removes_them` |  | 8.0 s | Remove keeps the settings and purge removes them. |
| `test_check_release_ps1.py` | `test_no_portal_only_an_app_remove_still_takes_what_the_apps_share` |  | 3.4 s | No portal only an app remove still takes what the apps share. |
| `test_check_release_ps1.py` | `test_local_on_a_computer_without_the_suite_leaves_nothing` |  | 2.2 s | Local on a computer without the suite leaves nothing. |
| `test_check_release_ps1.py` | `test_local_over_your_own_install_puts_it_back` |  | 5.0 s | Local over your own install puts it back. |
| `test_check_release_ps1.py` | `test_local_keep_keeps_what_the_portal_installed` |  | 3.2 s | Local keep keeps what the portal installed. |
| `test_check_release_ps1.py` | `test_a_draft_is_downloaded_with_gh_verified_and_installed` |  | 2.5 s | The device test of a release: without a tag, the draft of the portal\VERSION names. |
| `test_check_release_ps1.py` | `test_a_draft_that_is_not_there_is_reported` |  | 0.6 s | A draft that is not there is reported. |
| `test_check_release_ps1.py` | `test_a_release_github_has_not_built_yet_is_reported` |  | 0.6 s | No zip at the address and no draft either: the tag is not pushed, or the release workflow still runs. |
| `test_check_release_ps1.py` | `test_the_tag_defaults_to_the_version_of_the_portal` |  | 1.8 s | The tag defaults to the version of the portal. |
| `test_check_release_ps1.py` | `test_an_unknown_mode_prints_the_usage` |  | 0.4 s | An unknown mode prints the usage. |
| `test_check_upstream.py` | `test_the_suites_own_pins_are_read` |  |  | The suites own pins are read. |
| `test_check_upstream.py` | `test_a_pin_whose_file_is_in_another_repository` |  |  | The newest build and the file from BUILDS, the pinned file at BUILD_TAG (RPCS3's layout). |
| `test_check_upstream.py` | `test_all_in_step_writes_an_empty_report` |  |  | All in step writes an empty report. |
| `test_check_upstream.py` | `test_a_newer_release_is_reported` |  |  | A newer release is reported. |
| `test_check_upstream.py` | `test_a_replaced_or_missing_asset_is_reported` |  |  | A replaced or missing asset is reported. |
| `test_check_upstream.py` | `test_an_upstream_that_cannot_be_asked` |  |  | An upstream that cannot be asked. |
| `test_check_upstream.py` | `test_report_needs_a_file` |  |  | Report needs a file. |
| `test_check_upstream.py` | `test_a_tag_with_a_dot_after_the_v` |  |  | shadPS4 tags its releases "v.0.20.0": the version compared and shown without the "v.". |
| `test_check_upstream.py` | `test_a_build_for_every_change_is_compared_as_a_build` |  |  | CADENCE = "daily" (Vita3K's builds, one a day; owner, 04-11-2026: they come in): a higher build number is a newer build, the pinned build's file is checked as any pin's. |
| `test_check_upstream.py` | `test_a_daily_build_tagged_with_its_commit_is_newer_when_published_later` |  |  | Xenia's builds are tagged with their commit: a release published after PUBLISHED is a newer build. |
| `test_check_upstream.py` | `test_a_report_says_newer_and_broken_apart` |  |  | Nexus Dependencies shows a newer release and a file that is gone in their own way. |
| `test_check_versions.py` | `test_cargo_lock_entry_of_the_crate_itself` |  |  | Cargo lock entry of the crate itself. |
| `test_check_versions.py` | `test_copies_with_a_comment_are_read_and_odd_ones_reported` |  |  | Copies with a comment are read and odd ones reported. |
| `test_check_versions.py` | `test_the_suite_passes` |  | 0.2 s | The suite passes. |
| `test_check_versions.py` | `test_a_hidden_folder_is_no_app` |  |  | A tool's cache beside the apps (.ruff_cache) has no VERSION and is not asked for one. |
| `test_check_versions.py` | `test_one_suite_at_a_time` |  | 0.1 s | Each suite's CI checks core, dev/ and its own folders: one suite never blocks another (owner, 27-10-2026). |
| `test_check_wiki.py` | `test_a_section_that_names_a_changed_file_is_listed` |  | 0.4 s | A section that names a changed file is listed. |
| `test_check_wiki.py` | `test_a_section_that_changed_with_the_code_is_left_out` |  | 0.7 s | A section that changed with the code is left out. |
| `test_check_wiki.py` | `test_a_test_or_a_changelog_is_no_reason` |  |  | A test or a changelog is no reason. |
| `test_check_wiki.py` | `test_a_comment_in_a_code_block_is_no_heading` |  |  | A comment in a code block is no heading. |
| `test_ci_local.py` | `test_a_matrix_from_a_plan_job_is_read_by_running_it` |  |  | ci.yml's pytest matrix is the plan job's output (tools/ci_matrix.py, fromJSON): the plan job's steps run here and their $GITHUB_OUTPUT lines give the entries; the plan job itself is a job too. (Skipped here.) |
| `test_ci_local.py` | `test_the_jobs_of_ci_yml` |  |  | ci.yml's jobs: the Linux ones (core, the tools, dev/, the repository's rules) run here, the Windows ones not. (Skipped here.) |
| `test_ci_local.py` | `test_expressions_and_selection` |  |  | Expressions and selection. (Skipped here.) |
| `test_ci_local.py` | `test_requirement_files_follow_includes` |  |  | Requirement files follow includes. |
| `test_ci_local.py` | `test_ci_runs_for_every_branch_push_and_no_tag` |  |  | A push to a branch runs CI, a tag does not (tag-release.sh tags only a commit CI passed). |
| `test_ci_local.py` | `test_only_the_workflows_a_push_starts` |  |  | Without job names, the workflows GitHub starts for the push: ci.yml has no paths filter, so every push starts it. |
| `test_ci_local.py` | `test_each_job_is_named_as_it_ends` |  | 0.6 s | A job's line comes when the job ends, not after the jobs before it in the list (owner, 28-11-2026: a long job held back the lines of the jobs after it, and they came at once). |
| `test_ci_matrix.py` | `test_the_pytest_matrix_is_every_folder_with_tests` |  | 0.1 s | The pytest matrix is every folder with tests. |
| `test_ci_matrix.py` | `test_the_installers_matrix_is_every_app_then_the_portal` |  |  | The installers matrix is every app then the portal. |
| `test_ci_matrix.py` | `test_the_real_suite_matches_its_workflow_and_the_layout_rule` |  | 0.4 s | The suite's CI reads its matrices from this tool, and the list is what tools/tests/test_layout.py wants: every folder with tests/, core first, once. |
| `test_ci_matrix.py` | `test_the_command_line` |  | 0.4 s | The command line. |
| `test_ci_state.py` | `test_state_of_the_runs` |  |  | State of the runs. |
| `test_ci_state.py` | `test_waits_while_ci_runs_then_answers` |  |  | Waits while ci runs then answers. |
| `test_ci_state.py` | `test_gives_up_after_the_wait_and_reports_failure_at_once` |  |  | Gives up after the wait and reports failure at once. |
| `test_ci_state.py` | `test_a_commit_without_a_run_is_answered_within_minutes` |  |  | A suite's CI runs only when a push changes its paths (29-10-2026): a commit that has no run after the grace gets "none" then, with the reason, not after the whole wait; a run that appears in time is waited for. |
| `test_ci_state.py` | `test_unreachable_and_the_stub` |  |  | Unreachable and the stub. |
| `test_ci_state.py` | `test_a_suite_of_its_own_asks_for_its_own_workflow` |  |  | ci.yml by default (Nexus and the BC250 Bazzite Suite); --workflow another suite's CI (owner, 27-10-2026: one suite's CI never holds another suite's releases). |
| `test_ci_state.py` | `test_a_release_commit_is_answered_by_its_work_commit` |  |  | --release-commit (owner, 30-10-2026): a commit that only writes a release takes the CI of its parent, the work commit; one that changes more, or whose work commit has no run of the workflow, takes its own. |
| `test_ci_state.py` | `test_repo_names_the_checkout_the_commit_is_of` |  | 0.2 s | --repo: a suite in a repository of its own, cloned into the Nexus checkout (owner, 13-11-2026), is asked about at its own origin, also in a workflow, where GITHUB_REPOSITORY names the repository that runs it. |
| `test_design_panel.py` | `test_only_while_serving` |  |  | Only while serving. |
| `test_design_panel.py` | `test_the_panel_names_the_files_of_each_wiki` |  |  | Copy CSS goes to the wiki's own stylesheet: the panel says which, as a path in the checkout. |
| `test_design_panel.py` | `test_the_address_is_relative_to_the_page` |  |  | The address is relative to the page. |
| `test_design_panel.py` | `test_the_mock_is_stored_and_returned` |  |  | The mock is stored and returned. |
| `test_design_panel.py` | `test_a_bad_post_changes_nothing` |  |  | A bad post changes nothing. |
| `test_design_panel.py` | `test_screens_shows_pc_laptop_and_handheld_sizes` |  |  | Screens shows pc laptop and handheld sizes. |
| `test_design_panel.py` | `test_merge_writes_the_values_in_place` |  |  | Only the values change: the layout, the comments and the rest of the file stay; the same variable under @media is not the panel's and stays; a key no rule defines is not in the keys returned. |
| `test_design_panel.py` | `test_the_panels_merge_is_pythons` |  |  | Copy stylesheet in the browser and tools/apply_design.py give the same file: the panel's topRules() and merged() run in Node.js on the fixture above, against merge() here. (Skipped here.) |
| `test_design_panel.py` | `test_the_panel_offers_both_copies` |  |  | The panel offers both copies. |
| `test_design_panel.py` | `test_the_panel_keeps_its_own_colours_and_sizes` |  |  | A mock changes the site's variables and Material scales rem: the panel uses neither. |
| `test_dev_versions.py` | `test_the_entries_since_the_last_version_give_the_offer` |  | 0.1 s | The entries since the last version give the offer. |
| `test_dev_versions.py` | `test_setting_writes_version_its_copy_and_the_entry` |  |  | Setting writes version its copy and the entry. |
| `test_dev_versions.py` | `test_a_version_not_pushed_is_replaced_and_wrong_ones_are_refused` |  | 0.1 s | A version not pushed is replaced and wrong ones are refused. |
| `test_dev_versions.py` | `test_a_pushed_version_is_history` |  | 0.3 s | A pushed version is history. |
| `test_dev_versions.py` | `test_the_real_dev_apps_are_listed` |  |  | The real dev apps are listed. |
| `test_disclaimer.py` | `test_sets_the_text_and_fills_the_marker` |  |  | Sets the text and fills the marker. |
| `test_disclaimer.py` | `test_every_disclaimer_has_the_same_text` |  | 0.1 s | Every Disclaimer section in the repository's Markdown is the hook's text (owner, 28-10-2026: all disclaimers look the same): the marker on a wiki's home page, written out word for word everywhere else. |
| `test_disclaimer.py` | `test_xbox_is_in_capitals` |  |  | XBOX is the official name (owner, 29-12-2026). |
| `test_disclaimer.py` | `test_every_wiki_uses_it` |  |  | Every wiki uses it. |
| `test_installer_tests.py` | `test_every_app_and_portal_entry_has_an_installer_test` |  |  | Every app and portal entry has an installer test. |
| `test_installer_tests.py` | `test_every_installer_test_is_for_something_that_exists` |  |  | Every installer test is for something that exists. |
| `test_installer_tests.py` | `test_nexus_release_tool_installs_on_windows` |  |  | Nexus release tool installs on windows. |
| `test_installer_tests.py` | `test_ci_runs_each_installer_test_and_each_release_in_a_job_of_its_own` |  |  | The installers job is a matrix, one job per app and the portal (29-10-2026: one job doing them all in a row took six to fifteen minutes): each runs the installer test, builds the release (never published, owner 28-10-2026) and installs it; the Nexus Release Tool's Windows installer has a job of its own. |
| `test_installer_tests.py` | `test_the_installer_tests_never_touch_the_users_own_folders` |  |  | The installer tests never touch the users own folders. |
| `test_instance_copies.py` | `test_copy_matches_core` |  |  | Copy matches core. (Skipped here.) |
| `test_instance_copies.py` | `test_upstream_copy_matches_core` |  |  | Upstream copy matches core. (Skipped here.) |
| `test_instance_copies.py` | `test_theme_copy_matches_core` |  |  | Theme copy matches core. (Skipped here.) |
| `test_instance_copies.py` | `test_exit_keys_copy_matches_core` |  |  | Exit keys copy matches core. (Skipped here.) |
| `test_layout.py` | `test_packages_sit_at_the_app_root` |  |  | apps/<name>/<package>/__main__.py, never apps/<name>/<folder>/<package>/__main__.py. |
| `test_layout.py` | `test_every_app_has_a_package_and_images_at_its_root` |  |  | Every app has a package and images at its root. |
| `test_layout.py` | `test_every_app_has_an_installer_at_its_root` |  |  | Every app has an installer at its root. |
| `test_layout.py` | `test_installers_take_the_standard_options_and_refuse_root` |  |  | --no-desktop-shortcut, --uninstall, --uninstall --purge, --help; run as your own user, not with sudo (on Windows: not as administrator). |
| `test_layout.py` | `test_installers_read_a_programs_path_once` |  |  | Which programs run is asked while they start and end. |
| `test_layout.py` | `test_installers_upgrade_the_python_packages` |  |  | pip install -r with --upgrade: installing again brings each package to the newest version its requirements allow, a security fix within the range included (owner's decision, 13-10-2026). |
| `test_layout.py` | `test_every_suite_names_its_system` |  |  | Every suite names its system. |
| `test_layout.py` | `test_the_suites_tags_never_mix` |  |  | At most one suite has plain tags; every other has a TAG_PREFIX of its own, and no app of the plain suite starts with one, so a tag names one suite. |
| `test_layout.py` | `test_every_app_has_tests_and_ci_runs_them` |  | 1.1 s | Every app has tests and ci runs them. |
| `test_layout.py` | `test_each_suite_has_its_own_ci_and_release_workflows` |  |  | A change to one suite never touches another's checks or releases (owner, 27-10-2026). |
| `test_layout.py` | `test_nexus_checks_have_a_job_of_their_own` |  | 0.4 s | Core, the tools and the Nexus apps in dev/ run in ci.yml's nexus-tools job on Linux, as Nexus's CI ran them, or, made for Windows alone, in its nexus-windows job; the suite's pytest matrix (tools/ci_matrix.py) runs core and the tools on Windows too, and never dev/. |
| `test_make_design.py` | `test_design_is_up_to_date` |  |  | Design is up to date. |
| `test_make_design.py` | `test_a_text_sample_sits_on_the_backdrop_it_reads_on` |  |  | A text sample sits on the backdrop it reads on. |
| `test_make_design.py` | `test_a_translucent_colour_shows_over_a_checkerboard` |  |  | A translucent colour shows over a checkerboard. |
| `test_make_design.py` | `test_every_colour_of_the_wikis_is_listed` |  |  | Every colour of the wikis is listed. |
| `test_make_design.py` | `test_unlisted_reports_both_directions` |  |  | Unlisted reports both directions. |
| `test_make_design.py` | `test_check_lists_changed_and_unused_samples` |  |  | Check lists changed and unused samples. |
| `test_make_icons.py` | `test_icons_md_is_up_to_date` |  |  | Icons md is up to date. |
| `test_make_icons.py` | `test_every_picture_shown_is_in_the_checkout` |  |  | Every picture shown is in the checkout. |
| `test_make_icons.py` | `test_every_material_icon_of_the_wiki_is_listed` |  |  | Every material icon of the wiki is listed. |
| `test_move_pin.py` | `test_the_newest_build_gives_the_engines_constants` | 6 |  | What GitHub publishes, by the names the engine has: each can be rewritten in the real file, and what it has now changes nothing. |
| `test_move_pin.py` | `test_a_build_that_cannot_be_checked_is_refused` | 3 |  | A build that cannot be checked is refused. |
| `test_move_pin.py` | `test_a_vita3k_release_with_another_builds_archive_is_refused` |  |  | A vita3k release with another builds archive is refused. |
| `test_move_pin.py` | `test_rewrite_keeps_the_comments_in_their_column` |  |  | Rewrite keeps the comments in their column. |
| `test_move_pin.py` | `test_move_writes_the_pin_and_the_changelog_and_names_what_is_left` |  |  | Move writes the pin and the changelog and names what is left. |
| `test_move_pin.py` | `test_main_needs_known_names` |  |  | Main needs known names. |
| `test_move_pin.py` | `test_the_emulators_are_game_loaders` |  |  | The emulators are game loaders. |
| `test_move_pin.py` | `test_ffmpeg_stays_on_its_branch` |  |  | Ffmpeg stays on its branch. |
| `test_move_pin.py` | `test_signed_by_reads_the_good_signatures_only` |  |  | Signed by reads the good signatures only. |
| `test_move_pin.py` | `test_a_tarball_whose_signature_fails_is_not_pinned` |  |  | A tarball whose signature fails is not pinned. |
| `test_move_pin.py` | `test_move_ffmpeg_writes_both_files_and_the_changelog` |  |  | Move ffmpeg writes both files and the changelog. |
| `test_move_pin.py` | `test_gpg_is_found_where_git_for_windows_keeps_it` |  |  | gpg is not on Windows' PATH; Git for Windows brings one in its usr\bin. |
| `test_move_pin.py` | `test_gpg_starts_no_agent_and_never_waits_forever` |  |  | Git for Windows' gpg waits forever for the gpg-agent it starts (27-12-2026). |
| `test_move_requirement.py` | `test_the_new_cap_is_just_above_the_release` | 5 |  | The new cap is just above the release. |
| `test_move_requirement.py` | `test_a_less_or_equal_cap_is_refused` |  |  | A less or equal cap is refused. |
| `test_move_requirement.py` | `test_a_copy_is_the_requirement_written_out_whole` |  |  | A copy is the requirement written out whole. |
| `test_move_requirement.py` | `test_move_raises_the_caps_that_leave_the_release_out` |  | 0.1 s | Move raises the caps that leave the release out. |
| `test_move_requirement.py` | `test_the_tests_of_what_changed` |  |  | The tests of what changed. |
| `test_move_requirement.py` | `test_a_failing_test_fails_the_move` |  | 0.1 s | A failing test fails the move. |
| `test_move_requirement.py` | `test_without_a_venv_the_tests_do_not_pass` |  |  | Without a venv the tests do not pass. |
| `test_move_requirement.py` | `test_the_requirements_are_read_from_the_portal_core_and_the_apps` |  |  | The requirements are read from the portal core and the apps. |
| `test_move_requirement.py` | `test_an_owners_name_is_the_portals` |  |  | An owners name is the portals. |
| `test_move_requirement.py` | `test_a_requirement_with_a_comment_or_a_marker` |  |  | A requirement with a comment or a marker. |
| `test_move_requirement.py` | `test_a_cap_leaves_out_what_is_above_it` | 7 |  | A cap leaves out what is above it. |
| `test_move_requirement.py` | `test_pypi_latest_skips_pre_releases_and_yanked_files` |  |  | Pypi latest skips pre releases and yanked files. |
| `test_new_app.py` | `test_defaults` |  | 0.2 s | Defaults. |
| `test_new_app.py` | `test_writes_the_app_and_lists_it_everywhere` |  | 0.6 s | Writes the app and lists it everywhere. |
| `test_new_app.py` | `test_names_are_the_owners` |  | 0.4 s | Names are the owners. |
| `test_new_app.py` | `test_refusals` | 6 | 0.9 s | Refusals. |
| `test_new_app.py` | `test_a_suite_without_a_template_is_refused` |  | 0.1 s | A suite without a template is refused. |
| `test_new_app.py` | `test_the_help_names_the_steps` |  | 0.1 s | The help names the steps. |
| `test_new_app.py` | `test_a_windows_suites_app` |  | 1.6 s | A windows suites app. |
| `test_new_app.py` | `test_a_new_app_gets_its_place_in_nexus_improvements` |  |  | After the suite's last app, with the next number; the issues of the others stay. |
| `test_new_app.py` | `test_a_windows_home_page_with_cards` |  | 4.2 s | The home page lists the apps in a card per category: a new app's paragraph goes in its category's card, and a category without one gets a card at the end of the grid. |
| `test_new_app.py` | `test_a_windows_category_without_icons_is_refused` |  | 0.1 s | A windows category without icons is refused. |
| `test_new_app.py` | `test_a_nav_by_category_gets_the_app_under_its_category_by_name` |  |  | The BC250 wiki lists the apps by category, by name in each: a new app's line goes where its name belongs. |
| `test_pin_app.py` | `test_pin_changes_only_that_app` |  |  | Pin changes only that app. |
| `test_pin_app.py` | `test_pin_last_table_and_missing_app` |  |  | Pin last table and missing app. |
| `test_pin_app.py` | `test_pin_adds_the_sha256_line_a_new_app_lacks` |  |  | A new app is listed with its first tag and no sha256 line until that release exists (apps.toml allows it): the pin adds the line after the tag, in its place, and leaves the rest alone. |
| `test_pin_app.py` | `test_main_writes_the_manifest` |  |  | A pin from the command line writes the tag and sha256 lines of portal/apps.toml. |
| `test_portal_tour_stamp.py` | `test_the_wikis_portal_tour_was_recorded_from_this_portal` |  |  | The wikis portal tour was recorded from this portal. |
| `test_portal_tour_stamp.py` | `test_the_fingerprint_follows_the_portal_but_not_its_version` |  |  | The fingerprint follows the portal but not its version. |
| `test_portal_tour_stamp.py` | `test_the_fingerprint_follows_the_tiles_but_not_the_pins` |  | 0.1 s | New or removed tiles need a new video. |
| `test_portal_tour_stamp.py` | `test_the_line_endings_do_not_count` |  |  | The line endings do not count. |
| `test_portal_tour_stamp.py` | `test_the_fingerprint_follows_cores_colors` |  |  | The portal draws core's colors, so a color changed there needs a new video. |
| `test_pre_push.py` | `test_hints_at_git_setup_when_the_changelog_merge_driver_is_missing` |  | 0.4 s | This test has been removed as CHANGELOG merge driver checks are no longer performed. |
| `test_pre_push.py` | `test_checks_against_what_the_remote_has` |  | 2.2 s | Checks against what the remote has. |
| `test_pre_push.py` | `test_a_portal_bump_missing_stops_the_push` |  | 1.9 s | The release push CI failed on: apps.toml changed without the portal bump. |
| `test_pre_push.py` | `test_a_changelog_that_lost_entries_stops_the_push` |  | 0.4 s | The check has been removed; this test is no longer applicable. |
| `test_pre_push.py` | `test_a_changelog_that_lost_entries_and_a_hook_error` |  | 0.3 s | This test has been removed as CHANGELOG checks are no longer performed. |
| `test_pre_push.py` | `test_a_remote_ahead_says_pull_first` |  | 2.0 s | Pushed from the other machine meanwhile (owner, 28-10-2026: the hook blamed a CHANGELOG): the remote's commit is not here, or here but not under HEAD. |
| `test_pre_push.py` | `test_a_suite_is_checked_only_when_the_push_changes_it` |  | 6.6 s | Two suites in their folders: a push that changes one runs that suite's checks only, so the other's, failing, holds nothing (owner, 28-10-2026: a Windows check never holds a Bazzite push); core alone: --nexus. |
| `test_pre_push.py` | `test_a_version_mismatch_stops_the_push` |  | 1.9 s | A version mismatch stops the push. |
| `test_pre_push.py` | `test_a_new_branch_has_no_base_and_tags_are_left_alone` |  | 2.1 s | A new branch has no base and tags are left alone. |
| `test_pre_push.py` | `test_a_script_without_its_exec_bit_stops_the_push` |  | 2.0 s | A script without its exec bit stops the push. |
| `test_pre_push.py` | `test_crlf_stops_the_push` |  | 2.1 s | Crlf stops the push. |
| `test_pre_push.py` | `test_off_skips_every_check` |  | 0.6 s | Off skips every check. |
| `test_pre_push.py` | `test_by_hand_against_a_base` |  | 2.1 s | By hand against a base. |
| `test_pre_push.py` | `test_the_pushed_commit_is_checked_not_the_working_tree` |  | 0.3 s | This test has been removed as CHANGELOG checks are no longer performed. |
| `test_pre_push.py` | `test_a_branch_that_is_not_head_is_checked_too` |  | 1.9 s | The checks read a checkout of the pushed commit, so another branch than HEAD is checked as well. |
| `test_publish_release.py` | `test_a_new_release_is_published_with_its_tag_on_the_commit` |  | 0.3 s | A new release is published with its tag on the commit. |
| `test_publish_release.py` | `test_a_draft_run_makes_a_draft` |  | 0.3 s | A draft run makes a draft. |
| `test_publish_release.py` | `test_a_draft_there_already_is_made_anew` |  | 0.4 s | A draft there already is made anew. |
| `test_publish_release.py` | `test_a_release_out_already_is_left_alone_by_a_draft_run` |  | 0.2 s | A release out already is left alone by a draft run. |
| `test_publish_release.py` | `test_a_tag_pushed_again_uploads_the_assets_again` |  | 0.3 s | A tag pushed again uploads the assets again. |
| `test_readme_badges.py` | `test_every_readme_has_the_three_badges` |  | 0.1 s | Every readme has the three badges. |
| `test_release_commit.py` | `test_a_release_commit_as_the_nexus_release_tool_writes_it` |  | 1.7 s | A release commit as the nexus release tool writes it. |
| `test_release_commit.py` | `test_anything_more_is_not_a_release_commit` | 12 | 15.7 s | Anything more is not a release commit. |
| `test_release_commit.py` | `test_a_changed_file_that_holds_no_version_copy` |  | 1.6 s | A changed file that holds no version copy. |
| `test_release_commit.py` | `test_a_merge_or_an_unknown_parent_is_not` |  | 1.3 s | A merge or an unknown parent is not. |
| `test_script_help.py` | `test_help_is_the_header_comment` |  |  | Help is the header comment. (Skipped here.) |
| `test_spdx.py` | `test_every_text_file_opens_with_its_license_line` |  | 0.3 s | Every text file opens with its license line. |
| `test_spdx.py` | `test_the_line_may_follow_a_shebang_or_front_matter` |  |  | The line may follow a shebang or front matter. |
| `test_stage_app.py` | `test_stage_keeps_sources_and_drops_build_output` |  |  | Stage keeps sources and drops build output. |
| `test_stage_app.py` | `test_uses_core_stays_out_of_the_skipped_folders` |  |  | cargo's target is not walked: its folders come and go during a build, and one that was gone failed the walk. |
| `test_standalone.py` | `test_the_powershell_scripts_find_the_repository` |  |  | The powershell scripts find the repository. |
| `test_standalone.py` | `test_a_release_is_staged_with_this_repositorys_core` |  | 0.2 s | A release is staged with this repositorys core. |
| `test_standalone.py` | `test_nothing_points_at_nexuss_repository` |  | 0.3 s | The repository and its Pages site, in what runs, is released or is read by a user; a CHANGELOG is history, and a test may name any repository. |
| `test_standalone.py` | `test_the_workflows_run_from_the_root` |  |  | The checkout is the suite: no step runs in a windows-portable/ folder, which only Nexus's checkout had. |
| `test_standalone.py` | `test_the_wiki_is_published_where_the_suite_links_to` |  |  | docs.yml publishes the wiki on this repository's own Pages; mkdocs.yml, core and the READMEs name that address. |
| `test_suite_release.py` | `test_a_tag_pushed_by_hand_is_that_release_published_at_once` |  |  | A tag pushed by hand is that release published at once. |
| `test_suite_release.py` | `test_a_nexus_release_brings_the_unreleased_pins_and_a_draft_portal` |  |  | A nexus release brings the unreleased pins and a draft portal. |
| `test_suite_release.py` | `test_a_withdrawn_app_is_not_built` |  |  | A withdrawn app is not built. |
| `test_suite_release.py` | `test_a_portal_out_already_releases_nothing_but_apps_need_a_bump` |  |  | A portal out already releases nothing but apps need a bump. |
| `test_suite_release.py` | `test_only_the_portal_a_withdrawal_for_instance` |  |  | Only the portal a withdrawal for instance. |
| `test_suite_release.py` | `test_pin_sets_only_the_sha256_line_of_that_app` |  |  | Pin sets only the sha256 line of that app. |
| `test_suite_release.py` | `test_pin_refuses_a_tag_the_manifest_does_not_pin` |  |  | Pin refuses a tag the manifest does not pin. |
| `test_suite_release.py` | `test_the_checksum_comes_from_the_releases_own_sha256sums` |  |  | The checksum comes from the releases own sha256sums. |
| `test_suite_release.py` | `test_pin_on_the_command_line` |  |  | Pin on the command line. |
| `test_suites.py` | `test_the_suites_and_their_systems` |  |  | The suites and their systems. |
| `test_suites.py` | `test_the_default_is_the_suite_without_a_prefix` |  |  | The default is the suite without a prefix. |
| `test_suites.py` | `test_a_tag_names_its_suite` |  |  | A tag names its suite. |
| `test_suites.py` | `test_no_suite_is_no_default` |  |  | A checkout without a suite (Nexus alone since 14-11-2026): suite() says so, default() is None. |
| `test_suites.py` | `test_one_suite_laid_out_as_the_root` |  |  | The tools' test repositories: the root is the suite. |
| `test_suites.py` | `test_the_command_line` |  | 0.3 s | The command line. |
| `test_suites.py` | `test_a_suite_in_a_repository_of_its_own` |  |  | A suite may be a repository of its own, cloned into the checkout as its folder (owner, 13-11-2026): the tools find it as any suite, and it is not one of this repository's. |
| `test_sync_icons.py` | `test_category_icons_need_no_conversion` |  | 0.1 s | Category icons need no conversion. |
| `test_sync_icons.py` | `test_an_image_by_another_name_becomes_every_size` |  | 0.3 s | An image by another name becomes every size. |
| `test_sync_icons.py` | `test_an_image_named_by_its_size_replaces_only_that_size` |  | 0.2 s | leaf-512.png becomes leaf-512.webp; a 128 px PNG at the wrong size is scaled in place; the rest stays. |
| `test_sync_icons.py` | `test_a_size_of_its_own_wins_over_the_whole_set` |  | 0.3 s | A size of its own wins over the whole set. |
| `test_sync_icons.py` | `test_two_images_for_every_size_are_refused` |  | 0.1 s | Two images for every size are refused. |
| `test_sync_icons.py` | `test_a_wide_image_is_refused` |  | 0.1 s | A wide image is refused. |
| `test_sync_icons.py` | `test_from_converts_the_sizes_named_and_writes_the_copies` |  | 0.2 s | From converts the sizes named and writes the copies. |
| `test_sync_icons.py` | `test_from_options_that_do_not_go_together_are_refused` | 5 | 0.6 s | From options that do not go together are refused. |
| `test_sync_icons.py` | `test_suite_picks_the_suite_and_one_without_category_icons_is_refused` |  | 0.2 s | --suite names the suite as every Nexus tool does (tools/suites.py); the default is the checkout's default suite. |
| `test_sync_icons.py` | `test_a_suite_of_png_icons_and_wide_ones` |  | 0.5 s | [icons] format = "png": every size a PNG; wide = {gaming = 2}: a 2:1 picture, each size its width, and a square one refused there; apps = "portal": tools/make_icons.py writes the copies, checked by their pixels (the wide icon centered on a transparent square for the window and Start-menu icons). |
| `test_sync_icons.py` | `test_an_app_with_its_own_icon_and_the_nexus_icon` |  | 0.4 s | An app with a folder icons/<key>/ has that icon instead of its category's; icons/nexus/ is the icon of every Nexus app in dev/ (owner, 26-12-2026). |
| `test_sync_icons.py` | `test_the_real_suite_is_in_step` |  | 0.3 s | The real suite is in step. |
| `test_sync_icons.py` | `test_check_lists_what_is_not_converted` |  | 0.2 s | Check lists what is not converted. |
| `test_tag_release.py` | `test_refuses_a_bump_that_is_not_committed` |  | 1.6 s | Refuses a bump that is not committed. |
| `test_tag_release.py` | `test_refuses_a_new_app_that_is_not_committed` |  | 1.6 s | The owner's case of 29-10-2026: wp-shadps4-v0.1.0, staged but not committed, ended in a bare exit 128. |
| `test_tag_release.py` | `test_refuses_an_unpushed_bump_then_tags_the_pushed_one` |  | 5.4 s | Refuses an unpushed bump then tags the pushed one. |
| `test_tag_release.py` | `test_checks_every_tag_before_tagging_any` |  | 3.5 s | Checks every tag before tagging any. |
| `test_tag_release.py` | `test_tags_only_a_commit_ci_passed` |  | 6.6 s | Tags only a commit ci passed. |
| `test_tag_release.py` | `test_a_portal_tag_waits_for_the_app_releases_it_pins` |  | 7.6 s | The portal release that failed: tagged with an app release that was not tagged yet, pinned without sha256. |
| `test_tag_release.py` | `test_a_tag_goes_to_its_suite_by_its_prefix` |  | 5.3 s | Two suites: the one without a TAG_PREFIX takes the plain tags, wp- tags are windows-portable's. |
| `test_tag_release.py` | `test_a_suite_in_a_repository_of_its_own_is_tagged_there` |  | 5.4 s | Cloned into the checkout as its folder (owner, 13-11-2026): the tag is made in the suite's repository, on its HEAD, pushed to its origin, and Nexus's repository gets none. |
| `test_text_check.py` | `test_a_long_hint_is_listed_and_a_short_one_is_not` |  |  | A long hint is listed and a short one is not. |
| `test_text_check.py` | `test_a_list_in_a_window_is_no_long_sentence` |  |  | An info window has plain text: its lists are lines that start with "• " (26-12-2026). |
| `test_text_check.py` | `test_only_python_files_have_hints` |  |  | Only python files have hints. |
| `test_text_check.py` | `test_what_a_powershell_script_prints_is_text` |  |  | What a powershell script prints is text. |
| `test_text_check.py` | `test_a_button_is_no_article` |  |  | A button is no article. |
| `test_text_check.py` | `test_the_portals_texts_are_read` |  |  | The portals texts are read. |
| `test_text_check.py` | `test_a_program_that_is_only_in_wsl_runs_there` |  |  | A program that is only in wsl runs there. |
| `test_text_check.py` | `test_vales_lines_are_the_files_lines` |  |  | Vale names the copy with its own path (WSL's, on Windows), and its line is the passage's in the file. |
| `test_tour_frames.py` | `test_a_path_without_a_drive_stays` |  |  | A path without a drive stays. |
| `test_tour_frames.py` | `test_the_drive_is_left_out_on_the_working_folders_drive` |  |  | The drive is left out on the working folders drive. |
| `test_tour_frames.py` | `test_on_another_drive_the_working_folder_moves_to_the_file` |  |  | On another drive the working folder moves to the file. |
| `test_wiki_designs.py` | `test_the_suites_wiki_is_among_the_wikis` |  |  | The suites wiki is among the wikis. |
| `test_wiki_designs.py` | `test_a_wiki_stands_on_its_own` |  |  | A wiki stands on its own. |
| `test_wiki_designs.py` | `test_no_stylesheet_is_shared` |  |  | No stylesheet is shared. |
| `test_wiki_designs.py` | `test_every_variable_is_labelled` |  |  | Every variable is labelled. |
| `test_wiki_designs.py` | `test_every_colour_is_a_variable` |  |  | A color written anywhere but in a variable could not be changed in the design panel. |
| `test_wiki_designs.py` | `test_the_header_has_variables_of_its_own` |  |  | The header's background and text are what the panel changes for the header, in each wiki: the text is the name beside the icon (the wiki) or the links alone (the Nexus page, whose icon carries the name). |
| `test_wiki_names.py` | `test_everything_the_wiki_names_is_there` |  | 4.4 s | Everything the wiki names is there. |
| `test_wiki_names.py` | `test_a_gone_name_is_found` |  |  | A gone name is found. |
| `test_workflows.py` | `test_a_workflow_tries_a_stalled_checkout_again` |  |  | git gives up on a connection that stands still, so actions/checkout can try again: three times, up to 20 seconds apart. |
| `test_workflows.py` | `test_there_are_workflows` |  |  | There are workflows. |
