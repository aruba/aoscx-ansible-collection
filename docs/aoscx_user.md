# module: aoscx_user

description: This module provides configuration management of local users on
AOS-CX devices (CLI user <name> group <group> password ... and user <name>
authorized-key <key>). Requires a pyaoscx release that ships the User class.

##### NOTES

- The switch only returns the ciphertext of the password, so a plaintext password cannot be compared. The password of an existing user is only changed with update_password=always, and a plaintext password is then sent again and reported as changed on every run. The ciphertext shown by show running-config is compared and stays idempotent.

##### ARGUMENTS

```YAML
  name:
    description: Name of the local user.
    required: true
    type: str

  user_group:
    description: >
      Group of the user, for example administrators, operators,
      auditors or a user-defined group. The switch uses operators when
      it is omitted on creation. As with the CLI, the group of an existing
      user cannot be changed: the task fails, delete the user and create it
      again. Ignored when state is delete.
    required: false
    type: str

  password:
    description: >
      Password of the user, in plaintext or as the ciphertext shown by
      show running-config. Required to create the user. When omitted the
      password of an existing user is left unchanged. Ignored when state
      is delete.
    required: false
    type: str

  update_password:
    description: >
      on_create sets password only when the user is created, so that
      the module stays idempotent. always sets it on every run, and then
      always reports a change unless password is the current ciphertext.
    required: false
    type: str
    default: on_create
    choices:
      - on_create
      - always

  authorized_keys:
    description: >
      SSH public keys of the user, in the OpenSSH format (<type> <key>
      [<comment>]). The list replaces the current keys and is compared
      regardless of order, an empty list removes all the keys. When omitted
      they are left unchanged. Ignored when state is delete.
    required: false
    type: list
    elements: str

  state:
    description: >
      Create, update or delete the local user. Built-in users such as
      admin can be updated but not deleted.
    required: false
    default: create
    choices:
      - create
      - update
      - delete
    type: str
```

##### EXAMPLES

```YAML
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
```
