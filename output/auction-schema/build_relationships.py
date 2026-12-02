from pathlib import Path
from collections import defaultdict
import json
import re

ROOT=Path(__file__).resolve().parent
def load(name):
    result=json.loads((ROOT/(name+'.json')).read_text(encoding='utf-8'))['structuredContent']['result']
    assert len(result['rows'])<1000, 'Metadata pagination required'
    return [dict(zip(result['columns'],row)) for row in result['rows']]

tables=load('tables');columns=load('columns');keys=load('keys');indexes=load('indexes');rules=load('rules');views=load('views');generated=load('generated')
groups={
 '用户与员工':['auction_users','sys_users','invite_history','member_points_adjustment_history'],
 '车辆主档与附件':['sys_cars','sys_car_images','sys_car_inspection_reports','sys_car_damages','sys_car_translations'],
 '基础字典':['sys_countries','sys_car_brands','sys_car_manufacturers','sys_car_damage_types'],
 '销售与轮次':['sys_car_sales','sys_car_auction_settings','sys_car_fees'],
 '业务工单':['marketplace_auction_work_orders','marketplace_auction_trade_work_orders','marketplace_fixed_price_deposit_work_orders','marketplace_fixed_price_work_orders','marketplace_inquiry_work_orders'],
}
names={
 'auction_users':'网站客户','sys_users':'企业员工','invite_history':'邀请记录','member_points_adjustment_history':'积分人工调整记录',
 'sys_cars':'车辆主档','sys_car_images':'车辆图片','sys_car_inspection_reports':'检测报告','sys_car_damages':'车辆损伤关联','sys_car_translations':'车辆公开内容译文',
 'sys_countries':'国家地区','sys_car_brands':'汽车品牌','sys_car_manufacturers':'汽车制造商','sys_car_damage_types':'损伤类型',
 'sys_car_sales':'当前销售配置','sys_car_auction_settings':'拍卖轮次','sys_car_fees':'公开费用',
 'marketplace_auction_work_orders':'参拍保证金工单','marketplace_auction_trade_work_orders':'拍卖成交工单','marketplace_fixed_price_deposit_work_orders':'直售锁定金工单','marketplace_fixed_price_work_orders':'直售车款工单','marketplace_inquiry_work_orders':'询价跟进工单',
}
idx_groups=defaultdict(list)
for row in indexes:idx_groups[(row['TABLE_NAME'],row['INDEX_NAME'])].append(row)
unique={}
for table in names:
    unique[table]=[{'name':name,'columns':[r['COLUMN_NAME'] for r in sorted(rows,key=lambda r:int(r['SEQ_IN_INDEX']))]} for (t,name),rows in idx_groups.items() if t==table and rows[0]['NON_UNIQUE']=='0']
fk_groups=defaultdict(list)
for row in keys:
    if row['REFERENCED_TABLE_NAME']:fk_groups[(row['TABLE_NAME'],row['CONSTRAINT_NAME'])].append(row)
foreign=[]
for (child,constraint),parts in fk_groups.items():
    parts.sort(key=lambda p:int(p['ORDINAL_POSITION']))
    parent=parts[0]['REFERENCED_TABLE_NAME']; child_cols=[p['COLUMN_NAME'] for p in parts]
    at_most_one=any(set(index['columns']).issubset(child_cols) for index in unique[child])
    nullable=any(c['IS_NULLABLE']=='YES' for c in columns if c['TABLE_NAME']==child and c['COLUMN_NAME'] in child_cols)
    rule=next(r for r in rules if r['TABLE_NAME']==child and r['CONSTRAINT_NAME']==constraint)
    foreign.append(dict(id=constraint,child=child,parent=parent,childColumns=child_cols,parentColumns=[p['REFERENCED_COLUMN_NAME'] for p in parts],cardinality='父记录 → 0..1 子记录' if at_most_one else '父记录 → 0..N 子记录',parentOptional=nullable,deleteRule=rule['DELETE_RULE'],updateRule=rule['UPDATE_RULE'],evidence='数据库外键',note='复合外键，字段须成组匹配' if len(parts)>1 else ''))
