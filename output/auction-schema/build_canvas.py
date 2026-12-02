from pathlib import Path
import json

root=Path(__file__).resolve().parent
data=json.loads((root/'auction-relationships.json').read_text(encoding='utf-8'))
template='''import { useState, useHostTheme, Stack, Row, Grid, H1, H2, H3, Button, TextInput, Checkbox, CollapsibleSection } from "cursor/canvas";

const data = __DATA__;
const tableMap = Object.fromEntries(data.tables.map(t=>[t.name,t]));
const positions: Record<string,{x:number,y:number}> = {};
Object.values(data.groups).forEach((items,col)=>items.forEach((name,row)=>{positions[name]={x:20+col*315,y:60+row*104};}));

export default function AuctionRelationships() {
  const theme=useHostTheme();
  const [selected,setSelected]=useState('sys_cars');
  const [tab,setTab]=useState('关系总览');
  const [query,setQuery]=useState('');
  const [logical,setLogical]=useState(false);
  const focus=tableMap[selected];
  const incoming=data.foreign.filter(f=>f.parent===selected);
  const outgoing=data.foreign.filter(f=>f.child===selected);
  const related=data.logical.filter(f=>f.child===selected||f.parent===selected);
  const border=`1px solid ${theme.stroke.tertiary}`;
  const body={fontSize:14,lineHeight:1.8,color:theme.text.primary,margin:'6px 0 12px'};
  const small={fontSize:12,lineHeight:1.7,color:theme.text.secondary};
  const panel={padding:16,background:theme.fill.quaternary,borderRadius:6};
  const edges=[...data.foreign.map(f=>({...f,inferred:false})),...(logical?data.logical.map((f,i)=>({...f,id:'logical-'+i,inferred:true})):[])];
  const searchTables=data.tables.filter(t=>(t.name+' '+t.label+' '+t.comment).toLowerCase().includes(query.toLowerCase()));
  function edgePath(edge:typeof edges[number]) {
    const a=positions[edge.child],b=positions[edge.parent];
    if(a.x===b.x){
      const startY=a.y>b.y?a.y:a.y+64;
      const endY=a.y>b.y?b.y+64:b.y;
      return `M ${a.x+140} ${startY} C ${a.x+300} ${startY}, ${b.x+300} ${endY}, ${b.x+140} ${endY}`;
    }
    const x1=a.x>b.x?a.x:a.x+280;
    const x2=a.x>b.x?b.x+280:b.x;
    const mx=(x1+x2)/2;
    return `M ${x1} ${a.y+32} C ${mx} ${a.y+32}, ${mx} ${b.y+32}, ${x2} ${b.y+32}`;
  }
  function showRelation(edge:typeof data.foreign[number]) {
    return <div key={edge.id} style={{borderBottom:border,padding:'10px 0'}}>
      <div style={{fontSize:13,fontWeight:600}}>{tableMap[edge.child].label} → {tableMap[edge.parent].label}</div>
      <div style={{...small,overflowWrap:'anywhere'}}>{edge.child} ({edge.childColumns.join(', ')}) → {edge.parent} ({edge.parentColumns.join(', ')})</div>
      <div style={small}>{edge.cardinality} · 子记录{edge.parentOptional?'允许不关联父记录':'必须关联父记录'} · 删除 {edge.deleteRule} · 更新 {edge.updateRule}</div>
      <div style={small}>{edge.id}{edge.note?' · '+edge.note:''}</div>
    </div>;
  }
  return <Stack gap={20} style={{padding:24,color:theme.text.primary,maxWidth:1500,margin:'0 auto'}}>
    <header><div style={small}>DBX 实时元数据 · auction · {data.date}</div><H1>auction 全库表关系</H1><p style={body}>{data.scope}</p></header>
    <Row gap={26} wrap>{[['实体表',data.counts.tables],['公开视图',data.counts.views],['外键约束',data.counts.foreignKeys],['候选逻辑关联',data.counts.logical]].map(([label,value])=><div key={label}><div style={{fontSize:23,fontWeight:600,color:theme.accent.primary}}>{value}</div><div style={small}>{label}</div></div>)}</Row>
    <section style={panel}><H2>发现 5 个失效公开视图</H2><p style={body}>视图定义引用 vehicle、vehicle_listing 等旧表名，当前库中不存在这些对象。另有旧字段和销售模式值需要核对，5 个视图都返回 MySQL 1356 警告。</p><Button variant="ghost" onClick={()=>setTab('视图与发现')}>查看依赖与问题</Button></section>
    <Row gap={8} wrap>{['关系总览','完整外键','逻辑关联','视图与发现','业务解读'].map(name=><Button key={name} variant={tab===name?'primary':'ghost'} onClick={()=>setTab(name)}>{name}</Button>)}</Row>

    {tab==='关系总览'&&<Stack gap={18}>
      <Row gap={14} wrap><TextInput value={query} onChange={setQuery} placeholder="搜索表名、中文用途" style={{minWidth:240}}/><Checkbox checked={logical} onChange={setLogical} label="图中显示候选逻辑关联"/></Row>
      <div style={{overflowX:'auto',border,padding:8}}>
        <svg width="1585" height="650" viewBox="0 0 1585 650" role="img" aria-label="auction 的21张实体表与34条外键关系，箭头从子表指向父表，点击节点高亮关联">
          <defs><marker id="auction-arrow" markerWidth="7" markerHeight="7" refX="6" refY="3.5" orient="auto"><path d="M 0 0 L 7 3.5 L 0 7" fill={theme.text.tertiary}/></marker></defs>
          {Object.keys(data.groups).map((g,i)=><text key={g} x={20+i*315} y={25} fill={theme.text.secondary} fontSize="14">{g}</text>)}
          {edges.map(e=>{
            const active=e.child===selected||e.parent===selected;
            return <path key={e.id} d={edgePath(e)} fill="none" stroke={active?theme.accent.primary:theme.stroke.secondary} strokeWidth={active?2:1} opacity={active?1:0.3} strokeDasharray={e.inferred?'6 4':undefined} markerEnd="url(#auction-arrow)"><title>{e.child} ({e.childColumns.join(', ')}) → {e.parent} ({e.parentColumns.join(', ')})</title></path>;
          })}
          {data.tables.map(t=>{
            const pos=positions[t.name];const active=t.name===selected;
            return <g key={t.name} transform={`translate(${pos.x},${pos.y})`} role="button" tabIndex={0} aria-label={'选择'+t.label} onClick={()=>setSelected(t.name)} onKeyDown={e=>{if(e.key==='Enter')setSelected(t.name);}} style={{cursor:'pointer'}}>
              <rect width="280" height="64" rx="5" fill={active?theme.fill.secondary:theme.bg.editor} stroke={active?theme.accent.primary:theme.stroke.secondary} strokeWidth={active?2:1}/>
              <text x="12" y="24" fill={theme.text.primary} fontSize="14" fontWeight="600">{t.label}</text>
              <text x="12" y="45" fill={theme.text.secondary} fontSize="10">{t.name}</text>
            </g>;
          })}
        </svg>
      </div>
      <p style={small}>箭头由子表指向被引用父表。实线为数据库外键，虚线为字段注释或命名推断。点击节点查看字段和约束，图可横向滚动。复合外键按一条约束统计。</p>
      <Row gap={6} wrap>{searchTables.map(t=><Button key={t.name} variant={t.name===selected?'primary':'ghost'} onClick={()=>setSelected(t.name)}>{t.label}</Button>)}</Row>
      <section><H2>{focus.label}</H2><p style={{...body,overflowWrap:'anywhere'}}>{focus.name} · {focus.comment}</p>
        {outgoing.length>0&&<section><H3>本表引用的父表</H3>{outgoing.map(showRelation)}</section>}
        {incoming.length>0&&<section style={{marginTop:18}}><H3>引用本表的子表</H3>{incoming.map(showRelation)}</section>}
        {related.length>0&&<CollapsibleSection title="候选逻辑关联" count={related.length}><p style={small}>这些关系未设置数据库外键，需应用代码确认。</p>{related.map((e,i)=><p key={i} style={body}>{e.child}.{e.childColumns.join(', ')} → {e.parent}.{e.parentColumns.join(', ')}<br/>{e.note}</p>)}</CollapsibleSection>}
      </section>
      <CollapsibleSection key={selected+'fields'} title="完整字段" count={focus.columns.length}>
        {focus.columns.map(c=><div key={c.COLUMN_NAME} style={{padding:'8px 0',borderBottom:border}}><div style={{fontSize:13,fontWeight:600}}>{c.COLUMN_NAME} {c.COLUMN_KEY==='PRI'?'· 主键':''}</div><div style={{...small,overflowWrap:'anywhere'}}>{c.COLUMN_TYPE} · {c.IS_NULLABLE==='YES'?'可空':'非空'}{c.EXTRA?' · '+c.EXTRA:''}</div><div style={small}>{c.COLUMN_COMMENT}</div></div>)}
      </CollapsibleSection>
      <CollapsibleSection key={selected+'index'} title="索引与唯一约束" count={focus.indexes.length}>
        {focus.indexes.map(i=><p key={i.name} style={{...body,overflowWrap:'anywhere'}}>{i.name} · {i.unique?'唯一':'普通'}<br/>({i.columns.join(', ')})</p>)}
      </CollapsibleSection>
      {focus.generated.length>0&&<CollapsibleSection key={selected+'generated'} title="生成列规则" count={focus.generated.length}>{focus.generated.map(c=><p key={c.COLUMN_NAME} style={{...body,overflowWrap:'anywhere'}}><strong>{c.COLUMN_NAME}</strong><br/>{c.GENERATION_EXPRESSION}</p>)}</CollapsibleSection>}
    </Stack>}

    {tab==='完整外键'&&<Stack gap={14}><H2>全部 34 条外键约束</H2><p style={body}>涉及 42 个子表字段。基数由外键和子表唯一索引共同推导，父表可以没有子记录。唯一约束表示“最多”，不会保证关联记录必然存在。</p>{data.foreign.map(showRelation)}</Stack>}
    {tab==='逻辑关联'&&<Stack gap={16}><H2>13 条候选逻辑关联</H2><p style={body}>按字段注释和命名推断。多态译文 target_id 另需通过 field_key 的业务映射确定目标。</p>{data.logical.map((e,i)=><div key={i} style={{borderBottom:border,padding:'10px 0'}}><div style={{fontSize:13,fontWeight:600}}>{tableMap[e.child].label} → {tableMap[e.parent].label}</div><p style={{...body,overflowWrap:'anywhere'}}>{e.child} ({e.childColumns.join(', ')}) → {e.parent} ({e.parentColumns.join(', ')})</p><p style={small}>{e.note}</p></div>)}</Stack>}
    {tab==='视图与发现'&&<Stack gap={22}>
      {data.findings.map(([title,text])=><section key={title}><H2>{title}</H2><p style={body}>{text}</p></section>)}
      <H2>全部视图依赖</H2>
      {data.views.map(v=><CollapsibleSection key={v.name} title={v.name}><p style={body}>{v.warning}</p><p style={body}>依赖对象　{v.dependencies.join('、')}</p><p style={body}>当前缺失　{v.missing.join('、')}</p><p style={small}>安全方式　{v.security}</p><pre style={{...small,padding:12,background:theme.fill.quaternary,whiteSpace:'pre-wrap',overflowWrap:'anywhere'}}>{v.definition}</pre></CollapsibleSection>)}
    </Stack>}
    {tab==='业务解读'&&<Stack gap={20}>{data.notes.map(([title,text])=><section key={title}><H2>{title}</H2><p style={body}>{text}</p></section>)}<section style={panel}><H2>按三条交易线阅读</H2><p style={body}>拍卖　客户 → 参拍保证金工单 → 车辆拍卖轮次 → 拍卖成交工单。</p><p style={body}>直售　客户 → 直售锁定金工单 → 直售车款工单 → 车辆。</p><p style={body}>询价　客户 → 询价工单 → 跟进员工／关闭员工 → 车辆。</p><p style={small}>以上为表间关联的阅读路径，状态迁移、积分扣减和事务顺序需结合应用代码确认。</p></section></Stack>}
    <footer style={{...small,borderTop:border,paddingTop:12}}>来源为 auction 实时元数据快照，采集于 {data.date}。共 262 个实体字段、98 个索引。触发器元数据未返回可见记录。所有关系推导均保留约束名称与字段映射。</footer>
  </Stack>;
}
'''
canvas=template.replace('__DATA__',json.dumps(data,ensure_ascii=False))
path=Path('C:/Users/EDY/.cursor/projects/d-demo-agent/canvases/auction-relationships.canvas.tsx')
path.write_text(canvas,encoding='utf-8')
print(path)
