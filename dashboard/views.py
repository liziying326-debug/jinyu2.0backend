"""
Dashboard 视图 - 一体化后台管理
路由前缀: /manage/
"""
import json
import os
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods, require_POST
from django.utils import timezone
from django.core.paginator import Paginator
from django.db.models import Q
from django.conf import settings
from django.views.decorators.csrf import csrf_exempt

from .decorators import staff_required
from products.models import Category, Product, CategoryTranslation, ProductTranslation
from news.models import News, NewsTranslation
from cases.models import Case, CaseTranslation
from scenarios.models import Scenario, ScenarioTranslation
from contact.models import ContactMessage
from settings_app.models import FAQ, FAQTranslation, SocialLink, SiteSettings, DailyStats


LANGS = ['en', 'zh', 'vi', 'tl', 'fil']
LANG_NAMES = {'en': 'English', 'zh': '中文', 'vi': 'Tiếng Việt', 'tl': 'Tagalog', 'fil': 'Filipino'}


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  认证
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

def login_view(request):
    if request.user.is_authenticated and (request.user.is_staff or request.user.is_superuser):
        return redirect('dashboard:index')
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')
        user = authenticate(request, username=username, password=password)
        if user and (user.is_staff or user.is_superuser):
            login(request, user)
            return redirect(request.GET.get('next', 'dashboard:index'))
        messages.error(request, '用户名或密码错误，或无管理员权限')
    return render(request, 'dashboard/login.html')


def logout_view(request):
    logout(request)
    return redirect('dashboard:login')


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  仪表盘首页
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

@staff_required
def index(request):
    from datetime import datetime, timedelta
    
    # 获取今日访问数据
    today = timezone.now().date()
    today_stats = DailyStats.objects.filter(date=today).first()
    today_visits = today_stats.visits if today_stats else 0
    
    # 获取最近7天数据
    week_dates = [today - timedelta(days=i) for i in range(6, -1, -1)]
    week_stats = {s.date: s for s in DailyStats.objects.filter(date__gte=week_dates[-1])}
    week_labels = [d.strftime('%m/%d') for d in week_dates]
    week_visits = [week_stats.get(d, type('S', (), {'visits': 0})).visits for d in week_dates]
    
    # 获取最近6个月数据（按月汇总）
    from django.db.models import Sum
    from django.db.models.functions import TruncMonth
    
    month_data = (
        DailyStats.objects
        .annotate(month=TruncMonth('date'))
        .values('month')
        .annotate(total_visits=Sum('visits'), total_inquiries=Sum('inquiries'))
        .order_by('-month')[:6]
    )
    month_data = list(month_data)[::-1]  # 反转得到从旧到新的顺序
    month_labels = [d['month'].strftime('%m月') for d in month_data] or [(today - timedelta(days=30*i)).strftime('%m月') for i in range(5, -1, -1)]
    month_visits = [d['total_visits'] for d in month_data] or [0]*6
    month_inquiries = [d['total_inquiries'] for d in month_data] or [0]*6
    
    stats = {
        'products': Product.objects.count(),
        'products_active': Product.objects.filter(status='active').count(),
        'categories': Category.objects.count(),
        'news': News.objects.count(),
        'news_published': News.objects.filter(status='published').count(),
        'cases': Case.objects.count(),
        'cases_published': Case.objects.filter(status='published').count(),
        'scenarios': Scenario.objects.count(),
        'contacts': ContactMessage.objects.count(),
        'contacts_unread': ContactMessage.objects.filter(is_read=False).count(),
        'faqs': FAQ.objects.count(),
        # 真实访问统计
        'today_visits': today_visits,
        'month_labels': month_labels,
        'month_visits': month_visits,
        'month_inquiries': month_inquiries,
        'week_labels': week_labels,
        'week_visits': week_visits,
    }
    recent_contacts = ContactMessage.objects.order_by('-created_at')[:5]
    recent_products = Product.objects.order_by('-created_at')[:5]
    return render(request, 'dashboard/index.html', {
        'stats': stats,
        'recent_contacts': recent_contacts,
        'recent_products': recent_products,
    })


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  产品分类
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

@staff_required
def categories_list(request):
    qs = Category.objects.prefetch_related('translations').order_by('order', 'id')
    return render(request, 'dashboard/categories/list.html', {'categories': qs})


@staff_required
def category_new(request):
    if request.method == 'POST':
        slug = request.POST.get('slug', '').strip()
        if not slug:
            slug = request.POST.get('name_en', '').strip().lower().replace(' ', '-').replace('/', '-') or 'category'
        icon = request.POST.get('icon', '').strip()
        order = int(request.POST.get('order', 0) or 0)
        is_active = request.POST.get('is_active') == 'on'
        cat = Category.objects.create(slug=slug, icon=icon, order=order, is_active=is_active)
        for lang in LANGS:
            name = request.POST.get(f'name_{lang}', '').strip()
            if name:
                CategoryTranslation.objects.create(category=cat, lang=lang, name=name)
        messages.success(request, f'分类「{slug}」已创建')
        return redirect('dashboard:categories')
    return render(request, 'dashboard/categories/form.html', {
        'action': '新增分类', 'langs': LANGS, 'lang_names': LANG_NAMES
    })


