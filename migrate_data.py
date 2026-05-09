#!/usr/bin/env python3
"""
数据迁移脚本：从 Express JSON 文件导入 Django 数据库
路径：jinyu1.0/backend/migrate_data.py
"""

import os
import sys
import json
import django

# Django 设置
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from products.models import Category, CategoryTranslation, Product, ProductTranslation
from news.models import News, NewsTranslation
from cases.models import Case, CaseTranslation
from scenarios.models import Scenario, ScenarioTranslation
from contact.models import ContactMessage
from settings_app.models import Translation, SocialLink, SiteSettings, AboutConfig, PageView, FAQ, FAQTranslation
from django.contrib.auth.models import User

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'admin', 'data')


def load_json(filename):
    filepath = os.path.join(DATA_DIR, filename)
    if not os.path.exists(filepath):
        print(f'  ⚠️  {filename} 不存在，跳过')
        return None
    with open(filepath, 'r', encoding='utf-8') as f:
        return json.load(f)


def migrate_categories():
    """迁移分类"""
    print('\n📁 迁移分类...')
    data = load_json('categories.json')
    if not data:
        return
    count = 0
    for item in data:
        cat_id = item.get('id', '')
        # 用 id 作为 slug
        slug = item.get('slug', cat_id).lower().replace(' ', '-')
        cat, created = Category.objects.get_or_create(
            slug=slug,
            defaults={
                'icon': item.get('icon', ''),
                'order': item.get('sort_order', item.get('order', 0)),
                'is_active': True,
            }
        )
        if not created:
            # 更新
            cat.icon = item.get('icon', cat.icon)
            cat.order = item.get('sort_order', item.get('order', cat.order))
            cat.save()

        # 翻译
        lang_map = {'en': 'name_en', 'zh': 'name_zh', 'vi': 'name_vi', 'tl': 'name_tl'}
        for lang, key in lang_map.items():
            name = item.get(key, '').strip()
            if name:
                CategoryTranslation.objects.update_or_create(
                    category=cat, lang=lang,
                    defaults={'name': name}
                )
        count += 1
        print(f'  ✅ {slug}: {item.get("name_en", "")}')
    print(f'  合计: {count} 个分类')


def migrate_products():
    """迁移产品"""
    print('\n📦 迁移产品...')
    data = load_json('products.json')
    if not data:
        return
    count = 0
    for item in data:
        product_id = item.get('id', '')
        slug = str(item.get('slug', product_id)).lower().replace(' ', '-')
        
        # 找分类
        category = None
        cat_id = str(item.get('category_id', item.get('category', '')))
        if cat_id:
            cat_slug = cat_id.lower().replace(' ', '-')
            try:
                category = Category.objects.get(slug=cat_slug)
            except Category.DoesNotExist:
                print(f'  ⚠️  产品 {slug} 的分类 {cat_slug} 不存在')

        product, created = Product.objects.get_or_create(
            slug=slug,
            defaults={
                'category': category,
                'specs': item.get('specs', {}),
                'images': item.get('images', []),
                'status': item.get('status', 'active'),
                'order': item.get('order', 0),
            }
        )
        if not created:
            product.category = category
            product.specs = item.get('specs', product.specs)
            product.images = item.get('images', product.images)
            product.status = item.get('status', product.status)
            product.order = item.get('order', product.order)
            product.save()

        # 翻译
        lang_fields = {
            'en': ('name_en', 'description_en', 'features_en', 'application_en'),
            'zh': ('name_zh', 'description_zh', 'features_zh', 'application_zh'),
            'vi': ('name_vi', 'description_vi', 'features_vi', 'application_vi'),
            'tl': ('name_tl', 'description_tl', 'features_tl', 'application_tl'),
        }
        for lang, (name_key, desc_key, feat_key, app_key) in lang_fields.items():
            name = item.get(name_key, '') or ''
            if not isinstance(name, str):
                name = str(name)
            name = name.strip()
            desc = item.get(desc_key, '') or ''
            if not isinstance(desc, str):
                desc = str(desc)
            desc = desc.strip()
            feat = item.get(feat_key, '') or ''
            if not isinstance(feat, str):
                feat = json.dumps(feat, ensure_ascii=False) if feat else ''
            feat = feat.strip()
            app = item.get(app_key, '') or ''
            if not isinstance(app, str):
                app = json.dumps(app, ensure_ascii=False) if app else ''
            app = app.strip()
            if name or desc:
                ProductTranslation.objects.update_or_create(
                    product=product, lang=lang,
                    defaults={'name': name, 'description': desc, 'features': feat, 'application': app}
                )
        count += 1
        if count <= 5 or count % 10 == 0:
            print(f'  ✅ {slug}: {item.get("name_en", "")[:40]}')
    print(f'  合计: {count} 个产品')


