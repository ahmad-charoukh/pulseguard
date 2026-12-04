import httpx
from fastapi.testclient import TestClient
from app import main

client = TestClient(main.app)


def test_health():
    assert client.get('/health').json()['status'] == 'ok'


def test_page():
    assert 'PulseGuard' in client.get('/').text


def test_metrics():
    client.get('/health')
    assert 'pulseguard_http_requests_total' in client.get('/metrics').text


def test_probe_online(monkeypatch):
    monkeypatch.setattr(httpx.Client, 'get', lambda self, url: httpx.Response(200))
    assert main.probe('test', 'http://localhost')['outcome'] == 'online'


def test_probe_http_error(monkeypatch):
    monkeypatch.setattr(httpx.Client, 'get', lambda self, url: httpx.Response(404))
    assert main.probe('test', 'http://localhost')['outcome'] == 'http_error'


def test_probe_unreachable(monkeypatch):
    def fail(self, url):
        raise httpx.ConnectError('demo')
    monkeypatch.setattr(httpx.Client, 'get', fail)
    assert main.probe('test', 'http://localhost')['outcome'] == 'unreachable'


def test_checks_shape(monkeypatch):
    monkeypatch.setattr(main, 'probe', lambda name, url: {'service': name, 'outcome': 'online'})
    assert len(client.get('/api/checks').json()['checks']) == 3
