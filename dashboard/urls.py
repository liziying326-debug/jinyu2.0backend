"""
Dashboard URL Configuration
前缀: /manage/
"""
from django.urls import path
from . import views

app_name = 'dashboard'

urlpatterns = [
    # 认证
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    # 首页仪表盘
    path('', views.index, name='index'),

    # 分类
    path('categories/', views.categories_list, name='categories'),
    path('categories/new/', views.category_new, name='category_new'),
    path('categories/<int:pk>/edit/', views.category_edit, name='category_edit'),
    path('categories/<int:pk>/delete/', views.category_delete, name='category_delete'),

    # 产品
    path('products/', views.products_list, name='products'),
    path('products/new/', views.product_new, name='product_new'),
    path('products/<int:pk>/edit/', views.product_edit, name='product_edit'),
    path('products/<int:pk>/delete/', views.product_delete, name='product_delete'),
    path('products/<int:pk>/toggle-status/', views.product_toggle_status, name='product_toggle_status'),

    # 资讯
    path('news/', views.news_list, name='news'),
    path('news/new/', views.news_new, name='news_new'),
    path('news/<int:pk>/edit/', views.news_edit, name='news_edit'),
    path('news/<int:pk>/delete/', views.news_delete, name='news_delete'),

    # 案例
    path('cases/', views.cases_list, name='cases'),
    path('cases/new/', views.case_new, name='case_new'),
    path('cases/<int:pk>/edit/', views.case_edit, name='case_edit'),
    path('cases/<int:pk>/delete/', views.case_delete, name='case_delete'),

    # 应用场景
    path('scenarios/', views.scenarios_list, name='scenarios'),
    path('scenarios/new/', views.scenario_new, name='scenario_new'),
    path('scenarios/<int:pk>/edit/', views.scenario_edit, name='scenario_edit'),
    path('scenarios/<int:pk>/delete/', views.scenario_delete, name='scenario_delete'),

    # 留言
    path('contacts/', views.contacts_list, name='contacts'),
    path('contacts/<int:pk>/', views.contact_detail, name='contact_detail'),
    path('contacts/<int:pk>/read/', views.contact_mark_read, name='contact_mark_read'),
    path('contacts/<int:pk>/delete/', views.contact_delete, name='contact_delete'),

    # FAQ
    path('faq/', views.faq_list, name='faq'),
    path('faq/new/', views.faq_new, name='faq_new'),
    path('faq/<int:pk>/edit/', views.faq_edit, name='faq_edit'),
    path('faq/<int:pk>/delete/', views.faq_delete, name='faq_delete'),

    # 社交链接
    path('settings/social-links/', views.social_links_view, name='social_links'),
    path('settings/social-links/<int:pk>/edit/', views.social_link_edit, name='social_link_edit'),

    # 站点设置
    path('settings/site/', views.site_settings_view, name='site_settings'),

    # 账号管理
    path('accounts/', views.accounts_list, name='accounts'),
    path('accounts/new/', views.account_new, name='account_new'),
    path('accounts/<int:pk>/edit/', views.account_edit, name='account_edit'),
    path('accounts/<int:pk>/delete/', views.account_delete, name='account_delete'),

    # 图片上传
    path('upload/image/', views.upload_image, name='upload_image'),

    # 访问统计 API
    path('api/track-visit/', views.track_visit, name='track_visit'),
    path('api/stats/', views.stats_api, name='stats_api'),

    # 公司介绍
    path('company/', views.company_view, name='company'),

]
