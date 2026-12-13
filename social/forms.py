from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import Comment, Post, Profile


class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ["username", "email", "first_name", "last_name"]


class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ["content", "image_url"]
        widgets = {
            "content": forms.Textarea(attrs={"rows": 3, "placeholder": "Share something with your network..."}),
            "image_url": forms.URLInput(attrs={"placeholder": "Optional image URL (https://...)"}),
        }


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ["text"]
        widgets = {
            "text": forms.TextInput(attrs={"placeholder": "Write a comment..."}),
        }


class ProfileUpdateForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ["bio"]
        widgets = {
            "bio": forms.Textarea(attrs={"rows": 3, "placeholder": "Write a short bio..."}),
        }