def migrate_news():
    """迁移新闻"""
    print('\n📰 迁移新闻...')
    data = load_json('news.json')
    if not data:
        return
    count = 0
    for item in data:
        slug = str(item.get('slug', item.get('id', ''))).lower().replace(' ', '-')
        if not slug:
            slug = f'news-{item.get("id", count)}'
        
        news, created = News.objects.get_or_create(
            slug=slug,
            defaults={
                'image': item.get('image', item.get('cover', '')),
                'status': 'published' if item.get('status') != 'draft' else 'draft',
                'published_at': item.get('date', item.get('published_at', None)),
            }
        )

        # 翻译
        lang_fields = {
            'en': ('title_en', 'summary_en', 'content_en'),
            'zh': ('title_zh', 'summary_zh', 'content_zh'),
            'vi': ('title_vi', 'summary_vi', 'content_vi'),
            'tl': ('title_tl', 'summary_tl', 'content_tl'),
        }
        for lang, (title_key, summary_key, content_key) in lang_fields.items():
            title = item.get(title_key, '').strip()
            summary = item.get(summary_key, '').strip()
            content = item.get(content_key, '').strip()
            if title:
                NewsTranslation.objects.update_or_create(
                    news=news, lang=lang,
                    defaults={'title': title, 'summary': summary, 'content': content}
                )
        count += 1
        print(f'  ✅ {slug}: {item.get("title_en", "")[:40]}')
    print(f'  合计: {count} 条新闻')


def migrate_cases():
    """迁移案例"""
    print('\n💼 迁移案例...')
    data = load_json('cases.json')
    if not data:
        return
    count = 0
    for item in data:
        slug = str(item.get('slug', item.get('id', ''))).lower().replace(' ', '-')
        if not slug:
            slug = f'case-{item.get("id", count)}'

        case, created = Case.objects.get_or_create(
            slug=slug,
            defaults={
                'images': item.get('images', []),
                'client': item.get('client', ''),
                'status': 'published' if item.get('status') != 'draft' else 'draft',
            }
        )

        # 翻译
        lang_fields = {
            'en': ('title_en', 'content_en'),
            'zh': ('title_zh', 'content_zh'),
            'vi': ('title_vi', 'content_vi'),
            'tl': ('title_tl', 'content_tl'),
        }
        for lang, (title_key, content_key) in lang_fields.items():
            title = item.get(title_key, '').strip()
            content = item.get(content_key, '').strip()
            if title:
                CaseTranslation.objects.update_or_create(
                    case=case, lang=lang,
                    defaults={'title': title, 'content': content}
                )
        count += 1
        print(f'  ✅ {slug}: {item.get("title_en", "")[:40]}')
    print(f'  合计: {count} 个案例')


def migrate_scenarios():
    """迁移场景"""
    print('\n🎬 迁移场景...')
    data = load_json('scenarios.json')
    if not data:
        return
    count = 0
    for item in data:
        slug = str(item.get('slug', item.get('id', ''))).lower().replace(' ', '-')
        if not slug:
            slug = f'scenario-{item.get("id", count)}'

        scenario, created = Scenario.objects.get_or_create(
            slug=slug,
            defaults={
                'image': item.get('image', ''),
                'order': item.get('order', 0),
                'is_active': True,
            }
        )

        # 翻译
        lang_fields = {
            'en': ('title_en', 'description_en'),
            'zh': ('title_zh', 'description_zh'),
            'vi': ('title_vi', 'description_vi'),
            'tl': ('title_tl', 'description_tl'),
        }
        for lang, (title_key, desc_key) in lang_fields.items():
            title = item.get(title_key, '').strip()
            desc = item.get(desc_key, '').strip()
            if title:
                ScenarioTranslation.objects.update_or_create(
                    scenario=scenario, lang=lang,
                    defaults={'title': title, 'description': desc}
                )
        count += 1
        print(f'  ✅ {slug}: {item.get("title_en", "")[:40]}')
    print(f'  合计: {count} 个场景')