@staff_required
def category_edit(request, pk):
    cat = get_object_or_404(Category, pk=pk)
    trans = {t.lang: t for t in cat.translations.all()}
    if request.method == 'POST':
        cat.slug = request.POST.get('slug', cat.slug).strip()
        cat.icon = request.POST.get('icon', '').strip()
        cat.order = int(request.POST.get('order', 0) or 0)
        cat.is_active = request.POST.get('is_active') == 'on'
        cat.save()
        for lang in LANGS:
            name = request.POST.get(f'name_{lang}', '').strip()
            if name:
                CategoryTranslation.objects.update_or_create(
                    category=cat, lang=lang, defaults={'name': name}
                )
        messages.success(request, '分类已更新')
        return redirect('dashboard:categories')
    return render(request, 'dashboard/categories/form.html', {
        'action': '编辑分类', 'obj': cat, 'trans': trans,
        'langs': LANGS, 'lang_names': LANG_NAMES
    })


@staff_required
@require_POST
def category_delete(request, pk):
    cat = get_object_or_404(Category, pk=pk)
    cat.delete()
    messages.success(request, '分类已删除')
    return redirect('dashboard:categories')


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  产品
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

@staff_required
def products_list(request):
    q = request.GET.get('q', '').strip()
    status_filter = request.GET.get('status', '')
    cat_filter = request.GET.get('category', '')
    qs = Product.objects.select_related('category').prefetch_related('translations').order_by('order', '-created_at')
    if q:
        qs = qs.filter(
            Q(slug__icontains=q) | Q(translations__name__icontains=q)
        ).distinct()
    if status_filter:
        qs = qs.filter(status=status_filter)
    if cat_filter:
        qs = qs.filter(category__slug=cat_filter)
    paginator = Paginator(qs, 20)
    page_obj = paginator.get_page(request.GET.get('page'))
    cats = Category.objects.prefetch_related('translations').order_by('order')
    return render(request, 'dashboard/products/list.html', {
        'page_obj': page_obj, 'q': q,
        'status_filter': status_filter, 'cat_filter': cat_filter,
        'categories': cats,
    })


@staff_required
def product_new(request):
    cats = Category.objects.prefetch_related('translations').order_by('order')
    if request.method == 'POST':
        # 自动生成 slug
        name_en = request.POST.get('name_en', '').strip()
        base_slug = name_en.lower().replace(' ', '-').replace('/', '-') or 'product'
        # 确保 slug 唯一
        slug = base_slug
        counter = 1
        while Product.objects.filter(slug=slug).exists():
            slug = f'{base_slug}-{counter}'
            counter += 1
        
        category_id = request.POST.get('category') or None
        status = request.POST.get('status', 'active')
        specs_raw = request.POST.get('specs', '{}').strip()
        images_raw = request.POST.get('images', '[]').strip()
        # 产品特点（多语言共用英文内容）
        features_text = request.POST.get('features', '').strip()
        try:
            specs = json.loads(specs_raw)
        except Exception:
            specs = {}
        try:
            images = json.loads(images_raw)
        except Exception:
            images = []
        product = Product.objects.create(
            slug=slug, category_id=category_id, status=status,
            specs=specs, images=images
        )
        for lang in LANGS:
            name = request.POST.get(f'name_{lang}', '').strip()
            desc = request.POST.get(f'description_{lang}', '').strip()
            # 多语言共用英文特点
            ft = features_text if lang == 'en' else ''
            if name or lang == 'en':
                ProductTranslation.objects.create(
                    product=product, lang=lang, name=name or slug,
                    description=desc, features=ft, application=''
                )
        messages.success(request, f'产品「{slug}」已创建')
        return redirect('dashboard:products')
    return render(request, 'dashboard/products/form.html', {
        'action': '新增产品', 'categories': cats,
        'langs': LANGS, 'lang_names': LANG_NAMES
    })


@staff_required
def product_edit(request, pk):
    product = get_object_or_404(Product, pk=pk)
    cats = Category.objects.prefetch_related('translations').order_by('order')
    trans = {t.lang: t for t in product.translations.all()}
    if request.method == 'POST':
        product.category_id = request.POST.get('category') or None
        product.status = request.POST.get('status', 'active')
        specs_raw = request.POST.get('specs', '{}').strip()
        images_raw = request.POST.get('images', '[]').strip()
        # 产品特点（多语言共用英文内容）
        features_text = request.POST.get('features', '').strip()
        try:
            product.specs = json.loads(specs_raw)
        except Exception:
            pass
        try:
            product.images = json.loads(images_raw)
        except Exception:
            pass
        product.save()
        for lang in LANGS:
            name = request.POST.get(f'name_{lang}', '').strip()
            desc = request.POST.get(f'description_{lang}', '').strip()
            # 多语言共用英文特点
            ft = features_text if lang == 'en' else (trans.get(lang).features if trans.get(lang) else '')
            ProductTranslation.objects.update_or_create(
                product=product, lang=lang,
                defaults={'name': name or product.slug, 'description': desc,
                          'features': ft, 'application': trans.get(lang).application if trans.get(lang) else ''}
            )
        messages.success(request, '产品已更新')
        return redirect('dashboard:products')
    return render(request, 'dashboard/products/form.html', {
        'action': '编辑产品', 'obj': product, 'trans': trans,
        'categories': cats, 'langs': LANGS, 'lang_names': LANG_NAMES
    })


