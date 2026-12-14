import pytest
from fastapi.testclient import TestClient

from backend import main


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(main, 'DB', tmp_path / 'test.sqlite3')
    monkeypatch.setattr(main, 'API_TOKEN', '')
    main.init_db()

    async def no_model(*args, **kwargs):
        return '', False

    async def no_embeddings(texts):
        return None

    async def ollama_offline():
        return False, 'Ollama disabled for tests', []

    monkeypatch.setattr(main, 'ollama', no_model)
    monkeypatch.setattr(main, 'ollama_diagnostics', ollama_offline)
    monkeypatch.setattr(main, 'embed', no_embeddings)
    with TestClient(main.app) as test_client:
        yield test_client


def test_health_and_empty_live_dashboard(client):
    health = client.get('/api/health')
    dashboard = client.get('/api/dashboard')
    assert health.status_code == 200
    assert health.json()['status'] == 'ok'
    assert health.json()['llm_available'] is False
    assert dashboard.json()['metrics']['investigations'] == 0
    assert dashboard.json()['metrics']['has_data'] is False


def test_analysis_records_live_dashboard_entry(client):
    response = client.post('/api/analyze/threat', json={'text': 'An unusual executable arrived from an unknown source.'})
    assert response.status_code == 200
    assert response.json()['investigation_id']
    dashboard = client.get('/api/dashboard').json()
    assert dashboard['metrics']['investigations'] == 1
    assert dashboard['recent'][0]['kind'] == 'Threat'


def test_csv_log_correlates_repeated_source_and_user(client):
    body = 'timestamp,user,source_ip,event,result\n2025-01-01T00:00:00Z,admin,1.2.3.4,login,failed\n2025-01-01T00:00:01Z,admin,1.2.3.4,login,failed\n2025-01-01T00:00:02Z,admin,1.2.3.4,login,failed\n2025-01-01T00:00:03Z,admin,1.2.3.4,login,success'
    result = client.post('/api/analyze/logs', json={'text': body}).json()
    assert any('1.2.3.4' in e for e in result['events'])
    assert any('admin' in e for e in result['events'])


def test_url_check_never_fetches_url(client):
    result = client.post('/api/analyze/url', json={'url': 'http://paypal-login.invalid/verify'}).json()
    assert result['severity'] in {'Medium', 'High'}
    assert 'not visited' in result['summary']


def test_agent_routes_multiple_relevant_tools(client):
    result = client.post('/api/agent/run', json={'request': 'Investigate this phishing email and URL https://example.invalid/login'}).json()
    assert 'email_analysis' in result['tools_used']
    assert 'url_analysis' in result['tools_used']


def test_knowledge_upload_and_assistant_citation_fallback(client):
    uploaded = client.post('/api/knowledge/upload', files={'file': ('response.txt', b'Revoke active sessions after confirming a compromised account.', 'text/plain')})
    assert uploaded.status_code == 200
    assert uploaded.json()['chunks'] == 1
    answer = client.post('/api/assistant/chat', json={'message': 'How do I handle a compromised account?', 'history': []})
    assert answer.status_code == 200
    assert answer.json()['sources'][0]['source'] == 'response.txt'


def test_incident_lifecycle_and_audit(client):
    created = client.post('/api/incidents', json={'title': 'Test incident', 'severity': 'High'})
    assert created.status_code == 200
    ident = created.json()['id']
    updated = client.patch(f'/api/incidents/{ident}', json={'status': 'Resolved'})
    assert updated.status_code == 200
    assert client.get('/api/audit').json()['events']
    assert client.patch(f'/api/incidents/{ident}', json={'status': 'Bad'}).status_code == 400


def test_eval_reports_fallback_as_not_applicable_json(client):
    result = client.post('/api/evaluation/run', json={})
    assert result.status_code == 200
    body = result.json()
    assert body['case_count'] == 24
    assert body['metrics']['baseline']['execution_mode'] == 'deterministic fallback'
    assert body['metrics']['baseline']['json_validity'] is None
    assert client.get('/api/cases').json()['count'] == 24


def test_pdf_report_is_downloadable(client):
    response = client.post('/api/reports/pdf', json={'title': 'Test', 'summary': 'Investigation summary', 'severity': 'Medium'})
    assert response.status_code == 200
    assert response.headers['content-type'] == 'application/pdf'
    assert response.content.startswith(b'%PDF')


def test_api_token_is_enforced_for_data_routes(client, monkeypatch):
    monkeypatch.setattr(main, 'API_TOKEN', 'test-token')
    assert client.get('/api/dashboard').status_code == 401
    assert client.get('/api/dashboard', headers={'Authorization': 'Bearer test-token'}).status_code == 200
    assert client.get('/api/health').status_code == 200


def test_url_checks_catch_lookalikes_without_false_shortener_flags():
    flags, severity = main.url_checks('https://secure-paypaI.example-account.com/confirm')
    assert severity == 'High'
    assert any('lookalike' in f for f in flags)
    assert not any('shortener' in f for f in flags)
    assert main.url_checks('https://www.paypal.com/signin') == ([], 'Low')
    assert main.url_checks('https://pineapple.com')[1] == 'Low'
    assert any('non-ASCII' in f for f in main.url_checks('https://раураl.com/login')[0])
    assert any('shortener' in f for f in main.url_checks('https://bit.ly/abc')[0])


def test_unexpected_errors_return_json(client, monkeypatch):
    def boom(raw):
        raise RuntimeError('simulated failure')
    monkeypatch.setattr(main, 'url_checks', boom)
    with TestClient(main.app, raise_server_exceptions=False) as raw_client:
        response = raw_client.post('/api/analyze/url', json={'url': 'https://example.com'})
    assert response.status_code == 500
    assert 'Server error' in response.json()['detail']


def test_model_output_format_differences_are_normalized():
    result = main.validate_analysis({'severity': 'high', 'confidence': 85, 'summary': 'Phishing', 'indicators': 'Urgent language', 'steps': ['Report it']})
    assert result['severity'] == 'High'
    assert result['confidence'] == 0.85
    assert result['indicators'] == ['Urgent language']
    assert main.validate_analysis({'severity': 'extreme', 'confidence': 0.5, 'summary': 'x', 'indicators': [], 'steps': []}) is None
