# Streaming DAE status

Status of `StreamingDae` (`src/genie_python/genie_streaming_dae.py`) compared with the legacy
ISISICP `Dae` (`src/genie_python/genie_dae.py`).

**Tests:** `tests/test_genie_streaming_dae.py` has 43 passing tests.

## Contents

- [Unused PVs published by streaming IOCs](#unused-pvs-published-by-streaming-iocs)
- [Removed functions](#removed-functions)
- [Unavailable functions (need implementing)](#unavailable-functions-need-implementing)
- [Functions that do nothing on purpose](#functions-that-do-nothing-on-purpose)
- [Working, but some arguments are rejected](#working-but-some-arguments-are-rejected)
- [Behaviour that differs from the legacy DAE](#behaviour-that-differs-from-the-legacy-dae)
- [Test coverage](#test-coverage)
- [Known issues](#known-issues)

---

## Unused PVs published by streaming IOCs

### Run control and timing

| PV | Notes |
|---|---|
| `IRUNNUMBER` | Integer version of `RUNNUMBER`. Not needed. |
| `STOP_TIME` / `STOPTIME` | Legacy `genie_dae` doesn't use this either. |
| `FRAME_SYNC_DELAY` | |
| `FRAME_SYNC_DELAY:SP` | |
| `RUN_START_GPS_TIME` | |
| `RUN_END_GPS_TIME` | |
| `RUN_START_GPS_TIME_STR` | |
| `RUN_END_GPS_TIME_STR` | |

### Periods and counters

| PV | Notes |
|---|---|
| `NUMPERIODS:MAX` | |
| `RAWUAH_PD` | |

### Vetoes

| PV | Notes |
|---|---|
| `VETO:SP` | Could be used to implement `change_vetos` / `clear_vetoes`. |
| `VETO:HARD` | |
| `VETO:ENABLED` | |
| `VETO:RECENT:PERCENT` | |
| `VETO:RECENT:COUNT` | |
| `VETO:RUN:PERCENT` | |
| `VETO:RUN:COUNT` | |

### Binning and spectra

| PV | Notes |
|---|---|
| `TCB:LINEAR:START` | Could replace the removed `change_tcb` / `get_tcb_settings`. |
| `TCB:LINEAR:END` | |
| `TCB:LINEAR:NUM` | |
| `DETSPECMAP` | |
| `SPEC:<period>:<spectrum>:X` | Bin centres. In the PV lookup but no longer read, because `get_spectrum` now uses `XE`. |
| `NUMTIMECHANNELS` | In the PV lookup but not read, because `get_num_timechannels` is removed. |

### Streaming metadata (may need new functions)

| PV | Notes |
|---|---|
| `EVENTMESSAGES` | |
| `EVENTMODEFILEMB` | |
| `EVENTMODEDATARATE` | |
| `PROCESSINGLAG` | |
| `DIAGNOSTICSLAG` | |

### Other PV lookup entries that aren't read

| PV | Notes |
|---|---|
| `ED:SURNAME` (`users_surname`) | `get_users` reads `ED:USERNAME:DAE:SP` instead. |
| `KDAEDIAG:SPECDATA.NORD` (`specdata_size`) | Not needed: PVA returns correctly sized arrays, so `get_spec_data` doesn't truncate. Could be removed from the lookup. |

---

## Removed functions

These raise `NotImplementedError` with a "does not exist on the streaming DAE" message. They
won't come back.

| Function | Reason |
|---|---|
| `get_autosave_freq` | No CRPT, so nothing to autosave. |
| `set_autosave_freq` | No CRPT, so nothing to autosave. |
| `sum_all_dae_memory` | No DAE histogram memory. Use `sum_all_spectra()`, which is itself still unavailable. |
| `get_memory_used` | No DAE histogram memory. |
| `temporarily_kill_icp` | No ISISICP process. |
| `get_eventmode_fraction` | The streaming DAE is event mode only, so it would always be 1.0. |
| `change_tcb` | Binning is now a diagnostics concern. See `set_diagnostic_binning` (not written yet). |
| `change_tcb_file` | As above. |
| `get_tcb_settings` | See `get_diagnostic_binning` (not written yet). |
| `get_num_timechannels` | See the diagnostic and NeXus histogram time channels. |
| `update_run`, `store_run`, `update_store_run` | No CRPT. |
| `post_update_check`, `post_store_check`, `post_update_store_check` | No CRPT. |

> **CRPT** is the Current Run Parameter Table, the old in-memory copy of the run. The streaming
> DAE writes data continuously from Kafka instead.

---

## Unavailable functions (need implementing)

These raise `NotImplementedError` with an "is not available yet" message, naming the component
they depend on.

### kafka_dae_diagnostics (11)

| Area | Functions |
|---|---|
| Counters | `get_total_counts`, `get_total_dae_counts`, `get_npratio`, `sum_all_spectra` |
| Run timing | `get_run_duration(period=True)` |
| Monitor | `get_monitor_spectrum`, `get_monitor_counts`, `get_monitor_from`, `get_monitor_to`, `change_monitor` |
| Data | `get_spec_integrals` |

### kafka_dae_control (5)

| Area | Functions |
|---|---|
| Title | `set_title`, `get_display_title`, `set_display_title` |
| Periods | `get_period_seq` |
| Messages | `_print_verbose_messages` (needs a message log PV) |

### INSTETC (1)

| Area | Functions |
|---|---|
| Title | `get_title` |

### event_udp_to_kafka (5)

| Area | Functions |
|---|---|
| Detector tables | `change_tables`, `get_wiring_tables`, `get_spectra_tables`, `get_detector_tables`, `get_table_path` |

### Hardware period table PV (4)

`configure_hard_periods`, `configure_internal_periods`, `define_hard_period`, `get_period_files`

### Vetoes, on kafka_dae_control (2)

`change_vetos`, `clear_vetoes`

### Fermi chopper veto timing PV (1)

`set_fermi_veto`

### NeXus filewriter (2)

`snapshot_crpt`, `post_snapshot_check`

### Streaming DAE simulation mode (2)

`get_simulation_mode`, `set_simulation_mode`

---

## Functions that do nothing on purpose

| Function | Reason |
|---|---|
| `post_begin_check`, `post_end_check`, `post_abort_check`, `post_pause_check`, `post_resume_check`, `post_recover_check` | The IOC fails the put itself if a transition fails, so there's nothing extra to check. `genie.py` calls these after every transition. |
| `change_start`, `change_finish` | There's no change cache. Would need event_udp_to_kafka if a change block is ever needed. |
| `in_transition`, `is_changing` | Always return `False`. |

---

## Working, but some arguments are rejected

| Function | Rejected arguments |
|---|---|
| `begin_run` | `delayed=True`, `prepost=False` |
| `end_run` | `immediate=True`, `prepost=False`. `verbose=True` fails through `_print_verbose_messages`. |
| `pause_run` | `immediate=True`, `prepost=False` |
| `resume_run` | `prepost=False` |
| `abort_run` | `prepost=False` |
| `set_num_soft_periods` | Values below 1, or when the period type isn't `COMPUTER` |
| `set_period_mode` | `UNKNOWN` (read-only) |
| `set_timing_source` | `UNKNOWN` (read-only) |
| `change_sync` | `muon cerenkov`, `muon ms` (no matching `TimingSource`) |

---

## Behaviour that differs from the legacy DAE

| Area | Legacy `Dae` | `StreamingDae` |
|---|---|---|
| `get_spectrum` x-axis | `:X` PV truncated to NORD | `:XE` bin edges. All N+1 edges for counts and the left N edges for a distribution, which matches the legacy output. |
| `get_spectrum` NORD | Truncates the arrays to `.NORD` | No truncation. PVA returns correctly sized arrays (`NUMTIMECHANNELS` long). |
| `integrate_spectrum` | Uses `searchsorted` plus partial bins. Returns `None` if data is missing. | Uses `np.interp` over the cumulative sum, which gives the same results. Raises `ValueError` if data is missing. |
| `get_good_frames`, `get_raw_frames`, `get_uamps` | `period=True` reads one value for the current period | `period=True` reads the per-period array and indexes it with `period_i` (default: last). |
| `get_period_type` / `set_period_mode` | `soft`, `int`, `ext` | `PeriodType` enum. Legacy names are mapped. |
| `get_timing_source` / `change_sync` | Strings | `TimingSource` enum. `change_sync` maps the legacy names. |
| `begin_run` warnings | Simulation mode and test clock warnings | Test clock warning only |
| `get_spec_data` | Truncates to `SPECDATA.NORD` | No truncation. PVA returns correctly sized arrays. |

---

## Test coverage

### Covered

| Area | Tests |
|---|---|
| PV names | `_get_dae_pv_name` (lower and mixed case), `_prefix_pv_name` (`None` and a set prefix) |
| `set_period` | RUNNING, PAUSED, INVALID alarm |
| `begin_run` | Test clock warning shown or not shown |
| `get_spectrum` | `dist=True` and `dist=False` |
| `integrate_spectrum` | Whole range, unspecified range, single bin, partial bins, all three error cases |
| `set_users` | Empty, single and multiple users |
| `get_spec_data` | Returned values |
| Run state transitions | begin, abort, end, pause and resume across SETUP, RUNNING, PAUSED, ENDING and PAUSING |

### Not covered: working functions

**Run control**
- `recover_run`
- `begin_run` options: `paused=True` (sets options to 2), `delayed=True` (raises an error),
  `period=...`, the `meas_id` / `meas_type` / `meas_subid` / `sample_id` sample parameters,
  and `quiet=True`
- `end_run`: `immediate=True` (raises an error) and `verbose=True`
- `pause_run`: `immediate=True` (raises an error)
- `prepost=False` on any run control function, which goes through `_check_prepost_supported`
  and raises an error
- `set_verbose`: setting a bool, and the `TypeError` for anything else

**State**
- `get_run_state`: runs in every run-state test, but nothing checks what it returns or that it
  turns `OSError` into its own message
- `in_transition` and `is_changing`: both always return `False`
- `is_hardware_running`

**Run metadata**
- `get_run_number`: called inside `begin_run` and `end_run`, but its result is never checked
- `get_users`: called inside `begin_run`, but the joining with commas and "and" is never
  checked
- `get_rb_number` and `set_rb_number`
- `get_starttime`
- `get_time_since_begin`: both `get_timedelta` modes, plus its run-state guard
- `get_run_duration`: both `period=False` and `period=True` (raises an error)

**Counters**
- `get_good_frames`, `get_raw_frames`, `get_uamps`: both the total and the per-period
  branches, including `period_i`
- `get_total_uamps`, `get_events`, `get_mevents`, `get_countrate`, `get_beam_current`,
  `get_raw_beam_current`

**Periods**
- `get_period`
- `get_num_periods`: only appears in the `set_period` error message
- `get_period_type`
- `set_period_mode`: the legacy names `soft` / `int` / `ext`, names in different cases, an
  invalid name, and `UNKNOWN` (raises an error)
- `set_num_soft_periods`: a value below 1 raises an error, and so does any period type other
  than `COMPUTER`. The successful write is also untested.

**Vetoes, timing and spectra**
- `get_veto_names`: a comma-separated string, a list, `None`, and an unsupported type (raises
  an error)
- `get_timing_source`: every test so far mocks it out
- `set_timing_source`: a valid source, an invalid string, and `UNKNOWN` (raises an error)
- `change_sync`: each legacy name in the lookup table, and an invalid name (raises an error)
- `get_num_spectra`

**Helpers**
- `test_clock_warning` and `simulation_mode_warning`: both are mocked out, so nothing checks
  what they print
- `_prefix_pv_name` with `inst_prefix=""`
- `_get_pv_value` and `_set_pv_value`: only run indirectly

### Not covered: functions that do nothing

A single test that calls each one and checks nothing happens would cover them:

- `post_begin_check`, `post_end_check`, `post_abort_check`, `post_pause_check`,
  `post_resume_check`, `post_recover_check`
- `change_start`, `change_finish`

### Not covered: functions that should raise `NotImplementedError`

Nothing checks that these actually raise. One parameterised test could cover all of them.

| Area | Functions |
|---|---|
| Run metadata | `get_title`, `set_title`, `get_display_title`, `set_display_title` |
| Counters | `get_total_counts`, `get_total_dae_counts`, `get_npratio`, `sum_all_spectra`, `get_eventmode_fraction` |
| Periods | `get_period_seq`, `configure_hard_periods`, `configure_internal_periods`, `define_hard_period`, `get_period_files` |
| Vetoes | `clear_vetoes`, `change_vetos`, `set_fermi_veto` |
| Monitors | `get_monitor_spectrum`, `get_monitor_counts`, `get_monitor_from`, `get_monitor_to`, `change_monitor` |
| Tables | `change_tables`, `get_wiring_tables`, `get_spectra_tables`, `get_detector_tables`, `get_table_path` |
| Time channels | `change_tcb`, `change_tcb_file`, `get_tcb_settings`, `get_num_timechannels` |
| Spectra | `get_spec_integrals` |
| Simulation | `get_simulation_mode`, `set_simulation_mode` |
| Run storage | `update_run`, `store_run`, `update_store_run`, `post_update_check`, `post_store_check`, `post_update_store_check`, `snapshot_crpt`, `post_snapshot_check` |
| Removed | `get_autosave_freq`, `set_autosave_freq`, `sum_all_dae_memory`, `get_memory_used`, `temporarily_kill_icp` |
| Messages | `_print_verbose_messages` (reached when `end_run` is called with `verbose=True`) |

> `temporarily_kill_icp` is a `@contextmanager`, so the error only appears when the `with`
> block is entered, not when the function is called.

---

## Known issues

Each of these has a `TODO` comment in `genie_streaming_dae.py`.

- **`get_users` has a branch that can't run.** `if not names_list` is never true, because
  splitting an empty string gives `[""]`. An empty PV returns `""` by accident.
- **The per-period counters don't ask for numpy.** `get_good_frames`, `get_raw_frames` and
  `get_uamps` index into the per-period PV result without `use_numpy=True`. Depending on the API
  default, the result could be a list or a scalar.
- **`get_uamps` per-period cast is wrong.** It casts to `npt.NDArray[np.int32]`, but uamps are
  floats.
- **The `begin_run` simulation warning check is commented out.** `simulation_mode_warning` is
  never called.
