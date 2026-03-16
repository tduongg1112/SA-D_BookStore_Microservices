from rest_framework.views import APIView
from rest_framework.response import Response
import random
import requests

BOOK_SERVICE_URL = "http://book-service:8000"

class RecommendBooks(APIView):
    def get(self, request, customer_id):
        # In a real AI service, we'd use Collaborative Filtering or Content-Based ML model
        # For assignment, we randomly pick 2 books to recommend
        try:
            r = requests.get(f"{BOOK_SERVICE_URL}/books/", timeout=5)
            if r.status_code == 200:
                all_books = r.json()
                if len(all_books) >= 2:
                    recommended = random.sample(all_books, 2)
                else:
                    recommended = all_books
                
                return Response({
                    "customer_id": customer_id,
                    "recommendation_engine": "RandomSampler_v1",
                    "books": recommended
                })
        except requests.exceptions.RequestException:
            pass
            
        return Response({"error": "Unable to generate recommendations"}, status=503)
