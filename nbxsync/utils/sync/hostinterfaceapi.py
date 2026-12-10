def create_hostinterface(api, params):
    if api.api_version() < 8.0:
        return api.hostinterface.create(**params)['interfaceids'][0]

    hostid = params['hostid']
    interfaces = api.hostinterface.get(hostids=hostid, output=['interfaceid'])
    existing_ids = {str(interface['interfaceid']) for interface in interfaces}
    interface = {key: value for key, value in params.items() if key != 'hostid'}
    api.host.update(hostid=hostid, interfaces=[*interfaces, interface])

    # host.update returns host IDs, so retrieve the newly assigned interface ID.
    created = api.hostinterface.get(hostids=hostid, output=['interfaceid'])
    new_ids = {str(interface['interfaceid']) for interface in created} - existing_ids
    if len(new_ids) != 1:
        raise RuntimeError('Could not identify the newly created Zabbix host interface.')
    return new_ids.pop()


def update_hostinterface(api, hostid, params):
    if api.api_version() < 8.0:
        return api.hostinterface.update(**params)

    interfaces = api.hostinterface.get(hostids=hostid, output=['interfaceid'])
    if not any(str(interface['interfaceid']) == str(params['interfaceid']) for interface in interfaces):
        raise RuntimeError('Zabbix host interface does not belong to the assigned host.')
    interfaces = [params if str(interface['interfaceid']) == str(params['interfaceid']) else interface for interface in interfaces]
    return api.host.update(hostid=hostid, interfaces=interfaces)


def delete_hostinterfaces(api, hostid, interfaceids):
    if not interfaceids:
        return
    if api.api_version() < 8.0:
        for interfaceid in interfaceids:
            api.hostinterface.delete(interfaceid)
        return

    interfaces = api.hostinterface.get(hostids=hostid, output=['interfaceid'])
    deleted_ids = {str(interfaceid) for interfaceid in interfaceids}
    interfaces = [interface for interface in interfaces if str(interface['interfaceid']) not in deleted_ids]
    api.host.update(hostid=hostid, interfaces=interfaces)
