from django.contrib import admin
from .models import Translation, SocialLink, SiteSettings, AboutConfig, PageView


# ── UI 翻译 ──

@admin.register(Translation)
class TranslationAdmin(admin.ModelAdmin):
    list_display = ('key', 'lang', 'value_preview')
    list_editable = ('lang',)
    list_filter = ('lang',)
    search_fields = ('key', 'value')
    ordering = ('key', 'lang')

    def value_preview(self, obj):
        return obj.value[:60] + '...' if len(obj.value) > 60 else obj.value
    value_preview.short_description = '值'


# ── 社交链接 ──

@admin.register(SocialLink)
class SocialLinkAdmin(admin.ModelAdmin):
    list_display = ('name', 'icon', 'url', 'order', 'is_active')
    list_editable = ('order', 'is_active')
    list_filter = ('is_active', 'icon')


# ── 站点设置 ──

@admin.register(SiteSettings)
class SiteSettingsAdmin(admin.ModelAdmin):
    list_display = ('key', 'value_preview')
    search_fields = ('key',)
    ordering = ('key',)

    def value_preview(self, obj):
        return obj.value[:80] + '...' if len(obj.value) > 80 else obj.value
    value_preview.short_description = '值'


# ── About 配置 ──

@admin.register(AboutConfig)
class AboutConfigAdmin(admin.ModelAdmin):
    list_display = ('section', 'order', 'updated_at')
    list_editable = ('order',)
    list_filter = ('section',)


# ── 浏览量 ──

@admin.register(PageView)
class PageViewAdmin(admin.ModelAdmin):
    list_display = ('path', 'count')
    search_fields = ('path',)
    readonly_fields = ('path', 'count')
    ordering = ('-count',)

    def has_add_permission(self, request):
        return False
