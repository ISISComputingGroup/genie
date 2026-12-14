"""
Wrapping of p4p in genie_python
"""

import threading
from collections.abc import Callable

from ibex_non_ca_helpers.typing import PVValue
from p4p import Value
from p4p.client.thread import Context, Subscription

from .channel_access_exceptions import WriteAccessException
from .genie_base_wrapper import EXIST_TIMEOUT, TIMEOUT, Wrapper, disable_com_console_errors
from .utilities import waveform_to_string

CACHE = threading.local()
CACHE_LOCK = threading.local()

# Map of p4p type codes to the equivalent EPICS DB field type names
_P4P_TYPE_CODE_TO_DBF = {
    "?": "DBF_UCHAR",
    "s": "DBF_STRING",
    "b": "DBF_CHAR",
    "B": "DBF_UCHAR",
    "h": "DBF_SHORT",
    "H": "DBF_USHORT",
    "i": "DBF_LONG",
    "I": "DBF_ULONG",
    "l": "DBF_INT64",
    "L": "DBF_UINT64",
    "f": "DBF_FLOAT",
    "d": "DBF_DOUBLE",
}


class P4PWrapper(Wrapper):
    context: Context | None = None

    # noinspection PyPep8Naming
    @staticmethod
    def _log_error(message: str) -> None:
        """
        Log an error
        Args:
            message: message to log
        """
        if P4PWrapper.error_log_func is not None:
            try:
                P4PWrapper.error_log_func(message)
            except Exception:
                pass
        else:
            print(f"PVERROR: {message}")

    @staticmethod
    def set_pv_value(
        name: str,
        value: "PVValue|bytes",
        wait: bool = False,
        timeout: float = TIMEOUT,
        safe_not_quick: bool = True,
    ) -> None:
        if safe_not_quick:
            P4PWrapper._check_for_disp(name)
        context = P4PWrapper.get_context()
        context.put(name, value, timeout=timeout, wait=wait)

    @staticmethod
    def clear_monitor(name: str, timeout: float = EXIST_TIMEOUT) -> None:
        try:
            lock = CACHE_LOCK.lock
        except AttributeError:
            lock = CACHE_LOCK.lock = threading.RLock()
        with lock:
            try:
                subscriptions = CACHE.subscriptions
                if name in subscriptions:
                    subscriptions.pop(name).close()
            except AttributeError:
                return

    @staticmethod
    def _get_value(name: str, timeout: float) -> Value:
        context = P4PWrapper.get_context()
        output = context.get(name, timeout=timeout)
        if isinstance(output, Exception):
            raise output

        # Required to convince pyright the type won't be [Exception] which is only a valid response
        # to a list of names. This should be replaced by proper handling for [Value] and [Exception]
        # In a non-minimal/equivalent to CaChannel implementation.
        assert isinstance(output, Value)
        return output

    @staticmethod
    def get_pv_value(
        name: str,
        to_string: bool = False,
        timeout: float = TIMEOUT,
        use_numpy: bool | None = None,
    ) -> "PVValue":
        val = P4PWrapper._get_value(name, timeout).value

        # If it's still a Value type then it's an Enum, so get the index or choice.
        if isinstance(val, Value):
            return val.choices[val.index]

        if to_string:
            val = str(val)
        return val

    @staticmethod
    def get_pv_timestamp(name: str, timeout: float = TIMEOUT) -> tuple[int, int]:
        time = P4PWrapper._get_value(name, timeout).timeStamp
        return time.get("secondsPastEpoch"), time.get("nanoseconds")

    @staticmethod
    def get_field_type_string(name: str) -> str:
        value_type = P4PWrapper._get_value(name, TIMEOUT).type()["value"]

        if not isinstance(value_type, str):
            return "DBF_ENUM"

        return _P4P_TYPE_CODE_TO_DBF.get(value_type.lstrip("a"), "DBF_NOACCESS")

    @staticmethod
    def disable_console_errors() -> None:
        """
        Disable EPICS error messages to the console, using the Com library from epicscorelibs.
        """
        from epicscorelibs.path import get_lib

        disable_com_console_errors(get_lib("Com"))

    @staticmethod
    def pv_exists(name: str, timeout: float = EXIST_TIMEOUT) -> bool:
        try:
            P4PWrapper.get_pv_value(name, timeout=timeout)
            return True
        except TimeoutError:
            return False

    @staticmethod
    def add_monitor(
        name: str,
        call_back_function: "Callable[[PVValue, str | None, str | None], None]",
        link_alarm_on_disconnect: bool = True,
        to_string: bool = False,
        use_numpy: bool | None = None,
    ) -> Callable[[], None]:
        def _process_call_back(response: Value | Exception) -> None:
            if isinstance(response, Exception):
                P4PWrapper._log_error(str(response))
                return
            value = response.get("value")
            if isinstance(value, Value):
                value = value.choices[value.index]
            if to_string:
                # Could see if the element count is > 1 instead
                if isinstance(value, list):
                    value = waveform_to_string(value)
                else:
                    value = str(value)
            elif isinstance(value, Value):
                value = value.index

            call_back_function(
                value,
                response.get("alarm").get("severity"),
                response.get("alarm").get("status"),
            )

        context = P4PWrapper.get_context()
        subscription: Subscription = context.monitor(
            name, _process_call_back, notify_disconnect=True
        )

        # Add to a dict of subscriptions to reproduce ability to close a monitor by its name.
        try:
            lock = CACHE_LOCK.lock
        except AttributeError:
            lock = CACHE_LOCK.lock = threading.RLock()
        with lock:
            try:
                subscriptions = CACHE.subscriptions
                subscriptions.update({name: subscription})
            except AttributeError:
                CACHE.subscriptions = {name: subscription}
        return subscription.close

    @staticmethod
    def get_context(autowrap: bool = False) -> Context:
        try:
            lock = CACHE_LOCK.lock
        except AttributeError:
            lock = CACHE_LOCK.lock = threading.RLock()

        with lock:
            try:
                thread_context = CACHE.context
            except AttributeError:
                thread_context = CACHE.context = Context("pva", nt=autowrap)
            if thread_context is None:
                thread_context = Context("pva", nt=autowrap)
        return thread_context

    @staticmethod
    def _check_for_disp(name: str) -> None:
        """
        Check if DISP is set on a PV. If passed a field instead of a PV, do nothing.
        Only check DISP if it exists.
        """
        if (
            ".DISP" not in name
        ):  # Do not check for DISP if it's already in the name of the PV to check
            if "." in name:  # If given a field on a PV, check the PV itself if DISP is set
                name = name.split(".")[0]
            _disp_name = f"{name}.DISP"
            if P4PWrapper.pv_exists(_disp_name, 0) and P4PWrapper.get_pv_value(_disp_name) != "0":
                raise WriteAccessException(f"{name} (DISP is set)")

    @staticmethod
    def close_context() -> None:
        P4PWrapper.get_context().close()
