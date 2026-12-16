from abc import ABCMeta, abstractmethod
from collections.abc import Iterable
from typing import TYPE_CHECKING, Any

from genie_python.genie_base_wrapper import Wrapper

if TYPE_CHECKING:
    from genie_python.genie import (
        PVValue,
        _CgetReturn,
        _GetbeamlineparsReturn,
        _GetSampleParsReturn,
    )
    from genie_python.genie_base_dae import BaseDae
    from genie_python.genie_logging import GenieLogger


class BaseAPI(metaclass=ABCMeta):
    logger: "GenieLogger"

    @abstractmethod
    def get_instrument(self) -> str | None:
        """
        Gets the name of the local instrument (e.g. NDW1234, DEMO, EMMA-A)

        Returns:
            the name of the local instrument
        """

    @abstractmethod
    def get_instrument_full_name(self) -> str: ...

    @abstractmethod
    def set_instrument(
        self, machine_identifier: str, globs: dict[str, Any], import_instrument_init: bool = True
    ) -> None:
        """
        Set the instrument being used by setting the PV prefix or by the
        hostname if no prefix was passed.

        Will do some checking to allow you to pass instrument names in so.

        Args:
            machine_identifier: should be the pv prefix but also accepts
            instrument name; if none defaults to computer host name
            globs: globals
            import_instrument_init (bool): if True import the instrument init
                                           from the config area; otherwise don't
        """

    @abstractmethod
    def prefix_pv_name(self, name: str) -> str:
        """
        Adds the instrument prefix to the specified PV.
        """

    @abstractmethod
    def set_pv_value(
        self,
        name: str,
        value: "PVValue|bytes",
        wait: bool = False,
        attempts: int = 3,
        is_local: bool = False,
        wrapper: "type[Wrapper] | None" = None,
    ) -> None:
        """
        Set the PV to a value.

        When setting a PV value this call should be used unless there is a special requirement.

        Args:
            name: the PV name
            value: the value to set. If this is None, do nothing.
            wait: wait for the value to be set before returning
            is_local (bool, optional): whether to automatically prepend the
                                       local inst prefix to the PV name
            attempts: number of attempts to try to set the pv value
            wrapper: the PV access wrapper to use; None for the API's wrapper
        """

    @abstractmethod
    def get_pv_value(
        self,
        name: str,
        to_string: bool = False,
        attempts: int = 3,
        is_local: bool = False,
        use_numpy: bool | None = None,
        wrapper: "type[Wrapper] | None" = None,
    ) -> "PVValue":
        """
        Get the current value of the PV.

        When getting a PV value this call should be used unless there is a special requirement.

        Args:
            name: the PV name
            to_string (bool, optional): whether to cast it to a string
            attempts (int, optional): the number of times it tries to read the pv before
                                      throwing an exception if it
            can not
            is_local (bool, optional): whether to automatically prepend the local inst prefix
                                       to the PV name
            use_numpy (None|boolean): True use numpy to return arrays, False return a list;
                                      None for use the default
            wrapper: the PV access wrapper to use; None for the API's wrapper
        """

    @abstractmethod
    def pv_exists(
        self,
        name: str,
        fail_fast: bool = False,
        is_local: bool = False,
        wrapper: "type[Wrapper] | None" = None,
    ) -> bool:
        """
        See if the PV exists.

        Args:
            name (string): the name of the block
            fail_fast (bool, optional): if True the function will not attempt to wait for
                                        a disconnected PV
            is_local (bool, optional): whether to automatically prepend the local inst prefix
                                       to the PV name
            wrapper: the PV access wrapper to use; None for the API's wrapper

        Returns:
            bool: True if the block exists
        """

    @abstractmethod
    def connected_pvs_in_list(self, pv_list: list[str], is_local: bool = False) -> list[str]:
        """
        Checks whether the specified PVs are connected.

        Args:
            pv_list (list): the list of PVs to check
            is_local (bool, optional): whether to automatically prepend the
                                       local inst prefix to the PV names

        Returns:
            bool: True if all PVs are connected
        """

    @abstractmethod
    def reload_current_config(self) -> None:
        """
        Reload the current configuration.
        """

    @abstractmethod
    def correct_blockname(self, name: str, add_prefix: bool = True) -> str:
        """
        Corrects the casing of the block.
        """

    @abstractmethod
    def get_block_names(self) -> list[str]:
        """
        Gets a list of block names from the block name monitor.

        Note: does not include the prefix
        """

    @abstractmethod
    def block_exists(self, name: str, fail_fast: bool = False) -> bool:
        """
        Checks whether the block exists.

        Args:
            name (string): the name of the block
            fail_fast (bool): if True the function will not attempt to wait for a disconnected PV

        Note: this is case insensitive
        """

    @abstractmethod
    def set_block_value(
        self,
        name: str,
        value: "PVValue" = None,
        runcontrol: bool | None = None,
        lowlimit: float | None = None,
        highlimit: float | None = None,
        wait: bool | None = False,
    ) -> None:
        """
        Sets a range of block values.
        """

    @abstractmethod
    def set_multiple_blocks(self, names: list[str], values: list["PVValue"]) -> None:
        """
        Sets values for multiple blocks.
        """

    @abstractmethod
    def get_block_units(self, block_name: str) -> str | None:
        """
        Get the physical measurement units associated with a block name.

        Parameters
        ----------
        block_name: name of the block

        Returns
        -------
        units of the block
        """

    @abstractmethod
    def get_sample_pars(self) -> "_GetSampleParsReturn":
        """
        Get the current sample parameter values as a dictionary.
        """

    @abstractmethod
    def set_sample_par(self, name: str, value: "PVValue") -> None:
        """
        Set a new value for a sample parameter.

        Args:
            name: the name of the parameter to change
            value: the new value
        """

    @abstractmethod
    def get_beamline_pars(self) -> "_GetbeamlineparsReturn":
        """
        Get the current beamline parameter values as a dictionary.
        """

    @abstractmethod
    def set_beamline_par(self, name: str, value: "PVValue") -> None:
        """
        Set a new value for a beamline parameter.

        Args:
            name: the name of the parameter to change
            value: the new value
        """

    @abstractmethod
    def get_runcontrol_settings(self, block_name: str) -> tuple["PVValue", "PVValue", "PVValue"]:
        """
        Gets the current run-control settings for a block.

        Args:
            block_name: the full pv of the block

        Returns:
            tuple: (enabled, low_limit, high_limit)
        """

    @abstractmethod
    def check_alarms(self, blocks: tuple[str, ...]) -> tuple[list[str], list[str], list[str]]:
        """
        Checks whether the specified blocks are in alarm.

        Args:
            blocks (list): the blocks to check

        Returns:
            list, list, list: the blocks in minor, major and invalid alarm
        """

    @abstractmethod
    def check_limit_violations(self, blocks: Iterable[str]) -> list[str]:
        """
        Checks whether the specified blocks have soft limit violations.

        Args:
            blocks (iterable): the blocks to check

        Returns:
            list: the blocks which have soft limit violations
        """

    @abstractmethod
    def get_pv_from_block(self, block_name: str) -> str:
        """
        Get the full gateway level PV name for a given block.

        Args:
        block_name (str): The name of a block

        Returns:
            pv_name (str): The pv name as a string

        """

    @abstractmethod
    def send_sms(self, phone_num: str, message: str) -> None:
        """
        Sends an SMS message to a phone number.

        Args:
            phone_num (string): The phone number to send the SMS to.
            message (string): The message to send.
        """

    @abstractmethod
    def send_email(self, address: str, message: str) -> None:
        """
        Sends an email to a given address.

        Args:
            address (string): The email address to use.
            message (string): The message to send.
        """

    @abstractmethod
    def send_alert(self, message: str, inst: str | None) -> None:
        """
        Sends an alert message for a specified instrument.

        Args:
            message (string): The message to send.
            inst (string): The instrument to generate an alert for.
        """

    @abstractmethod
    def get_alarm_from_block(self, block: str) -> str:
        """
        Gets the alarm status from a single block

        args:
            block (str): the name of the block to get the alarm status of

        returns:
            (str) the alarm status as a string.
            One of "NO_ALARM", "MINOR", "MAJOR", "INVALID", or "UNKNOWN" if the
            alarm status could not be determined
        """

    @abstractmethod
    def get_pv_alarm(self, pv_name: str, wrapper: "type[Wrapper] | None" = None) -> str:
        """
        Gets the alarm status of a pv.

        args:
            pv_name (str): the name of the pv to get the alarm status of
            wrapper: the PV access wrapper to use; None for the API's wrapper

        returns:
            (str) the alarm status as a string.
            One of "NO_ALARM", "MINOR", "MAJOR", "INVALID", or "UNKNOWN" if the
            alarm status could not be determined
        """

    @abstractmethod
    def get_block_data(self, block: str, fail_fast: bool = False) -> "_CgetReturn":
        """
        Gets the useful values associated with a block.

        The value will be None if the block is not "connected".

        Args:
            block (string): the name of the block
            fail_fast (bool): if True the function will not attempt to wait for a disconnected PV

        Returns
            dict: details about about the block. Contains:
                name - name of the block
                value - value of the block
                unit - physical units of the block
                connected - True if connected; False otherwise
                runcontrol - NO not in runcontrol, YES otherwise
                lowlimit - run control low limit set
                highlimit - run control high limit set
                alarm - the alarm status of the block
        """

    @abstractmethod
    def set_dae_interface(self, dae: "type[BaseDae]") -> None: ...

    @abstractmethod
    def get_dae_interface(self) -> "type[BaseDae]": ...

    @abstractmethod
    def set_wrapper(self, wrapper: "type[Wrapper]") -> None: ...

    @abstractmethod
    def get_wrapper(self) -> type[Wrapper] | None: ...

    @abstractmethod
    def set_dae_wrapper(self, wrapper: "type[Wrapper] | None") -> None:
        """
        Set the wrapper used by the DAE, independently of the API's wrapper.

        Args:
            wrapper: the wrapper for the DAE to use; None to use the API's wrapper
        """

    @abstractmethod
    def get_dae_wrapper(self) -> type[Wrapper] | None:
        """
        Returns:
            the wrapper used by the DAE
        """
