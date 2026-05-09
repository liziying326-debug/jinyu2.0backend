"""
API URL Configuration - 完整 CRUD + 认证 + 统计 + 上传
兼容 React 后台 /api/* 路径
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'categories', views.CategoryViewSet)
router.register(r'products', views.ProductViewSet)
router.register(r'news', views.NewsViewSet)
router.register(r'cases', views.CaseViewSet)
router.register(r'scenarios', views.ScenarioViewSet)
router.register(r'faqs', views.FAQViewSet)

urlpatterns = [
    # ViewSet 路由（CRUD）
    path('', include(router.urls)),

    # ── 社交链接 ──
    path('social-links/', views.social_links_list, name='api-social-links'),
    path('social-links/update/', views.social_links_bulk_update, name='api-social-links-update'),

    # ── 翻译 ──
    path('i18n/<str:lang>/', views.i18n_translations, name='api-i18n'),
    path('i18n/', views.i18n_save, name='api-i18n-save'),
    path('i18n/<str:lang>/update/', views.i18n_update, name='api-i18n-update'),
    path('translate/', views.translate_text, name='api-translate'),
    path('translate/batch/', views.translate_batch, name='api-translate-batch'),

    # ── 站点设置 ──
    path('settings/', views.site_settings, name='api-settings'),
    path('settings/save/', views.site_settings_save, name='api-settings-save'),

    # ── 联系表单 ──
    path('contact/', views.submit_contact, name='api-contact'),
    path('contacts/', views.contact_list, name='api-contacts'),
    path('contacts/<int:pk>/read/', views.contact_mark_read, name='api-contact-read'),

    # ── 浏览量 ──
    path('pageviews/', views.page_views, name='api-pageviews'),
    path('news-views/', views.news_views, name='api-news-views'),

    # ── 统计看板 ──
    path('stats/', views.dashboard_stats, name='api-stats'),

    # ── 认证 ──
    path('auth/login/', views.auth_login, name='api-auth-login'),
    path('auth/', views.auth_accounts, name='api-auth-accounts'),
    path('auth/register/', views.auth_register, name='api-auth-register'),
    path('auth/accounts/<int:pk>/', views.auth_update_account, name='api-auth-update'),
    path('auth/accounts/<int:pk>/delete/', views.auth_delete_account, name='api-auth-delete'),
    path('auth/accounts/<int:pk>/password/', views.auth_get_password, name='api-auth-password'),

    # ── 文件上传 ──
    path('upload/video/', views.upload_video, name='api-upload-video'),
    path('upload/image/', views.upload_image, name='api-upload-image'),

    # ── 公司介绍 ──
    path('company/', views.company_api, name='api-company'),

    # ── 访问统计 ──
    path('track-visit/', views.track_visit, name='api-track-visit'),
    path('stats/', views.stats_api, name='api-stats'),
]
