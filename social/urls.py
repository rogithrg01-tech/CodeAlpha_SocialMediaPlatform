from django.urls import path

from . import views

urlpatterns = [
    path("", views.feed_view, name="feed"),
    path("register/", views.register_view, name="register"),
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("post/<int:post_id>/comment/", views.add_comment_view, name="add_comment"),
    path("post/<int:post_id>/like/", views.toggle_like_view, name="toggle_like"),
    path("u/<str:username>/", views.profile_view, name="profile"),
    path("u/<str:username>/follow/", views.toggle_follow_view, name="toggle_follow"),
]
