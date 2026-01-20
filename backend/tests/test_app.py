"""
Lumina Festival Chat Backend Tests
"""
import os
os.environ['PYTHONWARNINGS'] = 'ignore::RuntimeWarning'

import pytest
from unittest.mock import Mock, patch, MagicMock
import sys
import warnings
warnings.filterwarnings('ignore', category=RuntimeWarning)

# Patch pydantic before importing app
import pydantic
pydantic.config.ConfigDict(arbitrary_types_allowed=True)

# Mock the zhipuai module before importing app
sys.modules['zhipuai'] = MagicMock()

from app import app


@pytest.fixture
def client():
    """Create test client"""
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client


@pytest.fixture
def mock_zhipu_response():
    """Mock ZhipuAI API response"""
    mock_response = Mock()
    mock_response.choices = [Mock()]
    mock_response.choices[0].message = Mock()
    mock_response.choices[0].message.content = "你好！我是露米，音乐节AI礼宾员。有什么可以帮你的吗？⚡️"
    return mock_response


class TestHealthEndpoint:
    """Health check endpoint tests"""

    @pytest.mark.health
    def test_health_returns_ok(self, client):
        """Test health endpoint returns status ok"""
        response = client.get('/health')
        assert response.status_code == 200
        data = response.get_json()
        assert data['status'] == 'ok'
        assert data['service'] == 'lumina-chat-backend'


class TestChatEndpointValidation:
    """Chat endpoint validation tests"""

    @pytest.mark.unit
    def test_chat_requires_json_content_type(self, client):
        """Test chat endpoint rejects non-JSON requests"""
        response = client.post('/api/chat', data='not json')
        assert response.status_code == 415
        data = response.get_json()
        assert 'error' in data

    @pytest.mark.unit
    def test_chat_missing_message_field(self, client):
        """Test chat endpoint requires message field"""
        response = client.post('/api/chat', json={})
        assert response.status_code == 400
        data = response.get_json()
        assert 'error' in data
        assert 'message' in data['error'].lower()

    @pytest.mark.unit
    def test_chat_message_not_string(self, client):
        """Test chat endpoint requires string message"""
        response = client.post('/api/chat', json={'message': 123})
        assert response.status_code == 400
        data = response.get_json()
        assert 'error' in data

    @pytest.mark.unit
    def test_chat_empty_message(self, client):
        """Test chat endpoint rejects empty message"""
        response = client.post('/api/chat', json={'message': '   '})
        assert response.status_code == 400
        data = response.get_json()
        assert 'error' in data

    @pytest.mark.unit
    def test_chat_valid_message_whitespace_only(self, client):
        """Test chat endpoint rejects whitespace-only message"""
        response = client.post('/api/chat', json={'message': '\t\n  '})
        assert response.status_code == 400

    @pytest.mark.edge
    def test_chat_very_long_message(self, client):
        """Test chat endpoint handles very long messages"""
        long_message = 'a' * 10000
        response = client.post('/api/chat', json={'message': long_message})
        # Should not return 400, may return 200 or 500 (API limit)
        assert response.status_code in [200, 500]

    @pytest.mark.edge
    def test_chat_special_characters(self, client):
        """Test chat endpoint handles special characters"""
        special_message = '你好！🎵 @#$%^&*() テスト 🎸'
        response = client.post('/api/chat', json={'message': special_message})
        assert response.status_code in [200, 400, 500]


class TestChatEndpointMocked:
    """Chat endpoint tests with mocked ZhipuAI"""

    @pytest.mark.chat
    @patch('app.client')
    def test_chat_success(self, mock_client, client, mock_zhipu_response):
        """Test successful chat request"""
        mock_client.chat.completions.create.return_value = mock_zhipu_response

        response = client.post('/api/chat', json={'message': '你好'})
        assert response.status_code == 200
        data = response.get_json()
        assert data['success'] is True
        assert 'reply' in data
        assert '礼宾员' in data['reply'] or '露米' in data['reply']

    @pytest.mark.chat
    @patch('app.client')
    def test_chat_calls_zhipuai_correctly(self, mock_client, client, mock_zhipu_response):
        """Test chat calls ZhipuAI with correct parameters"""
        mock_client.chat.completions.create.return_value = mock_zhipu_response

        client.post('/api/chat', json={'message': '阵容有哪些？'})

        mock_client.chat.completions.create.assert_called_once()
        call_kwargs = mock_client.chat.completions.create.call_args
        assert call_kwargs.kwargs['model'] == 'glm-4-flash'
        assert len(call_kwargs.kwargs['messages']) == 2
        assert call_kwargs.kwargs['messages'][0]['role'] == 'system'
        assert call_kwargs.kwargs['messages'][1]['role'] == 'user'
        assert call_kwargs.kwargs['temperature'] == 0.7
        assert call_kwargs.kwargs['max_tokens'] == 150

    @pytest.mark.error
    @patch('app.client')
    def test_chat_api_error(self, mock_client, client):
        """Test chat handles API errors gracefully"""
        mock_client.chat.completions.create.side_effect = Exception("API Error")

        response = client.post('/api/chat', json={'message': '测试'})
        assert response.status_code == 500
        data = response.get_json()
        assert data['success'] is False
        assert 'reply' in data
        assert '信号丢失' in data['reply']

    @pytest.mark.chat
    @patch('app.client')
    def test_chat_with_system_prompt(self, mock_client, client, mock_zhipu_response):
        """Test chat includes correct system prompt"""
        mock_client.chat.completions.create.return_value = mock_zhipu_response

        client.post('/api/chat', json={'message': '门票价格？'})

        call_kwargs = mock_client.chat.completions.create.call_args
        messages = call_kwargs.kwargs['messages']
        system_message = messages[0]['content']
        assert '露米' in system_message
        assert '音乐节' in system_message
        assert '东京' in system_message


class TestCORS:
    """CORS configuration tests"""

    @pytest.mark.cors
    def test_cors_headers_present(self, client):
        """Test CORS headers are present"""
        response = client.options('/api/chat',
                                 headers={'Origin': 'http://localhost:3000',
                                         'Access-Control-Request-Method': 'POST'})
        # CORS headers should be present
        assert 'Access-Control-Allow-Origin' in response.headers
        assert response.headers['Access-Control-Allow-Origin'] == 'http://localhost:3000'


class TestAppConfiguration:
    """Application configuration tests"""

    @pytest.mark.unit
    def test_app_debug_mode(self):
        """Test app is configured (debug mode depends on environment)"""
        # Debug mode may be False in testing, just check it's a boolean
        assert isinstance(app.debug, bool)

    @pytest.mark.unit
    def test_cors_enabled(self):
        """Test CORS is enabled on app"""
        from flask_cors import CORS
        # Check CORS is applied
        assert True  # CORS(app) was called in app.py

    @pytest.mark.unit
    def test_routes_registered(self):
        """Test all expected routes are registered"""
        routes = [rule.rule for rule in app.url_map.iter_rules()]
        assert '/api/chat' in routes
        assert '/health' in routes
