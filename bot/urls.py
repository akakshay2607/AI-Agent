from django.urls import path
from . import views

urlpatterns = [
    path("",views.chatbot_view,name='home'),
    path('api/chat/', views.chat_api, name='chat_api'),  # New API endpoint
]
