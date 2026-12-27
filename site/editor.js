(() => {
  'use strict';
  const bank = QuestionBank, form = $('questionForm'), dialog = $('editor');
  const draftKey = 'meeting:author:draft:v1';
  const fields = ['q','a','b','f','g'];
  const field = k => $('e' + k.toUpperCase());
  let token = '', current = null, busy = false;
  DB.forEach((topic, i) => $('eTopic').add(new Option(topic.name, i)));
  bank.types.forEach(t => $('eType').add(new Option(t, t)));

  function data() {
    const item = {j:Number($('eTopic').value),type:$('eType').value,star:$('eStar').checked};
    for (const k of fields) item[k] = field(k).value.trim();
    return item;
  }
  function writeFields(item) {
    $('eTopic').value = String(item.j);
    $('eType').value = item.type;
    $('eStar').checked = !!item.star;
    fields.forEach(k => field(k).value = item[k] || '');
    $('moreFields').open = !!(item.b || item.f || item.g);
  }
  function blank() { return {j:typeof mode==='number'?mode:0, type:'原理'}; }
  function draft(message='') {
    $('draftStatus').textContent = message;
    $('clearDraft').hidden = !message;
  }
  function discard() {
    try { localStorage.removeItem(draftKey); } catch {}
    draft();
  }
  function containsCredential(item) {
    const text = fields.map(k=>item[k]).join('\n');
    const input = $('access').value.trim();
    return /github_pat_|gh[pousr]_[A-Za-z0-9]{20,}/i.test(text) ||
      (token && text.includes(token)) || (input.length>=12 && text.includes(input));
  }
  function saveDraft(event) {
    if (current || event.target === $('access')) return;
    const item = data();
    if (!fields.some(k=>item[k])) return discard();
    if (containsCredential(item)) return draft('含疑似令牌，已暂停保存');
    try {
      localStorage.setItem(draftKey,JSON.stringify(item));
      draft('草稿已存本机');
    } catch { draft('草稿未能保存'); }
  }
  function problem(message='') {
    $('formError').textContent = message;
    $('formError').hidden = !message;
    if (message) $('formError').scrollIntoView({block:'nearest'});
  }
  function openEditor(item=null) {
    if (busy) return;
    document.body.classList.remove('drawer');
    current = item;
    draft();
    let saved;
    if (!current) {
      try {
        saved = JSON.parse(localStorage.getItem(draftKey));
        if (saved && DB[saved.j] && bank.types.includes(saved.type)) draft('已恢复本机草稿');
        else saved = null;
      } catch {}
    }
    writeFields(item || saved || blank());
    $('editTitle').textContent = item ? '管理面试题 · Q' + pad(item.id,3) : '新增面试题';
    $('publish').textContent = item ? '保存修改' : '直接发布';
    $('retire').hidden = !item;
    $('access').value = '';
    $('authHelp').open = false;
    problem();
    dialog.showModal();
    dialog.scrollTop=0;
    $('eQ').focus({preventScroll:true});
  }
  function auth() {
    $('authState').textContent = token ? '已验证 · zpzz' : '仅站长 zpzz 可发布';
    $('signOut').hidden = !token;
    $('authFields').hidden = !!token;
    $('access').value = '';
  }
  function signOut() { token = ''; auth(); }
  function lock(value) {
    busy = value;
    for (const key of ['fields','editorClose','cancelEdit','publish','retire','clearDraft']) $(key).disabled = value;
    form.setAttribute('aria-busy',String(value));
  }
  async function request(url, method='GET', body, credential=token) {
    const headers = {Accept:'application/vnd.github+json','X-GitHub-Api-Version':'2022-11-28'};
    if (credential) headers.Authorization = 'Bearer ' + credential;
    if (body) headers['Content-Type']='application/json';
    let response;
    try {
      response = await fetch(url,{
        method, headers, body:body && JSON.stringify(body), cache:'no-store', credentials:'omit',
        redirect:'error', referrerPolicy:'no-referrer', signal:AbortSignal.timeout(20000)
      });
    } catch {
      throw new Error(method==='GET' ? '无法连接 GitHub，请检查网络后重试。' :
        '未收到 GitHub 的确认。请先同步最新题库，确认是否已保存后再重试。');
    }
    if (!response.ok) {
      if (response.status===401) { signOut(); throw new Error('令牌无效或已过期，请重新验证。'); }
      if (response.status===429 || response.headers.get('x-ratelimit-remaining')==='0')
        throw new Error('GitHub 请求次数已达上限，请稍后再试。');
      if ([403,404].includes(response.status)) throw new Error('无法访问题库。请确认令牌已选择 zpzz/meeting，并授予 Issues 读写权限。');
      if (response.status===422) throw new Error('GitHub 未接受这道题，请检查题目和答案的长度后再试。');
      throw new Error('GitHub 暂时无法完成操作（' + response.status + '）。请稍后重试。');
    }
    return response.json();
  }
  async function verify() {
    if (token) return;
    if (location.origin!=='https://zpzz.github.io' || !location.pathname.startsWith('/meeting/'))
      throw new Error('请在 https://zpzz.github.io/meeting/ 正式网站上验证和发布。');
    const candidate = $('access').value.trim();
    $('access').value = '';
    if (!candidate.startsWith('github_pat_')) {
      $('authHelp').open = true;
      throw new Error('请先按说明填写 GitHub 精细授权令牌，仅限站长 zpzz。');
    }
    const identity = await request('https://api.github.com/user','GET',null,candidate);
    if (!bank.owned(identity)) throw new Error('账号不匹配。只有 zpzz 可以发布和管理题目。');
    token = candidate;
    auth();
  }
  async function perform(task) {
    if (busy) return;
    lock(true);
    problem();
    try { await task(); } catch (e) { problem(e.message); }
    finally { lock(false); }
  }
  function install(list, selected=0) {
    additions = list;
    rebuildQuestions();
    refreshOverview();
    stop();
    mode='published'; filter='全部'; kw=$('find').value='';
    opened.clear();
    if (selected) opened.add(base.length + selected);
    jump();
    if (selected) $('q'+(base.length+selected))?.scrollIntoView({behavior:'instant',block:'start'});
  }
  function validate(item) {
    const why = bank.check(item,DB.length);
    if (why) { if (!!item.f !== !!item.g) $('moreFields').open = true; throw new Error(why); }
    if (containsCredential(item))
      throw new Error('题目中可能包含访问令牌，请移除后再发布。');
  }
  async function publish(retiring) {
    const item = data(), editing = current;
    if (!retiring) validate(item);
    await verify();
    const fresh = await bank.list(request,DB.length);
    const existing = editing && fresh.find(o=>o.issue===editing.issue);
    if (editing && (!existing || existing.updated !== editing.updated))
      throw new Error('原题已在其他设备上修改或下架。请复制本次修改，关闭窗口并同步最新题库。');
    if (!retiring && [...base,...fresh].some(o=>(!editing || o.issue!==editing.issue) &&
          o.q.trim().toLowerCase()===item.q.toLowerCase()))
      throw new Error('已有同名题目。请先同步最新题库，或为这道题换一个标题。');
    const url = bank.api+'/issues'+(editing?'/'+editing.issue:'');
    const result = await request(url, editing?'PATCH':'POST',retiring?{state:'closed'}:bank.toIssue(item));
    const next = fresh.filter(o=>o.issue!==editing?.issue);
    if (!retiring) {
      const updated = bank.fromIssue(result,DB.length);
      if (!updated) throw new Error('GitHub 已收到提交，但题目格式异常。请检查 GitHub Issues，避免重复提交。');
      next.push(updated);
    }
    if (!editing) discard();
    dialog.close();
    install(next.sort((a,b)=>a.issue-b.issue),retiring?0:result.number);
    toast((retiring?'已下架':editing?'修改已提交':'新题已提交')+'，其他设备可点「同步最新」立即查看');
  }
  async function publishedSnapshot() {
    const response = await fetch('./questions.json?ts='+Date.now(),{
      cache:'no-store', credentials:'omit', redirect:'error', signal:AbortSignal.timeout(10000)
    });
    if (!response.ok) throw new Error('暂时无法同步，已保留当前题库。');
    const list = await response.json();
    if (!Array.isArray(list)) throw new Error('题库格式异常，已保留当前题库。');
    return list.map(item=>{
      if (bank.check(item,DB.length) || !Number.isSafeInteger(item.issue) || item.issue<=0)
        throw new Error('题目格式异常，已保留当前题库。');
      const {q,a,b,f,g,j,type,star,issue,updated} = item;
      return {q,a,b,f,g,j,type,star,issue,updated};
    });
  }
  async function refresh(button) {
    if (busy) return;
    busy = true; button.disabled = true; button.textContent = '同步中…';
    try {
      let items, fallback=false;
      try { items = await bank.list(request,DB.length); }
      catch (e) {
        if (location.protocol!=='https:') throw e;
        items = await publishedSnapshot();
        fallback = true;
      }
      if (mode==='published' && button.isConnected) {
        install(items);
        toast(fallback?'已同步网站发布版，新提交的题目可能稍后显示':'已同步，新增题库共 '+items.length+' 道题');
      }
    } catch (e) { toast(e.message); }
    finally { busy=false;button.disabled=false;button.textContent='同步最新'; }
  }
  $('addQuestion').onclick = () => openEditor();
  document.addEventListener('click', e => {
    const button = e.target.closest('[data-act]');
    if (!button) return;
    const {act,x} = button.dataset;
    if (act==='editPublished') openEditor(byId.get(+x));
    if (act==='addPublished') openEditor();
    if (act==='syncPublished') refresh(button);
  });
  form.addEventListener('input',saveDraft);
  form.onsubmit = event => { event.preventDefault(); perform(()=>publish(false)); };
  $('verify').onclick = () => perform(verify);
  $('access').onkeydown = event => {
    if (event.key==='Enter') { event.preventDefault(); perform(verify); }
  };
  $('signOut').onclick = () => { signOut();problem(); };
  $('retire').onclick = () => {
    if (current && confirm('确认从公开题库下架这道题？对应的 GitHub Issue 会关闭，历史内容仍公开。'))
      perform(()=>publish(true));
  };
  $('clearDraft').onclick = () => {
    if (!confirm('清空本机保存的这道题目草稿？')) return;
    discard();writeFields(blank());problem();$('eQ').focus();
  };
  $('editorClose').onclick = $('cancelEdit').onclick = () => dialog.close();
  dialog.oncancel = event => { if (busy) event.preventDefault(); };
  dialog.onclose = () => { $('access').value=''; };
  window.addEventListener('pagehide',signOut);
})();
