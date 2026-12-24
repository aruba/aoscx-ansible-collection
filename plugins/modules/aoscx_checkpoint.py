#!/usr/bin/python
# -*- coding: utf-8 -*-

# (C) Copyright 2019-2023 Hewlett Packard Enterprise Development LP.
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
module: aoscx_checkpoint
version_added: "2.8.0"
short_description: >
  Creates a new checkpoint or copies an existing checkpoint to AOS-CX switch
  config.
description: >
  This module creates a new checkpoint or copies existing checkpoint to the
  running or startup config of an AOS-CX switch. If a checkpoint with
  identical content already exists under another name the module does not
  fail: it returns C(changed=false) and the name of that checkpoint in
  C(identical_checkpoint) when I(find_identical) is C(true) and it can be
  determined.
author: Aruba Networks (@ArubaNetworks)
options:
  source_config:
    description: >
      Name of the source configuration from which checkpoint needs to be
      created or copied.
    type: str
    required: false
    default: running-config
  destination_config:
    description: Name of the destination configuration or name of checkpoint.
    type: str
    required: false
    default: startup-config
  find_identical:
    description: >
      When the switch rejects the copy because a checkpoint with identical
      content already exists, look for that checkpoint and return its name in
      C(identical_checkpoint). Every stored checkpoint from the switch is read,
      this will increase task execution time in relation to the number of
      stored checkpoints, 10+ seconds. When C(false) the module still reports
      C(changed=false) but does not return the checkpoint name.
    type: bool
    required: false
    default: false
  auto:
    description: >
      Manage the auto-checkpoint (confirmed commit) timer instead of copying a
      configuration. C(start) arms the timer and takes an automatic rollback
      checkpoint (the C(checkpoint auto <minutes>) command); if it is not
      confirmed before the timer expires the switch automatically restores the
      configuration. C(confirm) ends the timer and keeps the running
      configuration (the C(checkpoint auto confirm) command). When set, the
      C(source_config) and C(destination_config) options are ignored.
    type: str
    required: false
    choices:
      - start
      - confirm
  auto_timeout:
    description: >
      Auto-checkpoint timer interval in minutes (1-60). Required when C(auto)
      is C(start).
    type: int
    required: false
"""

EXAMPLES = """
- name: Copy running-config to startup-config
  aoscx_checkpoint:
    source_config: 'running-config'
    destination_config: 'startup-config'

- name: Copy startup-config to running-config
  aoscx_checkpoint:
    source_config: 'startup-config'
    destination_config: 'running-config'

- name: Copy running-config to backup checkpoint
  aoscx_checkpoint:
    source_config: 'running-config'
    destination_config: 'checkpoint_20200128'

- name: Arm the auto-checkpoint timer for 2 minutes before a risky change
  aoscx_checkpoint:
    auto: start
    auto_timeout: 2

- name: Confirm the configuration and stop the auto-checkpoint timer
  aoscx_checkpoint:
    auto: confirm
"""

RETURN = r"""
identical_checkpoint:
  description: >
    Name of the existing checkpoint whose content is identical to the
    requested one. Only returned when the checkpoint is not created because of
    it and I(find_identical) is C(true).
  returned: when an identical checkpoint already exists and is identified
  type: str
"""

from ansible.module_utils.basic import AnsibleModule
from ansible_collections.arubanetworks.aoscx.plugins.module_utils.aoscx_pyaoscx import (  # NOQA
    get_pyaoscx_session,
)


def main():
    module_args = dict(
        source_config=dict(type="str", default="running-config"),
        destination_config=dict(type="str", default="startup-config"),
        auto=dict(type="str", required=False, choices=["start", "confirm"]),
        auto_timeout=dict(type="int", required=False),
        find_identical=dict(type="bool", default=False),
    )
    ansible_module = AnsibleModule(
        argument_spec=module_args,
        supports_check_mode=True,
        required_if=[("auto", "start", ["auto_timeout"])],
    )

    # Get playbook's arguments
    source_config = ansible_module.params["source_config"]
    destination_config = ansible_module.params["destination_config"]
    auto = ansible_module.params["auto"]
    auto_timeout = ansible_module.params["auto_timeout"]
    find_identical = ansible_module.params["find_identical"]

    result = dict(changed=False)

    if auto == "start" and auto_timeout not in range(1, 61):
        ansible_module.fail_json(
            msg="auto_timeout must be between 1 and 60 minutes"
        )

    if ansible_module.check_mode:
        ansible_module.exit_json(**result)

    try:
        from pyaoscx.configuration import Configuration
    except Exception as e:
        ansible_module.fail_json(msg=str(e))

    try:
        from pyaoscx.exceptions.checkpoint_name_conflict_error import (
            CheckpointNameConflictError,
        )
        from pyaoscx.exceptions.duplicate_checkpoint_error import (
            DuplicateCheckpointError,
        )
    except ImportError:
        # Older pyaoscx releases only raise the generic operation error.
        class CheckpointNameConflictError(Exception):
            pass

        class DuplicateCheckpointError(Exception):
            pass

    try:
        session = get_pyaoscx_session(ansible_module)
    except Exception as e:
        ansible_module.fail_json(
            msg="Could not get PYAOSCX Session: {0}".format(str(e))
        )

    # Only the checkpoint actions are used, so skip the Device and
    # Configuration.get() calls that read the whole system table.
    config = Configuration(session)

    # Auto-checkpoint (confirmed commit) timer management.
    if auto is not None:
        if auto == "start":
            success = config.set_auto_checkpoint(auto_timeout)
        else:
            success = config.confirm_auto_checkpoint()
        result["changed"] = success
        ansible_module.exit_json(**result)

    try:
        if find_identical:
            success = config.create_checkpoint(
                source_config, destination_config, find_identical=True
            )
        else:
            success = config.create_checkpoint(
                source_config, destination_config
            )
    except DuplicateCheckpointError as e:
        # The requested state already exists: a checkpoint with this content
        # is stored, possibly under another name.
        identical = getattr(e, "identical_checkpoint", None)
        result["msg"] = "An identical checkpoint already exists"
        if identical:
            result["msg"] += ": {0}".format(identical)
            result["identical_checkpoint"] = identical
        ansible_module.exit_json(**result)
    except CheckpointNameConflictError as e:
        ansible_module.fail_json(msg=str(e.message))

    # Changed
    result["changed"] = success

    # Exit
    ansible_module.exit_json(**result)


if __name__ == "__main__":
    main()
