from django.urls import path
from .views import (
    SignupView,
    LoginView,
    ResumeCreateView,
    ChatView,
    ClearChatView
)

urlpatterns = [
    # User auth
    path('users/signup/', SignupView.as_view(), name='signup'),
    path('users/login/', LoginView.as_view(), name='login'),

    # Resume creation
    path('resumes/create/', ResumeCreateView.as_view(), name='resume-create'),

    # AI Career Assistant chat endpoints
    path('ai/chat/', ChatView.as_view(), name='ai-chat'),
    path('ai/chat/clear/', ClearChatView.as_view(), name='clear-chat'),
]