def migrate_contacts():
    """迁移留言"""
    print('\n📨 迁移留言...')
    data = load_json('contacts.json')
    if not data:
        return
    count = 0
    for item in data:
        ContactMessage.objects.create(
            name=item.get('name', ''),
            email=item.get('email', ''),
            phone=item.get('phone', ''),
            company=item.get('company', ''),
            message=item.get('message', ''),
            is_read=item.get('is_read', item.get('read', False)),
        )
        count += 1
    print(f'  合计: {count} 条留言')


def migrate_social_links():
    """迁移社交链接"""
    print('\n🔗 迁移社交链接...')
    data = load_json('social-links.json')
    if not data:
        return
    count = 0
    for item in data:
        SocialLink.objects.create(
            name=item.get('name', item.get('platform', '')),
            icon=item.get('icon', item.get('platform', '')).lower(),
            url=item.get('url', ''),
            order=item.get('order', count),
            is_active=item.get('is_active', item.get('active', True)),
        )
        count += 1
    print(f'  合计: {count} 个社交链接')


def migrate_translations():
    """迁移 UI 翻译"""
    print('\n🌐 迁移 UI 翻译...')
    data = load_json('translations.json')
    if not data:
        return
    count = 0
    for lang, pairs in data.items():
        if not isinstance(pairs, dict):
            continue
        for key, value in pairs.items():
            if value and isinstance(value, str) and value.strip():
                Translation.objects.update_or_create(
                    lang=lang, key=key,
                    defaults={'value': value.strip()}
                )
                count += 1
    print(f'  合计: {count} 条翻译（{len(data)} 种语言）')


def migrate_about():
    """迁移 About 配置"""
    print('\n🏢 迁移 About 配置...')
    data = load_json('about.json')
    if not data:
        return
    count = 0
    for section, content in data.items():
        AboutConfig.objects.update_or_create(
            section=section,
            defaults={'content': content}
        )
        count += 1
    print(f'  合计: {count} 个区块')


def migrate_accounts():
    """迁移账号"""
    print('\n👤 迁移账号...')
    data = load_json('accounts.json')
    if not data:
        return
    count = 0
    for item in data:
        username = item.get('username', '')
        if not username:
            continue
        if User.objects.filter(username=username).exists():
            print(f'  ⏭️  {username} 已存在，跳过')
            continue
        user = User.objects.create_user(
            username=username,
            password=item.get('password', 'changeme123'),
        )
        role = item.get('role', 'editor')
        if role == 'admin':
            user.is_superuser = True
            user.is_staff = True
            user.save()
        count += 1
        print(f'  ✅ {username} ({role})')
    print(f'  合计: {count} 个账号')


def migrate_news_views():
    """迁移新闻浏览量"""
    print('\n👁️ 迁移浏览量...')
    data = load_json('news-views.json')
    if not data:
        return
    count = 0
    for slug, views in data.items():
        PageView.objects.update_or_create(
            path=f'news/{slug}',
            defaults={'count': views}
        )
        count += 1
    print(f'  合计: {count} 条浏览量')


def main():
    print('🚀 开始数据迁移...')
    print(f'数据目录: {DATA_DIR}')
    
    # 按依赖顺序迁移
    migrate_categories()
    migrate_products()
    migrate_news()
    migrate_cases()
    migrate_scenarios()
    migrate_contacts()
    migrate_social_links()
    migrate_translations()
    migrate_about()
    migrate_accounts()
    migrate_news_views()
    
    print('\n✅ 数据迁移完成！')
    
    # 统计
    print('\n📊 数据库统计:')
    print(f'  分类: {Category.objects.count()}')
    print(f'  产品: {Product.objects.count()}')
    print(f'  新闻: {News.objects.count()}')
    print(f'  案例: {Case.objects.count()}')
    print(f'  场景: {Scenario.objects.count()}')
    print(f'  留言: {ContactMessage.objects.count()}')
    print(f'  社交链接: {SocialLink.objects.count()}')
    print(f'  UI翻译: {Translation.objects.count()}')
    print(f'  About: {AboutConfig.objects.count()}')
    print(f'  用户: {User.objects.count()}')
    print(f'  浏览量: {PageView.objects.count()}')


if __name__ == '__main__':
    main()