@staff_required
@require_POST
def product_delete(request, pk):
    product = get_object_or_404(Product, pk=pk)
    product.delete()
    messages.success(request, '产品已删除')
    return redirect('dashboard:products')


@staff_required
@require_POST
def product_toggle_status(request, pk):
    product = get_object_or_404(Product, pk=pk)
    new_status = request.POST.get('status', 'active')
    product.status = new_status
    product.save(update_fields=['status'])
    return JsonResponse({'ok': True, 'status': product.status})


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  资讯/新闻
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

@staff_required
def news_list(request):
    q = request.GET.get('q', '').strip()
    status_filter = request.GET.get('status', '')
    qs = News.objects.prefetch_related('translations').order_by('-created_at')
    if q:
        qs = qs.filter(
            Q(slug__icontains=q) | Q(translations__title__icontains=q)
        ).distinct()
    if status_filter:
        qs = qs.filter(status=status_filter)
    paginator = Paginator(qs, 20)
    page_obj = paginator.get_page(request.GET.get('page'))
    return render(request, 'dashboard/news/list.html', {
        'page_obj': page_obj, 'q': q, 'status_filter': status_filter
    })


@staff_required
def news_new(request):
    if request.method == 'POST':
        status = request.POST.get('status', 'draft')
        published_at_raw = request.POST.get('published_at', '').strip()
        published_at = None
        if published_at_raw:
            from django.utils.dateparse import parse_datetime
            published_at = parse_datetime(published_at_raw)
        image = request.FILES.get('image')
        images_raw = request.POST.get('images', '[]')
        import json
        images = json.loads(images_raw) if images_raw else []
        news = News.objects.create(status=status, published_at=published_at, images=images)
        if image:
            news.image = image
            news.save()
        for lang in LANGS:
            title = request.POST.get(f'title_{lang}', '').strip()
            seo_title = request.POST.get(f'seo_title_{lang}', '').strip()
            h1_title = request.POST.get(f'h1_title_{lang}', '').strip()
            summary = request.POST.get(f'summary_{lang}', '').strip()
            content = request.POST.get(f'content_{lang}', '').strip()
            if title:
                NewsTranslation.objects.create(
                    news=news, lang=lang, title=title, seo_title=seo_title, h1_title=h1_title,
                    summary=summary, content=content
                )
        messages.success(request, '资讯已创建')
        return redirect('dashboard:news')
    return render(request, 'dashboard/news/form.html', {
        'action': '新增资讯', 'langs': LANGS, 'lang_names': LANG_NAMES
    })


@staff_required
def news_edit(request, pk):
    news = get_object_or_404(News, pk=pk)
    trans = {t.lang: t for t in news.translations.all()}
    if request.method == 'POST':
        news.status = request.POST.get('status', 'draft')
        published_at_raw = request.POST.get('published_at', '').strip()
        if published_at_raw:
            from django.utils.dateparse import parse_datetime
            news.published_at = parse_datetime(published_at_raw)
        image = request.FILES.get('image')
        if image:
            news.image = image
        images_raw = request.POST.get('images', '[]')
        import json
        news.images = json.loads(images_raw) if images_raw else []
        news.save()
        for lang in LANGS:
            title = request.POST.get(f'title_{lang}', '').strip()
            seo_title = request.POST.get(f'seo_title_{lang}', '').strip()
            h1_title = request.POST.get(f'h1_title_{lang}', '').strip()
            summary = request.POST.get(f'summary_{lang}', '').strip()
            content = request.POST.get(f'content_{lang}', '').strip()
            if title:
                NewsTranslation.objects.update_or_create(
                    news=news, lang=lang,
                    defaults={'title': title, 'seo_title': seo_title, 'h1_title': h1_title,
                              'summary': summary, 'content': content}
                )
        messages.success(request, '资讯已更新')
        return redirect('dashboard:news')
    return render(request, 'dashboard/news/form.html', {
        'action': '编辑资讯', 'obj': news, 'trans': trans,
        'langs': LANGS, 'lang_names': LANG_NAMES
    })


@staff_required
@require_POST
def news_delete(request, pk):
    news = get_object_or_404(News, pk=pk)
    news.delete()
    messages.success(request, '资讯已删除')
    return redirect('dashboard:news')


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  案例
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

@staff_required
@staff_required
def cases_list(request):
    q = request.GET.get('q', '').strip()
    status_filter = request.GET.get('status', '')
    qs = Case.objects.prefetch_related('translations').order_by('-created_at')
    if q:
        qs = qs.filter(
            Q(slug__icontains=q) | Q(translations__title__icontains=q) | Q(client__icontains=q)
        ).distinct()
    if status_filter:
        qs = qs.filter(status=status_filter)
    paginator = Paginator(qs, 20)
    page_obj = paginator.get_page(request.GET.get('page'))
    
    # 为每个案例构建完整的图片 URL
    cases_with_images = []
    for case in page_obj.object_list:
        item = {
            'obj': case,
            'image_url': ''
        }
        # 获取第一张图片的完整 URL
        if case.images and len(case.images) > 0:
            img_url = case.images[0]
            if not img_url.startswith(('http://', 'https://')):
                item['image_url'] = request.build_absolute_uri(img_url)
            else:
                item['image_url'] = img_url
        cases_with_images.append(item)
    
    return render(request, 'dashboard/cases/list.html', {
        'page_obj': page_obj, 
        'q': q, 
        'status_filter': status_filter,
        'cases_with_images': cases_with_images
    })


