from django.db import models


class Case(models.Model):
    STATUS_CHOICES = [
        ('draft', '草稿'),
        ('published', '已发布'),
    ]
    slug = models.SlugField(max_length=200, unique=True)
    region = models.CharField(max_length=200, blank=True, default='', verbose_name='地区')
    category = models.CharField(max_length=200, blank=True, default='', verbose_name='分类')
    date = models.DateField(null=True, blank=True, verbose_name='日期')
    video = models.URLField(max_length=500, blank=True, default='', verbose_name='案例视频')
    images = models.JSONField(default=list, blank=True, help_text='多图URL列表')
    client = models.CharField(max_length=200, blank=True, default='', verbose_name='客户名')
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='draft')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = '案例'
        verbose_name_plural = '案例'
        ordering = ['-created_at']

    def __str__(self):
        t = self.translations.filter(lang='en').first()
        return t.title if t else self.slug


class CaseTranslation(models.Model):
    LANG_CHOICES = [
        ('en', 'English'),
        ('zh', '中文'),
        ('vi', 'Tiếng Việt'),
        ('tl', 'Tagalog'),
        ('fil', 'Filipino'),
    ]
    case = models.ForeignKey(Case, on_delete=models.CASCADE, related_name='translations')
    lang = models.CharField(max_length=5, choices=LANG_CHOICES)
    seo_title = models.CharField(max_length=300, blank=True, default='', verbose_name='SEO标题')
    h1_title = models.CharField(max_length=300, blank=True, default='', verbose_name='H1标题')
    title = models.CharField(max_length=300)
    content = models.TextField(blank=True, default='')

    class Meta:
        verbose_name = '案例翻译'
        verbose_name_plural = '案例翻译'
        unique_together = ('case', 'lang')

    def __str__(self):
        return f'{self.lang}: {self.title}'
