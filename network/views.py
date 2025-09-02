from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.http import HttpResponseRedirect, JsonResponse, HttpResponse
from django.urls import reverse
import json
from .models import Post, Follow, Like
from django.contrib.auth.models import User

def index(request):
    posts = Post.objects.order_by('-timestamp').all()
    paginator = Paginator(posts, 10)
    page_number = request.GET.get('page', 1)
    page_obj = paginator.get_page(page_number)

    if request.user.is_authenticated:
        for post in page_obj:
            post.liked_by_user = post.like_set.filter(user=request.user).exists()
    else:
        for post in page_obj:
            post.liked_by_user = False

    return render(request, 'network/index.html', {'page_obj': page_obj})

def login_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return HttpResponseRedirect(reverse('index'))
        return render(request, 'network/login.html', {'message': 'Invalid credentials.'})
    return render(request, 'network/login.html')

def logout_view(request):
    logout(request)
    return HttpResponseRedirect(reverse('index'))

def register(request):
    if request.method == 'POST':
        username = request.POST['username']
        email = request.POST['email']
        password = request.POST['password']
        confirmation = request.POST['confirmation']
        if password != confirmation:
            return render(request, 'network/register.html', {'message': 'Passwords must match.'})
        try:
            user = User.objects.create_user(username, email, password)
            user.save()
        except Exception:
            return render(request, 'network/register.html', {'message': 'Username already taken.'})
        login(request, user)
        return HttpResponseRedirect(reverse('index'))
    return render(request, 'network/register.html')

@login_required(login_url='/login/')
def create_post(request):
    if request.method == 'POST':
        content = request.POST.get('content','').strip()
        if content:
            Post.objects.create(author=request.user, content=content)
        return HttpResponseRedirect(reverse('index'))
    return HttpResponse(status=400)

def profile_view(request, username):
    profile_user = get_object_or_404(User, username=username)
    posts = profile_user.posts.order_by('-timestamp').all()
    paginator = Paginator(posts, 10)
    page_obj = paginator.get_page(request.GET.get('page', 1))

    is_following = False
    if request.user.is_authenticated:
        is_following = Follow.objects.filter(follower=request.user, following=profile_user).exists()

    followers = profile_user.followers_set.count()
    following = profile_user.following_set.count()

    return render(request, 'network/profile.html', {
        'profile_user': profile_user,
        'page_obj': page_obj,
        'is_following': is_following,
        'followers': followers,
        'following': following
    })

@login_required(login_url='/login/')
def following_view(request):
    follows = Follow.objects.filter(follower=request.user).values_list('following', flat=True)
    posts = Post.objects.filter(author__in=follows).order_by('-timestamp')
    paginator = Paginator(posts, 10)
    page_obj = paginator.get_page(request.GET.get('page',1))
    return render(request, 'network/following.html', {'page_obj': page_obj})

@login_required(login_url='/login/')
def edit_post(request, post_id):
    post = get_object_or_404(Post, pk=post_id)
    if request.user != post.author:
        return JsonResponse({'error': 'Unauthorized'}, status=403)
    if request.method == 'PUT' and request.content_type == 'application/json':
        data = json.loads(request.body)
        content = data.get('content','').strip()
        if not content:
            return JsonResponse({'error': 'Empty content'}, status=400)
        post.content = content
        post.save()
        return JsonResponse({'message': 'Saved', 'content': post.content})
    return JsonResponse({'error': 'Bad request'}, status=400)

@login_required(login_url='/login/')
def like_post(request, post_id):
    post = get_object_or_404(Post, pk=post_id)
    if request.method == 'PUT' and request.content_type == 'application/json':
        data = json.loads(request.body)
        action = data.get('action')
        if action == 'like':
            Like.objects.get_or_create(user=request.user, post=post)
        elif action == 'unlike':
            Like.objects.filter(user=request.user, post=post).delete()
        return JsonResponse({'likes': post.like_set.count()})
    return JsonResponse({'error': 'Bad request'}, status=400)

@login_required(login_url='/login/')
def toggle_follow(request, username):
    profile_user = get_object_or_404(User, username=username)
    if request.user == profile_user:
        return redirect('profile', username=username)

    if Follow.objects.filter(follower=request.user, following=profile_user).exists():
        Follow.objects.filter(follower=request.user, following=profile_user).delete()
    else:
        Follow.objects.create(follower=request.user, following=profile_user)

    return redirect('profile', username=username)