@staff_required
def case_new(request):
    if request.method == 'POST':
        slug = request.POST.get('slug', '').strip()
        if not slug:
            slug = request.POST.get('title_en', '').strip().lower().replace(' ', '-').replace('/', '-') or 'case'
        region = request.POST.get('region', '').strip()
        category = request.POST.get('category', '').strip()
        date_raw = request.POST.get('date', '').strip()
        date_val = date_raw if date_raw else None
        video = request.POST.get('video', '').strip()
        client = request.POST.get('client', '').strip()
        status = request.POST.get('status', 'draft')
        images_raw = request.POST.get('images', '[]').strip()
        try:
            images = json.loads(images_raw)
        except Exception:
            images = []
        case = Case.objects.create(
            slug=slug, region=region, category=category,
            date=date_val, video=video,
            client=client, status=status, images=images
        )
        for lang in LANGS:
            seo_title = request.POST.get(f'seo_title_{lang}', '').strip()
            h1_title = request.POST.get(f'h1_title_{lang}', '').strip()
            title = request.POST.get(f'title_{lang}', '').strip()
            content = request.POST.get(f'content_{lang}', '').strip()
            if title:
                CaseTranslation.objects.create(
                    case=case, lang=lang,
                    seo_title=seo_title, h1_title=h1_title,
                    title=title, content=content
                )
        messages.success(request, f'案例「{slug}」已创建')
        return redirect('dashboard:cases')
    return render(request, 'dashboard/cases/form.html', {
        'action': '新增案例', 'langs': LANGS, 'lang_names': LANG_NAMES
    })


@staff_required
def case_edit(request, pk):
    case = get_object_or_404(Case, pk=pk)
    trans = {t.lang: t for t in case.translations.all()}
    if request.method == 'POST':
        new_slug = request.POST.get('slug', '').strip()
        if new_slug:
            case.slug = new_slug
        case.region = request.POST.get('region', '').strip()
        case.category = request.POST.get('category', '').strip()
        date_raw = request.POST.get('date', '').strip()
        case.date = date_raw if date_raw else None
        case.video = request.POST.get('video', '').strip()
        case.client = request.POST.get('client', '').strip()
        case.status = request.POST.get('status', 'draft')
        images_raw = request.POST.get('images', '[]').strip()
        try:
            case.images = json.loads(images_raw)
        except Exception:
            pass
        case.save()
        for lang in LANGS:
            seo_title = request.POST.get(f'seo_title_{lang}', '').strip()
            h1_title = request.POST.get(f'h1_title_{lang}', '').strip()
            title = request.POST.get(f'title_{lang}', '').strip()
            content = request.POST.get(f'content_{lang}', '').strip()
            if title:
                CaseTranslation.objects.update_or_create(
                    case=case, lang=lang,
        defaults={'seo_title': seo_title, 'h1_title': h1_title, 'title': title, 'content': content}
                )
        messages.success(request, '案例已更新')
        return redirect('dashboard:cases')
    
    # 为图片构建完整的 URL
    images_full = []
    if case.images:
        for img_url in case.images:
            if not img_url.startswith(('http://', 'https://')):
                images_full.append(request.build_absolute_uri(img_url))
            else:
                images_full.append(img_url)
    
    return render(request, 'dashboard/cases/form.html', {
        'action': '编辑案例', 'obj': case, 'trans': trans,
        'langs': LANGS, 'lang_names': LANG_NAMES,
        'images_full': images_full
    })


@staff_required
@require_POST
def case_delete(request, pk):
    case = get_object_or_404(Case, pk=pk)
    case.delete()
    messages.success(request, '案例已删除')
    return redirect('dashboard:cases')


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  应用场景
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

@staff_required
def scenarios_list(request):
    qs = Scenario.objects.prefetch_related('translations').order_by('order', 'id')
    # 为每个场景构建图片 URL（处理可能的完整URL）
    scenarios_with_images = []
    for scenario in qs:
        image_url = ''
        if scenario.image:
            # 获取图片URL，处理可能存储的完整URL
            img_name = scenario.image.name
            if 'http' in img_name:
                # 提取相对路径
                import re
                match = re.search(r'/media/(.+)', img_name)
                if match:
                    image_url = '/media/' + match.group(1)
                else:
                    image_url = ''  # 无法解析，返回空
            else:
                image_url = scenario.image.url
        item = {
            'obj': scenario,
            'image_url': image_url
        }
        scenarios_with_images.append(item)
    return render(request, 'dashboard/scenarios/list.html', {'scenarios_with_images': scenarios_with_images})


