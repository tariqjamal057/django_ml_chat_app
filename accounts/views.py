import random
import string

from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.shortcuts import redirect, render
from django.views import View


class LoginView(View):
    template_name = "login.html"

    def get(self, request):
        if request.user.is_authenticated:
            return redirect("user_list")
        return render(request, self.template_name)

    def post(self, request):
        email = request.POST.get("email")
        password = request.POST.get("password")
        remember_me = request.POST.get("remember_me")

        try:
            user = User.objects.get(email=email)
            username = user.username
            user = authenticate(request, username=username, password=password)

            if user is not None:
                # Set session expiry based on remember_me
                if remember_me:
                    # 30 days in seconds
                    request.session.set_expiry(30 * 24 * 60 * 60)
                else:
                    # 1 day in seconds
                    request.session.set_expiry(24 * 60 * 60)

                login(request, user)
                # Redirect to user list page after login
                return redirect("user_list")
            else:
                messages.error(request, "Invalid email or password")
        except User.DoesNotExist:
            messages.error(request, "Invalid email or password")

        return render(request, self.template_name)


class RegisterView(View):
    template_name = "register.html"

    def get(self, request):
        # If user is already logged in, redirect to user list
        if request.user.is_authenticated:
            return redirect("user_list")
        return render(request, self.template_name)

    def post(self, request):
        name = request.POST.get("name")
        email = request.POST.get("email")
        password = request.POST.get("password")

        if User.objects.filter(email=email).exists():
            messages.error(request, "Email already exists")
            return render(request, self.template_name)

        username = self.generate_username(name, email)
        user = User.objects.create_user(username=username, email=email, password=password)
        name_parts = name.split(" ", 1)
        user.first_name = name_parts[0]
        if len(name_parts) > 1:
            user.last_name = name_parts[1]
        user.save()

        # Redirect to login page after registration instead of logging in automatically
        messages.success(request, "Registration successful! Please log in.")
        return redirect("login")

    def generate_username(self, name, email):
        """Generate a random username based on name and email"""
        prefix = name.lower().replace(" ", "")[:5]
        email_part = email.split("@")[0][:3]
        random_suffix = "".join(random.choices(string.digits, k=4))
        return f"{prefix}{email_part}{random_suffix}"


class LogoutView(View):
    def get(self, request):
        logout(request)
        return redirect("login")
