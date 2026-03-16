from django.shortcuts import render
from django.http import JsonResponse, HttpResponse
import requests
from django.views.decorators.csrf import csrf_exempt
import json
from .models import Account

SERVICES = {
    'books': 'http://book-service:8000',
    'customers': 'http://customer-service:8000',
    'carts': 'http://cart-service:8000',
    'cart-items': 'http://cart-service:8000',
    'orders': 'http://order-service:8000',
    'payments': 'http://pay-service:8000',
    'shipments': 'http://ship-service:8000',
    'ai': 'http://recommender-ai-service:8000',
}

def home_view(request):
    """Phục vụ Frontend UI cho bài Assignment 5"""
    return render(request, 'app/index.html')

@csrf_exempt
def profileEdit(request):
    account, created = Account.objects.get_or_create(id=1, defaults={
        'username': 'admin', 'email': 'admin@ptit.edu.vn', 'full_name': 'Nguyen Tung Duong'
    })
    
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            account.full_name = data.get('full_name', account.full_name)
            account.bio = data.get('bio', account.bio)
            account.phone = data.get('phone', account.phone)
            account.save()
            return JsonResponse({'message': 'Profile updated successfully!', 'account': {
                'username': account.username,
                'email': account.email,
                'full_name': account.full_name,
                'bio': account.bio,
                'phone': account.phone
            }})
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)
            
    # GET method -> Render HTML Template
    return render(request, 'app/profile.html', {'account': account})


def books_view(request):
    return render(request, 'app/books.html')

def customers_view(request):
    return render(request, 'app/customers.html')

def orders_view(request):
    return render(request, 'app/orders.html')

@csrf_exempt
def proxy_request(request, path):
    # Determine the target service based on the first part of the path
    parts = path.split('/')
    resource = parts[0]
    
    if resource not in SERVICES:
        return JsonResponse({'error': 'Service not found in Gateway Registry'}, status=404)
        
    target_url = f"{SERVICES[resource]}/{path}"
    if request.META['QUERY_STRING']:
        target_url += f"?{request.META['QUERY_STRING']}"

    try:
        if request.method == 'GET':
            resp = requests.get(target_url, timeout=10)
        elif request.method == 'POST':
            body = json.loads(request.body) if request.body else {}
            resp = requests.post(target_url, json=body, timeout=10)
        else:
            return JsonResponse({'error': 'Method not supported by Gateway yet'}, status=405)

        # Trả CORS headers về cho trình duyệt (Quan trọng để UI gọi đc API)
        response = HttpResponse(
            resp.content,
            status=resp.status_code,
            content_type=resp.headers.get('Content-Type', 'application/json')
        )
        response["Access-Control-Allow-Origin"] = "*"
        response["Access-Control-Allow-Methods"] = "GET, OPTIONS, POST"
        response["Access-Control-Allow-Headers"] = "Origin, Content-Type, Accept"
        return response

    except requests.exceptions.RequestException as e:
        return JsonResponse({'error': f'Gateway Error connecting to Downstream: {str(e)}'}, status=503)
