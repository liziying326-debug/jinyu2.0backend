"""
页面 URL 配置
"""

from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('products/', views.products_page, name='products'),
    path('products/<slug:slug>/', views.product_detail, name='product-detail'),
    path('about/', views.about, name='about'),
    path('news/', views.news_list, name='news'),
    path('news/<slug:slug>/', views.news_detail, name='news-detail'),
    path('case-studies/', views.case_studies, name='case-studies'),
    path('case-studies/<slug:slug>/', views.case_detail, name='case-detail'),
    path('applications/', views.applications, name='applications'),
    path('contact/', views.contact, name='contact'),
]
