"""
迁移 AboutConfig 数据从旧格式到新格式
旧格式：每个字段一个记录 (intro_desc, mission, vision, ...)
新格式：5个记录 (intro, purpose, journey, capacity, team)，每个的 content 是 JSON
"""
import os
import sys
import django

# 设置 Django 环境
sys.path.append('/Users/mac/Desktop/WorkBuddy/Claw/jinyu2.0/backend')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from settings_app.models import AboutConfig

def migrate_about_data():
    print("开始迁移 AboutConfig 数据...")
    
    # 获取所有旧的 AboutConfig 记录
    all_records = AboutConfig.objects.all()
    print(f"找到 {all_records.count()} 条记录")
    
    # 构造新的数据结构
    intro_data = {}
    purpose_data = {}
    journey_data = []
    capacity_data = []
    team_data = []
    
    # 迁移数据
    for record in all_records:
        section = record.section
        content = record.content  # 直接使用 content
        
        # intro 相关
        if section == 'intro_desc':
            intro_data['intro_desc'] = content if isinstance(content, str) else ''
        elif section == 'export_countries' or section == 'export_markets':
            intro_data['export_countries'] = content if isinstance(content, str) else '50+'
        elif section == 'certification':
            intro_data['certification'] = content if isinstance(content, str) else 'ISO 9001:2015'
        elif section == 'factory_images':
            intro_data['factory_images'] = content if isinstance(content, list) else []
        
        # purpose 相关
        elif section == 'mission':
            purpose_data['mission'] = content if isinstance(content, str) else ''
        elif section == 'vision':
            purpose_data['vision'] = content if isinstance(content, str) else ''
        elif section == 'values':
            purpose_data['values'] = content if isinstance(content, str) else ''
        
        # journey 相关
        elif section == 'milestones':
            journey_data = content if isinstance(content, list) else []
        
        # capacity 相关
        elif section == 'capacity_cards':
            capacity_data = content if isinstance(content, list) else []
        
        # team 相关
        elif section == 'team_members':
            team_data = content if isinstance(content, list) else []
    
    # 保存新的数据结构
    intro_obj, _ = AboutConfig.objects.get_or_create(section='intro', defaults={'content': {}})
    intro_obj.content = intro_data
    intro_obj.save()
    print(f"✓ 已保存 intro 数据: intro_desc={'有' if intro_data.get('intro_desc') else '无'}, factory_images={len(intro_data.get('factory_images', []))}张")
    
    purpose_obj, _ = AboutConfig.objects.get_or_create(section='purpose', defaults={'content': {}})
    purpose_obj.content = purpose_data
    purpose_obj.save()
    print(f"✓ 已保存 purpose 数据: mission={'有' if purpose_data.get('mission') else '无'}, vision={'有' if purpose_data.get('vision') else '无'}, values={'有' if purpose_data.get('values') else '无'}")
    
    journey_obj, _ = AboutConfig.objects.get_or_create(section='journey', defaults={'content': []})
    journey_obj.content = journey_data
    journey_obj.save()
    print(f"✓ 已保存 journey 数据: {len(journey_data)} 个里程碑")
    
    capacity_obj, _ = AboutConfig.objects.get_or_create(section='capacity', defaults={'content': []})
    capacity_obj.content = capacity_data
    capacity_obj.save()
    print(f"✓ 已保存 capacity 数据: {len(capacity_data)} 个产能卡片")
    
    team_obj, _ = AboutConfig.objects.get_or_create(section='team', defaults={'content': []})
    team_obj.content = team_data
    team_obj.save()
    print(f"✓ 已保存 team 数据: {len(team_data)} 个团队成员")
    
    print("\n迁移完成！")

if __name__ == '__main__':
    migrate_about_data()
