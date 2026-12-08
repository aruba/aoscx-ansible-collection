#!/usr/bin/python
# -*- coding: utf-8 -*-

# (C) Copyright 2019-2026 Hewlett Packard Enterprise Development LP.
# GNU General Public License v3.0+
# (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function

__metaclass__ = type

ANSIBLE_METADATA = {
    "metadata_version": "1.1",
    "status": ["preview"],
    "supported_by": "certified",
}

DOCUMENTATION = """
---
module: aoscx_user
version_added: "4.6.0"
short_description: Create, Update or Delete a local user on AOS-CX
description: >
  This module provides configuration management of local users on AOS-CX
  devices (CLI C(user <name> group <group> password ...) and
  C(user <name> authorized-key <key>)). Requires a pyaoscx release that
  ships the C(User) class.
author: Aruba Networks (@ArubaNetworks)
notes:
  - The switch only returns the ciphertext of the password, so a plaintext
    I(password) cannot be compared. The password of an existing user is
    only changed with I(update_password=always), and a plaintext password
    is then sent again and reported as changed on every run. The ciphertext
    shown by C(show running-config) is compared and stays idempotent.
options:
  name:
    description: Name of the local user.
    required: true
    type: str
  user_group:
    description: >
      Group of the user, for example C(administrators), C(operators),
      C(auditors) or a user-defined group. The switch uses C(operators) when
      it is omitted on creation. As with the CLI, the group of an existing
      user cannot be changed: the task fails, delete the user and create it
      again. Ignored when I(state) is C(delete).
    required: false
    type: str
  password:
    description: >
      Password of the user, in plaintext or as the ciphertext shown by
      C(show running-config). Required to create the user. When omitted the
      password of an existing user is left unchanged. Ignored when I(state)
      is C(delete).
    required: false
    type: str
  update_password:
    description: >
      C(on_create) sets I(password) only when the user is created, so that
      the module stays idempotent. C(always) sets it on every run, and then
      always reports a change unless I(password) is the current ciphertext.
    required: false
    type: str
    default: on_create
    choices:
      - on_create
      - always
  authorized_keys:
    description: >
      SSH public keys of the user, in the OpenSSH format (C(<type> <key>
      [<comment>])). The list replaces the current keys and is compared
      regardless of order, an empty list removes all the keys. When omitted
      they are left unchanged. Ignored when I(state) is C(delete).
    required: false
    type: list
    elements: str
  state:
    description: >
      Create, update or delete the local user. Built-in users such as
      C(admin) can be updated but not deleted.
    required: false
    default: create
    choices:
      - create
      - update
      - delete
    type: str
"""

EXAMPLES = """
- name: Create a read-only user with an SSH public key
  aoscx_user:
    name: netops
    user_group: operators
    password: "{{ netops_password }}"
    authorized_keys:
      - ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIGq0l1bXbqk3oQ2l0YQ8sBq4kq0 netops

- name: Change the password of the admin user
  aoscx_user:
    name: admin
    password: "{{ admin_password }}"
    update_password: always
    state: update

- name: Remove all the SSH public keys of a user
  aoscx_user:
    name: netops
    authorized_keys: []
    state: update

- name: Delete a local user
  aoscx_user:
    name: netops
    state: delete
"""

RETURN = r"""
changed:
  description: Whether the local user was modified.
  returned: always
  type: bool
"""

from ansible.module_utils.basic import AnsibleModule
from ansible_collections.arubanetworks.aoscx.plugins.module_utils.aoscx_pyaoscx import (  # NOQA
    get_pyaoscx_session,
    pyaoscx_error_message,
)


def main():
    module_args = dict(
        name=dict(type="str", required=True),
        user_group=dict(type="str", default=None),
        password=dict(type="str", default=None, no_log=True),
        update_password=dict(
            type="str",
            default="on_create",
            choices=["on_create", "always"],
        ),
        authorized_keys=dict(
            type="list", elements="str", default=None, no_log=False
        ),
        state=dict(
            type="str",
            default="create",
            choices=["create", "update", "delete"],
        ),
    )
    ansible_module = AnsibleModule(
        argument_spec=module_args,
        supports_check_mode=True,
    )

    name = ansible_module.params["name"]
    user_group = ansible_module.params["user_group"]
    password = ansible_module.params["password"]
    update_password = ansible_module.params["update_password"]
    authorized_keys = ansible_module.params["authorized_keys"]
    state = ansible_module.params["state"]

    result = dict(changed=False)

    try:
        session = get_pyaoscx_session(ansible_module)
    except Exception as e:
        ansible_module.fail_json(
            msg="Could not get PYAOSCX Session: {0}".format(str(e))
        )

    try:
        user = session.api.get_module(session, "User", name)
    except Exception as e:
        ansible_module.fail_json(
            msg=(
                "This pyaoscx version does not support local users. "
                "Upgrade pyaoscx. Details: {0}".format(str(e))
            )
        )

    try:
        user.get(selector="writable")
        exists = True
    except Exception:
        exists = False

    # --------------------------------------------------------------- delete
    if state == "delete":
        if exists:
            if getattr(user, "origin", None) == user.BUILT_IN:
                ansible_module.fail_json(
                    msg="The built-in user {0} cannot be deleted".format(name)
                )
            if not ansible_module.check_mode:
                try:
                    user.delete()
                except Exception as e:
                    ansible_module.fail_json(
                        msg=pyaoscx_error_message(
                            session, "Could not delete the local user", e
                        )
                    )
        result["changed"] = exists
        ansible_module.exit_json(**result)

    # --------------------------------------------------------------- create
    if not exists:
        if password is None:
            ansible_module.fail_json(
                msg="password is required to create the user {0}".format(name)
            )
        kwargs = {"password": password}
        if user_group is not None:
            kwargs["user_group"] = user_group
        user = session.api.get_module(session, "User", name, **kwargs)
        try:
            if authorized_keys is not None:
                user.set_authorized_keys(authorized_keys)
            if not ansible_module.check_mode:
                user.create()
        except Exception as e:
            ansible_module.fail_json(
                msg=pyaoscx_error_message(
                    session, "Could not create the local user", e
                )
            )
        result["changed"] = True
        ansible_module.exit_json(**result)

    # --------------------------------------------------------------- update
    if user_group is not None and user_group != user.user_group:
        ansible_module.fail_json(
            msg=(
                "The group of the user {0} cannot be changed from {1} to "
                "{2}: delete the user and create it again".format(
                    name, user.user_group, user_group
                )
            )
        )

    changed = False
    if (
        password is not None
        and update_password == "always"
        and password != getattr(user, "password", None)
    ):
        user.password = password
        changed = True

    if authorized_keys is not None:
        try:
            changed |= user.set_authorized_keys(authorized_keys)
        except Exception as e:
            ansible_module.fail_json(
                msg=pyaoscx_error_message(
                    session, "Invalid authorized_keys", e
                )
            )

    result["changed"] = changed
    if changed and not ansible_module.check_mode:
        try:
            user.update()
        except Exception as e:
            ansible_module.fail_json(
                msg=pyaoscx_error_message(
                    session, "Could not update the local user", e
                )
            )

    ansible_module.exit_json(**result)


if __name__ == "__main__":
    main()
