# (C) Copyright 2024 Hewlett Packard Enterprise Development LP.
# GNU General Public License v3.0+
# (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""
Unit tests for the TLS certificate validation setting of the aoscx connection
plugin (validate_certs) and of the module side pyaoscx session.
"""

from __future__ import absolute_import, division, print_function

__metaclass__ = type

from unittest.mock import MagicMock, patch

import pytest

from ansible.playbook.play_context import PlayContext

from ansible_collections.arubanetworks.aoscx.plugins.connection import (
    aoscx as connection_plugin,
)
from ansible_collections.arubanetworks.aoscx.plugins.module_utils import (
    aoscx_pyaoscx,
)


def connect(validate_certs):
    play_context = PlayContext()
    play_context.network_os = "arubanetworks.aoscx.aoscx"
    connection = connection_plugin.Connection(play_context, None)
    options = {
        "host": "192.0.2.1",
        "remote_user": "admin",
        "password": "secret",
        "use_proxy": False,
        "validate_certs": validate_certs,
        "rest_version": "10.16",
    }
    with patch.object(
        connection, "get_option", side_effect=lambda name: options[name]
    ), patch.multiple(
        connection_plugin,
        create=True,
        HAS_PYAOSCX=True,
        HAS_REQUESTS=True,
        dict_from_cookiejar=MagicMock(return_value={}),
    ), patch.object(
        connection_plugin, "Session", create=True
    ) as pyaoscx_session, patch(
        "ansible.plugins.connection.NetworkConnectionBase._connect"
    ):
        connection._connect()
        return pyaoscx_session.login, connection.get_session()


@pytest.mark.parametrize("validate_certs", [True, False])
def test_login_uses_validate_certs(validate_certs):
    login, session_info = connect(validate_certs)
    assert login.call_args.kwargs["verify"] is validate_certs
    assert session_info["validate_certs"] is validate_certs


@pytest.mark.parametrize("validate_certs", [True, False])
def test_module_session_uses_validate_certs(validate_certs):
    session_data = {
        "success": True,
        "cookies": {"id": "abc"},
        "headers": {},
        "url": "https://192.0.2.1/rest/v10.16/",
        "use_proxy": False,
        "validate_certs": validate_certs,
        "credentials": {"username": "admin", "password": "secret"},
    }
    ansible_module = MagicMock()
    with patch.object(
        aoscx_pyaoscx, "Connection"
    ) as connection, patch.multiple(
        aoscx_pyaoscx,
        create=True,
        RequestsSession=MagicMock,
        add_dict_to_cookiejar=MagicMock(),
    ):
        connection.return_value.get_session.return_value = session_data
        session = aoscx_pyaoscx.Session(ansible_module)
    assert session.get_session()["s"].verify is validate_certs
