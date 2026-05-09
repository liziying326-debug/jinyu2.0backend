from django.db import models


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  FAQ（常见问题）
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

class FAQ(models.Model):
    TAB_CHOICES = [
        ('products', '产品'),
        ('ordering', '订购'),
        ('shipping', '运输'),
        ('quality', '质量'),
    ]
    tab = models.CharField(max_length=20, choices=TAB_CHOICES, verbose_name='分类')
    order = models.PositiveIntegerField(default=0, verbose_name='排序')

    class Meta:
        verbose_name = 'FAQ'
        verbose_name_plural = 'FAQ'
        ordering = ['tab', 'order', 'id']

    def __str__(self):
        t = self.translations.filter(lang='en').first()
        return f'[{self.tab}] {t.question[:30] if t else self.id}'


class FAQTranslation(models.Model):
    LANG_CHOICES = [
        ('en', 'English'),
        ('zh', '中文'),
        ('vi', 'Tiếng Việt'),
        ('tl', 'Tagalog'),
        ('fil', 'Filipino'),
    ]
    faq = models.ForeignKey(FAQ, on_delete=models.CASCADE, related_name='translations')
    lang = models.CharField(max_length=5, choices=LANG_CHOICES)
    question = models.TextField(verbose_name='问题')
    answer = models.TextField(verbose_name='回答')

    class Meta:
        verbose_name = 'FAQ翻译'
        verbose_name_plural = 'FAQ翻译'
        unique_together = ('faq', 'lang')

    def __str__(self):
        return f'{self.lang}: {self.question[:30]}'


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  UI 翻译键值对
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

class Translation(models.Model):
    LANG_CHOICES = [
        ('en', 'English'),
        ('zh', '中文'),
        ('vi', 'Tiếng Việt'),
        ('tl', 'Tagalog'),
        ('fil', 'Filipino'),
    ]
    lang = models.CharField(max_length=5, choices=LANG_CHOICES, verbose_name='语言')
    key = models.CharField(max_length=200, verbose_name='翻译键', help_text='如 nav.home')
    value = models.TextField(verbose_name='翻译值')

    class Meta:
        verbose_name = 'UI翻译'
        verbose_name_plural = 'UI翻译'
        unique_together = ('lang', 'key')
        indexes = [
            models.Index(fields=['lang', 'key']),
        ]

    def __str__(self):
        return f'{self.lang}.{self.key}'


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  社交链接
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

class SocialLink(models.Model):
    ICON_CHOICES = [
        ('facebook', 'Facebook'),
        ('twitter', 'Twitter/X'),
        ('linkedin', 'LinkedIn'),
        ('youtube', 'YouTube'),
        ('instagram', 'Instagram'),
        ('tiktok', 'TikTok'),
        ('whatsapp', 'WhatsApp'),
        ('pinterest', 'Pinterest'),
        ('weibo', '微博'),
        ('wechat', '微信'),
    ]
    name = models.CharField(max_length=100, verbose_name='名称')
    icon = models.CharField(max_length=50, choices=ICON_CHOICES, verbose_name='图标')
    url = models.URLField(verbose_name='链接')
    order = models.PositiveIntegerField(default=0, verbose_name='排序')
    is_active = models.BooleanField(default=True, verbose_name='启用')

    class Meta:
        verbose_name = '社交链接'
        verbose_name_plural = '社交链接'
        ordering = ['order', 'id']

    def __str__(self):
        return self.name


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  站点设置（SEO 等）
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

class SiteSettings(models.Model):
    key = models.CharField(max_length=100, unique=True, verbose_name='设置键',
                           help_text='如 meta_title, ga_code')
    value = models.TextField(blank=True, default='', verbose_name='设置值')

    class Meta:
        verbose_name = '站点设置'
        verbose_name_plural = '站点设置'

    def __str__(self):
        return self.key


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  About 页面配置
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

class AboutConfig(models.Model):
    SECTION_CHOICES = [
        ('hero', 'Hero区'),
        ('timeline', '发展历程'),
        ('stats', '数据统计'),
        ('certifications', '资质认证'),
        ('intro', '公司介绍-WHO WE ARE'),
        ('purpose', '公司介绍-PURPOSE'),
        ('journey', '公司介绍-JOURNEY'),
        ('capacity', '公司介绍-CAPACITY'),
        ('team', '公司介绍-TEAM'),
    ]
    section = models.CharField(max_length=50, choices=SECTION_CHOICES, verbose_name='区块')
    content = models.JSONField(default=dict, blank=True, verbose_name='内容')
    order = models.PositiveIntegerField(default=0)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'About配置'
        verbose_name_plural = 'About配置'
        ordering = ['order', 'id']

    def __str__(self):
        return f'About - {self.section}'


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  浏览量
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

class PageView(models.Model):
    path = models.CharField(max_length=500, unique=True, verbose_name='页面路径')
    count = models.PositiveIntegerField(default=0, verbose_name='浏览次数')

    class Meta:
        verbose_name = '浏览量'
        verbose_name_plural = '浏览量'

    def __str__(self):
        return f'{self.path}: {self.count}'

    @classmethod
    def increment(cls, path):
        """原子性 +1，不存在则创建"""
        obj, created = cls.objects.get_or_create(path=path, defaults={'count': 1})
        if not created:
            cls.objects.filter(pk=obj.pk).update(count=models.F('count') + 1)

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  访问日志（新）
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

class PageVisit(models.Model):
    """页面访问日志 - 用于统计"""
    path = models.CharField(max_length=500, verbose_name='页面路径')
    ip_address = models.GenericIPAddressField(null=True, blank=True, verbose_name='IP地址')
    user_agent = models.TextField(blank=True, verbose_name='User Agent')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='访问时间')

    class Meta:
        verbose_name = '访问日志'
        verbose_name_plural = '访问日志'
        indexes = [
            models.Index(fields=['created_at']),
            models.Index(fields=['path']),
        ]

    def __str__(self):
        return f'{self.path} @ {self.created_at.strftime("%Y-%m-%d %H:%M")}'


class DailyStats(models.Model):
    """每日统计摘要"""
    date = models.DateField(unique=True, verbose_name='日期')
    visits = models.PositiveIntegerField(default=0, verbose_name='访问次数')
    inquiries = models.PositiveIntegerField(default=0, verbose_name='询盘次数')

    class Meta:
        verbose_name = '每日统计'
        verbose_name_plural = '每日统计'
        ordering = ['-date']

    def __str__(self):
        return f'{self.date}: {self.visits} visits, {self.inquiries} inquiries'

    @classmethod
    def add_visit(cls, date=None):
        """增加指定日期的访问计数"""
        from django.utils import timezone
        if date is None:
            date = timezone.now().date()
        obj, created = cls.objects.get_or_create(date=date, defaults={'visits': 1})
        if not created:
            cls.objects.filter(id=obj.id).update(visits=models.F('visits') + 1)

    @classmethod
    def add_inquiry(cls, date=None):
        """增加指定日期的询盘计数"""
        from django.utils import timezone
        if date is None:
            date = timezone.now().date()
        obj, created = cls.objects.get_or_create(date=date, defaults={'inquiries': 1})
        if not created:
            cls.objects.filter(id=obj.id).update(inquiries=models.F('inquiries') + 1)
