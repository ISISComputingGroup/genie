from abc import ABCMeta, abstractmethod
from datetime import timedelta
from typing import TYPE_CHECKING, Any

import numpy.typing as npt

if TYPE_CHECKING:
    from genie_python.genie import _GetspectrumReturn
    from genie_python.genie_base_api import BaseAPI


class BaseDae(metaclass=ABCMeta):
    @abstractmethod
    def __init__(self, api: "BaseAPI", prefix: str = "") -> None:
        """
        The constructor.

        Args:
            api(genie_python.genie_epics_api.API): the API used for communication
            prefix: the PV prefix
        """

    @abstractmethod
    def set_verbose(self, verbose: bool) -> None:
        """
        Sets the verbosity of the DAE messages printed

        Args:
            verbose: bool setting

        Raise:
            Exception: if the supplied value is not a bool
        """

    @abstractmethod
    def begin_run(
        self,
        period: int | None = None,
        meas_id: str | None = None,
        meas_type: str | None = None,
        meas_subid: str | None = None,
        sample_id: str | None = None,
        delayed: bool = False,
        quiet: bool = False,
        paused: bool = False,
        prepost: bool = True,
    ) -> None:
        """Starts a data collection run.

        Args:
            period - the period to begin data collection in [optional]
            meas_id - the measurement id [optional]
            meas_type - the type of measurement [optional]
            meas_subid - the measurement sub-id[optional]
            sample_id - the sample id [optional]
            delayed - puts the period card to into delayed start mode [optional]
            quiet - suppress the output to the screen [optional]
            paused - begin in the paused state [optional]
            prepost - run pre and post commands [optional]
        """

    @abstractmethod
    def post_begin_check(self, verbose: bool = False) -> None:
        """
        Checks the BEGIN PV for errors after beginning a run.

        Args:
            verbose: whether to print verbosely
        """

    @abstractmethod
    def abort_run(self, prepost: bool = True) -> None:
        """
        Abort the current run.
            prepost - run pre and post commands [optional]
        """

    @abstractmethod
    def post_abort_check(self, verbose: bool = False) -> None:
        """
        Checks the ABORT PV for errors after aborting a run.

        Args:
            verbose: whether to print verbosely
        """

    @abstractmethod
    def end_run(
        self,
        verbose: bool = False,
        quiet: bool = False,
        immediate: bool = False,
        prepost: bool = True,
    ) -> None:
        """
        End the current run.

        Args:
            verbose: whether to print verbosely
            quiet: suppress the output to the screen [optional]
            immediate: end immediately, without waiting for a period sequence to finish [optional]
            prepost: run pre and post commands [optional]
        """

    @abstractmethod
    def post_end_check(self, verbose: bool = False) -> None:
        """
        Checks the END PV for errors after ending a run.

        Args:
            verbose: whether to print verbosely
        """

    @abstractmethod
    def recover_run(self) -> None:
        """
        Recovers the run if it has been aborted.

        The command should be run before the next run is started.
        Note: the run will be recovered in the paused state.
        """

    @abstractmethod
    def post_recover_check(self, verbose: bool = False) -> None:
        """
        Checks the RECOVER PV for errors after recovering a run.

        Args:
            verbose: whether to print verbosely
        """

    @abstractmethod
    def update_store_run(self) -> None:
        """
        Performs an update and a store operation in a combined operation.

        This is more efficient than doing the commands separately.
        """

    @abstractmethod
    def post_update_store_check(self, verbose: bool = False) -> None:
        """
        Checks the associated PV for errors after an update store.

        Args:
            verbose: whether to print verbosely
        """

    @abstractmethod
    def update_run(self) -> None:
        """
        Data is loaded from the DAE into the computer memory, but is not written to disk.
        """

    @abstractmethod
    def post_update_check(self, verbose: bool = False) -> None:
        """
        Checks the associated PV for errors after an update.

        Args:
            verbose: whether to print verbosely
        """

    @abstractmethod
    def store_run(self) -> None:
        """
        Data loaded into memory by a previous update_run command is now written to disk.
        """

    @abstractmethod
    def post_store_check(self, verbose: bool = False) -> None:
        """
        Checks the associated PV for errors after a store.

        Args:
            verbose: whether to print verbosely
        """

    @abstractmethod
    def snapshot_crpt(self, filename: str) -> None:
        """
        Save a snapshot of the CRPT.

        Args:
            filename - the name and location to save the file(s) to
        """

    @abstractmethod
    def post_snapshot_check(self, verbose: bool = False) -> None:
        """
        Checks the associated PV for errors after a snapshot.

        Args:
            verbose: whether to print verbosely
        """

    @abstractmethod
    def pause_run(self, immediate: bool = False, prepost: bool = True) -> None:
        """
        Pause the current run.

        Args:
            immediate: pause immediately, without waiting for a period sequence to complete
            prepost: run pre and post commands
        """

    @abstractmethod
    def post_pause_check(self, verbose: bool = False) -> None:
        """
        Checks the PAUSE PV for errors after pausing.

        Args:
            verbose: whether to print verbosely
        """

    @abstractmethod
    def resume_run(self, prepost: bool = True) -> None:
        """
        Resume the current run after it has been paused.
            prepost - run pre and post commands [optional]
        """

    @abstractmethod
    def post_resume_check(self, verbose: bool = False) -> None:
        """
        Checks the RESUME PV for errors after resuming.

        Args:
            verbose: whether to print verbosely
        """

    @abstractmethod
    def get_run_state(self) -> str:
        """
        Gets the current state of the DAE.

        Note: this value can take a few seconds to update after a change of state.

        Returns:
            string: the current run state

        Raises:
            Exception: if cannot retrieve value
        """

    @abstractmethod
    def get_run_number(self) -> str:
        """
        Gets the current run number.

        Returns:
            string: the current run number
        """

    @abstractmethod
    def get_period(self) -> int:
        """
        Gets the current period number.

        Returns:
            int: the current period
        """

    @abstractmethod
    def get_num_periods(self) -> int:
        """
        Gets the number of periods.

        Returns:
            int: the number of periods
        """

    @abstractmethod
    def set_period(self, period: int) -> None:
        """
        Change to the specified period.

        Args:
            period: the number of the period to change to

        Raises:
            IOError: if the DAE can not set the period to the given number.
        """

    @abstractmethod
    def get_uamps(self, period: bool = False) -> float:
        """
        Returns the current number of micro-amp hours.

        Args:
            period: whether to return the micro-amp hours for the current period [optional]
        """

    @abstractmethod
    def get_events(self) -> int:
        """
        Gets the total number of events for all the detectors.

        Returns:
            int: the total number of events
        """

    @abstractmethod
    def get_mevents(self) -> float:
        """
        Gets the total number of millions of events for all the detectors.

        Returns:
            float: the total number of millions of events
        """

    @abstractmethod
    def get_total_counts(self) -> int:
        """
        Gets the total counts for the current run.

        Returns:
            int: the total counts
        """

    @abstractmethod
    def get_good_frames(self, period: bool = False) -> int:
        """
        Gets the current number of good frames.

        Args:
            period: whether to get for the current period only [optional]

        Returns:
            int: the number of good frames
        """

    @abstractmethod
    def get_raw_frames(self, period: bool = False) -> int:
        """
        Gets the current number of raw frames.

        Args:
            period: whether to get for the current period only [optional]

        Returns:
            int: the number of raw frames
        """

    @abstractmethod
    def get_num_spectra(self) -> int:
        """
        Gets the number of spectra.

        Returns:
            int: the number of spectra
        """

    @abstractmethod
    def get_rb_number(self) -> str:
        """
        Gets the RB number for the current run.

        Returns:
            string: the current RB number
        """

    @abstractmethod
    def set_rb_number(self, rbno: str) -> None:
        """
        Set the RB number for the current run.

        Args:
            rbno (str): the new RB number
        """

    @abstractmethod
    def get_title(self) -> str:
        """
        Gets the title for the current run.

        Returns
            string: the current title
        """

    @abstractmethod
    def set_title(self, title: str) -> None:
        """
        Set the title for the current/next run.

        Args:
            title: the title to set
        """

    @abstractmethod
    def get_display_title(self) -> bool:
        """
        Gets the display title status for the current run.

        Returns
            boolean: the current display title status
        """

    @abstractmethod
    def set_display_title(self, display_title: bool) -> None:
        """
        Set the display title status for the current/next run.

        Args:
            display_title: the display title status to set
        """

    @abstractmethod
    def get_users(self) -> str:
        """
        Gets the users for the current run.

        Returns:
            string: the names
        """

    @abstractmethod
    def set_users(self, users: str) -> None:
        """
        Set the users for the current run.

        Args:
            users: the users as a comma-separated string
        """

    @abstractmethod
    def get_time_since_begin(self, get_timedelta: bool) -> float | timedelta:
        """
        Gets the time since start of the current run in seconds or in datetime
        Args:
            get_timedelta (bool): If true return the value as a datetime object,
                                  otherwise return seconds (defaults to false)
        Returns
            integer: the time since start in seconds if get_datetime is False
            datetime: the time since start in (Year-Month-Day  Hour:Minute:Second)
                      format if get_datetime is True
        """

    @abstractmethod
    def get_run_duration(self, period: bool = False) -> int:
        """
        Gets either the total run duration or the period duration

        Args:
            period: whether to return the duration for the current period [optional]

        Returns:
            int: the run duration in seconds
        """

    @abstractmethod
    def get_num_timechannels(self) -> int:
        """
        Gets the number of time channels.

        Returns:
            int: the number of time channels
        """

    @abstractmethod
    def get_monitor_counts(self) -> int:
        """
        Gets the number of monitor counts.

        Returns:
            int: the number of monitor counts
        """

    @abstractmethod
    def get_monitor_spectrum(self) -> int:
        """
        Gets the monitor spectrum.

        Returns:
            int: the detector number of the monitor
        """

    @abstractmethod
    def get_monitor_to(self) -> float:
        """
        Gets the monitor 'to' limit.

        Returns:
            float: the 'to' time for the monitor
        """

    @abstractmethod
    def get_monitor_from(self) -> float:
        """
        Gets the monitor 'from' limit.

        Returns:
            float: the 'from' time for the monitor
        """

    @abstractmethod
    def get_beam_current(self) -> float:
        """
        Gets the beam current.

        Returns:
            float: the current value
        """

    @abstractmethod
    def get_total_uamps(self) -> float:
        """
        Gets the total microamp hours for the current run.

        Returns:
            float: the total micro-amp hours.
        """

    @abstractmethod
    def get_spec_integrals(self) -> npt.NDArray[Any]:
        """
        Gets the event mode spectrum integrals.
        This includes spectrum 0

        Returns:
            numpy int array: the spectrum integrals
        """

    @abstractmethod
    def get_spec_data(self) -> npt.NDArray[Any]:
        """
        Gets the event mode spectrum data.
        This includes spectrum 0 and time bin 0

        Returns:
            numpy int array: the spectrum data
        """

    @abstractmethod
    def change_start(self) -> None:
        """
        Start a change operation.

        The operation is finished when change_finish is called.
        Between these two calls a sequence of other change commands can be called.
        For example: change_tables, change_tcb etc.

        Raises:
            ValueError: if the run state is not SETUP or change already started
        """

    @abstractmethod
    def change_finish(self) -> None:
        """
        End a change operation.

        The operation is begun when change_start is called.
        Between these two calls a sequence of other change commands can be called.
        For example: change_tables, change_tcb etc.

        Raises:
            ValueError: if the change has already finished
        """

    @abstractmethod
    def change_tables(
        self, wiring: str | None = None, detector: str | None = None, spectra: str | None = None
    ) -> None:
        """
        Load the wiring, detector and/or spectra tables.

        Args:
            wiring: the filename of the wiring table file [optional]
            detector: the filename of the detector table file [optional]
            spectra: the filename of the spectra table file [optional]
        """

    @abstractmethod
    def change_monitor(self, spec: int, low: float, high: float) -> None:
        """
        Change the monitor to a specified spectrum and range.

        Args:
            spec: the spectrum number (integer)
            low: the low end of the integral (float)
            high: the high end of the integral (float)

        Raises:
            TypeError: if a value supplied is not correctly typed
        """

    @abstractmethod
    def change_sync(self, source: str) -> None:
        """
        Change the source the DAE using for synchronisation.

        Args:
            source: the source to use ('isis', 'internal', 'smp', 'muon cerenkov',
                                       'muon ms', 'isis (first ts1)', 'isis (ts1 only)')

        Raises:
            Exception: if an invalid source is entered
        """

    @abstractmethod
    def change_tcb_file(self, tcb_file: str | None = None, default: bool = False) -> None:
        """
        Change the time channel boundaries.

        Args:
            tcb_file: the file to load [optional]
            default: load the default file "c:\\labview modules\\dae\\tcb.dat" [optional]

        Raises:
            Exception: if the TCB file is not specified or not found
        """

    @abstractmethod
    def change_tcb(
        self,
        low: float | None,
        high: float | None,
        step: float | None,
        trange: int,
        log: bool = False,
        regime: int = 1,
    ) -> None:
        """
        Change the time channel boundaries.

        Args:
            low: the lower limit
            high: the upper limit
            step: the step size
            trange: the time range (1 to 5)
            log: whether to use LOG binning [optional]
            regime: the time regime to set (1 to 6)[optional]
        """

    @abstractmethod
    def change_vetos(self, **params: bool) -> None:
        """
        Change the DAE veto settings.

        Args:
            clearall: remove all vetoes [optional]
            smp: set SMP veto [optional]
            ts2: set TS2 veto [optional]
            hz50: set 50 hz veto [optional]
            ext0: set external veto 0 [optional]
            ext1: set external veto 1 [optional]
            ext2: set external veto 2 [optional]
            ext3: set external veto 3 [optional]

        If clearall is specified then all vetoes are turned off,
        but it is possible to turn other vetoes back on at the same time.

        Example:
            Turns all vetoes off then turns the SMP veto back on
            >>> change_vetos(clearall=True, smp=True)
        """

    @abstractmethod
    def set_fermi_veto(
        self, enable: bool | None = None, delay: float = 1.0, width: float = 1.0
    ) -> None:
        """
        Configure the fermi chopper veto.

        Args:
            enable: enable the fermi veto
            delay: the veto delay
            width: the veto width

        Raises:
            Exception: if invalid typed value supplied.
        """

    @abstractmethod
    def set_num_soft_periods(self, number: int) -> None:
        """
        Sets the number of software periods for the DAE.

        Args:
            number: the number of periods to create

        Raises:
            Exception: if wrongly typed value supplied
        """

    @abstractmethod
    def set_period_mode(self, mode: str) -> None:
        """
        Sets the period mode for the DAE.

        Args:
            mode: the mode to switch to ('soft', 'int', 'ext')
        """

    @abstractmethod
    def configure_hard_periods(
        self,
        mode: str,
        period_file: str | None = None,
        sequences: int | None = None,
        output_delay: int | None = None,
        period: int | None = None,
        daq: bool = False,
        dwell: bool = False,
        unused: bool = False,
        frames: int | None = None,
        output: int | None = None,
        label: str | None = None,
    ) -> None:
        """
        Configures the DAE's hardware periods.

        Args:
            mode: set the mode to internal ('int') or external ('ext')

            Internal periods parameters [optional]:
                period_file: the file containing the internal period settings (ignores any
                             other settings)
                sequences: the number of period sequences
                output_delay: the output delay in microseconds
                period: the number of the period to set the following for:
                daq: period is an acquisition; if period is not set then applies for all periods
                dwell: period is a dwell; if period is not set then applies for all periods
                unused: period is a unused; if period is not set then applies for all periods
                frames: the number of frames to count for the period; if period is not set then
                        applies for all periods
                output: the binary output for the period; if period is not set then applies for
                        all periods
                label: the label for the period; if period is not set then applies for all periods

        Raises:
            Exception: if mode is not 'int' or 'ext'

        Examples:
            Setting external periods
            >>> enable_hardware_periods("ext")

            Setting internal periods from a file
            >>> enable_hardware_periods("int", "myperiods.txt")
        """

    @abstractmethod
    def configure_internal_periods(
        self,
        sequences: int | None = None,
        output_delay: int | None = None,
        period: int | None = None,
        daq: bool = False,
        dwell: bool = False,
        unused: bool = False,
        frames: int | None = None,
        output: int | None = None,
        label: str | None = None,
    ) -> None:
        """
        Configure the internal periods without switching to internal period mode.

        Args:
            sequences: the number of period sequences [optional]
            output_delay: the output delay in microseconds [optional]
            period: the number of the period to set values for [optional]
            daq:  the specified period is a aquisition period [optional]
            dwell: the specified period is a dwell period [optional]
            unused: the specified period is a unused period [optional]
            frames: the number of frames to count for the specified period [optional]
            output: the binary output the specified period [optional]
            label: the label for the period the specified period [optional]

        Note: if the period number is unspecified then the settings will be applied to all periods.

        Raises:
            Exception: if wrongly typed value supplied
        """

    @abstractmethod
    def define_hard_period(
        self,
        period: int | None = None,
        daq: bool = False,
        dwell: bool = False,
        unused: bool = False,
        frames: int | None = None,
        output: int | None = None,
        label: str | None = None,
    ) -> None:
        """
        Define the hardware periods.

        Args:
            period: the number of the period to set values for [optional]
            daq:  the specified period is a aquisition period [optional]
            dwell: the specified period is a dwell period [optional]
            unused: the specified period is a unused period [optional]
            frames: the number of frames to count for the specified period [optional]
            output: the binary output the specified period [optional]
            label: the label for the period the specified period [optional]

        Note: if the period number is unspecified then the settings will be applied to all periods.

        Raises:
            Exception: if supplied period is not a integer between 0 and 9
        """

    @abstractmethod
    def get_spectrum(
        self, spectrum: int, period: int = 1, dist: bool = True, use_numpy: bool | None = None
    ) -> "_GetspectrumReturn":
        """
        Gets a spectrum from the DAE via a PV.

        Args:
            spectrum: the spectrum number
            period: the period number
            dist: True to return as a distribution (default), False to return as a histogram
            use_numpy (None|boolean): True use numpy to return arrays, False return a list;
                                      None for use the default

        Returns:
            dict: all the spectrum data
        """

    @abstractmethod
    def in_transition(self) -> bool:
        """
        Checks whether the DAE is in transition.

        Returns:
            bool: is the DAE in transition
        """

    @abstractmethod
    def get_wiring_tables(self) -> list[str]:
        """
        Gets a list of wiring table choices.

        Returns:
            list: the table choices
        """

    @abstractmethod
    def get_spectra_tables(self) -> list[str]:
        """
        Gets a list of spectra table choices.

        Returns:
            list: the table choices
        """

    @abstractmethod
    def get_detector_tables(self) -> list[str]:
        """
        Gets a list of detector table choices.

        Returns:
            list: the table choices
        """

    @abstractmethod
    def get_period_files(self) -> list[str]:
        """
        Gets a list of period file choices.

        Returns:
            list: the table choices
        """

    @abstractmethod
    def get_tcb_settings(self, trange: int, regime: int = 1) -> dict[str, int]:
        """
        Gets a dictionary of the time channel settings.

        Args:
            regime: the regime to read (1 to 6)
            trange: the time range to read (1 to 5) [optional]

        Returns:
            dict: the low, high and step for the supplied range and regime
        """

    @abstractmethod
    def get_table_path(self, table_type: str) -> str | None: ...

    @abstractmethod
    def set_simulation_mode(self, mode: bool) -> None:
        """
        Sets the DAE simulation mode by writing to ICP_config.xml and restarting the
        DAE IOC and ISISICP
        Args:
            mode (bool): True to simulate the DAE, False otherwise
        """

    @abstractmethod
    def get_simulation_mode(self) -> bool:
        """
        Gets the DAE simulation mode.
        Returns:
            True if the DAE is in simulation mode, False otherwise.
        """

    @abstractmethod
    def integrate_spectrum(
        self, spectrum: int, period: int = 1, t_min: float | None = None, t_max: float | None = None
    ) -> float | None:
        """
        Integrates the spectrum within the time period and returns neutron counts.

        The underlying algorithm sums the counts from each bin, if a bin is split by the
        time region then a proportional fraction of the count for that bin is used.

        Args:
            spectrum (int): the spectrum number
            period (int, optional): the period
            t_min (float, optional): time of flight to start from
            t_max (float, optional): time of flight to finish at

        Returns:
            float: integral of the spectrum (neutron counts)
        """

    @abstractmethod
    def get_autosave_freq(self) -> int | None:
        """
        Gets the ICP autosave frequency (Frames).
        """

    @abstractmethod
    def set_autosave_freq(self, freq: int) -> None:
        """
        Sets the ICP autosave frequency (Frames).
        """
