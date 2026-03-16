#!/bin/bash

# Danh sách 12 services
SERVICES=(
    "staff-service"
    "manager-service"
    "customer-service"
    "catalog-service"
    "book-service"
    "cart-service"
    "order-service"
    "ship-service"
    "pay-service"
    "comment-rate-service"
    "recommender-ai-service"
    "api-gateway"
)

echo "Bắt đầu khởi tạo cấu trúc Microservices cho Assignment 5..."

for SERVICE in "${SERVICES[@]}"
do
    echo "=========================================="
    echo "Khởi tạo service: $SERVICE"
    mkdir -p "$SERVICE"
    cd "$SERVICE" || exit
    
    echo "Tạo môi trường ảo cho $SERVICE..."
    python3 -m venv venv
    
    echo "Kích hoạt venv và cài đặt Django, DRF, Requests..."
    source venv/bin/activate
    pip install django djangorestframework requests --quiet
    
    echo "Tạo Django project: ${SERVICE//-/_}_project"
    django-admin startproject "${SERVICE//-/_}_project" .
    
    echo "Tạo Django app: app"
    python manage.py startapp app
    
    echo "Tạo Dockerfile cho $SERVICE"
    cat <<EOF > Dockerfile
FROM python:3.9-slim
ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1
WORKDIR /code
COPY requirements.txt /code/
RUN pip install -r requirements.txt
COPY . /code/
CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]
EOF

    echo "Tạo requirements.txt cho $SERVICE"
    pip freeze > requirements.txt
    
    echo "Cập nhật ALLOWED_HOSTS trong settings.py"
    # Dùng sed để cập nhật nhanh ALLOWED_HOSTS = ['*'] trong settings.py
    sed -i '' "s/ALLOWED_HOSTS = \[\]/ALLOWED_HOSTS = \['*'\]/g" "${SERVICE//-/_}_project/settings.py"
    
    # Cài app vào INSTALLED_APPS
    sed -i '' "/'django.contrib.staticfiles',/a\\
    'rest_framework',\\
    'app'," "${SERVICE//-/_}_project/settings.py"

    # Thoát khỏi venv
    deactivate
    cd ..
    
    echo "Hoàn thành khởi tạo: $SERVICE"
    echo "------------------------------------------"
done

echo "Đã tạo xong bộ khung 12 services! Vui lòng kiểm tra."
