"""The daily organizer combines existing resources without changing their ownership."""
from datetime import UTC, datetime


def test_organization_groups_tasks_reminders_and_events_without_duplicates(client, users, monkeypatch):
    monkeypatch.setattr('app.services.organization.now', lambda: datetime(2026, 12, 13, 12, tzinfo=UTC))
    h=users[0]['headers']
    def add(kind,body,headers=h):
        r=client.post('/api/'+kind,headers=headers,json=body)
        assert r.status_code==201
        return r.json()
    task=add('tasks',{'title':'Preparar bolsa','due_date':'2026-12-13'})
    add('tasks',{'title':'Ya terminada','due_date':'2026-12-13','status':'done'})
    add('tasks',{'title':'Vencida','due_date':'2026-12-12'})
    add('tasks',{'title':'Sin fecha'})
    reminder=add('reminders',{'title':'Agua','remind_at':'2026-12-12T08:00:00Z','repeat':'daily'})
    add('reminders',{'title':'Desactivado','remind_at':'2026-12-13T08:00:00Z','enabled':False})
    event=add('calendar',{'title':'Paseo','start_at':'2026-12-13T18:00:00Z','end_at':'2026-12-13T19:00:00Z'})
    add('tasks',{'title':'Privada','due_date':'2026-12-13'},users[1]['headers'])
    r=client.get('/api/planning/overview',headers=h)
    assert r.status_code==200
    data=r.json()
    assert data['start_date']=='2026-12-13'
    today=data['days'][0]
    assert [r['id'] for r in today['tasks']]==[task['id']]
    assert [r['id'] for r in today['reminders']]==[reminder['id']]
    assert [r['id'] for r in today['events']]==[event['id']]
    assert len(data['days'])==3
    assert len(data['days'][1]['reminders'])==1
    assert [r['title'] for r in data['overdue']['items']]==['Vencida']
    assert [r['title'] for r in data['undated']['items']]==['Sin fecha']
    assert client.get('/api/planning/overview?day=invalid',headers=h).status_code==422
    assert client.get('/api/planning/overview').status_code==401


def test_organization_bounds_backlog_and_preserves_task_version_contract(client,users):
    h=users[0]['headers']
    for index in range(52):
        client.post('/api/tasks',headers=h,json={'title':f'Pendiente {index}'})
    data=client.get('/api/planning/overview?day=2026-12-13',headers=h).json()
    assert len(data['undated']['items'])==50 and data['undated']['has_more'] is True
    task=data['undated']['items'][0]
    r=client.patch('/api/tasks/'+task['id'],headers={**h,'If-Match':str(task['version'])},json={'status':'done'})
    assert r.status_code==200 and r.json()['title']==task['title']
    assert client.patch('/api/tasks/'+task['id'],headers={**h,'If-Match':str(task['version'])},json={'status':'done'}).status_code==409


def test_organization_local_midnight_multiday_and_recurrences(client,users):
    h=users[0]['headers']
    response=client.post('/api/calendar',headers=h,json={
        'title':'Dos días','start_date':'2026-10-24','end_date':'2026-10-26'})
    assert response.status_code==201
    event=response.json()
    response=client.post('/api/reminders',headers=h,json={
        'title':'Rutina mañana','remind_at':'2026-10-24T06:00:00Z','repeat':'daily'})
    assert response.status_code==201
    data=client.get('/api/planning/overview?day=2026-10-24',headers=h).json()
    assert [len(row['events']) for row in data['days']]==[1,1,0]
    assert data['days'][1]['events'][0]['id']==event['id']
    assert data['days'][0]['reminders'][0]['occurs_at']=='2026-10-24T06:00:00+00:00'
    assert data['days'][1]['reminders'][0]['occurs_at']=='2026-10-25T07:00:00+00:00'
    assert client.get('/api/planning/overview?day=9999-12-31',headers=h).status_code==422
