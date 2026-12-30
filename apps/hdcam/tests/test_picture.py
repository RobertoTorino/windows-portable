# SPDX-License-Identifier: GPL-3.0-or-later
"""Auto Exposure kept (picture.py): set and read back, again while the camera wakes with its old mode, and the
driver closed again when the camera keeps its own exposure. The kernel streaming request has the size the driver
expects."""

from __future__ import annotations

import ctypes
import threading

import pytest

from usb_hd_cam import picture


class FakeDriver:
    def __init__(self, auto_after: int):
        self.sets, self.auto_after, self.closed = 0, auto_after, False

    def set_auto(self):
        self.sets += 1

    def auto(self):
        return self.sets >= self.auto_after

    def close(self):
        self.closed = True


def test_auto_exposure_is_set_and_read_back():
    driver = FakeDriver(auto_after=1)
    assert picture.keep("video", open_driver=lambda video: driver, sleep=lambda s: None) is driver
    assert driver.sets == 1 and not driver.closed


def test_a_camera_that_is_waking_is_asked_again():
    """It may answer with its old mode while it wakes (the owner's Ally X, 01-11-2026)."""
    driver = FakeDriver(auto_after=3)
    picture.keep("video", open_driver=lambda video: driver, sleep=lambda s: None)
    assert driver.sets == 3 and not driver.closed


def test_a_camera_that_keeps_its_exposure_is_let_go():
    driver = FakeDriver(auto_after=99)
    with pytest.raises(OSError, match="kept its own exposure"):
        picture.keep("video", open_driver=lambda video: driver, sleep=lambda s: None)
    assert driver.sets == picture.TRIES and driver.closed


def test_the_request_is_the_size_the_driver_expects():
    """KSPROPERTY_CAMERACONTROL_S is 40 bytes on 64-bit Windows: 36 gave ERROR_INSUFFICIENT_BUFFER."""
    assert ctypes.sizeof(picture._CameraControl) == (40 if ctypes.sizeof(ctypes.c_void_p) == 8 else 36)


class FakeKernel:
    """The two calls of kernel32 a Driver makes once it is open."""

    def __init__(self):
        self.asked, self.closed = [], 0

    def DeviceIoControl(self, _handle, _code, request, _size, out, room, got, _more):
        asked = request._obj
        self.asked.append((asked.Property.Id, asked.Property.Flags, asked.Value, asked.Flags))
        if asked.Property.Flags == picture.KSPROPERTY_TYPE_DEFAULTVALUES:
            return 0
        if asked.Property.Flags == picture.KSPROPERTY_TYPE_GET:
            out._obj.Value, out._obj.Flags, out._obj.Capabilities = 7, picture.FLAGS_AUTO, 3
        got._obj.value = min(room, 72)
        return 1

    def CloseHandle(self, _handle):
        self.closed += 1


def opened() -> picture.Driver:
    driver = object.__new__(picture.Driver)
    driver.kernel, driver.busy, driver.handle = FakeKernel(), threading.Lock(), 5
    return driver


def test_a_property_is_read_set_and_described():
    driver, gain = opened(), (picture.PROPSETID_VIDCAP_CAMERACONTROL, 9)
    assert driver.auto() and driver.read(gain) == (7, 1, 3)
    driver.set_auto()
    driver.write(gain, 12, picture.FLAGS_MANUAL)
    assert driver.kernel.asked[-2:] == [(4, 2, 0, 1), (9, 2, 12, 2)]
    assert len(driver.describe(gain)) == 72 and driver.defaults(gain) == b""


def test_a_driver_that_was_closed_says_the_webcam_is_gone():
    driver = opened()
    driver.close()
    driver.close()
    assert driver.kernel.closed == 1
    with pytest.raises(OSError, match="gone"):
        driver.auto()
