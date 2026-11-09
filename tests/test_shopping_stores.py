def test_supermarket_history_download_and_isolation(client, users):
    h = users[0]['headers']
    item = client.post('/api/shopping', headers=h, json={'title':'Leche','supermarket':'Mercado Norte'} )
    assert item.status_code == 201, item.text
    row = item.json()
    assert row['supermarket'] == 'Mercado Norte'
    assert 'Mercado Norte' in client.get('/api/shopping/export',headers=h).text
    assert 'Leche' not in client.get('/api/shopping/export',headers=users[1]['headers']).text
    client.post('/api/shopping/'+row['id']+'/purchase',headers={**h,'If-Match':'1'})
    assert client.get('/api/shopping/history',headers=h).json()['items'][0]['supermarket']=='Mercado Norte'
    assert 'Leche' not in client.get('/api/shopping/export',headers=h).text