@staff_required
def scenario_new(request):
    if request.method == 'POST':
        import re, json
        order = int(request.POST.get('order', 0) or 0)
        is_active = request.POST.get('is_active') == 'on'
        image_file = request.FILES.get('image')
        image_url = request.POST.get('image', '').strip()
        long_desc = request.POST.get('long_desc', '').strip()
        detail = request.POST.get('detail', '').strip()
        gallery_raw = request.POST.get('gallery', '[]').strip()

        try:
            gallery = json.loads(gallery_raw)
        except:
            gallery = []

        scenario = Scenario.objects.create(
            order=order, is_active=is_active,
            long_desc=long_desc, detail=detail,
            gallery=gallery
        )
        if image_file:
            scenario.image = image_file
            scenario.save()
        elif image_url:
            path = re.sub(r'^/media/', '', image_url)
            scenario.image = path
            scenario.save()
        # 调试：打印接收到的products数据
        product_ids = request.POST.getlist('products')
        print(f"DEBUG NEW: Received product_ids: {product_ids}")
        if product_ids:
            scenario.products.set(product_ids)
        for lang in LANGS:
            title = request.POST.get(f'title_{lang}', '').strip()
            desc = request.POST.get(f'description_{lang}', '').strip()
            if title:
                ScenarioTranslation.objects.create(
                    scenario=scenario, lang=lang, title=title, description=desc
                )
        messages.success(request, '场景已创建')
        return redirect('dashboard:scenarios')
    all_products = list(Product.objects.filter(status='active').order_by('order'))
    def get_product_name(p):
        t = p.translations.filter(lang='en').first()
        return t.name if t else p.slug
    return render(request, 'dashboard/scenarios/form.html', {
        'action': '新增场景', 'langs': LANGS, 'lang_names': LANG_NAMES,
        'trans': {}, 'image_url': '', 'selected_products': [],
        'all_products': [(p, p.images[0] if p.images else '', get_product_name(p)) for p in all_products],
    })


@staff_required
def scenario_edit(request, pk):
    scenario = get_object_or_404(Scenario, pk=pk)
    trans = {t.lang: t for t in scenario.translations.all()}
    if request.method == 'POST':
        import re
        scenario.order = int(request.POST.get('order', 0) or 0)
        scenario.is_active = request.POST.get('is_active') == 'on'
        image_file = request.FILES.get('image')
        image_url = request.POST.get('image', '').strip()
        if image_file:
            scenario.image = image_file
        elif image_url:
            path = re.sub(r'^/media/', '', image_url)
            if path != str(scenario.image):
                scenario.image = path
        else:
            # image_url 为空，用户删除了图片
            if scenario.image:
                scenario.image = None
        
        scenario.long_desc = request.POST.get('long_desc', '').strip()
        scenario.detail = request.POST.get('detail', '').strip()
        
        gallery_raw = request.POST.get('gallery', '[]').strip()
        
        import json
        try:
            scenario.gallery = json.loads(gallery_raw)
        except:
            scenario.gallery = []
        
        scenario.save()
        # 调试：打印接收到的products数据
        product_ids = request.POST.getlist('products')
        print(f"DEBUG: Received product_ids: {product_ids}")
        scenario.products.set(product_ids)
        for lang in LANGS:
            title = request.POST.get(f'title_{lang}', '').strip()
            desc = request.POST.get(f'description_{lang}', '').strip()
            if title:
                ScenarioTranslation.objects.update_or_create(
                    scenario=scenario, lang=lang,
                    defaults={'title': title, 'description': desc}
                )
        messages.success(request, '场景已更新')
        return redirect('dashboard:scenarios')
    all_products = list(Product.objects.filter(status='active').order_by('order'))
    selected_ids = list(scenario.products.values_list('id', flat=True))
    def get_product_name(p):
        t = p.translations.filter(lang='en').first()
        return t.name if t else p.slug
    # 确保图片 URL 是完整的
    if scenario.image:
        # 使用 request.build_absolute_uri() 构建完整 URL
        image_url = request.build_absolute_uri(scenario.image.url)
    else:
        image_url = ''
    
    # 确保 gallery 中的 URL 格式正确
    gallery = scenario.gallery or []
    # 将相对路径转换为完整 URL
    full_gallery = []
    for url in gallery:
        if not url.startswith(('http://', 'https://')):
            full_gallery.append(request.build_absolute_uri(url))
        else:
            full_gallery.append(url)
    
    return render(request, 'dashboard/scenarios/form.html', {
        'action': '编辑场景', 'obj': scenario, 'trans': trans,
        'langs': LANGS, 'lang_names': LANG_NAMES,
        'image_url': image_url,
        'gallery_full': full_gallery,
        'selected_products': selected_ids,
        'all_products': [(p, p.images[0] if p.images else '', get_product_name(p)) for p in all_products],
    })


@staff_required
@require_POST
def scenario_delete(request, pk):
    scenario = get_object_or_404(Scenario, pk=pk)
    scenario.delete()
    messages.success(request, '场景已删除')
    return redirect('dashboard:scenarios')


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  留言管理
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

@staff_required
def contacts_list(request):
    is_read_filter = request.GET.get('is_read', '')
    q = request.GET.get('q', '').strip()
    qs = ContactMessage.objects.order_by('-created_at')
    if q:
        qs = qs.filter(
            Q(name__icontains=q) | Q(email__icontains=q) |
            Q(company__icontains=q) | Q(message__icontains=q)
        )
    if is_read_filter == '0':
        qs = qs.filter(is_read=False)
    elif is_read_filter == '1':
        qs = qs.filter(is_read=True)
    paginator = Paginator(qs, 20)
    page_obj = paginator.get_page(request.GET.get('page'))
    return render(request, 'dashboard/contacts/list.html', {
        'page_obj': page_obj, 'q': q, 'is_read_filter': is_read_filter,
        'unread_count': ContactMessage.objects.filter(is_read=False).count(),
    })


