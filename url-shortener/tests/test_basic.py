import pytest
import json
from app.main import app
from app.models import url_store
from app.utils import validate_url, generate_short_code, normalize_url

@pytest.fixture
def client():
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client

@pytest.fixture(autouse=True)
def clear_store():
    """Clear the URL store before each test."""
    url_store._mappings.clear()
    yield

def test_health_check(client):
    response = client.get('/')
    assert response.status_code == 200
    data = response.get_json()
    assert data['status'] == 'healthy'
    assert data['service'] == 'URL Shortener API'

def test_api_health(client):
    response = client.get('/api/health')
    assert response.status_code == 200
    data = response.get_json()
    assert data['status'] == 'ok'
    assert data['message'] == 'URL Shortener API is running'

def test_shorten_url_success(client):
    """Test successful URL shortening."""
    response = client.post('/api/shorten',
                          json={'url': 'https://www.example.com/very/long/url'},
                          content_type='application/json')
    
    assert response.status_code == 201
    data = response.get_json()
    assert 'short_code' in data
    assert 'short_url' in data
    assert 'original_url' in data
    assert len(data['short_code']) == 6
    assert data['original_url'] == 'https://www.example.com/very/long/url'

def test_shorten_url_missing_url(client):
    """Test shortening with missing URL."""
    response = client.post('/api/shorten',
                          json={},
                          content_type='application/json')
    
    assert response.status_code == 400
    data = response.get_json()
    assert data['error'] == 'URL is required in request body'

def test_shorten_url_invalid_url(client):
    """Test shortening with invalid URL."""
    response = client.post('/api/shorten',
                          json={'url': 'not-a-url'},
                          content_type='application/json')
    
    assert response.status_code == 400
    data = response.get_json()
    assert data['error'] == 'Invalid URL provided'

def test_shorten_url_without_scheme(client):
    """Test shortening URL without scheme (should add https://)."""
    response = client.post('/api/shorten',
                          json={'url': 'www.example.com'},
                          content_type='application/json')
    
    assert response.status_code == 201
    data = response.get_json()
    assert data['original_url'] == 'https://www.example.com'

def test_redirect_success(client):
    """Test successful redirect."""
    # First create a short URL
    shorten_response = client.post('/api/shorten',
                                 json={'url': 'https://www.example.com'},
                                 content_type='application/json')
    short_code = shorten_response.get_json()['short_code']
    
    # Test redirect
    response = client.get(f'/{short_code}', follow_redirects=False)
    assert response.status_code == 302
    assert response.location == 'https://www.example.com'

def test_redirect_not_found(client):
    """Test redirect with non-existent short code."""
    response = client.get('/nonexistent')
    assert response.status_code == 404

def test_stats_success(client):
    """Test getting stats for a valid short code."""
    # First create a short URL
    shorten_response = client.post('/api/shorten',
                                 json={'url': 'https://www.example.com'},
                                 content_type='application/json')
    short_code = shorten_response.get_json()['short_code']
    
    # Get stats
    response = client.get(f'/api/stats/{short_code}')
    assert response.status_code == 200
    data = response.get_json()
    assert data['url'] == 'https://www.example.com'
    assert data['clicks'] == 0
    assert 'created_at' in data
    assert data['short_code'] == short_code

def test_stats_not_found(client):
    """Test getting stats for non-existent short code."""
    response = client.get('/api/stats/nonexistent')
    assert response.status_code == 404
    data = response.get_json()
    assert data['error'] == 'Short code not found'

def test_click_tracking(client):
    """Test that clicks are properly tracked."""
    # Create a short URL
    shorten_response = client.post('/api/shorten',
                                 json={'url': 'https://www.example.com'},
                                 content_type='application/json')
    short_code = shorten_response.get_json()['short_code']
    
    # Check initial clicks
    stats_response = client.get(f'/api/stats/{short_code}')
    initial_clicks = stats_response.get_json()['clicks']
    
    # Perform redirect
    client.get(f'/{short_code}', follow_redirects=False)
    
    # Check updated clicks
    stats_response = client.get(f'/api/stats/{short_code}')
    updated_clicks = stats_response.get_json()['clicks']
    
    assert updated_clicks == initial_clicks + 1

def test_unique_short_codes(client):
    """Test that multiple URLs generate unique short codes."""
    # Create multiple short URLs
    short_codes = set()
    for i in range(5):
        response = client.post('/api/shorten',
                             json={'url': f'https://www.example{i}.com'},
                             content_type='application/json')
        short_code = response.get_json()['short_code']
        short_codes.add(short_code)
    
    # All short codes should be unique
    assert len(short_codes) == 5

def test_utils_validate_url():
    """Test URL validation utility."""
    assert validate_url('https://www.example.com') == True
    assert validate_url('http://www.example.com') == True
    assert validate_url('www.example.com') == True
    assert validate_url('not-a-url') == False
    assert validate_url('') == False

def test_utils_normalize_url():
    """Test URL normalization utility."""
    assert normalize_url('https://www.example.com') == 'https://www.example.com'
    assert normalize_url('http://www.example.com') == 'http://www.example.com'
    assert normalize_url('www.example.com') == 'https://www.example.com'

def test_utils_generate_short_code():
    """Test short code generation utility."""
    code1 = generate_short_code()
    code2 = generate_short_code()
    
    assert len(code1) == 6
    assert len(code2) == 6
    assert code1 != code2
    assert code1.isalnum()
    assert code2.isalnum()