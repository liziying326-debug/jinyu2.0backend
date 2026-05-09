from django.db import models
from django.utils.text import slugify


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  分类
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

class Category(models.Model):
    slug = models.SlugField(max_length=100, unique=True, help_text='URL标识，如 pvc-flex-banner')
    icon = models.CharField(max_length=100, blank=True, default='', help_text='SVG图标名')
    order = models.PositiveIntegerField(default=0, help_text='排序，越小越靠前')
    is_active = models.BooleanField(default=True, verbose_name='启用')

    class Meta:
        verbose_name = '产品分类'
        verbose_name_plural = '产品分类'
        ordering = ['order', 'id']

    def __str__(self):
        # 优先返回英文名
        t = self.translations.filter(lang='en').first()
        return t.name if t else self.slug


class CategoryTranslation(models.Model):
    LANG_CHOICES = [
        ('en', 'English'),
        ('zh', '中文'),
        ('vi', 'Tiếng Việt'),
        ('tl', 'Tagalog'),
        ('fil', 'Filipino'),
    ]
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='translations')
    lang = models.CharField(max_length=5, choices=LANG_CHOICES)
    name = models.CharField(max_length=200)

    class Meta:
        verbose_name = '分类翻译'
        verbose_name_plural = '分类翻译'
        unique_together = ('category', 'lang')

    def __str__(self):
        return f'{self.lang}: {self.name}'


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  产品
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

class Product(models.Model):
    STATUS_CHOICES = [
        ('active', '上架'),
        ('inactive', '下架'),
        ('draft', '草稿'),
    ]
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True,
                                 related_name='products', verbose_name='分类')
    slug = models.SlugField(max_length=150, unique=True, help_text='URL标识')
    model_number = models.CharField(max_length=100, blank=True, default='', help_text='型号')
    specs = models.JSONField(default=dict, blank=True, help_text='规格参数（非多语言）')
    images = models.JSONField(default=list, blank=True, help_text='图片URL列表')
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='active')
    order = models.PositiveIntegerField(default=0, help_text='排序')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = '产品'
        verbose_name_plural = '产品'
        ordering = ['order', '-created_at']

    def __str__(self):
        t = self.translations.filter(lang='en').first()
        return t.name if t else self.slug


class ProductTranslation(models.Model):
    LANG_CHOICES = [
        ('en', 'English'),
        ('zh', '中文'),
        ('vi', 'Tiếng Việt'),
        ('tl', 'Tagalog'),
        ('fil', 'Filipino'),
    ]
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='translations')
    lang = models.CharField(max_length=5, choices=LANG_CHOICES)
    name = models.CharField(max_length=300)
    description = models.TextField(blank=True, default='')
    features = models.TextField(blank=True, default='', help_text='产品特点')
    application = models.TextField(blank=True, default='', help_text='应用场景')

    class Meta:
        verbose_name = '产品翻译'
        verbose_name_plural = '产品翻译'
        unique_together = ('product', 'lang')

    def __str__(self):
        return f'{self.lang}: {self.name}'