@staff_required
def contact_detail(request, pk):
    msg = get_object_or_404(ContactMessage, pk=pk)
    if not msg.is_read:
        msg.mark_as_read()
    return render(request, 'dashboard/contacts/detail.html', {'msg': msg})


@staff_required
@require_POST
def contact_mark_read(request, pk):
    msg = get_object_or_404(ContactMessage, pk=pk)
    msg.mark_as_read()
    return JsonResponse({'ok': True})


@staff_required
@require_POST
def contact_delete(request, pk):
    msg = get_object_or_404(ContactMessage, pk=pk)
    msg.delete()
    messages.success(request, '留言已删除')
    return redirect('dashboard:contacts')


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  FAQ
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

@staff_required
def faq_list(request):
    tab = request.GET.get('tab', 'products')
    counts = {
        'products': FAQ.objects.filter(tab='products').count(),
        'ordering': FAQ.objects.filter(tab='ordering').count(),
        'shipping': FAQ.objects.filter(tab='shipping').count(),
        'quality': FAQ.objects.filter(tab='quality').count(),
    }
    qs = FAQ.objects.filter(tab=tab).prefetch_related('translations').order_by('id')
    return render(request, 'dashboard/faq/list.html', {'faqs': qs, 'tab': tab, 'counts': counts})


@staff_required
def faq_new(request):
    TAB_CHOICES = FAQ.TAB_CHOICES
    if request.method == 'POST':
        tab = request.POST.get('tab', 'products')
        faq = FAQ.objects.create(tab=tab)
        for lang in LANGS:
            question = request.POST.get(f'question_{lang}', '').strip()
            answer = request.POST.get(f'answer_{lang}', '').strip()
            if question:
                FAQTranslation.objects.create(faq=faq, lang=lang, question=question, answer=answer)
        messages.success(request, 'FAQ 已创建')
        return redirect('dashboard:faq')
    return render(request, 'dashboard/faq/form.html', {
        'action': '新增FAQ', 'tab_choices': TAB_CHOICES,
        'langs': LANGS, 'lang_names': LANG_NAMES
    })


@staff_required
def faq_edit(request, pk):
    faq = get_object_or_404(FAQ, pk=pk)
    trans = {t.lang: t for t in faq.translations.all()}
    TAB_CHOICES = FAQ.TAB_CHOICES
    if request.method == 'POST':
        faq.tab = request.POST.get('tab', faq.tab)
        faq.save()
        for lang in LANGS:
            question = request.POST.get(f'question_{lang}', '').strip()
            answer = request.POST.get(f'answer_{lang}', '').strip()
            if question:
                FAQTranslation.objects.update_or_create(
                    faq=faq, lang=lang,
                    defaults={'question': question, 'answer': answer}
                )
        messages.success(request, 'FAQ 已更新')
        return redirect('dashboard:faq')
    return render(request, 'dashboard/faq/form.html', {
        'action': '编辑FAQ', 'obj': faq, 'trans': trans,
        'tab_choices': TAB_CHOICES, 'langs': LANGS, 'lang_names': LANG_NAMES
    })


@staff_required
@require_POST
def faq_delete(request, pk):
    faq = get_object_or_404(FAQ, pk=pk)
    faq.delete()
    messages.success(request, 'FAQ 已删除')
    return redirect('dashboard:faq')


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  社交链接
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

@staff_required
def social_links_view(request):
    links = SocialLink.objects.order_by('order', 'id')
    ICON_CHOICES = SocialLink.ICON_CHOICES
    if request.method == 'POST':
        action = request.POST.get('_action', '')
        if action == 'new':
            SocialLink.objects.create(
                name=request.POST.get('name', ''),
                icon=request.POST.get('icon', 'facebook'),
                url=request.POST.get('url', ''),
                order=int(request.POST.get('order', 0) or 0),
                is_active=request.POST.get('is_active') == 'on',
            )
            messages.success(request, '社交链接已添加')
        elif action == 'delete':
            pk = request.POST.get('pk')
            SocialLink.objects.filter(pk=pk).delete()
            messages.success(request, '已删除')
        return redirect('dashboard:social_links')
    return render(request, 'dashboard/settings/social_links.html', {
        'links': links, 'icon_choices': ICON_CHOICES
    })


@staff_required
@require_POST
def social_link_edit(request, pk):
    link = get_object_or_404(SocialLink, pk=pk)
    link.name = request.POST.get('name', link.name)
    link.icon = request.POST.get('icon', link.icon)
    link.url = request.POST.get('url', link.url)
    link.order = int(request.POST.get('order', link.order) or 0)
    link.is_active = request.POST.get('is_active') == 'on'
    link.save()
    messages.success(request, '已更新')
    return redirect('dashboard:social_links')


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  站点设置
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

