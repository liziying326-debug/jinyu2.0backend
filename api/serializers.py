"""
DRF Serializers - 兼容 React 后台 API 格式，支持完整 CRUD
"""

from rest_framework import serializers
from products.models import Category, CategoryTranslation, Product, ProductTranslation
from news.models import News, NewsTranslation
from cases.models import Case, CaseTranslation
from scenarios.models import Scenario, ScenarioTranslation
from contact.models import ContactMessage
from settings_app.models import Translation, SocialLink, SiteSettings, AboutConfig, PageView, FAQ, FAQTranslation
from django.contrib.auth.models import User


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  分类
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

class CategoryTranslationSerializer(serializers.ModelSerializer):
    class Meta:
        model = CategoryTranslation
        fields = ('lang', 'name')


class CategoryReadSerializer(serializers.ModelSerializer):
    """分类读取（兼容前台 + 后台列表）"""
    translations = CategoryTranslationSerializer(many=True, read_only=True)
    name = serializers.SerializerMethodField()

    class Meta:
        model = Category
        fields = ('id', 'slug', 'name', 'icon', 'order', 'is_active', 'translations')

    def get_name(self, obj):
        lang = self.context.get('lang', 'en')
        t = obj.translations.filter(lang=lang).first()
        return t.name if t else (obj.translations.filter(lang='en').first().name if obj.translations.filter(lang='en').first() else obj.slug)


class CategoryWriteSerializer(serializers.ModelSerializer):
    """分类写入（后台创建/更新）"""
    translations = CategoryTranslationSerializer(many=True, required=False)

    class Meta:
        model = Category
        fields = ('id', 'slug', 'icon', 'order', 'is_active', 'translations')

    def create(self, validated_data):
        translations_data = validated_data.pop('translations', [])
        category = Category.objects.create(**validated_data)
        for t_data in translations_data:
            CategoryTranslation.objects.create(category=category, **t_data)
        return category

    def update(self, instance, validated_data):
        translations_data = validated_data.pop('translations', [])
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        # 更新翻译：按 lang upsert
        for t_data in translations_data:
            CategoryTranslation.objects.update_or_create(
                category=instance, lang=t_data['lang'],
                defaults={'name': t_data['name']}
            )
        return instance


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  产品
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

class ProductTranslationSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductTranslation
        fields = ('lang', 'name', 'description', 'features', 'application')


class ProductListSerializer(serializers.ModelSerializer):
    """产品列表（精简，兼容前台+后台）"""
    name = serializers.SerializerMethodField()
    category_name = serializers.SerializerMethodField()
    image = serializers.SerializerMethodField()
    specs = serializers.JSONField(required=False, allow_null=True)
    features = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = ('id', 'slug', 'name', 'category', 'category_name', 'image',
                   'status', 'order', 'specs', 'features', 'model_number')

    def get_name(self, obj):
        lang = self.context.get('lang', 'en')
        t = obj.translations.filter(lang=lang).first()
        return t.name if t else (obj.translations.filter(lang='en').first().name if obj.translations.filter(lang='en').first() else obj.slug)

    def get_category_name(self, obj):
        if not obj.category:
            return ''
        lang = self.context.get('lang', 'en')
        t = obj.category.translations.filter(lang=lang).first()
        return t.name if t else obj.category.slug

    def get_image(self, obj):
        if obj.images and len(obj.images) > 0:
            return obj.images[0]
        return None

    def get_features(self, obj):
        lang = self.context.get('lang', 'en')
        t = obj.translations.filter(lang=lang).first()
        return t.features if t else ''


