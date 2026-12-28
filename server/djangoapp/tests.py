import json
from django.test import TestCase
from unittest.mock import patch
from .models import CarMake, CarModel

class CapstoneTests(TestCase):

    def test_car_models(self):
        make = CarMake.objects.create(name="Toyota")
        CarModel.objects.create(
            car_make=make,
            name="Camry",
            year=2022,
            type="sedan"
        )
        response = self.client.get('/djangoapp/get_cars')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()['CarModels']), 1)

    def test_registration_login_logout(self):
        data = {
            'userName': 'testcapstone',
            'password': 'TestPassword123',
            'email': 'test@example.com'
        }
        response = self.client.post(
            '/djangoapp/register',
            json.dumps(data),
            content_type='application/json'
        )
        self.assertEqual(response.json()['status'], 'Authenticated')
        self.client.get('/djangoapp/logout')

        response = self.client.post(
            '/djangoapp/login',
            json.dumps(data),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)

    @patch('djangoapp.views.get_request')
    def test_dealer_api(self, mock_request):
        mock_request.return_value = [{'id': 1, 'full_name': 'Test Dealer'}]
        response = self.client.get('/djangoapp/get_dealers')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()['dealers']), 1)

    def test_review_requires_login(self):
        response = self.client.post(
            '/djangoapp/add_review',
            json.dumps({'review': 'Good service'}),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 401)
