# module: aoscx_checkpoint

description: This module creates a new checkpoint or copies an existing
checkpoint to the running or startup config of an AOS-CX switch. If a
checkpoint with identical content already exists under another name, the
module returns `changed: false` and the name of that checkpoint in
`identical_checkpoint` (when `find_identical` is `true` and it can be
determined) instead of failing.

##### ARGUMENTS

```YAML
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
```

##### EXAMPLES

```YAML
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
```
