"""
DRF Views - 完整 CRUD + 认证 + 统计 + 文件上传
兼容 React 后台 /api/* 路径和返回格式
"""

from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, JSONParser
from django_filters.rest_framework import DjangoFilterBackend
from django.contrib.auth import authenticate, login
from django.contrib.auth.models import User
from django.db.models import Count, F
from django.utils import timezone
from django.conf import settings
from datetime import timedelta
import os

from products.models import Category, Product
from news.models import News
from cases.models import Case
from scenarios.models import Scenario
from contact.models import ContactMessage
from settings_app.models import Translation, SocialLink, SiteSettings, PageView, FAQ, FAQTranslation

from .serializers import (
    CategoryReadSerializer, CategoryWriteSerializer,
    ProductListSerializer, ProductDetailSerializer, ProductWriteSerializer,
    NewsListSerializer, NewsDetailSerializer, NewsWriteSerializer,
    CaseReadSerializer, CaseWriteSerializer,
    ScenarioReadSerializer, ScenarioWriteSerializer,
    FAQReadSerializer, FAQWriteSerializer,
    ContactMessageSerializer,
    TranslationSerializer, SocialLinkSerializer, SiteSettingsSerializer,
    LoginSerializer, RegisterSerializer, UserSerializer,
)


# ── 语言参数辅助 ──

def get_lang(request):
    """从查询参数或 header 获取语言，默认 en"""
    return request.query_params.get('lang', request.META.get('HTTP_ACCEPT_LANGUAGE', 'en')[:2])


def is_from_frontend(request):
    """判断是否来自前台（React 后台不带 X-From-Frontend header）"""
    return request.META.get('HTTP_X_FROM_FRONTEND') == '1'


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  分类 API
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

class CategoryViewSet(viewsets.ModelViewSet):
    """分类 CRUD /api/categories/"""
    queryset = Category.objects.prefetch_related('translations')
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['slug', 'is_active']

    def get_serializer_class(self):
        if self.action in ('create', 'update', 'partial_update'):
            return CategoryWriteSerializer
        return CategoryReadSerializer

    def get_serializer_context(self):
        ctx = super().get_serializer_context()
        ctx['lang'] = get_lang(self.request)
        return ctx

    def get_queryset(self):
        qs = super().get_queryset()
        # 前台只返回启用的分类
        if is_from_frontend(self.request):
            qs = qs.filter(is_active=True)
        return qs


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  产品 API
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

class ProductViewSet(viewsets.ModelViewSet):
    """产品 CRUD /api/products/"""
    queryset = Product.objects.select_related('category').prefetch_related('translations')
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['category', 'category__slug', 'status']
    lookup_field = 'slug'  # 使用 slug 而不是 pk

    def get_serializer_class(self):
        if self.action in ('create', 'update', 'partial_update'):
            return ProductWriteSerializer
        if self.action == 'retrieve':
            return ProductDetailSerializer
        return ProductListSerializer

    def get_serializer_context(self):
        ctx = super().get_serializer_context()
        ctx['lang'] = get_lang(self.request)
        return ctx

    def get_queryset(self):
        qs = super().get_queryset()
        # 前台只返回上架产品
        if is_from_frontend(self.request):
            qs = qs.filter(status='active')
        return qs

    def retrieve(self, request, *args, **kwargs):
        """详情：支持 /api/products/{id}/"""
        return super().retrieve(request, *args, **kwargs)

    @action(detail=False, url_path='by-slug/(?P<slug>[^/.]+)')
    def by_slug(self, request, slug=None):
        """按 slug 查询产品详情 /api/products/by-slug/{slug}/"""
        try:
            product = Product.objects.get(slug=slug)
        except Product.DoesNotExist:
            return Response({'error': 'Product not found'}, status=status.HTTP_404_NOT_FOUND)
        ctx = self.get_serializer_context()
        serializer = ProductDetailSerializer(product, context=ctx)
        return Response(serializer.data)


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  新闻 API
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

