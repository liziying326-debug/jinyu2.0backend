from django.contrib import admin
from .models import Scenario, ScenarioTranslation


class ScenarioTranslationInline(admin.TabularInline):
    model = ScenarioTranslation
    extra = 1
    max_num = 5
    fields = ('lang', 'title', 'description')


@admin.register(Scenario)
class ScenarioAdmin(admin.ModelAdmin):
    list_display = ('title_display', 'order', 'is_active')
    list_editable = ('order', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('translations__title',)
    inlines = [ScenarioTranslationInline]

    def title_display(self, obj):
        t = obj.translations.filter(lang='en').first()
        return t.title if t else '-'
    title_display.short_description = '标题(EN)'
