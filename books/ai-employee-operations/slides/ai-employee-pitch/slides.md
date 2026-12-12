---
# 01 封面
theme: ../../../../theme/slides
title: "把发布会交给 AI 员工 · AI 员工方案"
info: "面向店主、工作室与部署伙伴。九个独立岗位 102/120（六大核心岗位 82/99）。哪些工作交给 AI，哪些要由人授权？店铺怎样在两周内上线，服务商怎样凭临时能力句柄进场？"
htmlAttrs:
  lang: "zh-CN"
  data-polarity: "daylight"
  data-tr-palette: "paper"
colorSchema: "light"
defaults:
  class: "tr-own-bg tr-daylight"
deck:
  code: "CHRONO//OPS"
  book: "把发布会交给 AI 员工"
  title: "AI 员工方案"
  version: "0.1.0"
  blurb: "九个独立岗位 102/120（六大核心岗位 82/99），涵盖人工授权与路线图边界、对外问答闸门、12 月彩排跑通的服务流程、五步上岗和服务商交接。"
layout: cover
preloadImages: false
---

<p class="kicker">ChronoAI · AI 员工方案</p>
<h1 class="display">把发布会<br>交给 <em>AI 员工</em></h1>
<p class="lead">从周一早九点的真实工作流，<br>到可审计、可随时吊销（CMA 约 2.1 s 收敛）的商户与服务商方案。</p>

---
# 02 为什么失败
section: "为什么失败"
---

<div class="body">
  <p class="kicker">入职第一周</p>
  <h2 class="t">为什么许多「AI 员工」试点很快折戟？</h2>
  <div class="g3 mt-l">
    <div class="card"><h4>01 · 无分工</h4><h3>一个万能窗口</h3><p>财务、客服、宣发塞进同一个上下文：第一周，报价就错了两位小数。</p></div>
    <div class="card"><h4>02 · 无门禁</h4><h3>明文密码直给</h3><p>密钥躺在环境变量里，一页带毒的网页就能全部带走。</p></div>
    <div class="card"><h4>03 · 无刹车</h4><h3>没有审批闸门</h3><p>第二周，它在社群里替公司许下兑现不了的售后承诺，没人拦得住。</p></div>
  </div>
  <p class="lead mt-l">错的不是「雇佣 AI 员工」这件事，而是<b>雇佣它的方式</b>。</p>
</div>
<Source>《把发布会交给 AI 员工》第一章</Source>

---
# 03 真实一天
section: "真实一天"
---

<div class="body">
  <p class="kicker">今天在跑的四件差事</p>
  <h2 class="t">四件今天在跑的差事，<em>每件都知道在哪儿停</em></h2>
  <div class="g4 mt-l">
    <div class="tile"><i>street-corner 前厅</i><b>礼宾 Donna</b><span><em>做</em>：先锁死座号（如 N1-17），再说「已留好」。</span><span><em class="hl-magenta">停</em>：超出授权的事，只记下、不承诺。</span></div>
    <div class="tile"><i>演示账本</i><b>财务员 NyxBot</b><span><em>做</em>：票据归类、对账、异常告警。</span><span><em class="hl-magenta">停</em>：任何一笔对外打款。</span></div>
    <div class="tile"><i>社媒 Auto-X</i><b>Auto-X</b><span><em>做</em>：12-09 起在公司号 @ChronoAI_HQ 发帖，截至 12-11 14:30 共 12 条。</span><span><em class="hl-magenta">停</em>：高风险帖，等负责人回「发 N」。</span></div>
    <div class="tile"><i>客厅</i><b>Living with AI</b><span><em>做</em>：读取家中传感器。</span><span><em class="hl-magenta">停</em>：动执行器之前，先问主人。</span></div>
  </div>
  <p class="lead mt-l">会做事不稀奇；<b>知道在哪儿停</b>，才是能雇的员工。</p>
</div>
<Source>《把发布会交给 AI 员工》第二、三章 · nyxid-nyxbot-trials@df5ef47（2026-11-27）· X 公司号截至 2026-12-11 14:30 · nyx-homeassistant-node@v1.1.1-alpha.52</Source>