@staff_required
def site_settings_view(request):
    # Footer 配置字段定义
    FOOTER_FIELDS = [
        ('company_name', '公司名称', 'text'),
        ('address', '地址', 'text'),
        ('phone', '联系电话', 'text'),
        ('email', '邮箱', 'text'),
        ('copyright', '版权信息', 'text'),
        ('icp', 'ICP备案号', 'text'),
    ]
    
    # 获取现有值
    settings_qs = SiteSettings.objects.all()
    settings_dict = {s.key: s.value for s in settings_qs}
    
    if request.method == 'POST':
        for key, _, _ in FOOTER_FIELDS:
            value = request.POST.get(key, '').strip()
            SiteSettings.objects.update_or_create(key=key, defaults={'value': value})
        messages.success(request, 'Footer 配置已保存')
        return redirect('dashboard:site_settings')
    
    return render(request, 'dashboard/settings/site_settings.html', {
        'footer_fields': FOOTER_FIELDS,
        'settings_dict': settings_dict,
    })


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  账号管理
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

@staff_required
def accounts_list(request):
    users = User.objects.filter(is_staff=True).order_by('id')
    return render(request, 'dashboard/account/list.html', {'users': users})


@staff_required
def account_new(request):
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '').strip()
        is_superuser = request.POST.get('is_superuser') == 'on'
        if User.objects.filter(username=username).exists():
            messages.error(request, '用户名已存在')
        else:
            u = User.objects.create_user(username=username, password=password,
                                          is_staff=True, is_superuser=is_superuser)
            messages.success(request, f'账号「{username}」已创建')
            return redirect('dashboard:accounts')
    return render(request, 'dashboard/account/form.html', {'action': '新增账号'})


@staff_required
def account_edit(request, pk):
    u = get_object_or_404(User, pk=pk)
    if request.method == 'POST':
        u.username = request.POST.get('username', u.username).strip()
        u.is_superuser = request.POST.get('is_superuser') == 'on'
        new_password = request.POST.get('password', '').strip()
        if new_password:
            u.set_password(new_password)
        u.save()
        messages.success(request, '账号已更新')
        return redirect('dashboard:accounts')
    return render(request, 'dashboard/account/form.html', {'action': '编辑账号', 'obj': u})


@staff_required
@require_POST
def account_delete(request, pk):
    if request.user.pk == pk:
        messages.error(request, '不能删除当前登录账号')
        return redirect('dashboard:accounts')
    u = get_object_or_404(User, pk=pk)
    u.delete()
    messages.success(request, '账号已删除')
    return redirect('dashboard:accounts')


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  图片上传 AJAX
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

@staff_required
@require_POST
def upload_image(request):
    """AJAX 图片上传，返回 URL"""
    img = request.FILES.get('image') or request.FILES.get('file')
    if not img:
        return JsonResponse({'error': '未选择文件'}, status=400)
    # 保存到 media/uploads/
    upload_dir = os.path.join(settings.MEDIA_ROOT, 'uploads')
    os.makedirs(upload_dir, exist_ok=True)
    from django.utils.crypto import get_random_string
    ext = os.path.splitext(img.name)[1].lower()
    filename = get_random_string(16) + ext
    filepath = os.path.join(upload_dir, filename)
    with open(filepath, 'wb') as f:
        for chunk in img.chunks():
            f.write(chunk)
    url = settings.MEDIA_URL + 'uploads/' + filename
    return JsonResponse({'url': url, 'filename': filename})


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  访问统计 API
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

@csrf_exempt
def track_visit(request):
    """记录页面访问 - 供前端调用"""
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            path = data.get('path', '/')
        except Exception:
            path = request.POST.get('path', '/')
    else:
        path = request.GET.get('path', '/')
    
    # 记录访问日志
    ip = request.META.get('HTTP_X_FORWARDED_FOR', '').split(',')[0].strip() or \
         request.META.get('REMOTE_ADDR', '')
    user_agent = request.META.get('HTTP_USER_AGENT', '')
    
    PageVisit.objects.create(
        path=path,
        ip_address=ip,
        user_agent=user_agent
    )
    
    # 更新每日统计
    DailyStats.add_visit()
    
    return JsonResponse({'ok': True})


@staff_required
def stats_api(request):
    """返回统计数据 - 供仪表盘图表使用"""
    from django.db.models import Sum
    from django.db.models.functions import TruncMonth
    
    # 最近7天
    today = timezone.now().date()
    week_dates = [today - timezone.timedelta(days=i) for i in range(6, -1, -1)]
    week_stats = {s.date: s for s in DailyStats.objects.filter(date__in=week_dates)}
    week_labels = [d.strftime('%m/%d') for d in week_dates]
    week_visits = [week_stats.get(d, type('S', (), {'visits': 0})).visits for d in week_dates]
    
    # 最近6个月
    month_data = (
        DailyStats.objects
        .annotate(month=TruncMonth('date'))
        .values('month')
        .annotate(total_visits=Sum('visits'), total_inquiries=Sum('inquiries'))
        .order_by('-month')[:6]
    )
    month_data = list(month_data)[::-1]
    month_labels = [d['month'].strftime('%m月') for d in month_data]
    month_visits = [d['total_visits'] for d in month_data]
    month_inquiries = [d['total_inquiries'] for d in month_data]
    
    return JsonResponse({
        'week_labels': week_labels,
        'week_visits': week_visits,
        'month_labels': month_labels,
        'month_visits': month_visits,
        'month_inquiries': month_inquiries,
    })


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  Company - 公司介绍
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