class NewsViewSet(viewsets.ModelViewSet):
    """新闻 CRUD /api/news/"""
    queryset = News.objects.prefetch_related('translations')
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['slug', 'status']

    def get_serializer_class(self):
        if self.action in ('create', 'update', 'partial_update'):
            return NewsWriteSerializer
        if self.action == 'retrieve':
            return NewsDetailSerializer
        return NewsListSerializer

    def get_serializer_context(self):
        ctx = super().get_serializer_context()
        ctx['lang'] = get_lang(self.request)
        return ctx

    def get_queryset(self):
        qs = super().get_queryset()
        if is_from_frontend(self.request):
            qs = qs.filter(status='published')
        return qs

    @action(detail=False, url_path='by-slug/(?P<slug>[^/.]+)')
    def by_slug(self, request, slug=None):
        try:
            news = News.objects.get(slug=slug, status='published')
        except News.DoesNotExist:
            return Response({'error': 'News not found'}, status=status.HTTP_404_NOT_FOUND)
        ctx = self.get_serializer_context()
        serializer = NewsDetailSerializer(news, context=ctx)
        return Response(serializer.data)


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  案例 API
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

class CaseViewSet(viewsets.ModelViewSet):
    """案例 CRUD /api/cases/"""
    queryset = Case.objects.prefetch_related('translations')
    serializer_class = CaseReadSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['slug', 'status']

    def get_serializer_class(self):
        if self.action in ('create', 'update', 'partial_update'):
            return CaseWriteSerializer
        return CaseReadSerializer

    def get_serializer_context(self):
        ctx = super().get_serializer_context()
        ctx['lang'] = get_lang(self.request)
        return ctx

    def get_queryset(self):
        qs = super().get_queryset()
        if is_from_frontend(self.request):
            qs = qs.filter(status='published')
        return qs


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  场景 API
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

class ScenarioViewSet(viewsets.ModelViewSet):
    """场景 CRUD /api/scenarios/"""
    queryset = Scenario.objects.prefetch_related('translations')
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['is_active']

    def get_serializer_class(self):
        if self.action in ('create', 'update', 'partial_update'):
            return ScenarioWriteSerializer
        return ScenarioReadSerializer

    def get_serializer_context(self):
        ctx = super().get_serializer_context()
        ctx['lang'] = get_lang(self.request)
        return ctx

    def get_queryset(self):
        qs = super().get_queryset()
        if is_from_frontend(self.request):
            qs = qs.filter(is_active=True)
        return qs.order_by('order', 'id')


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  FAQ API
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

class FAQViewSet(viewsets.ModelViewSet):
    """FAQ CRUD /api/faqs/"""
    queryset = FAQ.objects.prefetch_related('translations')
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['tab']

    def get_serializer_class(self):
        if self.action in ('create', 'update', 'partial_update'):
            return FAQWriteSerializer
        return FAQReadSerializer

    def get_serializer_context(self):
        ctx = super().get_serializer_context()
        ctx['lang'] = get_lang(self.request)
        return ctx

    def list(self, request, *args, **kwargs):
        """兼容 React 后台 {success: true, data: [...]} 格式"""
        queryset = self.filter_queryset(self.get_queryset())
        serializer = self.get_serializer(queryset, many=True)
        return Response({'success': True, 'data': serializer.data})

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        instance.delete()
        return Response({'success': True})

    def update(self, request, *args, **kwargs):
        """兼容 React 后台 PUT 返回 {success: true}"""
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response({'success': True})

    def create(self, request, *args, **kwargs):
        """兼容 React 后台 POST 返回 {success: true, id, index}"""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        faq = serializer.save()
        return Response({'success': True, 'id': f'{faq.tab}_{faq.id}', 'index': faq.order})


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  社交链接 API
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

@api_view(['GET'])
def social_links_list(request):
    """获取社交链接 /api/social-links/"""
    links = SocialLink.objects.order_by('order', 'id')
    serializer = SocialLinkSerializer(links, many=True)
    return Response(serializer.data)


@api_view(['PUT'])
def social_links_bulk_update(request):
    """批量更新社交链接 /api/social-links/ (PUT，替换全部)"""
    data = request.data
    if not isinstance(data, list):
        return Response({'error': 'Expected a list'}, status=status.HTTP_400_BAD_REQUEST)

    # 清除旧数据，写入新数据
    SocialLink.objects.all().delete()
    for idx, item in enumerate(data):
        SocialLink.objects.create(
            name=item.get('name', ''),
            icon=item.get('icon', ''),
            url=item.get('url', ''),
            order=item.get('order', idx),
            is_active=item.get('is_active', True),
        )
    links = SocialLink.objects.order_by('order', 'id')
    serializer = SocialLinkSerializer(links, many=True)
    return Response({'success': True, 'data': serializer.data})


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  翻译 API
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

