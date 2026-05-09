from django.contrib import admin
from .models import Case, CaseTranslation


class CaseTranslationInline(admin.TabularInline):
    model = CaseTranslation
    extra = 1
    max_num = 5
    fields = ('lang', 'title', 'content')


@admin.register(Case)
class CaseAdmin(admin.ModelAdmin):
    list_display = ('slug', 'title_display', 'client', 'status', 'created_at')
    list_editable = ('status',)
    list_filter = ('status',)
    search_fields = ('slug', 'client', 'translations__title')
    inlines = [CaseTranslationInline]
    readonly_fields = ('created_at', 'updated_at')

    def title_display(self, obj):
        t = obj.translations.filter(lang='en').first()
        return t.title if t else '-'
    title_display.short_description = '标题(EN)'
