import json

from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.models import User
from django.http import HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.template.loader import render_to_string
from django.utils.decorators import method_decorator
from django.views import View
from django.views.decorators.http import require_POST

from .models import AbusiveWord, Group, Message
from .templatetags.chat_filters import mask_abusive_content


class UserListView(LoginRequiredMixin, View):
    def get(self, request):
        users = User.objects.exclude(id=request.user.id)
        return render(request, "chat/user_list.html", {"users": users})


class CreateGroupView(LoginRequiredMixin, View):
    def post(self, request):
        data = json.loads(request.body)
        group_name = data.get("name")
        member_ids = data.get("members", [])

        if not group_name:
            return JsonResponse({"error": "Group name is required"}, status=400)

        # Create group
        group = Group.objects.create(name=group_name, created_by=request.user)

        # Add members
        group.members.add(request.user)  # Add the creator
        for member_id in member_ids:
            try:
                user = User.objects.get(id=member_id)
                group.members.add(user)
            except User.DoesNotExist:
                pass

        return JsonResponse(
            {"id": group.id, "name": group.name, "redirect": f"/chat/groups/{group.id}/"}
        )


class GroupListView(LoginRequiredMixin, View):
    def get(self, request):
        groups = request.user.chat_groups.all()
        return render(request, "chat/group_list.html", {"groups": groups})


class GroupDetailView(LoginRequiredMixin, View):
    def get(self, request, group_id):
        group = get_object_or_404(Group, id=group_id)

        # Check if user is a member of the group
        if request.user not in group.members.all():
            return redirect("group_list")

        messages = group.messages.all().order_by("created_at")
        return render(request, "chat/group_detail.html", {"group": group, "messages": messages})


class ReportAbusiveWordView(LoginRequiredMixin, View):
    def post(self, request):
        data = json.loads(request.body)
        word = data.get("word")
        message_id = data.get("message_id")

        if not word or not message_id:
            return JsonResponse({"error": "Word and message ID are required"}, status=400)

        try:
            message = Message.objects.get(id=message_id)

            # Check if user is tagged in the message
            if request.user not in message.tagged_users.all() and request.user != message.user:
                return JsonResponse(
                    {"error": "You are not authorized to report this word"}, status=403
                )

            # Create abusive word
            AbusiveWord.objects.create(word=word, created_by=request.user, message=message)

            # Mark message as abusive
            message.is_abusive = True
            message.save()

            return JsonResponse({"success": True})
        except Message.DoesNotExist:
            return JsonResponse({"error": "Message not found"}, status=404)


class GetUsersForTaggingView(LoginRequiredMixin, View):
    def get(self, request):
        query = request.GET.get("q", "")
        group_id = request.GET.get("group_id")

        if not group_id:
            return JsonResponse({"error": "Group ID is required"}, status=400)

        try:
            group = Group.objects.get(id=group_id)
            users = group.members.filter(username__icontains=query).exclude(id=request.user.id)

            user_list = [{"id": user.id, "username": user.username} for user in users]
            return JsonResponse({"users": user_list})
        except Group.DoesNotExist:
            return JsonResponse({"error": "Group not found"}, status=404)


class GroupMembersView(LoginRequiredMixin, View):
    def get(self, request, group_id):
        group = get_object_or_404(Group, id=group_id)

        # Check if user is a member of the group
        if request.user not in group.members.all():
            return HttpResponse("Unauthorized", status=403)

        members = group.members.all().order_by("username")

        html = render_to_string(
            "chat/partials/group_members.html",
            {
                "members": members,
                "group": group,
            },
        )

        return HttpResponse(html)


class GetFilteredMessageView(LoginRequiredMixin, View):
    def get(self, request, message_id):
        message = get_object_or_404(Message, id=message_id)
        filtered_content = mask_abusive_content(message, request.user)
        return JsonResponse({"success": True, "filtered_content": filtered_content})
