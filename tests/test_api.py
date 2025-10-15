
import pytest
from fastapi.testclient import TestClient
import pandas as pd

from app.main import app
from app.core.predictor import GenderPredictor
from app.utils.preprocessing import load_dataset



client = TestClient(app)


@pytest.fixture
def setup_test_predictor():

    arabic_data = {
        'name': ['محمد', 'فاطمة', 'علي', 'مريم'],
        'gender': ['male', 'female', 'male', 'female'],
        'frequency': [1000, 900, 800, 700]
    }
    english_data = {
        'name': ['john', 'sarah', 'michael', 'jennifer'],
        'gender': ['male', 'female', 'male', 'female'],
        'frequency': [1000, 900, 800, 700]
    }
    
    arabic_df = pd.DataFrame(arabic_data)
    english_df = pd.DataFrame(english_data)
    

    from app.main import predictor
    global predictor
    predictor = GenderPredictor(arabic_df, english_df)
    
    yield predictor


class TestHealthEndpoint:
    
    def test_health_check(self):
        response = client.get('/health')
        assert response.status_code == 200
        data = response.json()
        assert 'status' in data
        assert 'version' in data


class TestRootEndpoint:
    
    def test_root(self):
        response = client.get('/')
        assert response.status_code == 200
        data = response.json()
        assert 'name' in data
        assert 'version' in data
        assert 'endpoints' in data


class TestPredictionEndpoint:
    
    def test_predict_single_valid_name(self, setup_test_predictor):
        response = client.get('/api/v1/predict-gender?name=محمد')
        assert response.status_code == 200
        data = response.json()
        assert 'gender' in data
        assert 'confidence' in data
        assert 'language' in data
    
    def test_predict_with_threshold(self, setup_test_predictor):
        response = client.get('/api/v1/predict-gender?name=محمد&threshold=80')
        assert response.status_code == 200
        data = response.json()
        assert data['confidence'] >= 0
    
    def test_predict_empty_name(self):
        response = client.get('/api/v1/predict-gender?name=')
        assert response.status_code == 422
    
    def test_predict_batch_valid(self, setup_test_predictor):
        payload = {
            'names': ['محمد', 'Sarah', 'علي'],
            'threshold': 70
        }
        response = client.post('/api/v1/predict-gender/batch', json=payload)
        assert response.status_code == 200
        data = response.json()
        assert 'results' in data
        assert len(data['results']) == 3
        assert 'total' in data
    
    def test_predict_batch_empty(self):
        payload = {'names': []}
        response = client.post('/api/v1/predict-gender/batch', json=payload)
        assert response.status_code == 422

