=================================
Arubanetworks.Aoscx Release Notes
=================================

.. contents:: Topics


v4.6.0
======

Release Summary
---------------

Over 70 new modules covering AAA, Port Access, routing, EVPN and VXLAN, monitoring and system features, new options on existing modules and bugfixes, with community contributions

Major Changes
-------------

- Update the default REST API version of the ``aoscx`` connection plugin from 10.04 to 10.13 and accept REST API versions 10.13, 10.16, 10.17 and ``latest``
- Update the minimum supported AOS-CX firmware version from 10.04 to 10.13
- Require ``pyaoscx`` 2.7.0 or later. The ``aoscx`` connection plugin now verifies the switch TLS certificate by default, set ``ansible_aoscx_validate_certs`` to ``false`` for switches with a self-signed certificate
- New AAA modules ``aoscx_aaa``, ``aoscx_aaa_accounting``, ``aoscx_aaa_server_group``, ``aoscx_aaa_server_group_prio``, ``aoscx_radius_server``, ``aoscx_tacacs_server`` and ``aoscx_radius_config_attribute``
- New RADIUS dynamic authorization and proxy modules ``aoscx_radius_dynamic_authorization``, ``aoscx_radius_dynamic_authorization_client``, ``aoscx_radius_dynauth_proxy_server``, ``aoscx_radius_dynauth_proxy_client_group``, ``aoscx_radius_dynauth_proxy_profile``, ``aoscx_radius_proxy_client_group`` and ``aoscx_radius_proxy_profile``
- New Port Access modules ``aoscx_port_access``, ``aoscx_port_access_interface``, ``aoscx_port_access_auth``, ``aoscx_port_access_role``, ``aoscx_port_access_policy``, ``aoscx_port_access_gbp``, ``aoscx_port_access_abp``, ``aoscx_port_access_vlan_group``, ``aoscx_port_access_cdp_group``, ``aoscx_port_access_lldp_group``, ``aoscx_captive_portal_profile`` and ``aoscx_class``
- New MACsec modules ``aoscx_macsec_policy``, ``aoscx_keychain`` and ``aoscx_mka_policy``
- New SNMP modules ``aoscx_snmpv3_user``, ``aoscx_snmp_community``, ``aoscx_snmp_view`` and ``aoscx_snmp_trap``
- New IPFIX modules ``aoscx_ipfix_flow_record``, ``aoscx_ipfix_flow_exporter``, ``aoscx_ipfix_flow_monitor`` and ``aoscx_interface_ipfix``
- New Traffic Insight modules ``aoscx_traffic_insight`` and ``aoscx_traffic_insight_monitor``
- New IP SLA modules ``aoscx_ipsla_source``, ``aoscx_ipsla_responder`` and ``aoscx_ipsla_track_object``
- New mirroring and sampling modules ``aoscx_mirror``, ``aoscx_mirror_endpoint``, ``aoscx_sflow`` and ``aoscx_sflow_collector``
- New DHCP and IP source guard modules ``aoscx_dhcp_snooping``, ``aoscx_dhcpv4_snooping_guard``, ``aoscx_dhcpv6_snooping_guard``, ``aoscx_ipv6_destination_guard``, ``aoscx_static_ip_binding``, ``aoscx_dhcp_relay`` and ``aoscx_udp_bcast_forwarder``
- New BGP modules ``aoscx_bgp_router`` and ``aoscx_bgp_neighbor`` by legalla
- New routing policy modules ``aoscx_bgp_aspath_list``, ``aoscx_bgp_community_list``, ``aoscx_prefix_list``, ``aoscx_route_map`` and ``aoscx_pbr_action_list``
- New EVPN and VXLAN modules ``aoscx_evpn``, ``aoscx_evpn_vlan``, ``aoscx_evpn_vlan_aware_bundle``, ``aoscx_vni`` and ``aoscx_vxlan_interface``
- New Spanning Tree modules ``aoscx_stp`` and ``aoscx_interface_stp``
- New system modules ``aoscx_app_recognition``, ``aoscx_client_probe``, ``aoscx_ntp_key``, ``aoscx_ntp_server``, ``aoscx_syslog_remote`` and ``aoscx_user``

Minor Changes
-------------

