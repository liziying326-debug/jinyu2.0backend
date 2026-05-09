#!/usr/bin/env python
"""
初始化翻译数据到数据库
将 locales/*.json 文件导入到 Django Translation 表
"""
import os
import sys
import json

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

import django
django.setup()

from settings_app.models import Translation

def load_translations():
    locales_dir = os.path.join(os.path.dirname(__file__), '..', 'frontend', 'src', 'locales')
    
    for lang in ['en', 'zh', 'vi', 'tl']:
        json_file = os.path.join(locales_dir, f'{lang}.json')
        if not os.path.exists(json_file):
            print(f'Skipping {json_file} (not found)')
            continue
        
        with open(json_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # 展平嵌套的 JSON
        def flatten(obj, prefix=''):
            items = {}
            if isinstance(obj, dict):
                for k, v in obj.items():
                    new_key = f'{prefix}.{k}' if prefix else k
                    if isinstance(v, (dict, list)):
                        items.update(flatten(v, new_key))
                    else:
                        items[new_key] = v
            return items
        
        flat_data = flatten(data)
        
        # 写入数据库
        for key, value in flat_data.items():
            if value and isinstance(value, str) and value.strip():
                Translation.objects.update_or_create(
                    lang=lang,
                    key=key,
                    defaults={'value': value.strip()}
                )
        
        print(f'Loaded {len(flat_data)} translations for {lang}')

if __name__ == '__main__':
    print('Loading translations to database...')
    load_translations()
    print('Done!')
