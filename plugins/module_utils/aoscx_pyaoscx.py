#!/usr/bin/env python
# -*- coding: utf-8 -*-

# (C) Copyright 2019-2022 Hewlett Packard Enterprise Development LP.
# GNU General Public License v3.0+
# (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function

__metaclass__ = type

from ansible.module_utils.connection import Connection

try:
    from requests import Session as RequestsSession
    from requests.utils import add_dict_to_cookiejar

    HAS_REQUESTS = True
except ImportError:
    HAS_REQUESTS = False

if HAS_REQUESTS:
    import urllib3

    urllib3.disable_warnings()

# guard against pyaoscx published v0.2.0 which does not have a firmware module
# yet
try:
    from pyaoscx import firmware
    from pyaoscx.session import Session as PyaoscxSession

    HAS_PYAOSCX_FIRMWARE = True
except ImportError:
    HAS_PYAOSCX_FIRMWARE = False


class Session(object):
    def __init__(self, ansible_module):
        if not HAS_REQUESTS:
            ansible_module.fail_json(
                msg="The 'requests' python library is required to use the "
                "aoscx connection type."
            )
        s = RequestsSession()
        connection = Connection(ansible_module._socket_path)
        session_data = connection.get_session()

        if session_data["success"] is False:
            ansible_module.fail_json(msg="Connection Failed")

        add_dict_to_cookiejar(s.cookies, session_data["cookies"])
        s.headers = session_data["headers"]
        s.verify = session_data["validate_certs"]
        if session_data["use_proxy"] is False:
            s.proxies = {"http": None, "https": None}
        self._session = dict(
            s=s,
            url=session_data["url"],
            credentials=session_data["credentials"],
        )

    def get_session(self):
        return self._session

    def check_supported_firmware(self, ansible_module):
        if HAS_PYAOSCX_FIRMWARE:
            version = firmware.get_firmware_version(**self._session)
            if version is None:
                ansible_module.fail_json(
                    msg="Unable to retrieve switch firmware version"
                )
            elif (
                "10.00" in version or "10.01" in version or "10.02" in version
            ):
                ansible_module.fail_json(
                    msg="Minimum supported firmware version is 10.03"
                )


def get_pyaoscx_session(ansible_module):
    # Get session's serialized information
    ansible_module_session = Session(ansible_module)
    ansible_module_session_info = ansible_module_session.get_session()
    # Create pyaoscx session object
    requests_session = ansible_module_session_info["s"]
    base_url = ansible_module_session_info["url"]
    auth = ansible_module_session_info["credentials"]
    return PyaoscxSession.from_session(requests_session, base_url, credentials=auth)


def pyaoscx_error_message(session, feature, exc):
    """
    Build the failure message of a pyaoscx error raised while configuring
    feature. The switch answers 404, 405 or 415 when it does not know the
    resource or request format, and 400 "invalid attribute" (already flagged
    by pyaoscx) when its firmware does not know an attribute; in these cases
    the platform, firmware and REST API version are added to the message.
    """
    code = getattr(exc, "response_code", None)
    detail = getattr(exc, "message", None) or str(exc)
    detail = str(detail).strip()
    msg = "{0}: {1}".format(feature, detail)
    if code:
        msg += " (HTTP {0})".format(code)
    if code in (404, 405, 415) and "not supported" not in detail:
        msg += ", probably not supported by this switch"
    if code in (404, 405, 415) or "not supported" in detail:
        try:
            firmware_resp = session.request("GET", "firmware")
            system_resp = session.request(
                "GET", "system", params={"attributes": "platform_name"}
            )
            msg += ". Switch: {0}, firmware {1}, REST API v{2}".format(
                system_resp.json().get("platform_name"),
                firmware_resp.json().get("current_version"),
                session.api,
            )
        except Exception:
            pass
    return msg


def require_system_feature(ansible_module, session, attribute, feature):
    """
    Fail when the switch does not expose the system table attribute backing
    feature. The switch answers 400 "resource or attribute: X not found" (or
    404 "unknown attribute for System") in that case; reporting it up front avoids a misleading "does not exist" result
    or a generic creation error. Other failures are left to the caller.
    """
    try:
        response = session.request("GET", "system/{0}".format(attribute))
    except Exception:
        return
    if response.status_code not in (400, 404) or attribute not in (
        response.text or ""
    ):
        return
    msg = "{0} is not supported by this switch".format(feature)
    try:
        firmware_resp = session.request("GET", "firmware")
        system_resp = session.request(
            "GET", "system", params={"attributes": "platform_name"}
        )
        msg += ". Switch: {0}, firmware {1}, REST API v{2}".format(
            system_resp.json().get("platform_name"),
            firmware_resp.json().get("current_version"),
            session.api,
        )
    except Exception:
        pass
    ansible_module.fail_json(msg=msg)