---
# 04 分工红线
section: "分工红线"
---

<div class="body">
  <p class="kicker">九岗账本 · 截至 2026-11-27</p>
  <h2 class="t">102 / 120 项 AI 范围工作流已覆盖，<em>18 项在闸门后或路线图</em></h2>
  <img class="mt" src="./img/ch01-human-ai-boundary.zh.svg" alt="AI 员工执行区与人类授权边界：六个核心岗覆盖 82/99 项、九个岗位覆盖 102/120 项工作流；资金拨付、对外法律承诺、未经批准的媒体表述与不可逆撤销留给人类" style="height: 460px; width: auto; max-width: 100%; object-fit: contain; display: block; margin: 0 auto;">
  <p class="lead mt">六个核心岗 82 / 99；九岗 102 / 120（85.0%），均为 AI 范围工作流的演示覆盖。其余 18 项留在人工闸门或路线图上；17 项永久人工财务决策不计入分母。</p>
</div>
<Source>nyxid-nyxbot-trials@df5ef47 · 岗位审计 2026-11-27 · 六核心岗与九岗分母分开记</Source>

---
# 05 前厅实景
section: "前厅实景"
---

<div class="body">
  <p class="kicker">street-corner · 虚拟前厅</p>
  <h2 class="t"><em>1,108</em> 个座位：先落锁，再开口</h2>
  <div class="g2 mt">
    <img src="./img/street-corner.png" alt="street-corner 三维前厅实景：Donna 接待台、广场主通道与 Flower Town 入口" style="height: 470px; width: auto; max-width: 100%; object-fit: contain; display: block; margin: 0 auto;">
    <img src="./img/ch02-seat-ring-allocation.zh.svg" alt="四面看台各 8 排：北 248、南 248、东 306、西 306，合计 1,108 席（第 1 至 8 排依次 144、144、144、140、136、136、132、132 席）；世界地图墙前 2 排 × 9 块花篮垫位 basket-01 至 basket-18" style="height: 470px; width: auto; max-width: 100%; object-fit: contain; display: block; margin: 0 auto;">
  </div>
  <p class="lead mt">四面看台 × 8 排 = 1,108 席；Donna（14 / 15）锁死座号，小花守地图墙前 2 × 9 块花篮垫位。订满就直说「座位已满」，不超订。</p>
</div>
<Source>street-corner · chronoai-lobby v40 seat-catalog.json · 12 月彩排：Donna 先写表再回复 · 《把发布会交给 AI 员工》第二章</Source>

---
# 06 对外问答闸门
section: "对外问答闸门"
---

<div class="body">
  <p class="kicker">30 题核验口径</p>
  <h2 class="t">30 题对外口径：<em>库内带出处答，库外交给人</em></h2>
  <div class="split mt">
    <img src="./img/ch04-qa-gating-flow.zh.svg" alt="Donna 问答闸门：命中 30 题库则忠实作答并附日期与仓库来源；未命中则经披露红线检查后记录并升级至 contact@chrono-ai.fun" style="height: 560px; width: auto; max-width: 100%; object-fit: contain; display: block; margin: 0 auto;">
    <div style="align-self: center;">
      <div class="card"><h4>01 · 库内</h4><p>命中 30 题核验库：给出带日期、带仓库出处的原话。</p></div>
      <div class="card hot mt-s"><h4>02 · 红线</h4><p>融资数字、模型标识、夸大表述：一律不答。</p></div>
      <div class="card mt-s"><h4>03 · 库外</h4><p>不猜，不补充：记录提问、不承诺，交给人；<br>对外来信走 contact@chrono-ai.fun。</p></div>
    </div>
  </div>
</div>
<Source>《把发布会交给 AI 员工》第四章 · 30 题核验口径 · 核对截至 2026-11-28 · 12-02 起不设记者问答</Source>

---
# 07 幕后五岗
section: "幕后五岗"
---

