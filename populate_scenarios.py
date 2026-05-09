"""
为 jinyu2.0 应用场景造数脚本
创建多语言翻译和详细字段内容
"""
import os
import sys
import django
import json

# 设置 Django 环境
sys.path.insert(0, '/Users/mac/Desktop/WorkBuddy/Claw/jinyu2.0/backend')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'jinyu2.settings')
django.setup()

from scenarios.models import Scenario, ScenarioTranslation

# 应用场景数据
scenarios_data = [
    {
        'id': 2,
        'slug': 'automotive',
        'image': '/media/scenarios/automotive.jpg',
        'long_desc': 'High-performance materials engineered for the automotive industry, delivering exceptional durability and precision for critical components.',
        'detail': 'The automotive industry demands materials that can withstand extreme conditions while maintaining precision and reliability. Our specialized alloys and composite materials are designed to meet the rigorous standards of modern automotive manufacturing, from engine components to structural elements. With excellent thermal stability and corrosion resistance, our materials help improve vehicle performance and longevity.',
        'key_facts': [
            {'label': 'INDUSTRY', 'value': 'Automotive'},
            {'label': 'TEMPERATURE RANGE', 'value': '-40°C to 300°C'},
            {'label': 'CERTIFICATION', 'value': 'ISO/TS 16949'},
        ],
        'materials': [
            {'name': 'High-Strength Alloy Series', 'desc': 'Optimized for engine and transmission components with superior fatigue resistance.'},
            {'name': 'Thermal Management Materials', 'desc': 'Excellent heat dissipation for electric vehicle battery systems.'},
            {'name': 'Corrosion-Resistant Coatings', 'desc': 'Advanced protection for chassis and body structure components.'},
        ],
        'gallery': [
            '/media/scenarios/auto_1.jpg',
            '/media/scenarios/auto_2.jpg',
            '/media/scenarios/auto_3.jpg',
        ],
        'translations': {
            'en': {
                'title': 'Automotive Industry',
                'description': 'High-performance materials for automotive components, from engine parts to structural elements.'
            },
            'zh': {
                'title': '汽车工业',
                'description': '为汽车零部件提供高性能材料，从发动机零件到结构件。'
            },
            'vi': {
                'title': 'Công nghiệp ô tô',
                'description': 'Vật liệu hiệu suất cao cho các linh kiện ô tô, từ phụ tùng động cơ đến các bộ phận cấu trúc.'
            },
            'tl': {
                'title': 'Automotive Industry',
                'description': 'Mataas na performance na materyales para sa mga automotive components, mula sa engine parts hanggang sa structural elements.'
            },
        }
    },
    {
        'id': 3,
        'slug': 'electronics',
        'image': '/media/scenarios/electronics.jpg',
        'long_desc': 'Advanced materials for electronics and semiconductor applications, enabling miniaturization and enhanced thermal management.',
        'detail': 'As electronics continue to shrink while demanding higher performance, the materials used in semiconductor packaging and circuit boards become increasingly critical. Our specialized materials offer excellent thermal conductivity, electrical insulation, and dimensional stability. From smartphone components to high-power computing systems, our materials enable the next generation of electronic devices.',
        'key_facts': [
            {'label': 'INDUSTRY', 'value': 'Electronics & Semiconductor'},
            {'label': 'THERMAL CONDUCTIVITY', 'value': 'Up to 400 W/mK'},
            {'label': 'TOLERANCE', 'value': '±0.01mm'},
        ],
        'materials': [
            {'name': 'Ceramic Substrates', 'desc': 'High thermal conductivity and excellent electrical insulation for power modules.'},
            {'name': 'Semiconductor Packaging Materials', 'desc': 'Low-stress materials for advanced chip packaging and assembly.'},
            {'name': 'PCB Base Materials', 'desc': 'High-frequency laminates for 5G and high-speed digital applications.'},
        ],
        'gallery': [
            '/media/scenarios/elec_1.jpg',
            '/media/scenarios/elec_2.jpg',
            '/media/scenarios/elec_3.jpg',
        ],
        'translations': {
            'en': {
                'title': 'Electronics & Semiconductor',
                'description': 'Advanced materials enabling the next generation of electronic devices and semiconductor applications.'
            },
            'zh': {
                'title': '电子半导体',
                'description': '先进材料赋能新一代电子设备和半导体应用。'
            },
            'vi': {
                'title': 'Điện tử & Bán dẫn',
                'description': 'Vật liệu tiên tiến enabling thế hệ thiết bị điện tử và ứng dụng bán dẫn mới.'
            },
            'tl': {
                'title': 'Electronics & Semiconductor',
                'description': 'Advanced materials enabling ang next generation ng electronic devices at semiconductor applications.'
            },
        }
    },
    {
        'id': 4,
        'slug': 'aerospace',
        'image': '/media/scenarios/aerospace.jpg',
        'long_desc': 'Lightweight, high-strength materials designed for aerospace applications where performance and reliability are paramount.',
        'detail': 'Aerospace applications demand the ultimate in material performance—lightweight yet incredibly strong, able to withstand extreme temperature variations and harsh environmental conditions. Our aerospace-grade materials are used in aircraft structures, engine components, and satellite systems. Each batch undergoes rigorous testing to meet the most demanding aerospace specifications and certifications.',
        'key_facts': [
            {'label': 'INDUSTRY', 'value': 'Aerospace'},
            {'label': 'STRENGTH-TO-WEIGHT', 'value': 'Best-in-class'},
            {'label': 'CERTIFICATION', 'value': 'AS9100 & NADCAP'},
        ],
        'materials': [
            {'name': 'Aerospace-Grade Alloys', 'desc': 'Ultra-high strength-to-weight ratio for aircraft structural components.'},
            {'name': 'High-Temperature Superalloys', 'desc': 'Designed for turbine engines and exhaust systems operating above 1000°C.'},
            {'name': 'Composite Matrix Materials', 'desc': 'Advanced polymer and ceramic matrices for next-generation aircraft.'},
        ],
        'gallery': [
            '/media/scenarios/aero_1.jpg',
            '/media/scenarios/aero_2.jpg',
            '/media/scenarios/aero_3.jpg',
        ],
        'translations': {
            'en': {
                'title': 'Aerospace',
                'description': 'Mission-critical materials for aerospace and defense applications.'
            },
            'zh': {
                'title': '航空航天',
                'description': '航空航天和国防应用的关键任务材料。'
            },
            'vi': {
                'title': 'Hàng không vũ trụ',
                'description': 'Vật liệu quan trọng cho các ứng dụng hàng không vũ trụ và quốc phòng.'
            },
            'tl': {
                'title': 'Aerospace',
                'description': 'Mission-critical na materyales para sa aerospace at defense applications.'
            },
        }
    },
    {
        'id': 5,
        'slug': 'construction',
        'image': '/media/scenarios/construction.jpg',
        'long_desc': 'Durable materials for construction and infrastructure, built to withstand harsh environments and heavy loads.',
        'detail': 'Modern construction requires materials that combine durability, sustainability, and cost-effectiveness. Our construction-grade materials are engineered to withstand harsh environmental conditions including extreme weather, seismic activity, and corrosive atmospheres. From high-rise buildings to critical infrastructure projects, our materials provide the foundation for safe and long-lasting structures.',
        'key_facts': [
            {'label': 'INDUSTRY', 'value': 'Construction & Infrastructure'},
            {'label': 'DESIGN LIFE', 'value': '50+ years'},
            {'label': 'CORROSION RATING', 'value': 'C5 (Very High)'},
        ],
        'materials': [
            {'name': 'Structural Steel Series', 'desc': 'High-yield strength steel for seismic-resistant building frames.'},
            {'name': 'Weathering Alloys', 'desc': 'Self-protecting materials that eliminate need for coating maintenance.'},
            {'name': 'Architectural Composite Panels', 'desc': 'Lightweight, fire-resistant cladding for modern facades.'},
        ],
        'gallery': [
            '/media/scenarios/const_1.jpg',
            '/media/scenarios/const_2.jpg',
            '/media/scenarios/const_3.jpg',
        ],
        'translations': {
            'en': {
                'title': 'Construction & Infrastructure',
                'description': 'High-durability materials for modern construction and infrastructure projects.'
            },
            'zh': {
                'title': '建筑工程',
                'description': '用于现代建筑和基础设施项目的高耐用性材料。'
            },
            'vi': {
                'title': 'Xây dựng & Cơ sở hạ tầng',
                'description': 'Vật liệu độ bền cao cho các dự án xây dựng hiện đại và cơ sở hạ tầng.'
            },
            'tl': {
                'title': 'Construction & Infrastructure',
                'description': 'High-durability na materyales para sa modern construction at infrastructure projects.'
            },
        }
    },
]

