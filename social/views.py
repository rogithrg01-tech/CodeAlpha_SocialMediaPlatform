from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.models import User
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import CommentForm, PostForm, ProfileUpdateForm, RegisterForm
from .models import Like, Post, Profile


def register_view(request):
    if request.user.is_authenticated:
        return redirect("feed")
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Account created! Welcome to PulseSocial.")
            return redirect("feed")
    else:
        form = RegisterForm()
    return render(request, "social/register.html", {"form": form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect("feed")
    if request.method == "POST":
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect("feed")
    else:
        form = AuthenticationForm()
    return render(request, "social/login.html", {"form": form})


@require_POST
def logout_view(request):
    logout(request)
    return redirect("login")


@login_required
def feed_view(request):
    if request.method == "POST":
        post_form = PostForm(request.POST)
        if post_form.is_valid():
            post = post_form.save(commit=False)
            post.author = request.user
            post.save()
            messages.success(request, "Your post is live!")
            return redirect("feed")
    else:
        post_form = PostForm()

    posts = Post.objects.select_related("author", "author__profile").prefetch_related(
        "comments__author",
        "likes",
    )
    liked_post_ids = set(
        Like.objects.filter(user=request.user).values_list("post_id", flat=True)
    )
    following_user_ids = set(
        request.user.following_profiles.values_list("user_id", flat=True)
    )
    suggested_users = User.objects.exclude(id=request.user.id)[:6]

    context = {
        "post_form": post_form,
        "comment_form": CommentForm(),
        "posts": posts,
        "liked_post_ids": liked_post_ids,
        "following_user_ids": following_user_ids,
        "suggested_users": suggested_users,
    }
    return render(request, "social/feed.html", context)


@login_required
@require_POST
def add_comment_view(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    form = CommentForm(request.POST)
    if form.is_valid():
        comment = form.save(commit=False)
        comment.author = request.user
        comment.post = post
        comment.save()
    return redirect("feed")


@login_required
@require_POST
def toggle_like_view(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    existing_like = Like.objects.filter(user=request.user, post=post).first()
    if existing_like:
        existing_like.delete()
        liked = False
    else:
        Like.objects.create(user=request.user, post=post)
        liked = True
    return JsonResponse({"liked": liked, "like_count": post.like_count})


@login_required
@require_POST
def toggle_follow_view(request, username):
    target_user = get_object_or_404(User, username=username)
    if target_user == request.user:
        return JsonResponse({"error": "Cannot follow yourself"}, status=400)

    target_profile, _ = Profile.objects.get_or_create(user=target_user)
    if request.user in target_profile.followers.all():
        target_profile.followers.remove(request.user)
        following = False
    else:
        target_profile.followers.add(request.user)
        following = True

    return JsonResponse({
        "following": following,
        "follower_count": target_profile.follower_count,
    })


@login_required
def profile_view(request, username):
    profile_user = get_object_or_404(User, username=username)
    profile_obj, _ = Profile.objects.get_or_create(user=profile_user)

    if request.method == "POST" and profile_user == request.user:
        bio_form = ProfileUpdateForm(request.POST, instance=profile_obj)
        if bio_form.is_valid():
            bio_form.save()
            messages.success(request, "Bio updated.")
            return redirect("profile", username=username)
    else:
        bio_form = ProfileUpdateForm(instance=profile_obj)

    user_posts = Post.objects.filter(author=profile_user).prefetch_related(
        "comments__author",
        "likes",
    )
    is_following = request.user in profile_obj.followers.all()

    return render(
        request,
        "social/profile.html",
        {
            "profile_user": profile_user,
            "profile_obj": profile_obj,
            "user_posts": user_posts,
            "is_following": is_following,
            "bio_form": bio_form,
        },
    )
