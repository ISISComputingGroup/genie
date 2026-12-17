# This file is part of the ISIS IBEX application.
# Copyright (C) 2012-2016 Science & Technology Facilities Council.
# All rights reserved.
#
# This program is distributed in the hope that it will be useful.
# This program and the accompanying materials are made available under the
# terms of the Eclipse Public License v1.0 which accompanies this distribution.
# EXCEPT AS EXPRESSLY SET FORTH IN THE ECLIPSE PUBLIC LICENSE V1.0, THE PROGRAM
# AND ACCOMPANYING MATERIALS ARE PROVIDED ON AN "AS IS" BASIS, WITHOUT WARRANTIES
# OR CONDITIONS OF ANY KIND.  See the Eclipse Public License v1.0 for more details.
#
# You should have received a copy of the Eclipse Public License v1.0
# along with this program; if not, you can obtain a copy from
# https://www.eclipse.org/org/documents/epl-v10.php or
# http://opensource.org/licenses/eclipse-1.0.php

# pyright: reportMissingParameterType=false
import itertools
import unittest
from unittest.mock import MagicMock, patch

import numpy as np
from hamcrest import assert_that, calling, close_to, is_, raises

from genie_python.genie_streaming_dae import StreamingDae, TimingSource
from genie_python.utilities import dehex_and_decompress

YC_RETURN = [0.0, 1.0, 2.0, 3.0, 4.0, 5.0]
WIDTHS = [2.0, 3.0, 4.0, 5.0, 6.0, 7.0]
Y_RETURN = [yc / width for yc, width in zip(YC_RETURN, WIDTHS)]
NUM_TIME_CHANNELS = len(YC_RETURN)
XE_RETURN = [10.0 + sum(WIDTHS[0:i]) for i in range(NUM_TIME_CHANNELS + 1)]
X_RETURN = [(lo + hi) / 2 for lo, hi in itertools.pairwise(XE_RETURN)]

SPECINT = [1.0, 2.0]
SPECDATA = [1.0, 2.0, 3.0, 4.0]


