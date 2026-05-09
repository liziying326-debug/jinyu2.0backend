"""
JinYu 1.0 URL Configuration
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.http import HttpResponseRedirect

# 旧前台已废弃，重定向到 Vue 前端
def old_frontend_redirect(request):
    return HttpResponseRedirect('http://localhost:5176')

urlpatterns = [
    # Django Admin
    path('admin/', admin.site.urls),

    # API（兼容现有前端 /api/* 路径）
    path('api/', include('api.urls')),

    # 自定义管理后台
    path('manage/', include('dashboard.urls')),

    # 旧前台已废弃，重定向到 Vue 前端
    path('', old_frontend_redirect),
]

# 开发模式下处理媒体文件
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

# Admin 站点标题
admin.site.site_header = 'JinYu 管理后台'
admin.site.site_title = 'JinYu Admin'
admin.site.index_title = '欢迎使用 JinYu 管理系统'