class ProductDetailSerializer(serializers.ModelSerializer):
    """产品详情（完整）"""
    translations = ProductTranslationSerializer(many=True, read_only=True)
    category_name = serializers.SerializerMethodField()
    name = serializers.SerializerMethodField()
    description = serializers.SerializerMethodField()
    features = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = ('id', 'slug', 'name', 'category', 'category_name', 'description',
                  'features', 'specs', 'images', 'status', 'order', 'translations',
                  'created_at', 'updated_at')

    def get_name(self, obj):
        lang = self.context.get('lang', 'en')
        t = obj.translations.filter(lang=lang).first()
        return t.name if t else ''

    def get_description(self, obj):
        lang = self.context.get('lang', 'en')
        t = obj.translations.filter(lang=lang).first()
        return t.description if t else ''

    def get_features(self, obj):
        lang = self.context.get('lang', 'en')
        t = obj.translations.filter(lang=lang).first()
        return t.features if t else ''

    def get_category_name(self, obj):
        if not obj.category:
            return ''
        lang = self.context.get('lang', 'en')
        t = obj.category.translations.filter(lang=lang).first()
        return t.name if t else obj.category.slug


class ProductWriteSerializer(serializers.ModelSerializer):
    """产品写入（后台创建/更新）"""
    translations = ProductTranslationSerializer(many=True, required=False)

    class Meta:
        model = Product
        fields = ('id', 'slug', 'category', 'specs', 'images', 'status', 'order', 'translations')

    def create(self, validated_data):
        translations_data = validated_data.pop('translations', [])
        product = Product.objects.create(**validated_data)
        for t_data in translations_data:
            ProductTranslation.objects.create(product=product, **t_data)
        return product

    def update(self, instance, validated_data):
        translations_data = validated_data.pop('translations', [])
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        for t_data in translations_data:
            ProductTranslation.objects.update_or_create(
                product=instance, lang=t_data['lang'],
                defaults={k: v for k, v in t_data.items() if k != 'lang'}
            )
        return instance


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  新闻
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

class NewsTranslationSerializer(serializers.ModelSerializer):
    class Meta:
        model = NewsTranslation
        fields = ('lang', 'title', 'summary', 'content')


class NewsListSerializer(serializers.ModelSerializer):
    title = serializers.SerializerMethodField()
    summary = serializers.SerializerMethodField()

    class Meta:
        model = News
        fields = ('id', 'slug', 'title', 'summary', 'image', 'published_at', 'status')

    def get_title(self, obj):
        lang = self.context.get('lang', 'en')
        t = obj.translations.filter(lang=lang).first()
        return t.title if t else ''

    def get_summary(self, obj):
        lang = self.context.get('lang', 'en')
        t = obj.translations.filter(lang=lang).first()
        return t.summary if t else ''


class NewsDetailSerializer(serializers.ModelSerializer):
    translations = NewsTranslationSerializer(many=True, read_only=True)
    title = serializers.SerializerMethodField()
    content = serializers.SerializerMethodField()

    class Meta:
        model = News
        fields = ('id', 'slug', 'title', 'content', 'image', 'published_at',
                  'status', 'translations', 'created_at')

    def get_title(self, obj):
        lang = self.context.get('lang', 'en')
        t = obj.translations.filter(lang=lang).first()
        return t.title if t else ''

    def get_content(self, obj):
        lang = self.context.get('lang', 'en')
        t = obj.translations.filter(lang=lang).first()
        return t.content if t else ''


class NewsWriteSerializer(serializers.ModelSerializer):
    """新闻写入"""
    translations = NewsTranslationSerializer(many=True, required=False)

    class Meta:
        model = News
        fields = ('id', 'slug', 'image', 'status', 'published_at', 'translations')

    def create(self, validated_data):
        translations_data = validated_data.pop('translations', [])
        news = News.objects.create(**validated_data)
        for t_data in translations_data:
            NewsTranslation.objects.create(news=news, **t_data)
        return news

    def update(self, instance, validated_data):
        translations_data = validated_data.pop('translations', [])
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        for t_data in translations_data:
            NewsTranslation.objects.update_or_create(
                news=instance, lang=t_data['lang'],
                defaults={k: v for k, v in t_data.items() if k != 'lang'}
            )
        return instance


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  案例
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

class CaseTranslationSerializer(serializers.ModelSerializer):
    class Meta:
        model = CaseTranslation
        fields = ('lang', 'title', 'content')


