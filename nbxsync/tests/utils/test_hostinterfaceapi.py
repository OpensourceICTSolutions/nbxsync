from unittest import TestCase
from unittest.mock import MagicMock

from zabbix_utils.types import APIVersion

from nbxsync.utils.sync.hostinterfaceapi import create_hostinterface, delete_hostinterfaces, update_hostinterface


class HostInterfaceAPITests(TestCase):
    def setUp(self):
        self.api = MagicMock()
        self.api.api_version.return_value = APIVersion('8.0.0')
        self.params = {'hostid': '10101', 'type': 2, 'main': 1, 'useip': 1, 'ip': '192.0.2.1', 'dns': '', 'port': '161', 'details': {'version': 2, 'community': '{$SNMP_COMMUNITY}', 'bulk': 1}}

    def test_legacy_api_calls_are_unchanged(self):
        for version in ('7.0.0', '7.2.0', '7.4.0'):
            with self.subTest(version=version):
                self.api.reset_mock()
                self.api.api_version.return_value = APIVersion(version)
                self.api.hostinterface.create.return_value = {'interfaceids': ['42']}
                self.assertEqual(create_hostinterface(self.api, self.params), '42')
                self.api.hostinterface.create.assert_called_once_with(**self.params)

                params = {'interfaceid': 42, 'ip': '192.0.2.2'}
                update_hostinterface(self.api, '10101', params)
                self.api.hostinterface.update.assert_called_once_with(**params)
                delete_hostinterfaces(self.api, '10101', [42, 43])
                self.assertEqual(self.api.hostinterface.delete.call_count, 2)
                self.api.host.update.assert_not_called()
                self.api.hostinterface.get.assert_not_called()

    def test_create_preserves_existing_interfaces_and_returns_new_id(self):
        self.api.hostinterface.get.side_effect = [[{'interfaceid': '41'}], [{'interfaceid': '41'}, {'interfaceid': '42'}]]
        self.assertEqual(create_hostinterface(self.api, self.params), '42')
        interface = {key: value for key, value in self.params.items() if key != 'hostid'}
        self.api.host.update.assert_called_once_with(hostid='10101', interfaces=[{'interfaceid': '41'}, interface])
        self.api.hostinterface.create.assert_not_called()

    def test_create_on_host_without_interfaces(self):
        self.api.hostinterface.get.side_effect = [[], [{'interfaceid': '42'}]]
        self.assertEqual(create_hostinterface(self.api, self.params), '42')

    def test_create_rejects_missing_or_ambiguous_new_id(self):
        for created in ([], [{'interfaceid': '42'}, {'interfaceid': '43'}]):
            with self.subTest(created=created):
                self.api.hostinterface.get.side_effect = [[], created]
                with self.assertRaisesRegex(RuntimeError, 'Could not identify'):
                    create_hostinterface(self.api, self.params)

    def test_create_propagates_api_failure_without_retry(self):
        self.api.hostinterface.get.return_value = []
        self.api.host.update.side_effect = RuntimeError('Permission denied')
        with self.assertRaisesRegex(RuntimeError, 'Permission denied'):
            create_hostinterface(self.api, self.params)
        self.api.host.update.assert_called_once()
        self.api.hostinterface.create.assert_not_called()

    def test_update_preserves_ids_and_other_interfaces(self):
        self.api.hostinterface.get.return_value = [{'interfaceid': '41'}, {'interfaceid': '42'}]
        params = {'interfaceid': 42, 'ip': '192.0.2.2'}
        update_hostinterface(self.api, '10101', params)
        self.api.host.update.assert_called_once_with(hostid='10101', interfaces=[{'interfaceid': '41'}, params])
        self.api.hostinterface.update.assert_not_called()

    def test_update_rejects_interface_on_another_host(self):
        self.api.hostinterface.get.return_value = [{'interfaceid': '41'}]
        with self.assertRaisesRegex(RuntimeError, 'does not belong'):
            update_hostinterface(self.api, '10101', {'interfaceid': 42})
        self.api.host.update.assert_not_called()

    def test_delete_preserves_remaining_interfaces(self):
        self.api.hostinterface.get.return_value = [{'interfaceid': '41'}, {'interfaceid': '42'}]
        delete_hostinterfaces(self.api, '10101', [42])
        self.api.host.update.assert_called_once_with(hostid='10101', interfaces=[{'interfaceid': '41'}])
        self.api.hostinterface.delete.assert_not_called()

    def test_delete_last_interface(self):
        self.api.hostinterface.get.return_value = [{'interfaceid': '42'}]
        delete_hostinterfaces(self.api, '10101', [42])
        self.api.host.update.assert_called_once_with(hostid='10101', interfaces=[])

    def test_delete_without_changes_makes_no_api_calls(self):
        delete_hostinterfaces(self.api, '10101', [])
        self.assertEqual(self.api.mock_calls, [])
