import httpx
from fastapi.testclient import TestClient
from app import main

client = TestClient(main.app)


# 1. Health endpoint
def test_health():
    assert client.get('/health').json()['status'] == 'ok'


# 2. Application interface
def test_page():
    assert 'PulseGuard' in client.get('/').text


# 3. Prometheus metrics
def test_metrics():
    client.get('/health')
    assert 'pulseguard_http_requests_total' in client.get('/metrics').text


# 4. Successful service check
def test_probe_online(monkeypatch):
    monkeypatch.setattr(
        httpx.Client,
        'get',
        lambda self, url: httpx.Response(200)
    )
    assert main.probe('test', 'http://localhost')['outcome'] == 'online'


# 5. HTTP error detection
def test_probe_http_error(monkeypatch):
    monkeypatch.setattr(
        httpx.Client,
        'get',
        lambda self, url: httpx.Response(404)
    )
    assert main.probe('test', 'http://localhost')['outcome'] == 'http_error'


# 6. Unavailable service detection
def test_probe_unreachable(monkeypatch):
    def fail(self, url):
        raise httpx.ConnectError('demo')

    monkeypatch.setattr(httpx.Client, 'get', fail)

    assert main.probe('test', 'http://localhost')['outcome'] == 'unreachable'


# 7. Service checks response structure
def test_checks_shape(monkeypatch):
    monkeypatch.setattr(
        main,
        'probe',
        lambda name, url: {
            'service': name,
            'outcome': 'online'
        }
    )

    assert len(client.get('/api/checks').json()['checks']) == 3


# 8. HTML injection protection
def test_owner_html_escaping(monkeypatch):
    monkeypatch.setenv(
        'PULSEGUARD_OWNER',
        '<script>alert(1)</script>'
    )

    response = client.get('/')

    assert response.status_code == 200
    assert '<script>alert(1)</script>' not in response.text
    assert '&lt;script&gt;' in response.text


# 9. Missing route handling
def test_missing_route():
    response = client.get('/missing-demo')

    assert response.status_code == 404


# 10. Fixed monitoring targets protection
def test_fixed_monitoring_targets(monkeypatch):
    targets = []

    def fake_probe(name, url):
        targets.append((name, url))

        return {
            'service': name,
            'outcome': 'online'
        }

    monkeypatch.setattr(main, 'probe', fake_probe)

    response = client.get(
        '/api/checks?url=https://example.com'
    )

    assert response.status_code == 200
    assert targets == list(main.TARGETS.items())