class CaseReadSerializer(serializers.ModelSerializer):
    title = serializers.SerializerMethodField()
    content = serializers.SerializerMethodField()
    translations = CaseTranslationSerializer(many=True, read_only=True)
    images = serializers.SerializerMethodField()

    class Meta:
        model = Case
        fields = ('id', 'slug', 'title', 'content', 'client', 'images', 'status', 'translations', 'created_at')

    def get_title(self, obj):
        lang = self.context.get('lang', 'en')
        t = obj.translations.filter(lang=lang).first()
        return t.title if t else ''
    
    def get_content(self, obj):
        """获取当前语言的案例内容"""
        lang = self.context.get('lang', 'en')
        t = obj.translations.filter(lang=lang).first()
        return t.content if t else ''
    
    def get_images(self, obj):
        """构建完整的图片 URL"""
        if not obj.images:
            return []
        request = self.context.get('request')
        full_urls = []
        for url in obj.images:
            if url.startswith(('http://', 'https://')):
                full_urls.append(url)
            elif request:
                full_urls.append(request.build_absolute_uri(url))
            else:
                full_urls.append(url)
        return full_urls


class CaseWriteSerializer(serializers.ModelSerializer):
    """案例写入"""
    translations = CaseTranslationSerializer(many=True, required=False)

    class Meta:
        model = Case
        fields = ('id', 'slug', 'client', 'images', 'status', 'translations')

    def create(self, validated_data):
        translations_data = validated_data.pop('translations', [])
        case = Case.objects.create(**validated_data)
        for t_data in translations_data:
            CaseTranslation.objects.create(case=case, **t_data)
        return case

    def update(self, instance, validated_data):
        translations_data = validated_data.pop('translations', [])
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        for t_data in translations_data:
            CaseTranslation.objects.update_or_create(
                case=instance, lang=t_data['lang'],
                defaults={k: v for k, v in t_data.items() if k != 'lang'}
            )
        return instance


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  场景
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

class ScenarioTranslationSerializer(serializers.ModelSerializer):
    class Meta:
        model = ScenarioTranslation
        fields = ('lang', 'title', 'description')


class ScenarioReadSerializer(serializers.ModelSerializer):
    title = serializers.SerializerMethodField()
    description = serializers.SerializerMethodField()
    image = serializers.SerializerMethodField()
    gallery = serializers.SerializerMethodField()
    products = serializers.SerializerMethodField()

    class Meta:
        model = Scenario
        fields = ('id', 'title', 'description', 'image', 'order', 'is_active',
                   'long_desc', 'detail', 'gallery', 'products')

    def get_title(self, obj):
        lang = self.context.get('lang', 'en')
        t = obj.translations.filter(lang=lang).first()
        return t.title if t else ''
    
    def get_description(self, obj):
        lang = self.context.get('lang', 'en')
        t = obj.translations.filter(lang=lang).first()
        return t.description if t else ''
    
    def get_image(self, obj):
        if not obj.image:
            return None
        # 获取图片的相对路径
        image_name = obj.image.name
        # 如果 image.name 包含完整URL，提取相对路径
        if 'http' in image_name:
            import re
            match = re.search(r'/media/(.+)', image_name)
            if match:
                return '/media/' + match.group(1)
        # 返回相对路径
        return obj.image.url
    
    def get_gallery(self, obj):
        """构建完整的图册 URL"""
        if not obj.gallery:
            return []
        request = self.context.get('request')
        full_urls = []
        for url in obj.gallery:
            if url.startswith(('http://', 'https://')):
                full_urls.append(url)
            elif request:
                full_urls.append(request.build_absolute_uri(url))
            else:
                full_urls.append(url)
        return full_urls
    
    def get_products(self, obj):
        """返回推荐产品的精简信息"""
        products = obj.products.filter(status='active')
        return [{'id': p.id, 'slug': p.slug} for p in products]


