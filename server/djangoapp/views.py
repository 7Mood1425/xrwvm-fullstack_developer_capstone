import json
import requests
from django.http import JsonResponse
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.models import User
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST, require_GET
from django.db import IntegrityError
from .models import CarMake, CarModel
from .restapis import get_request, post_review, analyze_review_sentiments

def payload(request):
    return json.loads(request.body or b'{}')

def failure(message, code=400):
    return JsonResponse({'status': code, 'message': message}, status=code)

@csrf_exempt
@require_POST
def login_user(request):
    try:
        data = payload(request)
    except ValueError:
        return failure('Invalid JSON')
    username = data.get('userName', '')
    user = authenticate(
        request, username=username,
        password=data.get('password', '')
    )
    if user is None:
        return failure('Invalid credentials', 401)
    login(request, user)
    return JsonResponse({
        'userName': username,
        'status': 'Authenticated'
    })

def logout_request(request):
    username = request.user.username
    logout(request)
    return JsonResponse({
        'userName': username,
        'status': 'Logged out'
    })

@csrf_exempt
@require_POST
def registration(request):
    try:
        data = payload(request)
    except ValueError:
        return failure('Invalid JSON')
    username = data.get('userName', '').strip()
    password = data.get('password', '')
    if not username or len(password) < 8:
        return failure('Username and password of at least 8 characters required')
    try:
        user = User.objects.create_user(
            username=username,
            password=password,
            email=data.get('email', ''),
            first_name=data.get('firstName', ''),
            last_name=data.get('lastName', '')
        )
    except IntegrityError:
        return failure('Username already exists', 409)
    login(request, user)
    return JsonResponse({
        'userName': username,
        'status': 'Authenticated'
    })

@require_GET
def get_dealerships(request, state=None):
    try:
        endpoint = '/fetchDealers'
        if state and state.lower() != 'all':
            endpoint += '/' + state
        data = get_request(endpoint)
        dealers = data.get('dealers', data) if isinstance(data, dict) else data
        return JsonResponse({'status': 200, 'dealers': dealers})
    except requests.RequestException:
        return failure('Dealership service unavailable', 503)

@require_GET
def get_dealer_details(request, dealer_id):
    try:
        data = get_request(f'/fetchDealer/{dealer_id}')
        dealer = data.get('dealer', data) if isinstance(data, dict) else data
        return JsonResponse({'status': 200, 'dealer': dealer})
    except requests.RequestException:
        return failure('Dealership service unavailable', 503)

@require_GET
def get_dealer_reviews(request, dealer_id):
    try:
        data = get_request(f'/fetchReviews/dealer/{dealer_id}')
        reviews = data.get('reviews', data) if isinstance(data, dict) else data
        for review in reviews:
            if isinstance(review, dict):
                result = analyze_review_sentiments(review.get('review', ''))
                review['sentiment'] = result.get('sentiment', 'unavailable')
        return JsonResponse({'status': 200, 'reviews': reviews})
    except requests.RequestException:
        return failure('Review service unavailable', 503)

@csrf_exempt
@require_POST
def add_review(request):
    if not request.user.is_authenticated:
        return failure('Login required', 401)
    try:
        data = payload(request)
        if not data.get('review'):
            return failure('Review required')
        data['name'] = (
            request.user.get_full_name() or request.user.username
        )
        result = post_review(data)
        return JsonResponse({'status': 200, 'result': result})
    except ValueError:
        return failure('Invalid JSON')
    except requests.RequestException:
        return failure('Review service unavailable', 503)

@require_GET
def get_cars(request):
    cars = [
        {
            'id': car.id,
            'CarMake': car.car_make.name,
            'CarModel': car.name,
            'name': car.name,
            'model': car.name,
            'car_make': car.car_make.name,
            'make': car.car_make.name,
            'year': car.year,
            'type': car.type,
        }
        for car in CarModel.objects.select_related('car_make').all()
    ]
    return JsonResponse({
        'status': 200,
        'CarModels': cars,
        'cars': cars
    })

@require_GET
def analyze_review(request, text):
    result = analyze_review_sentiments(text)
    if result.get('sentiment') == 'unavailable':
        return failure('Sentiment service unavailable', 503)
    return JsonResponse(result)
