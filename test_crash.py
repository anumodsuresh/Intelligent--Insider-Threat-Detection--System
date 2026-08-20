from app import create_app

app = create_app()

with app.test_client() as client:
    with app.app_context():
        # First we login
        response = client.post('/auth/login', data={
            'username': 'admin',
            'password': 'admin123'
        }, follow_redirects=True)
        
        # Then request dashboard
        response = client.get('/admin/')
        print(response.status_code)
        if response.status_code == 500:
            print(response.data.decode('utf-8'))