- Add Spanning Tree options ``bpdu_filter_enable``, ``bpdu_guard_enable``, ``link_type``, ``loop_guard_enable`` and ``root_guard_enable`` to ``aoscx_l2_interface`` by alagoutte
- Add physical layer and protection options ``pause``, ``eee``, ``error_control``, ``speed_downshift``, ``udld_enable``, ``udld_interval``, ``udld_retries``, ``loop_protect_enable``, ``loop_protect_action``, ``urpf_check`` and ``ip_mtu`` to ``aoscx_interface``
- Add ``sflow_enabled``, ``arp_inspection_trust``, ``client_probe_enable``, ``pvlan_port_type`` and per-interface DHCP snooping trust and binding limit options to ``aoscx_interface``
- Add Private VLAN options ``pvlan_type`` and ``pvlan_association``, per-VLAN DHCP snooping options and ``arp_inspection_enable`` to ``aoscx_vlan``
- Add ``rd`` and ``address_families`` options to ``aoscx_vrf`` to manage the route distinguisher and the route targets per address family, and support check mode by legalla
- Add ``config_cli`` and ``operation`` options to ``aoscx_upload_config`` to upload a local CLI configuration without a TFTP server by legalla
- Add ``auto`` and ``auto_timeout`` options to ``aoscx_checkpoint`` to manage the auto-checkpoint (confirmed commit) timer, and skip unused system reads to save REST requests
- Add ``stacking`` subset to ``aoscx_facts`` returning the VSF member count and members
- Report features not supported by the switch with an explicit message, including the HTTP code, platform, firmware and REST API version, in ``aoscx_vrf``, ``aoscx_upload_config`` and the new BGP, route map and VXLAN modules by legalla
- Remove the unused ``tcp_*`` flag suboptions from the ``aoscx_acl`` documentation, use ``tcp_flags`` instead

Bugfixes
--------

- Fix ``aoscx_acl`` not applying changed attributes when updating an existing ACL entry
- Fix ``aoscx_vrf`` creating a VRF when reading it failed with an error other than 404 by legalla
- Fix ``aoscx_checkpoint`` failing with a generic 400 error when a checkpoint with the same content already exists, it now returns ``changed=false`` with the ``identical_checkpoint`` name when the new ``find_identical`` option is enabled, and fails with a dedicated message on a real name conflict
- Fix the ``aoscx`` connection plugin ignoring ``validate_certs``, which made every module fail with ``CERTIFICATE_VERIFY_FAILED`` on switches with a self-signed certificate under ``pyaoscx`` 2.7.0, even when set to ``false`` by ed6869

Community Contributions
-----------------------

- alagoutte: #91
- legalla: #253, #254, #255, #256, #257, #258, #273, #274
- ed6869: #142, #143, #144, #145, #146, #147, #149, #150, #151, #152, #153, #154, #155, #156, #157, #158, #159, #160, #161, #162, #163, #165, #167, #169, #171, #173, #175, #177, #179, #181, #183, #185, #211, #212, #213, #217, #218, #219, #221, #223, #224, #227, #229, #231, #235, #237, #294

v4.5.2
======

Release Summary
---------------

Bugfix for aoscx_command regression

Bugfixes
--------

- Fix regression in ``aoscx_command`` where the ``commands`` option only accepted strings, elements of any type are accepted again

v4.5.1
======

Release Summary
---------------

Bugfix for connection variable precedence

Minor Changes
-------------

