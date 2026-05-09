"""
全局模板上下文处理器：注入站点设置和社交链接到所有页面
"""

from settings_app.models import SocialLink, SiteSettings


def site_context(request):
    """向所有模板注入站点全局变量"""
    context = {}

    # 社交链接（缓存友好，后续可加 cache）
    try:
        social_links = SocialLink.objects.filter(is_active=True).order_by('order')
        context['social_links'] = social_links
    except Exception:
        context['social_links'] = []

    # 站点设置
    try:
        settings_qs = SiteSettings.objects.all()
        site_settings = {s.key: s.value for s in settings_qs}
        context['site_settings'] = site_settings
    except Exception:
        context['site_settings'] = {}

    # 当前语言
    context['current_lang'] = getattr(request, 'LANGUAGE_CODE', 'en')

    # 后台未读留言数（仅在管理后台路径下查询）
    if request.path.startswith('/manage/') and request.user.is_authenticated:
        try:
            from contact.models import ContactMessage
            context['unread_count'] = ContactMessage.objects.filter(is_read=False).count()
        except Exception:
            context['unread_count'] = 0

    return context
