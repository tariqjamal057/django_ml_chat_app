from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib import messages
from django.views import View
import random
import string


class LoginView(View):
    template_name = "login.html"

    def get(self, request):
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
                return redirect("home")
            else:
                messages.error(request, "Invalid email or password")
        except User.DoesNotExist:
            messages.error(request, "Invalid email or password")

        return render(request, self.template_name)


class RegisterView(View):
    template_name = "register.html"

    def get(self, request):
        return render(request, self.template_name)

    def post(self, request):
        name = request.POST.get("name")
        email = request.POST.get("email")
        password = request.POST.get("password")

        if User.objects.filter(email=email).exists():
            messages.error(request, "Email already exists")
            return render(request, self.template_name)

        username = self.generate_username(name, email)
        user = User.objects.create_user(
            username=username, email=email, password=password
        )
        name_parts = name.split(" ", 1)
        user.first_name = name_parts[0]
        if len(name_parts) > 1:
            user.last_name = name_parts[1]
        user.save()

        # Log the user in
        login(request, user)
        return redirect("home")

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
