// The browser and the Pages builder share one allowlist and one issue format.
const QuestionBank = (() => {
  const owner = 'zpzz', ownerId = 49120153, repo = 'zpzz/meeting';
  const prefix = '[面试题] ';
  const types = ['原理','场景','设计','实操','口述','核验','模拟'];
  const parts = {a:'参考答案', b:'展开说明', f:'追问', g:'追问答案'};
  const limits = {q:180, a:20000, b:12000, f:500, g:10000};
  const owned = user => user?.id === ownerId && user.login === owner;
  const api = 'https://api.github.com/repos/' + repo;
  function check(o, topics) {
    if (!Number.isInteger(o.j) || o.j < 0 || o.j >= topics ||
        !types.includes(o.type) || typeof o.star !== 'boolean') return '请选择专题和题型。';
    for (const [key, max] of Object.entries(limits)) {
      const value = o[key];
      if (typeof value !== 'string' || value.length > max) return (parts[key] || '题目') + '最多 ' + max + ' 个字符。';
      if (value.includes('<!-- interview:')) return '正文中含有系统保留标记，请移除。';
    }
    if (!o.q.trim() || /[\r\n]/.test(o.q) || !o.a.trim()) return '请填写单行题目和参考答案。';
    if (!!o.f.trim() !== !!o.g.trim()) return '追问和追问答案需要一起填写，也可以都留空。';
    return '';
  }
  function toIssue(o) {
    const meta = JSON.stringify({j:o.j, type:o.type, star:o.star});
    let body = '<!-- interview:v1 ' + meta + ' -->';
    for (const [k, label] of Object.entries(parts)) {
      if (o[k]) body += '\n\n<!-- interview:' + k + ' -->\n## ' + label + '\n' + o[k];
    }
    return {title:prefix + o.q, body};
  }
  function fromIssue(issue, topics) {
    if (!owned(issue?.user) || issue.pull_request || issue.state !== 'open' ||
        !Number.isSafeInteger(issue.number) || issue.number <= 0 ||
        !issue.title?.startsWith(prefix) || !issue.body) return null;
    const lines = issue.body.replace(/\r\n?/g,'\n').trim().split(/\n\n<!-- interview:([abfg]) -->\n/);
    const meta = /^<!-- interview:v1 (\{[^\n]+\}) -->$/.exec(lines[0]);
    if (!meta) return null;
    let spec;
    try { spec = JSON.parse(meta[1]); } catch { return null; }
    const o = {issue:issue.number, updated:issue.updated_at, q:issue.title.slice(prefix.length).trim(),
      j:spec.j, type:spec.type, star:spec.star, a:'', b:'', f:'', g:''};
    for (let i=1; i<lines.length; i+=2) {
      const k = lines[i], heading = '## ' + parts[k] + '\n';
      if (o[k] || !lines[i+1]?.startsWith(heading)) return null;
      o[k] = lines[i+1].slice(heading.length).trim();
    }
    return check(o, topics) ? null : o;
  }
  // Use the same ordered, paginated list for a deployment and for the editor.
  async function list(read, topics) {
    const result = new Map();
    for (let page=1; ; page++) {
      const issues = await read(api + '/issues?state=open&creator=' + owner +
        '&sort=created&direction=asc&per_page=100&page=' + page);
      if (!Array.isArray(issues)) throw new Error('无法获取题库列表。');
      for (const issue of issues) {
        const item = fromIssue(issue, topics);
        if (item) result.set(item.issue, item);
      }
      if (issues.length < 100) return [...result.values()].sort((a,b)=>a.issue-b.issue);
    }
  }
  return {owner, repo, api, types, owned, check, toIssue, fromIssue, list};
})();
if (typeof module !== 'undefined') module.exports = QuestionBank;
