# Installation

## Docker

Installing on Docker is fairly simple and [documented by the Netbox Docker project](https://github.com/netbox-community/netbox-docker/wiki/Using-Netbox-Plugins). Just ensure to restart both the Netbox and Netbox-Worker container, as both will need to have nbxSync installed.

Also, replace `netbox_secrets` with `nbxsync` obviously.

## Normal install
### Prerequisites

- NetBox >= 4.x
- Python >= 3.8
- A supported Zabbix LTS server release from 7.0 onwards (see the compatibility policy below)

In order to install NetBox, please see [their installation instructions](https://netboxlabs.com/docs/netbox/installation/). Once you have a working Netbox installation, proceed with the steps below.

### Zabbix compatibility

nbxSync maintains backwards compatibility with supported Zabbix LTS release series from **7.0 onwards** throughout both Full Support and Limited Support. Compatibility is maintained through each series' **End of Limited Support** date, as published in the [Zabbix lifecycle and release policy](https://www.zabbix.com/life_cycle_and_release_policy). This applies to LTS releases.

Feature releases may also work where their APIs are compatible, but maintaining their backwards compatibility is not part of this commitment.

Zabbix 6.4 and earlier are excluded: nbxSync's Zabbix compatibility starts at 7.0. After an LTS release series reaches its End of Limited Support, future nbxSync releases may drop compatibility with it.

The support windows for Zabbix LTS versions supported by nbxSync 1.0.6 are shown below, as of 10 December 2026. The linked Zabbix lifecycle page is authoritative if these dates change.

| Zabbix release | End of Limited Support |
| -------------- | ---------------------- |
| 7.0 LTS        | 30 June 2029           |
| 8.0 LTS        | 30 November 2031       |

### Steps

#### Install the plugin

```bash
cd /opt/netbox/netbox/
source venv/bin/activate
pip install nbxsync
echo nbxsync >> /opt/netbox/local_requirements.txt
```

#### Configuration

If you want to change the default configuration, can add the following configuration and alter it accordingly. This is _not_ required though.

```python title="netbox/configuration.py"
PLUGINS = ['nbxsync']
PLUGINS_CONFIG = {
    'nbxsync': {
        'sot': {
            'proxygroup': 'netbox',
            'proxy': 'netbox',
            'macro': 'netbox',
            'host': 'netbox',
            'hostmacro': 'netbox',
            'hostgroup': 'netbox',
            'hostinterface': 'netbox',
            'hosttemplate': 'netbox',
            'maintenance': 'netbox',
        },
        'statusmapping': {
            'device': {
                'active': 'enabled',
                'planned': 'disabled',
                'failed': 'deleted',
                'staged': 'disabled',
                'offline': 'deleted',
                'inventory': 'deleted',
                'decommissioning': 'deleted',
            },
            'virtualmachine': {
                'offline': 'deleted',
                'active': 'enabled',
                'planned': 'enabled_in_maintenance',
                'paused': 'enabled_no_alerting',
                'failed': 'deleted',
            },
        },
        'snmpconfig': {
            'snmp_community': '{$SNMP_COMMUNITY}',
            'snmp_authpass': '{$SNMP_AUTHPASS}',
            'snmp_privpass': '{$SNMP_PRIVPASS}',
        },
        'inheritance_chain': [
            ['device'],
            ['role'],
            ['device', 'role'],
            ['role', 'parent'],
            ['device', 'role', 'parent'],
            ['device', 'device_type'],
            ['device_type'],
            ['device', 'platform'],
            ['platform'],
            ['device', 'device_type', 'manufacturer'],
            ['device_type', 'manufacturer'],
            ['device', 'manufacturer'],
            ['manufacturer'],
            ['cluster'],
            ['cluster', 'type'],
            ['type'],
        ],
        'backgroundsync': {
            'objects': {
                'enabled': True,
                'interval': 60,  # 1 hour
            },
            'templates': {
                'enabled': True,
                'interval': 1440,  # 24 hours
            },
            'proxies': {
                'enabled': True,
                'interval': 1440,  # 24 hours
            },
            'maintenance': {
                'enabled': True,
                'interval': 15,  # 15 minutes
            },
        },
        'no_alerting_tag': 'NO_ALERTING',
        'no_alerting_tag_value': '1',
        'maintenance_window_duration': 3600,
        'attach_objtag': True,
        'objtag_type': 'nb_type',
        'objtag_id': 'nb_id',
        'custom_field_hostname': '',
        'custom_field_display_name': '',
    }
}
```

#### Run migrations

```python
python3 manage.py migrate nbxsync
python3 manage.py collectstatic --no-input
```

#### Restart services

```bash
sudo systemctl restart netbox netbox-worker
```
