"""
Interface for the PV access wrappers used by genie_python.

This module must not import any EPICS client library (CaChannel, p4p, ...) so that only the
implementation actually chosen gets loaded into the process.
"""

from abc import ABC, abstractmethod
from collections.abc import Callable
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ibex_non_ca_helpers.typing import PVValue

TIMEOUT = 15  # Default timeout for PV set/get
EXIST_TIMEOUT = 3  # Separate smaller timeout for pv_exists() and searchw() operations


class Wrapper(ABC):
    """
    Interface for wrapping PV access in genie_python. Implementations are used as classes
    (all methods are static) rather than instances.
    """

    error_log_func: Callable[[str], None] | None = None

    @staticmethod
    @abstractmethod
    def set_pv_value(
        name: str,
        value: "PVValue|bytes",
        wait: bool = False,
        timeout: float = TIMEOUT,
        safe_not_quick: bool = True,
    ) -> None:
        """
        Set the PV to a value.

        Args:
            name: The PV name.
            value: The value to set.
            wait: Wait for the value to be set before returning.
            timeout: How long to wait for the PV to connect etc.
            safe_not_quick: True run all checks while setting the pv, False don't run checks
                just write the value, e.g. disp check
        """

    @staticmethod
    @abstractmethod
    def get_pv_value(
        name: str,
        to_string: bool = False,
        timeout: float = TIMEOUT,
        use_numpy: bool | None = None,
    ) -> "PVValue":
        """
        Get the current value of the PV.

        Args:
            name: The PV.
            to_string: Whether to convert the value to a string.
            timeout: How long to wait for the PV to connect etc.
            use_numpy: True use numpy to return arrays, False return a list;
                None for use the default
        """

    @staticmethod
    @abstractmethod
    def get_pv_timestamp(name: str, timeout: float = TIMEOUT) -> tuple[int, int]:
        """
        Get the timestamp of when the PV was last processed.

        Returns:
            tuple of: (seconds, nanoseconds)
        """

    @staticmethod
    @abstractmethod
    def pv_exists(name: str, timeout: float = EXIST_TIMEOUT) -> bool:
        """
        See if the PV exists.

        Args:
            name: The PV name.
            timeout: How long to wait for the PV to "appear".
        """

    @staticmethod
    @abstractmethod
    def add_monitor(
        name: str,
        call_back_function: "Callable[[PVValue, str | None, str | None], None]",
        link_alarm_on_disconnect: bool = True,
        to_string: bool = False,
        use_numpy: bool | None = None,
    ) -> Callable[[], None]:
        """
        Add a callback to a pv which responds on a monitor (i.e. value change).

        Returns:
            function which cancels the monitor
        """

    @staticmethod
    @abstractmethod
    def clear_monitor(name: str, timeout: float = EXIST_TIMEOUT) -> None:
        """
        Clear any monitors on a PV.
        """

    @staticmethod
    @abstractmethod
    def get_field_type_string(name: str) -> str:
        """
        Get the DB field type of a PV as text, e.g. DBF_STRING, DBF_DOUBLE, DBF_ENUM.
        """

    @staticmethod
    @abstractmethod
    def disable_console_errors() -> None:
        """
        Disable EPICS error messages to the console (e.g. from disconnected PVs). This must act on
        the copy of the EPICS Com library used by this wrapper's client library.
        """


def disable_com_console_errors(com_lib: str) -> None:
    """
    Disable EPICS errlog console output by calling eltc(0) in the given EPICS Com library.

    Args:
        com_lib: path (ideally absolute, so the already-loaded copy is used) of the Com library
    """
    import ctypes

    try:
        hcom = ctypes.cdll.LoadLibrary(com_lib)
        hcom.eltc(ctypes.c_int(0))
    except Exception as e:
        print(f"Unable to disable EPICS console errors from {com_lib}: {e}")


def default_wrapper() -> type[Wrapper]:
    """
    Get the default wrapper (CaChannelWrapper). Imported lazily so that CaChannel (and its copy
    of the EPICS Com DLL) is only loaded if channel access is actually used.
    """
    from genie_python.genie_cachannel_wrapper import CaChannelWrapper

    return CaChannelWrapper
