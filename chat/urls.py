from django.urls import path

from . import views

urlpatterns = [
    path("users/", views.UserListView.as_view(), name="user_list"),
    path("groups/", views.GroupListView.as_view(), name="group_list"),
    path("groups/<int:group_id>/", views.GroupDetailView.as_view(), name="group_detail"),
    path("groups/<int:group_id>/members/", views.GroupMembersView.as_view(), name="group_members"),
    path("api/create-group/", views.CreateGroupView.as_view(), name="create_group"),
    path(
        "api/report-abusive-word/",
        views.ReportAbusiveWordView.as_view(),
        name="report_abusive_word",
    ),
    path(
        "api/get-users-for-tagging/",
        views.GetUsersForTaggingView.as_view(),
        name="get_users_for_tagging",
    ),
    path(
        "api/get-filtered-message/<int:message_id>/",
        views.GetFilteredMessageView.as_view(),
        name="get_filtered_message",
    ),
]
