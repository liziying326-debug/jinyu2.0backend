"""
页面视图 - Django 模板渲染
"""

from django.shortcuts import render
from products.models import Category, Product
from news.models import News
from cases.models import Case
from scenarios.models import Scenario
from settings_app.models import AboutConfig


def home(request):
    """首页"""
    categories = Category.objects.filter(is_active=True).order_by('order')[:8]
    featured_products = Product.objects.filter(status='active').order_by('order')[:12]
    latest_news = News.objects.filter(status='published').order_by('-published_at')[:3]
    about_sections = {ac.section: ac.content for ac in AboutConfig.objects.all()}

    context = {
        'page_title': 'Home',
        'categories': categories,
        'featured_products': featured_products,
        'latest_news': latest_news,
        'about_sections': about_sections,
    }
    return render(request, 'home.html', context)


def products_page(request):
    """产品列表页"""
    categories = Category.objects.filter(is_active=True).order_by('order')
    products = Product.objects.filter(status='active').select_related('category').order_by('order')

    context = {
        'page_title': 'Products',
        'categories': categories,
        'products': products,
    }
    return render(request, 'products.html', context)


def product_detail(request, slug):
    """产品详情页"""
    product = Product.objects.get(slug=slug, status='active')
    related = Product.objects.filter(category=product.category, status='active').exclude(pk=product.pk)[:4]

    context = {
        'page_title': 'Product Detail',
        'product': product,
        'related_products': related,
    }
    return render(request, 'product_detail.html', context)


def about(request):
    """关于页"""
    about_sections = {ac.section: ac.content for ac in AboutConfig.objects.all()}

    context = {
        'page_title': 'About Us',
        'about_sections': about_sections,
    }
    return render(request, 'about.html', context)


def news_list(request):
    """新闻列表页"""
    news_list = News.objects.filter(status='published').order_by('-published_at')

    context = {
        'page_title': 'News',
        'news_list': news_list,
    }
    return render(request, 'news.html', context)


def news_detail(request, slug):
    """新闻详情页"""
    news = News.objects.get(slug=slug, status='published')
    related = News.objects.filter(status='published').exclude(pk=news.pk).order_by('-published_at')[:3]

    context = {
        'page_title': 'News Detail',
        'news': news,
        'related_news': related,
    }
    return render(request, 'news_detail.html', context)


def case_studies(request):
    """案例页"""
    cases = Case.objects.filter(status='published').order_by('-created_at')

    context = {
        'page_title': 'Case Studies',
        'cases': cases,
    }
    return render(request, 'case_studies.html', context)


def case_detail(request, slug):
    """案例详情页"""
    case = Case.objects.get(slug=slug, status='published')

    context = {
        'page_title': 'Case Detail',
        'case': case,
    }
    return render(request, 'case_detail.html', context)


def applications(request):
    """应用场景页"""
    scenarios = Scenario.objects.filter(is_active=True).order_by('order')

    context = {
        'page_title': 'Applications',
        'scenarios': scenarios,
    }
    return render(request, 'applications.html', context)


def contact(request):
    """联系页"""
    context = {
        'page_title': 'Contact Us',
    }
    return render(request, 'contact.html', context)
