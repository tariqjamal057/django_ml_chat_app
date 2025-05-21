from django.contrib.auth.models import User
from django.db import models


class Group(models.Model):
    name = models.CharField(max_length=100, unique=True)
    members = models.ManyToManyField(User, related_name="chat_groups", blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name="created_groups")

    def __str__(self):
        return str(self.name)


class Message(models.Model):
    group = models.ForeignKey(Group, on_delete=models.CASCADE, related_name="messages")
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    content = models.TextField()
    tagged_users = models.ManyToManyField(User, related_name="tagged_messages", blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    is_abusive = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.user.username} - {self.group.name}"


class AbusiveWord(models.Model):
    word = models.CharField(max_length=100, unique=True)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    message = models.ForeignKey(
        Message, on_delete=models.CASCADE, null=True, blank=True, related_name="reported_words"
    )

    def __str__(self):
        return str(self.word)