@api_view(['GET'])
def i18n_translations(request, lang):
    """获取 UI 翻译 /api/i18n/{lang}/"""
    translations = Translation.objects.filter(lang=lang)
    data = {t.key: t.value for t in translations}
    return Response(data)


@api_view(['POST'])
def i18n_save(request):
    """保存 UI 翻译 /api/i18n/ (POST，替换某语言全部)"""
    lang = request.data.get('lang')
    data = request.data.get('data', {})
    if not lang:
        return Response({'error': 'Missing lang'}, status=status.HTTP_400_BAD_REQUEST)
    # 删除旧数据
    Translation.objects.filter(lang=lang).delete()
    # 写入新数据
    objs = [Translation(lang=lang, key=k, value=v) for k, v in data.items() if v]
    Translation.objects.bulk_create(objs)
    return Response({'success': True})


@api_view(['PUT'])
def i18n_update(request, lang):
    """更新部分翻译 /api/i18n/{lang}/ (PUT，增量更新)"""
    updates = request.data
    if not isinstance(updates, dict):
        return Response({'error': 'Expected object'}, status=status.HTTP_400_BAD_REQUEST)
    count = 0
    for key, value in updates.items():
        if value and isinstance(value, str) and value.strip():
            Translation.objects.update_or_create(
                lang=lang, key=key,
                defaults={'value': value.strip()}
            )
            count += 1
    return Response({'success': True, 'count': count})


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  翻译服务 API
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

@api_view(['POST'])
def translate_text(request):
    """翻译文本 /api/translate/ (POST)
    body: { text, from, to }
    """
    text = request.data.get('text', '')
    from_lang = request.data.get('from', 'en')
    to_lang = request.data.get('to', '')

    if not text or not to_lang:
        return Response({'success': False, 'result': text})

    # 相同语言直接返回
    if from_lang == to_lang:
        return Response({'success': True, 'result': text})

    result = _translate_with_youdao(text, from_lang, to_lang)
    if result:
        return Response({'success': True, 'result': result})

    # 有道失败，尝试 MyMemory
    result = _translate_with_mymemory(text, from_lang, to_lang)
    if result:
        return Response({'success': True, 'result': result})

    return Response({'success': False, 'result': text})


@api_view(['POST'])
def translate_batch(request):
    """批量翻译 /api/translate/batch/ (POST)
    body: { texts: {key: text}, from, to }
    """
    texts = request.data.get('texts', {})
    from_lang = request.data.get('from', 'en')
    to_lang = request.data.get('to', '')

    if not texts or not to_lang:
        return Response({'success': False, 'translations': {}})

    results = {}
    for key, text in texts.items():
        if not text or not isinstance(text, str):
            continue

        # 尝试有道
        result = _translate_with_youdao(text, from_lang, to_lang)
        if not result:
            result = _translate_with_mymemory(text, from_lang, to_lang)

        if result:
            results[key] = result
        else:
            results[key] = text

    return Response({'success': True, 'translations': results})