def populate_scenarios():
    for data in scenarios_data:
        try:
            scenario = Scenario.objects.get(id=data['id'])
            print(f'Updating Scenario ID {data["id"]}...')
            
            # 更新基础字段
            scenario.slug = data['slug']
            scenario.long_desc = data['long_desc']
            scenario.detail = data['detail']
            scenario.key_facts = data['key_facts']
            scenario.materials = data['materials']
            scenario.gallery = data['gallery']
            # 注意：image 字段需要实际文件，这里先设置为空字符串
            scenario.save()
            
            # 创建或更新翻译
            for lang, trans in data['translations'].items():
                translation, created = ScenarioTranslation.objects.update_or_create(
                    scenario=scenario,
                    lang=lang,
                    defaults={
                        'title': trans['title'],
                        'description': trans['description'],
                    }
                )
                status = 'Created' if created else 'Updated'
                print(f'  {status} translation: {lang} - {trans["title"]}')
            
            print(f'  ✓ Scenario "{data["translations"]["en"]["title"]}" updated successfully!')
            print()
            
        except Scenario.DoesNotExist:
            print(f'Scenario with ID {data["id"]} does not exist, skipping...')
            print()
    
    print('=' * 60)
    print(f'Total scenarios in database: {Scenario.objects.count()}')
    print('Done!')

if __name__ == '__main__':
    populate_scenarios()
