from django.db import models
import json


class Scenario(models.Model):
    """应用场景（前台 applications 页面）"""
    image = models.ImageField(upload_to='scenarios/%Y%m/', blank=True, null=True)
    products = models.ManyToManyField('products.Product', blank=True, related_name='scenarios', verbose_name='推荐产品')
    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    # 详情页字段
    long_desc = models.TextField(blank=True, default='', verbose_name='概览描述')
    detail = models.TextField(blank=True, default='', verbose_name='详细介绍')
    gallery = models.JSONField(default=list, blank=True, verbose_name='图册')

    class Meta:
        verbose_name = '应用场景'
        verbose_name_plural = '应用场景'
        ordering = ['order', 'id']

    def __str__(self):
        t = self.translations.filter(lang='en').first()
        return t.title if t else f'场景 #{self.id}'


class ScenarioTranslation(models.Model):
    LANG_CHOICES = [
        ('en', 'English'),
        ('zh', '中文'),
        ('vi', 'Tiếng Việt'),
        ('tl', 'Tagalog'),
        ('fil', 'Filipino'),
    ]
    scenario = models.ForeignKey(Scenario, on_delete=models.CASCADE, related_name='translations')
    lang = models.CharField(max_length=5, choices=LANG_CHOICES)
    title = models.CharField(max_length=300)
    description = models.TextField(blank=True, default='')

    class Meta:
        verbose_name = '场景翻译'
        verbose_name_plural = '场景翻译'
        unique_together = ('scenario', 'lang')

    def __str__(self):
        return f'{self.lang}: {self.title}'
