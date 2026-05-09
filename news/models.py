from django.db import models


class News(models.Model):
    STATUS_CHOICES = [
        ('draft', '草稿'),
        ('published', '已发布'),
    ]
    image = models.ImageField(upload_to='news/%Y%m/', blank=True, null=True, verbose_name='封面图')
    images = models.JSONField(default=list, blank=True, help_text='封面图集（最多6张）')
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='draft')
    published_at = models.DateTimeField(blank=True, null=True, verbose_name='发布时间')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = '新闻'
        verbose_name_plural = '新闻'
        ordering = ['-published_at', '-created_at']

    def __str__(self):
        t = self.translations.filter(lang='en').first()
        return t.title if t else f'资讯 #{self.id}'


class NewsTranslation(models.Model):
    LANG_CHOICES = [
        ('en', 'English'),
        ('zh', '中文'),
        ('vi', 'Tiếng Việt'),
        ('tl', 'Tagalog'),
        ('fil', 'Filipino'),
    ]
    news = models.ForeignKey(News, on_delete=models.CASCADE, related_name='translations')
    lang = models.CharField(max_length=5, choices=LANG_CHOICES)
    title = models.CharField(max_length=300)
    seo_title = models.CharField(max_length=300, blank=True, default='')
    h1_title = models.CharField(max_length=300, blank=True, default='')
    summary = models.TextField(blank=True, default='')
    content = models.TextField(blank=True, default='', help_text='HTML富文本')

    class Meta:
        verbose_name = '新闻翻译'
        verbose_name_plural = '新闻翻译'
        unique_together = ('news', 'lang')

    def __str__(self):
        return f'{self.lang}: {self.title}'