- Fix order of connection variables to prioritize ``inventory_hostname`` over ``ansible_host`` in the connection plugin by Arne Opdal (https://github.com/aruba/aoscx-ansible-collection/pull/139)

v4.5.0
======

Release Summary
---------------

Bugfixes, documentation improvements, and compatibility updates with community contributions

Major Changes
-------------

- Update required Ansible version to 2.19.10
- Migrated warnings to use ``AnsibleModule.warn`` by kberstene (https://github.com/aruba/aoscx-ansible-collection/pull/135)
- Added ``inventory_hostname`` as an acceptable connection variable by malicks (https://github.com/aruba/aoscx-ansible-collection/pull/101)
- Fix ansible-test sanity: specify ``elements`` type for ``commands`` option in ``aoscx_command`` module

Minor Changes
-------------

- Fix typo(s) on example about interface port in ``aoscx_interface`` documentation by alagoutte (https://github.com/aruba/aoscx-ansible-collection/pull/93)
- Add ``wait_firmware_upload`` on example when using ``remote_firmware_file_path`` (HTTP/HTTPS) in ``aoscx_upload_firmware`` by alagoutte (https://github.com/aruba/aoscx-ansible-collection/pull/98)
- Fix warning deprecation to use ``ansible_module.warn``

v4.4.0
======

Release Summary
---------------

Bugfixes and ACL module enhancements

Major Changes
-------------

- ACL module fixes and enhancements (Ports and protocols can be set by name, like in CLI; TCP flags can be specified in a list, modules ``aoscx_acl_interface`` and ``aoscx_acl_vlan`` are now deprecated and attaching ACL can be done with ``aoscx_interface``, ``aoscx_vlan`` and ``aoscx_vlan_interface`` as needed
- Fix Fault in aoscx_acl module, error when updating existing acl (https://github.com/aruba/aoscx-ansible-collection/issues/85)
- Fix Fault in aoscx_acl, suboptions do not work (https://github.com/aruba/aoscx-ansible-collection/issues/84)
- Fixes for issues found internally
- New module ``aoscx_object_group``

v4.3.2
======

Release Summary
---------------

Fixes for aoscx_upload_firmware

Major Changes
-------------

- Fix error for aoscx_upload_firmware 401 Authorization Required Aruba CX 6200f / 6300M (https://github.com/aruba/aoscx-ansible-collection/issues/78)
- Fix error for aoscx_upload_firmware processing the command Code 502 (https://github.com/aruba/aoscx-ansible-collection/issues/94)
- Fix errors for aoscx_upload_firmware when a non mgmt VRF is used

Minor Changes
-------------

- Fix error in sanity tests for Ansible 2.16

v4.3.1
======

Release Summary
---------------

Fixes for documentation, enhancements (aoscx_facts) and bugfixes (aoscx_l3_interface)

Major Changes
-------------

- Add option lldp_neighbors to aoscx_facts (https://github.com/aruba/aoscx-ansible-collection/issues/79)
- Bugfixes for vrf attach in l3 Interface module

Minor Changes
-------------

- Add documentation for passive and active interfaces in ospf module (https://github.com/aruba/aoscx-ansible-collection/issues/65)
- Add support for cgroupv2 and Ubuntu 22.04 by Alexis La Goutte(https://github.com/ansible-collections/collection_template/pull/56)
- Fix in README for requirements documentation by Olivier Magloire (https://github.com/aruba/aoscx-ansible-collection/pull/74)

v4.3.0
======

Release Summary
---------------

New features (LAG and DNS), enhancements (VLAN) and bugfixes

Major Changes
-------------

- Add enhancements for VLAN module by Alexis La Goutte (https://github.com/aruba/aoscx-ansible-collection/pull/60)
- Add new modules for LAG (aoscx_lag_interface) and DNS (aoscx_dns)
- Include fixes for issues found internally.

Minor Changes
-------------

- Fix Facts Ansible module. The ``gather_subset`` choices ``management_interface`` , ``platform_name``, ``host_name``, ``product_info``, ``software_images`` are working again. (https://github.com/aruba/aoscx-ansible-collection/issues/76)
- Fix aoscx_command module (https://github.com/aruba/aoscx-ansible-collection/issues/70)
- Fix sanity tests errors.
- The ``gather_subsets`` choice ``config`` is not available yet and it will be available in a future release.

v4.2.1
======

Release Summary
---------------

Documentation and bug fixes release

Major Changes
-------------

- Fix errors in documentation.
- Fix module aoscx_facts (failing on 6000 and 6100, also with other platforms when stressing the device).
- Remove legacy code not using the pyaoscx library.

Minor Changes
-------------

- Fix sanity errors for Ansible 2.12.

v4.2.0
======

Release Summary
---------------

New features (port security, PoE, MAC, static MAC and speed/duplex) and bugfixes

Major Changes
-------------

- Add new modules for PoE (aoscx_poe), MAC (aoscx_mac) and Static MAC (aoscx_static_mac)
- Add port security support (aoscx_l2_interface).
- Add speed and duplex support (aoscx_interface).
- Fix module aoscx_upload firmware using HTTP.
- Fix module aoscx_upload_firmware for local path (https://github.com/aruba/aoscx-ansible-collection/issues/28).
- Include fixes for issues found internally.

Minor Changes
-------------

- Fix Interface MTU support (https://github.com/aruba/aoscx-ansible-collection/issues/38).
- Fix idempotency in ACL module.

v4.1.1
======

Release Summary
---------------

Bug fixes release

Major Changes
-------------

- Fix Checkpoint module that was showing 404 error (https://github.com/aruba/aoscx-ansible-collection/issues/33).
- Fix Facts module for 6xxx platforms (https://github.com/aruba/aoscx-ansible-collection/issues/27).
- Fix Github action Ansible-test (https://github.com/aruba/aoscx-ansible-collection/issues/40).
- Fix Static MAC module.
- Fix compatibility issue with Ansible version 2.13 (https://github.com/aruba/aoscx-ansible-collection/issues/39).
- Fix for ACL module, delete ACE.
- Support for anti-CSRF tokens for REST API.
- Update versions in Ansible-test (https://github.com/aruba/aoscx-ansible-collection/issues/35).

Minor Changes
-------------

- Added option to set REST version (10.04, 10.08, 10.09).
- Fix default string value (https://github.com/aruba/aoscx-ansible-collection/issues/42).

v4.1.0
======

Release Summary
---------------

Feature OSPF and bug fixes.

Major Changes
-------------

- Bug fixes.
- Feature not yet supported, Port Security and Speed Duplex.
- New feature supported, OSPFv2 and OSPFv3.
