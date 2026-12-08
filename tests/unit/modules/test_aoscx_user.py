# (C) Copyright 2026 Hewlett Packard Enterprise Development LP.
# GNU General Public License v3.0+
# (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

import json
from types import SimpleNamespace

import pytest

from ansible.module_utils import basic
from ansible_collections.arubanetworks.aoscx.plugins.modules import aoscx_user
from pyaoscx.rest.v10_16.api import v10_16

PREFIX = "/rest/v10.16/"
KEY_1 = "ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIGq0 one@test"
KEY_2 = "ssh-rsa AAAAB3NzaC1yc2EAAAADAQABAAABgQDq two@test"


class ModuleResult(Exception):
    pass


def cipher(password):
    return password if password.startswith("cipher-") else "cipher-" + password


@pytest.fixture
def switch(monkeypatch):
    """Run the real module and SDK against an in-memory REST transport."""
    state = SimpleNamespace(
        users={
            "admin": {
                "group": "administrators",
                "origin": "built-in",
                "password": "cipher-admin",
                "authorized_keys": {},
            }
        },
        writes=[],
        errors={},
    )

    def request(method, path, params=None, data=None):
        body = json.loads(data) if data is not None else None
        if method != "GET":
            state.writes.append((method, path, body))
        name = path.split("/")[2] if path.count("/") == 2 else None
        user = state.users.get(name)
        if (method, path) in state.errors:
            code, response = state.errors[(method, path)]
        elif method == "POST" and path == "system/users":
            state.users[body["name"]] = {
                "group": body.get("user_group", "operators").split("/")[-1],
                "origin": "configuration",
                "password": cipher(body["password"]),
                "authorized_keys": body.get("authorized_keys", {}),
            }
            code, response = 201, {}
        elif user is None:
            code, response = 404, {}
        elif method == "GET" and "attributes" in params:
            code, response = 200, {
                "origin": user["origin"],
                "user_group": {
                    user["group"]: PREFIX
                    + "system/user_groups/"
                    + user["group"]
                },
            }
        elif method == "GET":
            code, response = 200, {
                "authorized_keys": user["authorized_keys"],
                "current_password": "",
                "is_disabled": False,
                "password": user["password"],
            }
        elif method == "PUT":
            assert "user_group" not in body
            user["password"] = cipher(body["password"])
            user["authorized_keys"] = body["authorized_keys"]
            code, response = 200, {}
        else:
            assert method == "DELETE"
            del state.users[name]
            code, response = 204, {}
        return SimpleNamespace(status_code=code, text=json.dumps(response))

    def run(**params):
        monkeypatch.setattr(
            basic, "_load_params", lambda: dict({"name": "netops"}, **params)
        )
        with pytest.raises(ModuleResult) as result:
            aoscx_user.main()
        return result.value.args[0]

    def finish(module, **result):
        raise ModuleResult(result)

    def fail(module, **result):
        finish(module, failed=True, **result)

    monkeypatch.setattr(basic.AnsibleModule, "exit_json", finish)
    monkeypatch.setattr(basic.AnsibleModule, "fail_json", fail)
    session = SimpleNamespace(
        api=v10_16(),
        connected=True,
        request=request,
        resource_prefix=PREFIX,
    )
    monkeypatch.setattr(aoscx_user, "get_pyaoscx_session", lambda _: session)
    state.session = session
    return state, run


def test_create_then_rerun_with_keys_in_another_order(switch):
    state, run = switch
    args = dict(
        user_group="auditors",
        password="Secret-1",
        authorized_keys=[KEY_1, KEY_2],
    )
    assert run(_ansible_check_mode=True, **args) == {"changed": True}
    assert not state.writes
    assert run(**args) == {"changed": True}
    assert state.writes == [
        (
            "POST",
            "system/users",
            {
                "name": "netops",
                "password": "Secret-1",
                "user_group": PREFIX + "system/user_groups/auditors",
                "authorized_keys": {"1": KEY_1, "2": KEY_2},
            },
        )
    ]
    state.writes.clear()
    args["authorized_keys"] = [KEY_2, KEY_1, KEY_1]
    assert run(**args) == {"changed": False}
    assert not state.writes


def test_create_requires_a_password(switch):
    state, run = switch
    result = run(user_group="operators")
    assert result["failed"] is True
    assert "password is required" in result["msg"]
    assert not state.writes


def test_plaintext_password_is_always_sent(switch):
    state, run = switch
    assert run(password="Secret-1") == {"changed": True}
    state.writes.clear()
    assert run(
        password="Secret-1", update_password="always", state="update"
    ) == {"changed": True}
    assert state.writes == [
        (
            "PUT",
            "system/users/netops",
            {
                "authorized_keys": {},
                "current_password": "",
                "is_disabled": False,
                "password": "Secret-1",
            },
        )
    ]


def test_existing_password_is_kept_or_compared_as_ciphertext(switch):
    state, run = switch
    assert run(password="Secret-1") == {"changed": True}
    state.writes.clear()
    assert run(password="cipher-Secret-1", update_password="always") == {
        "changed": False
    }
    assert run(password="Secret-2") == {"changed": False}
    assert not state.writes


def test_update_keys_keeps_the_password(switch):
    state, run = switch
    assert run(password="Secret-1", authorized_keys=[KEY_1]) == {
        "changed": True
    }
    state.writes.clear()
    assert run(authorized_keys=[KEY_2], _ansible_check_mode=True) == {
        "changed": True
    }
    assert not state.writes
    assert run(authorized_keys=[]) == {"changed": True}
    assert state.writes[0][2]["password"] == "cipher-Secret-1"
    assert state.users["netops"]["authorized_keys"] == {}


def test_invalid_key_fails(switch):
    state, run = switch
    run(password="Secret-1")
    state.writes.clear()
    result = run(authorized_keys=[" "])
    assert result["failed"] is True
    assert "Invalid authorized_keys" in result["msg"]
    assert not state.writes


def test_group_change_fails(switch):
    state, run = switch
    run(password="Secret-1")
    state.writes.clear()
    for check_mode in (True, False):
        result = run(
            user_group="administrators", _ansible_check_mode=check_mode
        )
        assert result["failed"] is True
        assert "operators to administrators" in result["msg"]
    assert run(user_group="operators") == {"changed": False}
    assert not state.writes


def test_create_refused_by_the_switch_fails(switch):
    state, run = switch
    state.errors[("POST", "system/users")] = (400, "unknown user group")
    result = run(password="Secret-1", user_group="unknown")
    assert result["failed"] is True
    assert result["msg"].startswith("Could not create the local user")
    assert "HTTP 400" in result["msg"]


def test_delete(switch):
    state, run = switch
    run(password="Secret-1")
    state.writes.clear()
    assert run(state="delete", _ansible_check_mode=True) == {"changed": True}
    assert not state.writes
    assert run(state="delete") == {"changed": True}
    assert state.writes == [("DELETE", "system/users/netops", None)]
    assert run(state="delete") == {"changed": False}


def test_delete_built_in_user_fails(switch):
    state, run = switch
    result = run(name="admin", state="delete")
    assert result["failed"] is True
    assert "built-in user admin" in result["msg"]
    assert "admin" in state.users
    assert not state.writes


def test_pyaoscx_without_user_class_fails(switch, monkeypatch):
    state, run = switch

    def get_module(*args, **kwargs):
        raise ModuleNotFoundError("No module named 'pyaoscx.user'")

    monkeypatch.setattr(state.session.api, "get_module", get_module)
    result = run(password="Secret-1")
    assert result["failed"] is True
    assert "Upgrade pyaoscx" in result["msg"]