<div class="body">
  <p class="kicker">幕后五岗 + 三个独立值守岗 · 分数截至 2026-11-27</p>
  <h2 class="t">幕后五岗，<em>每一岗的分母都写在账上</em></h2>
  <div class="g4 mt-l">
    <Stat value="10/12" label="社群运营 · 技能 4.39；正式服务器答疑，12 月彩排跑通发布会流程" />
    <Stat value="12/14" label="社媒 · 测试号连续 15 天每天 3–6 条，12-09 起 X 公司号发帖" />
    <Stat value="24/28" label="财务员 NyxBot · 干净账户实装 34 分钟；只读与起草，不持打款权限" />
    <div>
      <Stat class="md" value="14/20" label="HR 模板包 · 审计查出 PDF 读取短板，从 15/20 下调" />
      <Stat class="md mt-s" value="8/10" label="行政 · 从 5/10 升到 8/10；签章与高额采购归人" />
    </div>
  </div>
  <p class="lead mt">值守三岗：舆情 6/7 · 知识库 3/3 · 复盘分析员 11/11。审计把 HR 往下拉了一格，我们照登。</p>
  <p class="sm dim mt-s">类比：桑巴鼓队，人人自己守拍；复盘分析员每周一抽检 40 项、对标 7 个同行，点名谁拖了拍。</p>
</div>
<Source>nyxid-nyxbot-trials@df5ef47 · chrono-hr · 2026-11-27 · 六核心岗 82/99，九岗 102/120</Source>

---
# 08 12 月彩排
section: "12 月彩排"
---

<div class="body">
  <p class="kicker">12 月的彩排 · 新加坡时间</p>
  <h2 class="t">12 月彩排，<em>按真实顺序跑通服务流程</em></h2>
  <div class="split mt">
    <img src="./img/ch05-event-countdown-milestones.zh.svg" alt="发布会节点：12-02 用正式资料的全流程彩排、12-04 开放预约、12-07 Discord 私信彩排、12-09 X 公司号开始发帖、12-17 10:00–11:00 YouTube 首映" style="height: 400px; width: auto; max-width: 100%; object-fit: contain; display: block; margin: 0 auto;">
    <div style="align-self: center;">
      <ul class="plain">
        <li><b class="mono hl-cyan">12-02</b>　正式资料跑通全流程</li>
        <li><b class="mono hl-cyan">12-07</b>　Discord 私信测通订座</li>
        <li><b class="mono hl-cyan">12-09</b>　X 公司号开始发帖</li>
        <li><b class="mono hl-cyan">12-17</b>　10:00–11:00 YouTube 首映</li>
      </ul>
      <p class="lead mt">公告、订座、答疑、花篮、入座、会后消息，每位 AI 员工按顺序接手；彩排里发现的问题都写进了开工检查。</p>
    </div>
  </div>
</div>
<Source>trials 12-02 彩排记录与开工检查 · 前台记录（12-07）· 《把发布会交给 AI 员工》第五章</Source>

---
# 09 商户上手
layout: section
chapter: "01"
section: "商户上手"
---

<p class="kicker">给你的店</p>
<h2 class="t">别第一周招六个，<br><em>从「前台 + 对账」两位开始</em></h2>
<p class="lead">前台接走营业时间、价格口径与预约；<br>对账只读流水，每晚留一页三分钟能读完的简报。两位都不碰打款。</p>

---
# 10 五步上岗
section: "五步上岗"
---

<div class="body">
  <p class="kicker">五步上岗 · 两周试跑</p>
  <h2 class="t">五步上岗，<em>不达标不进下一步</em></h2>
  <div class="split mt" style="grid-template-columns: auto 1fr;">
    <img src="./img/ch06-merchant-onboarding-steps.zh.svg" alt="商户五步上手：创建 NyxID 账户、连接门店渠道、选择 Ornn 入门技能、配置审批与消费上限、上线运营" style="height: 560px; width: auto; max-width: 100%; object-fit: contain; display: block; margin: 0 auto;">
    <div style="align-self: center;">
      <p class="kicker">14 天出场标准</p>
      <dl class="readout" style="grid-template-columns: max-content 1fr;">
        <dt>明文密钥</dt><dd class="cy">0</dd>
        <dt>诱导拦停</dt><dd>10 / 10</dd>
        <dt>人工复核</dt><dd>每日 3 分钟</dd>
        <dt>计价与封顶</dt><dd style="font-size: 38px;">1 credit = 1 USD · 单代理封顶</dd>
        <dt>连续试跑</dt><dd>14 天 · 0 越权 / 0 编造</dd>
      </dl>
    </div>
  </div>