ROLE_CHOICES = [
    ('management', '管理层 Management'),
    ('sales', '销售 Sales'),
    ('technical', '技术 Technical'),
    ('production', '生产 Production'),
    ('design', '设计 Design'),
]


@staff_required
def company_view(request):
    """公司介绍管理页面"""
    import json
    from settings_app.models import AboutConfig
    
    # 获取或创建各区块配置
    def get_section(section_name):
        obj, _ = AboutConfig.objects.get_or_create(section=section_name, defaults={'content': {}})
        return obj
    
    # GET 请求：渲染页面
    if request.method == 'GET':
        # WHO WE ARE 数据
        intro_section = get_section('intro')
        intro_data = intro_section.content if isinstance(intro_section.content, dict) else {}
        
        # OUR PURPOSE 数据
        purpose_section = get_section('purpose')
        purpose_data = purpose_section.content if isinstance(purpose_section.content, dict) else {}
        
        # OUR JOURNEY 数据（里程碑）
        journey_section = get_section('journey')
        milestones_data = journey_section.content if isinstance(journey_section.content, list) else []
        
        # PRODUCTION CAPACITY 数据
        capacity_section = get_section('capacity')
        capacity_data = capacity_section.content if isinstance(capacity_section.content, list) else []
        
        # OUR TEAM 数据
        team_section = get_section('team')
        team_data = team_section.content if isinstance(team_section.content, list) else []
        
        # 构造 about 对象（模板需要）
        about = type('AboutData', (), {
            'intro_desc': intro_data.get('intro_desc', ''),
            'export_countries': intro_data.get('export_countries', '50+'),
            'certification': intro_data.get('certification', 'ISO 9001:2015'),
            'mission': purpose_data.get('mission', ''),
            'vision': purpose_data.get('vision', ''),
            'values': purpose_data.get('values', ''),
        })()
        
        return render(request, 'dashboard/company.html', {
            'about': about,
            'milestones': milestones_data,
            'factory_images_json': json.dumps(intro_data.get('factory_images', [])),
            'capacity_cards_json': json.dumps(capacity_data),
            'members': team_data,
            'role_choices': ROLE_CHOICES,
            'url_name': 'company',  # 显式传递 url_name
        })
    
    # POST 请求：保存数据
    elif request.method == 'POST':
        import json
        from settings_app.models import AboutConfig
        
        # 保存 WHO WE ARE
        intro_section, _ = AboutConfig.objects.get_or_create(section='intro', defaults={'content': {}})
        factory_images = request.POST.get('factory_images_data', '[]')
        try:
            factory_images_list = json.loads(factory_images)
        except:
            factory_images_list = []
        
        intro_section.content = {
            'intro_desc': request.POST.get('intro_desc', ''),
            'export_countries': request.POST.get('export_countries', '50+'),
            'certification': request.POST.get('certification', 'ISO 9001:2015'),
            'factory_images': factory_images_list,
        }
        intro_section.save()
        
        # 保存 OUR PURPOSE
        purpose_section, _ = AboutConfig.objects.get_or_create(section='purpose', defaults={'content': {}})
        purpose_section.content = {
            'mission': request.POST.get('mission', ''),
            'vision': request.POST.get('vision', ''),
            'values': request.POST.get('values', ''),
        }
        purpose_section.save()
        
        # 保存 OUR JOURNEY（里程碑）
        journey_section, _ = AboutConfig.objects.get_or_create(section='journey', defaults={'content': []})
        years = request.POST.getlist('milestone_year[]')
        dates = request.POST.getlist('milestone_date[]')
        titles = request.POST.getlist('milestone_title[]')
        descs = request.POST.getlist('milestone_desc[]')
        milestones = []
        for i in range(len(years)):
            if years[i] or titles[i]:
                milestones.append({
                    'year': years[i],
                    'date': dates[i],
                    'title': titles[i],
                    'desc': descs[i],
                })
        journey_section.content = milestones
        journey_section.save()
        
        # 保存 PRODUCTION CAPACITY
        capacity_section, _ = AboutConfig.objects.get_or_create(section='capacity', defaults={'content': []})
        capacity_cards = request.POST.get('capacity_cards_data', '[]')
        try:
            capacity_section.content = json.loads(capacity_cards)
        except:
            capacity_section.content = []
        capacity_section.save()
        
        # 保存 OUR TEAM
        team_section, _ = AboutConfig.objects.get_or_create(section='team', defaults={'content': []})
        member_names = request.POST.getlist('member_name[]')
        member_roles = request.POST.getlist('member_role[]')
        member_bios = request.POST.getlist('member_bio[]')
        member_emails = request.POST.getlist('member_email[]')
        member_avatars = request.POST.getlist('member_avatar[]')
        member_ids = request.POST.getlist('member_id[]')
        
        members = []
        for i in range(len(member_names)):
            if member_names[i]:
                members.append({
                    'id': member_ids[i] if i < len(member_ids) else '',
                    'name': member_names[i],
                    'role': member_roles[i] if i < len(member_roles) else 'management',
                    'bio': member_bios[i] if i < len(member_bios) else '',
                    'email': member_emails[i] if i < len(member_emails) else '',
                    'avatar': member_avatars[i] if i < len(member_avatars) else '',
                })
        
        team_section.content = members
        team_section.save()
        
        messages.success(request, '公司介绍已保存')
        return redirect('dashboard:company')