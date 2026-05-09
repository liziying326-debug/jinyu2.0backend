from django.contrib import admin
from .models import News, NewsTranslation


class NewsTranslationInline(admin.TabularInline):
    model = NewsTranslation
    extra = 1
    max_num = 5
    fields = ('lang', 'title', 'summary', 'content')


@admin.register(News)
class NewsAdmin(admin.ModelAdmin):
    list_display = ('id', 'title_display', 'status', 'published_at', 'created_at')
    list_editable = ('status',)
    list_filter = ('status',)
    search_fields = ('translations__title',)
    inlines = [NewsTranslationInline]
    readonly_fields = ('created_at', 'updated_at')
    date_hierarchy = 'published_at'

    def title_display(self, obj):
        t = obj.translations.filter(lang='en').first()
        return t.title if t else '-'
    title_display.short_description = '标题(EN)'