class TestGenieStreamingDAE(unittest.TestCase):
    def setUp(self):
        self.api = MagicMock()
        self.dae = StreamingDae(self.api, "")

    @patch.dict("genie_python.genie_streaming_dae.DAE_PVS_LOOKUP", {"period_rbv": "DAE:PERIOD:RBV"})
    def test_GIVEN_lower_case_DAE_name_WHEN_get_dae_pv_name_THEN_get_correct_pv_name(self):
        self.assertEqual(self.dae._get_dae_pv_name("period_rbv"), "DAE:PERIOD:RBV")

    @patch.dict("genie_python.genie_streaming_dae.DAE_PVS_LOOKUP", {"period_rbv": "DAE:PERIOD:RBV"})
    def test_GIVEN_sentence_case_DAE_name_WHEN_get_dae_pv_name_THEN_get_correct_pv_name(self):
        self.assertEqual(self.dae._get_dae_pv_name("Period_Rbv"), "DAE:PERIOD:RBV")

    def test_GIVEN_pv_name_WHEN_no_inst_prefix_THEN_get_get_unchanged_pv_name(self):
        self.dae.inst_prefix = None
        self.assertEqual(self.dae._prefix_pv_name("DAE:PERIOD:SP"), "DAE:PERIOD:SP")

    def test_GIVEN_pv_name_WHEN_has_inst_prefix_THEN_get_get_full_pv_name(self):
        self.dae.inst_prefix = "TE:NDW1801:"
        self.assertEqual(self.dae._prefix_pv_name("DAE:PERIOD:SP"), "TE:NDW1801:DAE:PERIOD:SP")

    def test_GIVEN_in_running_state_and_period_pv_no_alarm_WHEN_set_period_called_THEN_value_error_thrown(
        self,
    ):
        self.dae.api.get_pv_value = MagicMock(return_value="RUNNING")
        self.dae.api.get_pv_alarm = MagicMock(return_value="NO_ALARM")

        self.assertRaises(ValueError, self.dae.set_period, 1)

    def test_GIVEN_in_paused_state_and_period_pv_no_alarm_WHEN_set_period_called_THEN_no_exception_thrown(
        self,
    ):
        self.dae.api.get_pv_value = MagicMock(return_value="PAUSED")
        self.dae.api.get_pv_alarm = MagicMock(return_value="NO_ALARM")

        self.dae.set_period(1)

    def test_GIVEN_in_setup_state_and_period_pv_invalid_alarm_WHEN_set_period_called_THEN_io_error_thrown(
        self,
    ):
        self.dae.api.get_pv_value = MagicMock(return_value="SETUP")
        self.dae.api.get_pv_alarm = MagicMock(return_value="INVALID")

        self.assertRaises(IOError, self.dae.set_period, -1)

    def test_GIVEN_in_test_clock_AND_not_in_simulation_mode_WHEN_begin_run_THEN_user_is_warned(
        self,
    ):
        self.dae.api.get_pv_value = MagicMock(return_value="SETUP")
        self.dae.get_timing_source = MagicMock(return_value=TimingSource.INTERNAL_TEST_CLOCK)
        sim_mock_warning = MagicMock()
        clock_mock_warning = MagicMock()
        self.dae.test_clock_warning = clock_mock_warning
        self.dae.simulation_mode_warning = sim_mock_warning

        self.dae.begin_run()

        sim_mock_warning.assert_not_called()
        clock_mock_warning.assert_called_once()

    def test_GIVEN_not_in_test_clock_not_in_simulation_mode_WHEN_begin_run_THEN_user_is_warned(
        self,
    ):
        self.dae.api.get_pv_value = MagicMock(return_value="SETUP")
        self.dae.get_timing_source = MagicMock(return_value=TimingSource.ISIS)
        sim_mock_warning = MagicMock()
        clock_mock_warning = MagicMock()
        self.dae.test_clock_warning = clock_mock_warning
        self.dae.simulation_mode_warning = sim_mock_warning

        self.dae.begin_run()

        sim_mock_warning.assert_not_called()
        clock_mock_warning.assert_not_called()

    def get_y_or_yc_pv_value(self, pv, _, use_numpy=False):
        if pv.endswith(":XE"):
            result = XE_RETURN
        elif pv.endswith(":X"):
            result = X_RETURN
        elif pv.endswith(":YC"):
            result = YC_RETURN
        else:
            result = Y_RETURN

        if use_numpy:
            return np.array(result)
        else:
            return result

    def test_WHEN_get_spectrum_dist_true_THEN_returns_distribution_with_left_bin_edges(self):
        self.api.get_pv_value = MagicMock(side_effect=self.get_y_or_yc_pv_value)
        spectrum = self.dae.get_spectrum(1, 1, True)
        self.assertEqual(spectrum["signal"], Y_RETURN, "Should return value of get_spectrum_y")
        self.assertEqual(spectrum["time"], XE_RETURN[:-1], "Should return left bin edges")
        self.assertEqual(spectrum["mode"], "distribution", "Should return 'distribution'")

    def test_WHEN_get_spectrum_dist_false_THEN_returns_counts_with_all_bin_edges(self):
        self.api.get_pv_value = MagicMock(side_effect=self.get_y_or_yc_pv_value)
        spectrum = self.dae.get_spectrum(1, 1, False)
        self.assertEqual(spectrum["signal"], YC_RETURN, "Should return value of get_spectrum_yc")
        self.assertEqual(spectrum["time"], XE_RETURN, "Should return all bin edges")

        assert spectrum["signal"] is not None
        assert spectrum["time"] is not None

        self.assertEqual(
            len(spectrum["signal"]) + 1,
            len(spectrum["time"]),
            "x_size should be one larger than y_size",
        )
        self.assertEqual(spectrum["mode"], "non-distribution", "should return 'non-distribution'")

    def test_WHEN_get_spectrum_integrate_for_whole_range_THEN_whole_integrated_range(self):
        self.api.get_pv_value = MagicMock(side_effect=self.get_y_or_yc_pv_value)

        result = self.dae.integrate_spectrum(1, 1, XE_RETURN[0], XE_RETURN[-1])

        expected_result = sum(YC_RETURN)
        assert_that(result, is_(expected_result))

    def test_WHEN_get_spectrum_integrate_for_unspecified_range_THEN_get_whole_range(self):
        self.api.get_pv_value = MagicMock(side_effect=self.get_y_or_yc_pv_value)

        result = self.dae.integrate_spectrum(1, 1)

        expected_result = sum(YC_RETURN)
        assert_that(result, is_(expected_result))

    def test_WHEN_get_spectrum_integrate_for_one_count_THEN_get_just_that_count(self):
        self.api.get_pv_value = MagicMock(side_effect=self.get_y_or_yc_pv_value)

        result = self.dae.integrate_spectrum(1, 1, XE_RETURN[1], XE_RETURN[2])

        assert_that(result, is_(YC_RETURN[1]))

    def test_WHEN_get_spectrum_integrate_for_count_partial_first_bin_top_limit_not_on_boundry_THEN_get_part_of_count(
        self,
    ):
        self.api.get_pv_value = MagicMock(side_effect=self.get_y_or_yc_pv_value)

        result = self.dae.integrate_spectrum(1, 1, XE_RETURN[1], XE_RETURN[1] + WIDTHS[1] * 0.25)

        assert_that(result, is_(YC_RETURN[1] * 0.25))

    def test_WHEN_get_spectrum_integrate_for_count_partial_first_bin_lower_limit_no_on_boundryTHEN_get_part_of_count(
        self,
    ):
        self.api.get_pv_value = MagicMock(side_effect=self.get_y_or_yc_pv_value)

        result = self.dae.integrate_spectrum(1, 1, XE_RETURN[1] + WIDTHS[1] * 0.25, XE_RETURN[2])

        assert_that(result, is_(YC_RETURN[1] * 0.75))

    def test_WHEN_get_spectrum_integrate_for_count_partial_of_two_different_bins_none_apart_THEN_get_part_of_count(
        self,
    ):
        self.api.get_pv_value = MagicMock(side_effect=self.get_y_or_yc_pv_value)

        result = self.dae.integrate_spectrum(
            1, 1, XE_RETURN[1] + WIDTHS[1] * 0.25, XE_RETURN[2] + WIDTHS[2] * 0.4
        )

        expected_from_low_bin = YC_RETURN[1] * 0.75
        expected_from_high_bin = YC_RETURN[2] * 0.4
        assert_that(result, is_(close_to(expected_from_high_bin + expected_from_low_bin, 1e-6)))

    def test_WHEN_get_spectrum_integrate_for_count_partial_of_two_different_bins_one_apart_THEN_get_part_of_count(
        self,
    ):
        self.api.get_pv_value = MagicMock(side_effect=self.get_y_or_yc_pv_value)

        result = self.dae.integrate_spectrum(
            1, 1, XE_RETURN[1] + WIDTHS[1] * 0.25, XE_RETURN[3] + WIDTHS[3] * 0.4
        )

        expected_from_low_bin = YC_RETURN[1] * 0.75
        expected_from_middle_bin = YC_RETURN[2]
        expected_from_high_bin = YC_RETURN[3] * 0.4
        assert_that(
            result,
            is_(
                close_to(
                    expected_from_high_bin + expected_from_middle_bin + expected_from_low_bin, 1e-6
                )
            ),
        )

    def test_WHEN_get_spectrum_integrate_for_count_partial_of_one_bins_THEN_get_part_of_count(self):
        self.api.get_pv_value = MagicMock(side_effect=self.get_y_or_yc_pv_value)

        result = self.dae.integrate_spectrum(
            1, 1, XE_RETURN[1] + WIDTHS[1] * 0.25, XE_RETURN[1] + WIDTHS[1] * 0.4
        )

        expected = YC_RETURN[1] * (0.4 - 0.25)
        assert_that(result, is_(close_to(expected, 1e-6)))

    def test_WHEN_get_spectrum_integrate_and_low_limit_is_below_lowest_bin_THEN_error(self):
        self.api.get_pv_value = MagicMock(side_effect=self.get_y_or_yc_pv_value)

        assert_that(
            calling(self.dae.integrate_spectrum).with_args(1, 1, XE_RETURN[0] - 0.01, XE_RETURN[1]),
            raises(ValueError),
        )

    def test_WHEN_get_spectrum_integrate_and_upper_limit_is_above_highest_bin_THEN_error(self):
        self.api.get_pv_value = MagicMock(side_effect=self.get_y_or_yc_pv_value)

        assert_that(
            calling(self.dae.integrate_spectrum).with_args(1, 1, XE_RETURN[0], XE_RETURN[-1] + 0.1),
            raises(ValueError),
        )

    def test_WHEN_get_spectrum_integrate_and_upper_limit_is_below_lower_limit_THEN_error(self):
        self.api.get_pv_value = MagicMock(side_effect=self.get_y_or_yc_pv_value)

        assert_that(calling(self.dae.integrate_spectrum).with_args(1, 1, 10, 9), raises(ValueError))

    def test_WHEN_users_set_with_empty_string_THEN_new_users_sent_to_db_server(self):
        self.api.set_pv_value = MagicMock()

        self.dae.set_users("")

        set_pv_arguments = self.api.set_pv_value.call_args_list[0][0]

        self.assertEqual("ED:USERNAME:SP", set_pv_arguments[0])
        self.assertEqual("[]", dehex_and_decompress(set_pv_arguments[1]))
        self.assertEqual(True, set_pv_arguments[2])

    def test_WHEN_users_set_with_single_user_THEN_new_users_sent_to_db_server(self):
        self.api.set_pv_value = MagicMock()

        self.dae.set_users("Smith")

        set_pv_arguments = self.api.set_pv_value.call_args_list[0][0]

        self.assertEqual("ED:USERNAME:SP", set_pv_arguments[0])
        self.assertEqual('[{"name": "Smith"}]', dehex_and_decompress(set_pv_arguments[1]))
        self.assertEqual(True, set_pv_arguments[2])

    def test_WHEN_users_set_with_multiple_users_THEN_new_users_sent_to_db_server(self):
        self.api.set_pv_value = MagicMock()

        self.dae.set_users("Smith, Jones")

        set_pv_arguments = self.api.set_pv_value.call_args_list[0][0]

        self.assertEqual("ED:USERNAME:SP", set_pv_arguments[0])
        self.assertEqual(
            '[{"name": "Smith"}, {"name": "Jones"}]', dehex_and_decompress(set_pv_arguments[1])
        )
        self.assertEqual(True, set_pv_arguments[2])

    def get_specdata_pv_value(self, pv, _, use_numpy=False):
        if "KDAEDIAG:SPECDATA.NORD" in pv:
            result = len(SPECDATA)
        elif "KDAEDIAG:SPECDATA" in pv:
            result = SPECDATA
        else:
            result = []
        if use_numpy:
            return np.array(result)
        else:
            return result

    def test_WHEN_get_specdata_called_THEN_expected_values(self):
        self.api.get_pv_value = MagicMock(side_effect=self.get_specdata_pv_value)
        data = self.dae.get_spec_data()
        self.assertTrue((data == SPECDATA).all())