class ScenarioWriteSerializer(serializers.ModelSerializer):
    """场景写入"""
    translations = ScenarioTranslationSerializer(many=True, required=False)
    products = serializers.PrimaryKeyRelatedField(
        many=True, 
        queryset=Product.objects.all(),
        required=False
    )

    class Meta:
        model = Scenario
        fields = ('id', 'image', 'order', 'is_active', 
                   'long_desc', 'detail', 'gallery',
                   'translations', 'products')

    def create(self, validated_data):
        products_data = validated_data.pop('products', [])
        translations_data = validated_data.pop('translations', [])
        scenario = Scenario.objects.create(**validated_data)
        if products_data:
            scenario.products.set(products_data)
        for t_data in translations_data:
            ScenarioTranslation.objects.create(scenario=scenario, **t_data)
        return scenario

    def update(self, instance, validated_data):
        products_data = validated_data.pop('products', None)
        translations_data = validated_data.pop('translations', [])
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        if products_data is not None:
            instance.products.set(products_data)
        for t_data in translations_data:
            ScenarioTranslation.objects.update_or_create(
                scenario=instance, lang=t_data['lang'],
                defaults={k: v for k, v in t_data.items() if k != 'lang'}
            )
        return instance


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  FAQ
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

class FAQTranslationSerializer(serializers.ModelSerializer):
    class Meta:
        model = FAQTranslation
        fields = ('lang', 'question', 'answer')


class FAQReadSerializer(serializers.ModelSerializer):
    """FAQ 读取（兼容 React 后台 {id, tab, index, question, answer} 格式）"""
    question = serializers.SerializerMethodField()
    answer = serializers.SerializerMethodField()
    index = serializers.SerializerMethodField()

    class Meta:
        model = FAQ
        fields = ('id', 'tab', 'index', 'question', 'answer')

    def get_question(self, obj):
        lang = self.context.get('lang', 'en')
        t = obj.translations.filter(lang=lang).first()
        if t:
            return t.question
        t = obj.translations.filter(lang='en').first()
        return t.question if t else ''

    def get_answer(self, obj):
        lang = self.context.get('lang', 'en')
        t = obj.translations.filter(lang=lang).first()
        if t:
            return t.answer
        t = obj.translations.filter(lang='en').first()
        return t.answer if t else ''

    def get_index(self, obj):
        # 返回在同 tab 中的排序索引
        return obj.order


class FAQWriteSerializer(serializers.ModelSerializer):
    """FAQ 写入"""
    question = serializers.CharField(write_only=True, required=False)
    answer = serializers.CharField(write_only=True, required=False)
    lang = serializers.CharField(write_only=True, required=False, default='en')

    class Meta:
        model = FAQ
        fields = ('id', 'tab', 'order', 'question', 'answer', 'lang')

    def create(self, validated_data):
        question = validated_data.pop('question', '')
        answer = validated_data.pop('answer', '')
        lang = validated_data.pop('lang', 'en')
        faq = FAQ.objects.create(**validated_data)
        if question or answer:
            FAQTranslation.objects.create(faq=faq, lang=lang, question=question, answer=answer)
        return faq

    def update(self, instance, validated_data):
        question = validated_data.pop('question', '')
        answer = validated_data.pop('answer', '')
        lang = validated_data.pop('lang', 'en')
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        if question or answer:
            FAQTranslation.objects.update_or_create(
                faq=instance, lang=lang,
                defaults={'question': question, 'answer': answer}
            )
        return instance


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  联系表单
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

class ContactMessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ContactMessage
        fields = '__all__'
        read_only_fields = ('is_read', 'created_at')


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  站点配置
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

class TranslationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Translation
        fields = ('key', 'value', 'lang')


class SocialLinkSerializer(serializers.ModelSerializer):
    class Meta:
        model = SocialLink
        fields = ('id', 'name', 'icon', 'url', 'order', 'is_active')


class SiteSettingsSerializer(serializers.ModelSerializer):
    class Meta:
        model = SiteSettings
        fields = ('key', 'value')


class AboutConfigSerializer(serializers.ModelSerializer):
    class Meta:
        model = AboutConfig
        fields = ('section', 'content', 'order')


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  认证
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField()


class RegisterSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField()
    role = serializers.CharField(required=False, default='editor')


class UserSerializer(serializers.ModelSerializer):
    """用户列表（不暴露密码）"""
    role = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ('id', 'username', 'role', 'is_active', 'date_joined')

    def get_role(self, obj):
        return 'admin' if obj.is_superuser else 'editor'
