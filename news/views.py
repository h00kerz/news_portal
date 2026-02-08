from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from .models import News, Category, Comment
from .forms import NewsForm, CommentForm, CustomUserCreationForm
from django.contrib.auth import logout as auth_logout

def news_list(request):
    news_list = News.objects.filter(is_published=True).select_related('category', 'author')
    categories = Category.objects.all()

    category_slug = request.GET.get('category')
    if category_slug:
        category = get_object_or_404(Category, slug=category_slug)
        news_list = news_list.filter(category=category)

    query = request.GET.get('q')
    if query:
        news_list = news_list.filter(
            Q(title__icontains=query) | Q(content__icontains=query)
        )

    paginator = Paginator(news_list, 6)
    page_number = request.GET.get('page')
    news_paginated = paginator.get_page(page_number)

    context = {
        'news': news_paginated,
        'categories': categories,
        'selected_category': category_slug,
        'query': query,
    }
    return render(request, 'news/list.html', context)

def news_detail(request, pk):
    news = get_object_or_404(News, pk=pk, is_published=True)

    if request.method == 'POST':
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.news = news
            comment.author = request.user
            comment.save()
            return redirect('news:detail', pk=news.pk)
    else:
        form = CommentForm()

    return render(request, 'news/detail.html', {
        'news': news,
        'form': form
    })

@login_required
def news_create(request):
    if request.method == 'POST':
        form = NewsForm(request.POST, request.FILES)
        if form.is_valid():
            news = form.save(commit=False)
            news.author = request.user
            news.is_published = True
            news.save()
            messages.success(request, 'Новость создана!')
            return redirect('news:list')
    else:
        form = NewsForm()
    return render(request, 'news/form.html', {'form': form, 'title': 'Создать новость'})

@login_required
def news_update(request, pk):
    news = get_object_or_404(News, pk=pk, author=request.user)
    if request.method == 'POST':
        form = NewsForm(request.POST, request.FILES, instance=news)
        if form.is_valid():
            form.save()
            messages.success(request, 'Новость обновлена!')
            return redirect('news:list')
    else:
        form = NewsForm(instance=news)
    return render(request, 'news/form.html', {'form': form, 'title': 'Редактировать новость'})

@login_required
def news_delete(request, pk):
    news = get_object_or_404(News, pk=pk, author=request.user)
    if request.method == 'POST':
        news.delete()
        messages.success(request, 'Новость удалена!')
        return redirect('news:list')
    return render(request, 'news/confirm_delete.html', {'news': news})

def register(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            messages.success(request, f'Аккаунт {user.username} создан!')
            login(request, user)
            return redirect('news:list')
    else:
        form = CustomUserCreationForm()
    return render(request, 'accounts/register.html', {'form': form})


@login_required
def logout_view(request):
    auth_logout(request)
    messages.success(request, 'Вы вышли из аккаунта!')
    return redirect('news:list')