class TestGenieStreamingDAERunStateTransitions(unittest.TestCase):
    def setUp(self):
        self.api = MagicMock()
        self.dae = StreamingDae(self.api, "")

    def set_run_state(self, new_runstate):
        self.dae.api.get_pv_value = MagicMock(return_value=new_runstate)

    def test_GIVEN_in_setup_state_WHEN_begin_run_called_THEN_no_exception_thrown(self):
        self.set_run_state("SETUP")
        self.dae.get_timing_source = MagicMock(return_value=TimingSource.ISIS)
        self.dae.begin_run()

    def test_GIVEN_in_setup_state_WHEN_abort_run_called_THEN_exception_thrown(self):
        self.set_run_state("SETUP")

        with self.assertRaises(Exception):
            self.dae.abort_run()

    def test_GIVEN_in_setup_state_WHEN_end_run_called_THEN_exception_thrown(self):
        self.set_run_state("SETUP")

        with self.assertRaises(Exception):
            self.dae.end_run()

    def test_GIVEN_in_setup_state_WHEN_pause_run_called_THEN__exception_thrown(self):
        self.set_run_state("SETUP")

        with self.assertRaises(Exception):
            self.dae.pause_run()

    def test_GIVEN_in_setup_state_WHEN_resume_run_called_THEN_exception_thrown(self):
        self.set_run_state("SETUP")

        with self.assertRaises(Exception):
            self.dae.resume_run()

    def test_GIVEN_in_running_state_WHEN_begin_run_called_THEN_exception_thrown(self):
        self.set_run_state("RUNNING")

        with self.assertRaises(Exception):
            self.dae.begin_run()

    def test_GIVEN_in_running_state_WHEN_abort_run_called_THEN_no_exception_thrown(self):
        self.set_run_state("RUNNING")

        self.dae.abort_run()

    def test_GIVEN_in_running_state_WHEN_end_run_called_THEN_no_exception_thrown(self):
        self.set_run_state("RUNNING")

        self.dae.end_run()

    def test_GIVEN_in_running_state_WHEN_pause_run_called_THEN_no_exception_thrown(self):
        self.set_run_state("RUNNING")

        self.dae.pause_run()

    def test_GIVEN_in_running_state_WHEN_resume_run_called_THEN_exception_thrown(self):
        self.set_run_state("RUNNING")

        with self.assertRaises(Exception):
            self.dae.resume_run()

    def test_GIVEN_in_paused_state_WHEN_begin_run_called_THEN_exception_thrown(self):
        self.set_run_state("PAUSED")

        with self.assertRaises(Exception):
            self.dae.begin_run()

    def test_GIVEN_in_paused_state_WHEN_abort_run_called_THEN_no_exception_thrown(self):
        self.set_run_state("PAUSED")

        self.dae.abort_run()

    def test_GIVEN_in_paused_state_WHEN_end_run_called_THEN_no_exception_thrown(self):
        self.set_run_state("PAUSED")

        self.dae.end_run()

    def test_GIVEN_in_paused_state_WHEN_pause_run_called_THEN_exception_thrown(self):
        self.set_run_state("PAUSED")

        with self.assertRaises(Exception):
            self.dae.pause_run()

    def test_GIVEN_in_ending_state_WHEN_end_run_called_THEN_no_exception_thrown(self):
        self.set_run_state("ENDING")

        self.dae.end_run()

    def test_GIVEN_in_pausing_state_WHEN_pause_run_called_THEN_no_exception_thrown(self):
        self.set_run_state("PAUSING")

        self.dae.pause_run()

    def test_GIVEN_in_paused_state_WHEN_resume_run_called_THEN_no_exception_thrown(self):
        self.set_run_state("PAUSED")

        self.dae.resume_run()