def _translate_with_youdao(text, from_lang, to_lang):
    """有道翻译"""
    import urllib.request
    import urllib.parse
    import json

    # 有道语言代码映射
    LANG_MAP = {
        'en': 'EN', 'zh': 'zh-CHS', 'vi': 'vie', 'tl': 'fil',
        'fil': 'fil', 'zh-CN': 'zh-CHS', 'zh-TW': 'zh-CHT'
    }

    from_code = LANG_MAP.get(from_lang, 'EN')
    to_code = LANG_MAP.get(to_lang, 'EN')

    # 有道免费 API（v1）
    url = 'http://fanyi.youdao.com/openapi.do'
    params = {
        'keyfrom': 'jinyu-materials',
        'key': '1234567890',
        'type': 'data',
        'doctype': 'json',
        'version': '1.1',
        'q': text[:500]
    }

    try:
        query = urllib.parse.urlencode(params)
        full_url = f'{url}?{query}'
        req = urllib.request.Request(full_url, headers={
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        with urllib.request.urlopen(req, timeout=5) as resp:
            data = json.loads(resp.read().decode('utf-8'))
            if data.get('errorCode') == 0:
                translation = data.get('translation', [])
                if translation:
                    return translation[0]
    except Exception as e:
        print(f'Youdao error: {e}')

    return None


def _translate_with_mymemory(text, from_lang, to_lang):
    """MyMemory 免费翻译"""
    import urllib.request
    import urllib.parse
    import json

    # 语言代码映射
    LANG_MAP = {'en': 'en', 'zh': 'zh-CN', 'vi': 'vi', 'tl': 'fil', 'fil': 'fil'}
    from_code = LANG_MAP.get(from_lang, 'en')
    to_code = LANG_MAP.get(to_lang, 'en')

    lang_pair = f'{from_code}|{to_code}'
    params = urllib.parse.urlencode({'q': text[:500], 'langpair': lang_pair})
    url = f'https://api.mymemory.translated.net/get?{params}'

    try:
        req = urllib.request.Request(url, headers={
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        with urllib.request.urlopen(req, timeout=5) as resp:
            # 尝试不同编码
            try:
                data = json.loads(resp.read().decode('utf-8'))
            except:
                data = json.loads(resp.read().decode('latin-1'))
            
            result = data.get('responseData', {}).get('translatedText', '')
            if result and 'MYMEMORY WARNING' not in result:
                # 清理 HTML 实体
                import html
                result = html.unescape(result)
                return result
    except Exception as e:
        print(f'MyMemory error: {e}')

    return None


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  站点设置 API
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

@api_view(['GET'])
def site_settings(request):
    """获取站点设置 /api/settings/"""
    settings_qs = SiteSettings.objects.all()
    data = {s.key: s.value for s in settings_qs}
    return Response(data)


@api_view(['POST'])
def site_settings_save(request):
    """保存站点设置 /api/settings/"""
    data = request.data
    if not isinstance(data, dict):
        return Response({'error': 'Expected object'}, status=status.HTTP_400_BAD_REQUEST)
    for key, value in data.items():
        SiteSettings.objects.update_or_create(key=key, defaults={'value': str(value)})
    return Response({'success': True})


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  联系表单 API
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

@api_view(['POST'])
def submit_contact(request):
    """提交联系表单 /api/contact/"""
    serializer = ContactMessageSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response({'success': True, 'message': 'Message sent successfully'}, status=status.HTTP_201_CREATED)
    return Response({'success': False, 'errors': serializer.errors}, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
def contact_list(request):
    """获取留言列表 /api/contacts/（后台用）"""
    messages = ContactMessage.objects.all().order_by('-created_at')
    serializer = ContactMessageSerializer(messages, many=True)
    return Response(serializer.data)


@api_view(['PATCH'])
def contact_mark_read(request, pk):
    """标记留言已读 /api/contacts/{pk}/read/"""
    try:
        msg = ContactMessage.objects.get(pk=pk)
    except ContactMessage.DoesNotExist:
        return Response({'error': 'Not found'}, status=status.HTTP_404_NOT_FOUND)
    msg.is_read = True
    msg.save(update_fields=['is_read'])
    return Response({'success': True})


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  浏览量 API
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

@api_view(['GET'])
def page_views(request):
    """浏览量 /api/pageviews/"""
    views = PageView.objects.all()
    data = {v.path: v.count for v in views}
    return Response({'data': data})


@api_view(['GET'])
def news_views(request):
    """新闻浏览量 /api/news-views/"""
    views = PageView.objects.filter(path__startswith='news/')
    data = {v.path: v.count for v in views}
    return Response(data)


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  统计 API（后台看板）
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

@api_view(['GET'])
def dashboard_stats(request):
    """后台看板统计 /api/stats/"""
    today = timezone.now().date()
    month_ago = today - timedelta(days=30)

    total_products = Product.objects.count()
    total_categories = Category.objects.count()
    total_news = News.objects.count()
    total_contacts = ContactMessage.objects.count()
    unread_contacts = ContactMessage.objects.filter(is_read=False).count()
    today_contacts = ContactMessage.objects.filter(created_at__date=today).count()

    # 今日浏览量
    today_visits = PageView.objects.filter(
        path__startswith='page:'
    ).aggregate(total=Count('count'))['total'] or 0

    # 月度访问统计（模拟数据，后续接 GA）
    monthly_visits = []
    for i in range(6):
        m = today - timedelta(days=30 * (5 - i))
        monthly_visits.append({
            'name': m.strftime('%b'),
            'visits': PageView.objects.count() * (i + 1) // 6 + 10,  # 简化
            'inquiries': ContactMessage.objects.filter(
                created_at__month=m.month
            ).count()
        })

    # 周访问统计
    weekly_visits = []
    for i in range(7):
        d = today - timedelta(days=6 - i)
        weekly_visits.append({
            'name': d.strftime('%a'),
            'visits': PageView.objects.filter(
                path__startswith=f'page:{d.isoformat()}'
            ).aggregate(total=Count('count'))['total'] or 0
        })

    return Response({
        'products': total_products,
        'categories': total_categories,
        'news': total_news,
        'contacts': total_contacts,
        'unreadContacts': unread_contacts,
        'todayContacts': today_contacts,
        'todayVisits': today_visits,
        'monthlyVisits': monthly_visits,
        'weeklyVisits': weekly_visits,
    })


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  认证 API
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

@api_view(['POST'])
def auth_login(request):
    """登录 /api/auth/login/"""
    serializer = LoginSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    user = authenticate(
        request,
        username=serializer.validated_data['username'],
        password=serializer.validated_data['password'],
    )
    if user:
        login(request, user)
        return Response({
            'success': True,
            'user': {
                'id': user.id,
                'username': user.username,
                'role': 'admin' if user.is_superuser else 'editor',
            }
        })
    return Response({'success': False, 'error': 'Invalid credentials'}, status=status.HTTP_401_UNAUTHORIZED)


@api_view(['GET'])
def auth_accounts(request):
    """获取账号列表 /api/auth/"""
    users = User.objects.all().order_by('id')
    serializer = UserSerializer(users, many=True)
    return Response(serializer.data)


@api_view(['POST'])
def auth_register(request):
    """注册账号 /api/auth/register/"""
    serializer = RegisterSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    data = serializer.validated_data
    if User.objects.filter(username=data['username']).exists():
        return Response({'success': False, 'error': 'Username already exists'}, status=status.HTTP_400_BAD_REQUEST)
    user = User.objects.create_user(
        username=data['username'],
        password=data['password'],
    )
    if data.get('role') == 'admin':
        user.is_superuser = True
        user.is_staff = True
        user.save()
    return Response({
        'success': True,
        'user': {'id': user.id, 'username': user.username, 'role': data.get('role', 'editor')}
    })


@api_view(['PUT'])
def auth_update_account(request, pk):
    """更新账号 /api/auth/accounts/{pk}/"""
    try:
        user = User.objects.get(pk=pk)
    except User.DoesNotExist:
        return Response({'error': 'Not found'}, status=status.HTTP_404_NOT_FOUND)
    password = request.data.get('password')
    role = request.data.get('role')
    if password:
        user.set_password(password)
    if role:
        user.is_superuser = role == 'admin'
        user.is_staff = role == 'admin'
    user.save()
    return Response({'success': True})


@api_view(['DELETE'])
def auth_delete_account(request, pk):
    """删除账号 /api/auth/accounts/{pk}/"""
    try:
        user = User.objects.get(pk=pk)
    except User.DoesNotExist:
        return Response({'error': 'Not found'}, status=status.HTTP_404_NOT_FOUND)
    user.delete()
    return Response({'success': True})


@api_view(['GET'])
def auth_get_password(request, pk):
    """获取账号密码（仅返回掩码，安全考虑） /api/auth/accounts/{pk}/password/"""
    try:
        user = User.objects.get(pk=pk)
    except User.DoesNotExist:
        return Response({'error': 'Not found'}, status=status.HTTP_404_NOT_FOUND)
    # 安全：不再返回明文密码，返回掩码
    return Response({'password': '••••••••'})


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  文件上传 API
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

@api_view(['POST'])
def upload_video(request):
    """上传视频 /api/upload/video/"""
    if 'file' not in request.FILES and 'video' not in request.FILES:
        return Response({'error': 'No file'}, status=status.HTTP_400_BAD_REQUEST)
    f = request.FILES.get('file') or request.FILES.get('video')
    if f.size > 50 * 1024 * 1024:
        return Response({'error': 'File too large (max 50MB)'}, status=status.HTTP_400_BAD_REQUEST)
    upload_dir = os.path.join(settings.MEDIA_ROOT, 'videos')
    os.makedirs(upload_dir, exist_ok=True)
    import uuid
    ext = os.path.splitext(f.name)[1]
    filename = f'{uuid.uuid4().hex}{ext}'
    filepath = os.path.join(upload_dir, filename)
    with open(filepath, 'wb+') as dest:
        for chunk in f.chunks():
            dest.write(chunk)
    url = f'{settings.MEDIA_URL}videos/{filename}'
    return Response({'success': True, 'url': url})


@api_view(['POST'])
def upload_image(request):
    """上传图片 /api/upload/image/（base64 或 multipart）"""
    # base64 上传
    if request.content_type and 'json' in request.content_type:
        import base64
        data = request.data.get('image', '')
        if not data:
            return Response({'error': 'No image data'}, status=status.HTTP_400_BAD_REQUEST)
        # 去掉 data:image/xxx;base64, 前缀
        if ';base64,' in data:
            header, data = data.split(';base64,', 1)
            ext = '.jpg'
            if 'png' in header:
                ext = '.png'
            elif 'webp' in header:
                ext = '.webp'
        else:
            ext = '.jpg'
        upload_dir = os.path.join(settings.MEDIA_ROOT, 'images')
        os.makedirs(upload_dir, exist_ok=True)
        import uuid
        filename = f'{uuid.uuid4().hex}{ext}'
        filepath = os.path.join(upload_dir, filename)
        with open(filepath, 'wb') as dest:
            dest.write(base64.b64decode(data))
        url = f'{settings.MEDIA_URL}images/{filename}'
        return Response({'success': True, 'url': url})

    # multipart 上传
    if 'file' not in request.FILES and 'image' not in request.FILES:
        return Response({'error': 'No file'}, status=status.HTTP_400_BAD_REQUEST)
    f = request.FILES.get('file') or request.FILES.get('image')
    upload_dir = os.path.join(settings.MEDIA_ROOT, 'images')
    os.makedirs(upload_dir, exist_ok=True)
    import uuid
    ext = os.path.splitext(f.name)[1]
    filename = f'{uuid.uuid4().hex}{ext}'
    filepath = os.path.join(upload_dir, filename)
    with open(filepath, 'wb+') as dest:
        for chunk in f.chunks():
            dest.write(chunk)
    url = f'{settings.MEDIA_URL}images/{filename}'
    return Response({'success': True, 'url': url})


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  About 页面 API（里程碑 / 团队成员 / 统计）
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

def _get_lang(request):
    """获取语言参数"""
    return request.query_params.get('lang', request.META.get('HTTP_ACCEPT_LANGUAGE', 'en')[:2])



# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  Company - 公司介绍 API
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

from settings_app.models import AboutConfig

@api_view(['GET'])
def company_api(request):
    """获取公司介绍数据 /api/company/"""
    import json
    
    def get_section_content(section_name):
        try:
            obj = AboutConfig.objects.get(section=section_name)
            return obj.content
        except AboutConfig.DoesNotExist:
            if section_name in ['intro', 'purpose']:
                return {}
            else:
                return []
    
    intro_data = get_section_content('intro')
    purpose_data = get_section_content('purpose')
    journey_data = get_section_content('journey')
    capacity_data = get_section_content('capacity')
    team_data = get_section_content('team')
    
    return Response({
        'intro': intro_data,
        'purpose': purpose_data,
        'journey': journey_data,
        'capacity': capacity_data,
        'team': team_data,
    })


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  访问统计 API
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

from settings_app.models import PageVisit, DailyStats
from rest_framework.decorators import api_view
from rest_framework.response import Response
import json

@api_view(['POST', 'GET'])
def track_visit(request):
    """记录页面访问 - 供前端调用"""
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            path = data.get('path', '/')
        except Exception:
            path = request.data.get('path', '/')
    else:
        path = request.query_params.get('path', '/')
    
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
    
    return Response({'ok': True})


@api_view(['GET'])
def stats_api(request):
    """返回统计数据 - 供仪表盘图表使用"""
    from django.db.models import Sum
    from django.db.models.functions import TruncMonth
    from django.utils import timezone
    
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
    
    return Response({
        'week_labels': week_labels,
        'week_visits': week_visits,
        'month_labels': month_labels,
        'month_visits': month_visits,
        'month_inquiries': month_inquiries,
    })