logical=[
 dict(child='auction_users',childColumns=['user_country_code'],parent='sys_countries',parentColumns=['country_code_alpha3'],note='字段注释明确指向国家三字码，数据库未设置外键。'),
 dict(child='invite_history',childColumns=['invite_user_id'],parent='auction_users',parentColumns=['user_id'],note='被邀请用户。invite_user_id 有唯一索引，每位被邀请用户最多一条记录；可为空。'),
 dict(child='invite_history',childColumns=['invite_user_code'],parent='auction_users',parentColumns=['user_invite_code'],note='根据邀请码字段推断邀请人，需业务代码确认；字段长度不同，匹配还需检查排序规则。'),
]
audit={
 'sys_cars':['created_by','updated_by'], 'sys_car_sales':['created_by','updated_by'],
 'sys_car_auction_settings':['updated_by'], 'sys_car_fees':['created_by','updated_by'],
 'sys_car_images':['created_by'], 'sys_car_inspection_reports':['created_by'], 'sys_car_translations':['updated_by'],
}
for table,fields in audit.items():
    for field in fields:
        logical.append(dict(child=table,childColumns=[field],parent='sys_users',parentColumns=['sys_user_id'],note='后台操作人逻辑关联，由字段注释及账号体系推断，需应用校验；未设置外键。'))

view_items=[]
all_names={t['TABLE_NAME'] for t in tables}
for v in views:
    deps=sorted(set(re.findall(r'`auction`\.`([^`]+)`',v['VIEW_DEFINITION'] or '')))
    view_items.append(dict(name=v['TABLE_NAME'],definition=v['VIEW_DEFINITION'],dependencies=deps,missing=[x for x in deps if x not in all_names],security=v['SECURITY_TYPE'],warning='MySQL 1356，定义存在旧表依赖；依赖表重建后仍需核对字段、业务条件和 DEFINER 权限。'))
table_items=[]
for t in tables:
    if t['TABLE_TYPE']!='BASE TABLE':continue
    name=t['TABLE_NAME']
    table_items.append(dict(name=name,label=names[name],group=next(g for g,items in groups.items() if name in items),comment=t['TABLE_COMMENT'],columns=[c for c in columns if c['TABLE_NAME']==name],unique=unique[name],indexes=[dict(name=n,unique=rows[0]['NON_UNIQUE']=='0',columns=[r['COLUMN_NAME'] for r in sorted(rows,key=lambda r:int(r['SEQ_IN_INDEX']))]) for (tn,n),rows in idx_groups.items() if tn==name],generated=[g for g in generated if g['TABLE_NAME']==name]))

