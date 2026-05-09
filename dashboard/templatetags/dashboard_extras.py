from django import template

register = template.Library()


@register.filter
def get_item(dictionary, key):
    if hasattr(dictionary, 'get'):
        return dictionary.get(key)
    return None


@register.filter
def get_attr(obj, attr):
    if obj is None:
        return ''
    return getattr(obj, attr, '')
