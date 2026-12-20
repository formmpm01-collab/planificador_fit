import pytest
from types import SimpleNamespace
from app.domain.errors import DomainError
from app.services.resources import ResourceService


pytestmark = [pytest.mark.security]

def test_resource_access_rules_work_with_an_in_memory_gateway():
    class Gateway:
        def get(self, key):
            return {'mine':SimpleNamespace(owner_id='me'), 'other':SimpleNamespace(owner_id='other')}.get(key)
    service = ResourceService(None, SimpleNamespace(id='me'), 'tasks', repository=Gateway())
    assert service.get('mine').owner_id == 'me'
    with pytest.raises(DomainError) as missing:
        service.get('missing')
    assert missing.value.status == 404
    with pytest.raises(DomainError) as forbidden:
        service.get('other')
    assert forbidden.value.status == 404
