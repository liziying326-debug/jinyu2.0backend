from django.contrib import admin
from .models import Category, CategoryTranslation, Product, ProductTranslation


# ── 内联翻译 ──

class CategoryTranslationInline(admin.TabularInline):
    model = CategoryTranslation
    extra = 1
    max_num = 5


class ProductTranslationInline(admin.TabularInline):
    model = ProductTranslation
    extra = 1
    max_num = 5
    fields = ('lang', 'name', 'description', 'features', 'application')


# ── 分类 Admin ──

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('slug', 'name_display', 'order', 'is_active', 'product_count')
    list_editable = ('order', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('slug', 'translations__name')
    prepopulated_fields = {'slug': ('slug',)}  # 手动填写 slug
    inlines = [CategoryTranslationInline]

    def name_display(self, obj):
        t = obj.translations.filter(lang='en').first()
        return t.name if t else '-'
    name_display.short_description = '名称(EN)'

    def product_count(self, obj):
        return obj.products.count()
    product_count.short_description = '产品数'


# ── 产品 Admin ──

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('slug', 'name_display', 'category', 'status', 'order', 'updated_at')
    list_editable = ('status', 'order')
    list_filter = ('status', 'category')
    search_fields = ('slug', 'translations__name')
    inlines = [ProductTranslationInline]
    readonly_fields = ('created_at', 'updated_at')
    fieldsets = (
        ('基本信息', {
            'fields': ('category', 'slug', 'status', 'order')
        }),
        ('产品数据', {
            'fields': ('specs', 'images'),
            'description': 'specs: JSON 格式规格参数; images: 图片URL列表'
        }),
        ('时间', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def name_display(self, obj):
        t = obj.translations.filter(lang='en').first()
        return t.name if t else '-'
    name_display.short_description = '名称(EN)'