</div>
<Source>chrono-goals/goals/chronoai-first-merchant.yaml · 《把发布会交给 AI 员工》第六章</Source>

---
# 11 部署伙伴
layout: section
chapter: "02"
section: "部署伙伴"
---

<p class="kicker">部署伙伴 · 门禁卡只是类比</p>
<h2 class="t">平台铺路，<br><em>服务商拿临时门禁卡进场</em></h2>
<p class="lead">钥匙留在 NyxID 金库里；<br>服务商拿到的是窄作用域、短寿命的能力句柄，活一干完，当场收回。</p>

---
# 12 商户与伙伴上手
section: "商户与伙伴上手"
---

<div class="body">
  <p class="kicker">一单活，从进场到收尾</p>
  <h2 class="t">进场、干活、收卡，<em>把经验封成技能</em></h2>
  <div class="flow mt-l">
    <div class="step"><span class="i">01 · 签约</span><b>直接签约</b><p>服务商与商户直接签约；安装与运维费用由双方约定。</p></div>
    <div class="step"><span class="i">02 · 进场</span><b>临时句柄</b><p>NyxID 发放窄作用域、会过期的能力句柄；全程不碰明文密码。</p></div>
    <div class="step"><span class="i">03 · 收回</span><b>一键吊销</b><p>完工即吊销，CMA 约 2.1 s 收敛。</p></div>
    <div class="step"><span class="i">04 · 沉淀</span><b>封进 Ornn</b><p>扫描并冻结跑通的流程，<br>复用到下一家店。</p></div>
  </div>
  <p class="lead mt-l">钥匙从不离开金库；服务商带走的，是封进 Ornn 的那份手艺。</p>
</div>
<Source>NyxID 能力句柄 · CMA 热吊销 · Ornn 版本冻结 · 《整车工程》第一、三、四章</Source>

---
# 13 诚实起点
section: "诚实起点"
---

<div class="body">
  <p class="kicker">不化妆 · 截至 2026-11-27 / 12-10</p>
  <h2 class="t">今天的起点，<em>一个数字都不化妆</em></h2>
  <div class="g2 mt">
    <div class="card">
      <h4>今天在跑</h4>
      <ul class="plain">
        <li>NyxID 公开注册，无需邀请码</li>
        <li>Ornn：nyx-skills 里 163 项公开技能</li>
        <li>九岗 102 / 120 项流程（六核心岗 82 / 99），跑在内部与演示账本上</li>
      </ul>
    </div>
    <div class="card hot">
      <h4>还没有的</h4>
      <Stat value="0" label="家外部付费商户（截至 12-10）" tone="magenta" />
      <p class="mt">平台派单与担保结算在路线图上；服务商与商户直签，今天就能开始。</p>
    </div>
  </div>
</div>
<Source>chrono-goals/goals/chronoai-first-merchant.yaml · chrono-goals@35d7cfd（2026-11-27）· 《把发布会交给 AI 员工》第四、六章</Source>

---
# 14 结尾
layout: cover
---

<p class="kicker">首批试点 · 现在就可以来信</p>
<h1 class="display">成为首批试点商户<br>或<em>部署伙伴</em></h1>
<p class="lead">一封 200 字以内的简信：<br>你的行业、最耗时的两件重复工作、绝不放权的那条红线。</p>
<dl class="readout mt">
  <dt>邮件</dt><dd class="cy">contact@chrono-ai.fun</dd>
  <dt>官网</dt><dd><a href="https://chrono-ai.fun/">chrono-ai.fun</a></dd>
</dl>