notes=[
 ['车辆是业务中心','sys_cars 承载车辆主档，销售配置、图片、检测、损伤、译文以及各类工单均围绕车辆 ID 关联。sys_car_sales 的 car_id 同时是主键和外键，因此每车最多一份当前销售配置。'],
 ['拍卖轮次与保证金归属','参拍工单使用 (auction_session_id, car_id) 对应轮次，拍卖成交工单还通过 (deposit_work_order_id, user_id, car_id, auction_session_id) 指向同一份参拍保证金单，约束工单、用户、车辆与轮次一致。保证金状态及谁是获胜用户仍需要业务逻辑校验。'],
 ['拍卖成交一轮一单','marketplace_auction_trade_work_orders.auction_session_id 唯一，因此每轮最多一张成交工单。sys_car_auction_settings 用生成列 active_car_id 唯一限制每车最多一个生效轮次。'],
 ['直售锁定金与车款工单','直售车款通过 (deposit_work_order_id, user_id, car_id) 复合外键关联锁定金单，同时 deposit_work_order_id 单列唯一，每张锁定金单最多对应一张车款单。MEMBER_DEPOSIT 与 POINTS_GUARANTEE 的结算规则以字段注释和应用逻辑为准。'],
 ['活动状态下的唯一性','多表使用 CASE 生成列加 UNIQUE，在指定状态下限制活跃工单、锁定车辆或已成交车辆。该约束在各自表内成立，跨销售方式与跨表状态一致性还需事务及业务校验。'],
 ['车辆损伤是多对多','sys_car_damages 连接车辆与损伤类型，(car_id, damage_type_id) 唯一，同车同类型损伤最多一条。'],
 ['主图和当前报告是至多一条','cover_car_id 与 current_car_id 的生成列唯一约束保证每车至多一张主图、至多一份当前报告，并不强制每车一定存在主图或当前报告。'],
 ['两类用户分工','auction_users 是网站客户，sys_users 是企业员工。工单中的 user_id 指向客户，processed_by、expired_by、assigned_staff_id、closed_by 等员工字段有相应外键；车辆维护人员字段多为应用逻辑关联。'],
 ['翻译目标是多态关系','sys_car_translations.car_id 有车辆外键；target_id 按 field_key 指向车辆或子项，当前字段结构无法唯一确定其目标表，需要应用层白名单及归属检查。四字段唯一索引限制同车、同目标、同字段、同语言只保留一条。'],
 ['费用挂在销售配置上','sys_car_fees.car_id 的真实外键目标是 sys_car_sales.car_id。拍卖轮次的 (car_id, currency_code) 也通过复合外键对应销售配置，约束两者币种一致。'],
 ['删除与更新规则','34 条外键中，品牌和制造商关联国家的两条使用 UPDATE CASCADE / DELETE SET NULL；其余 32 条均为 NO ACTION。删除被引用的车辆、客户或工单通常会受到约束。'],
]
findings=[
 ['5 个公开视图存在失效依赖','定义仍引用 vehicle、vehicle_listing、vehicle_brand 等旧表名，这些对象不在当前 auction 表清单中。5 个视图均报告 1356，公开查询链路需修复。'],
 ['修复视图需要核对字段和销售模式','主视图包含 direct_price_type、publication_status 及 DIRECT 条件；当前销售表采用 publish_status、FIXEDPRICE，且没有 direct_price_type。图片视图还引用 mime_type、width_px、height_px，当前图片表未包含这些列。不能仅替换表名。'],
 ['未设外键的关联需要应用保证','邀请关系、客户国家、部分员工审计字段以及译文 target_id 依赖应用层校验。本报告已列出 13 条候选逻辑关联，均标明证据。'],
 ['表清单未显示竞价明细和完整积分流水','当前元数据未见独立的出价记录、通用积分充值或全量交易流水表。相关事实可能在外部系统或应用其他存储，现有 member_points_adjustment_history 的注释只覆盖人工调整。'],
]
data=dict(database='auction',date='2026-11-27',connectionLabel='已验证的远程 MySQL 连接',scope='实时读取 information_schema 表、字段、索引、外键、生成列、视图及可见触发器元数据。实体关系以约束为准，候选逻辑关系依据字段注释和命名推断。未据此验证应用事务和实际业务数据。',tables=table_items,foreign=foreign,logical=logical,views=view_items,notes=notes,findings=findings,counts=dict(tables=len(table_items),views=len(views),foreignKeys=len(foreign),foreignColumns=sum(len(f['childColumns']) for f in foreign),logical=len(logical),columns=sum(len(t['columns']) for t in table_items),indexes=len(idx_groups)),groups=groups)
(ROOT/'auction-relationships.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')

# Mermaid ER source retains every physical foreign-key constraint.
lines=['erDiagram']
for t in table_items:
    lines.append('    '+t['name']+' {')
    fk_cols={c for f in foreign if f['child']==t['name'] for c in f['childColumns']}
    for c in t['columns']:
        dtype=re.sub('[^a-zA-Z0-9_]','_',c['COLUMN_TYPE'].split('(')[0]).strip('_')
        marker=' PK' if c['COLUMN_KEY']=='PRI' else (' FK' if c['COLUMN_NAME'] in fk_cols else '')
        lines.append('        '+dtype+' '+c['COLUMN_NAME']+marker)
    lines.append('    }')
for f in foreign:
    left='o|' if f['parentOptional'] else '||'
    right='o|' if '0..1' in f['cardinality'] else 'o{'
    lines.append('    '+f['parent']+' '+left+'--'+right+' '+f['child']+' : "'+f['id']+'"')
(ROOT/'auction-ER.mmd').write_text('\n'.join(lines),encoding='utf-8')
print(json.dumps(data['counts'],ensure_ascii=False))
