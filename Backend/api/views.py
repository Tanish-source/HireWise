from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.exceptions import AuthenticationFailed
from rest_framework.permissions import IsAuthenticated
from rest_framework.authentication import BaseAuthentication
from django.conf import settings
from datetime import datetime, timedelta
import jwt
import openai

from .models import User, Resume, Chat
from .serializers import SignupSerializer, LoginSerializer, ResumeSerializer, ChatSerializer

# Set OpenAI API key from settings
openai.api_key = settings.OPENAI_API_KEY


# ------------------ User Auth Views ------------------

class SignupView(APIView):
    def post(self, request):
        serializer = SignupSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({"message": "User registered successfully"}, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class LoginView(APIView):
    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        if serializer.is_valid():
            username = serializer.validated_data['username']
            password = serializer.validated_data['password']

            user = User.objects(username=username).first() or User.objects(email=username).first()
            if not user or not user.check_password(password):
                raise AuthenticationFailed("Invalid credentials")

            payload = {
                "user_id": str(user.id),
                "username": user.username,
                "exp": datetime.utcnow() + timedelta(hours=1),
                "iat": datetime.utcnow()
            }
            token = jwt.encode(payload, settings.SECRET_KEY, algorithm="HS256")

            return Response({
                "token": token,
                "user_id": str(user.id),
                "username": user.username,
                "email": user.email
            }, status=status.HTTP_200_OK)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class JWTAuthentication(BaseAuthentication):
    def authenticate(self, request):
        auth_header = request.headers.get("Authorization")
        if not auth_header:
            return None
        try:
            token = auth_header.split(" ")[1]
            payload = jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])
            user = User.objects(id=payload["user_id"]).first()
            return (user, None)
        except:
            raise AuthenticationFailed("Invalid or expired token")


class DashboardView(APIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response({"message": f"Welcome {request.user.username}"})


# ------------------ Resume Views ------------------

class ResumeCreateView(APIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = ResumeSerializer(data=request.data)
        if serializer.is_valid():
            resume = serializer.save()
            return Response({
                "message": "Resume created successfully",
                "resumeId": resume.resumeId,
                "atsScore": resume.atsScore
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# ------------------ AI Career Assistant Views ------------------

class ChatView(APIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def post(self, request):
        user = request.user
        message = request.data.get("message")
        if not message:
            return Response({"error": "Message is required"}, status=status.HTTP_400_BAD_REQUEST)

        # Get or create chat
        chat = Chat.objects(user=user).first()
        if not chat:
            chat = Chat(user=user, messages=[])

        # Append user message
        chat.messages.append({"role": "user", "content": message})

        # Call OpenAI API
        try:
            response = openai.ChatCompletion.create(
                model="gpt-4",
                messages=[{"role": m["role"], "content": m["content"]} for m in chat.messages]
            )
            ai_message = response.choices[0].message.content
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        # Append AI response
        chat.messages.append({"role": "ai", "content": ai_message})
        chat.save()

        return Response({"ai_response": ai_message, "chat_id": str(chat.id)})


class ClearChatView(APIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def post(self, request):
        user = request.user
        Chat.objects(user=user).delete()
        return Response({"message": "Chat cleared successfully"})