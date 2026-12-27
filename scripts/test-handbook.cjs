const test = require('node:test');
const assert = require('node:assert/strict');
const bank = require('../site/bank.js');
const user = {id:49120153,login:'zpzz'};
const example = {q:'如何设计检索服务？',a:'步骤一\n步骤二\n\n</script>$&',b:'4 < 5',f:'追问？',g:'追问答案',type:'原理',j:1,star:true};
const ticket = {user,state:'open',number:42,updated_at:'2026-01-01T00:00:00Z',...bank.toIssue(example)};

test('round-trip markdown and Windows line endings',()=>{
  assert.deepEqual(bank.fromIssue({...ticket,body:ticket.body.replaceAll('\n','\r\n')},17),
    {...example,issue:42,updated:ticket.updated_at});
  const basic = {...example,b:'',f:'',g:''};
  assert.equal(bank.fromIssue({...ticket,...bank.toIssue(basic)},17).a,basic.a);
});
test('ignore other users, unrelated or closed issues, PRs and invalid metadata',()=>{
  for(const change of [{user:{...user,id:1}},{user:{...user,login:'guest'}},{state:'closed'},{pull_request:{}},
    {title:'normal issue'},{body:'broken'}, {body:'<!-- interview:v1 {x} -->'}, ...[{j:17},{type:'"><img>'},{g:''},{a:' '}].map(p=>bank.toIssue({...example,...p}))])
    assert.equal(bank.fromIssue({...ticket,...change},17),null);
});
test('list across pages and skip duplicates',async()=>{
  const found = await bank.list(async url=>{
    assert.ok(url.startsWith(bank.api+'/issues?state=open&creator=zpzz&'));
    return url.endsWith('page=1')?Array(100).fill(ticket):[{...ticket,number:44}];
  },17);
  assert.deepEqual(found.map(o=>o.issue),[42,44]);
});
