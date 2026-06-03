# 知识星图 — 界面重设计文档

## 概述

基于 Vue3 + ElementPlus + Three.js + FastAPI + MySQL 的学术论文知识管理平台，本次重设计聚焦极简现代风格，提升视觉品质和交互体验。

## 设计系统

### 配色
- 主背景：暖白 `#faf8f5` / 纯白 `#fff`
- 文字：深灰 `#2c2416` / 正文 `#6b5f4a` / 辅助 `#8c7a5a`
- 强调色：墨绿 `#3d6b4f` / 浅绿 `#5b8c5a` / `#8ab88a`
- 警告/高亮：金 `#e6a23c`
- 边框/分割：`#e8e4dc`
- 标签底色：`#f0ebe0`

### 排版
- 字体：系统无衬线字体（PingFang SC / Microsoft YaHei / Helvetica）
- 标题：26px 粗体 / 16px 中粗 / 14px 常规
- 正文：12-14px，行高 1.6-1.85

### 布局
- 全局：左侧图标导航栏（56px 宽，悬停展开名称）
- 内容区：顶部无标题栏，直接全宽内容
- 图标导航项：星图、论文、学科、统计、我的、登录按钮

## 页面设计

### 1. 首页 — 3D 关系图谱 (`/`)
- Three.js 渲染 3D 力导向空间图
- 论文节点：球体，颜色=学科，大小=重要度，位置=动态力导向
- 连线显示关联类型：实线=引用、虚线=共引、点线=同关键词
- 左侧 200px 筛选面板（学科多选、年份范围、关联类型、重要度）
- 交互：
  - 悬浮：节点放大发光 + 关联连线高亮 + 无关节点淡出 + 自动追焦
  - 点击：图谱左缩，右侧滑入详情面板（关联论文列表、快捷收藏/跳转）
  - 搜索：顶栏输入即搜、下拉建议、匹配节点脉冲闪烁、上下键切换
  - 拖拽：3D 节点可拖拽移动，Pin 固定，释放后自动平衡
  - 粒子：连线粒子流动动画，方向=引用方向，颜色=关联类型
  - 时间轴：底部年份滑块，播放按钮，论文按时间逐批出现
  - 筛选动画：条件变更时节点平滑淡入淡出
- 右上角统计卡片（可见节点数、关联连线数）
- 右下角视角控件（旋转/缩放/重置）

### 2. 论文广场 (`/papers`)
- 瀑布流 3 列卡片布局（CSS columns）
- 顶部增强筛选栏：
  - 搜索框（标题/作者/摘要）
  - 学科多选 Chip（可添加/删除）
  - 年份范围选择器
  - 重要度过滤（≥N★）
  - 排序下拉（最新/重要度/引用数）
  - 清除全部筛选
  - 筛选摘要行：当前条件 → 结果数量
- 卡片内容：学科标签 + 星级 + 标题 + 作者·年份 + 摘要（自适应高度）+ 关键词 tag 列表
- 分页：底部居中圆角按钮组

### 3. 论文详情 (`/papers/:id`)
- 顶栏：← 返回按钮 + 收藏/编辑/删除操作按钮
- 内容区居中阅读排版（max-width 720px）
- 元信息行：学科标签 + 星级 + 年份
- 标题 26px 粗体
- 作者列表
- 关键词圆角 tag 列表
- 分割线
- 摘要（14px，行高 1.85）
- 原文链接
- 阅读笔记区：输入框 → 添加按钮 → 笔记时间线列表（可编辑/删除）

### 4. 提交/编辑论文 (`/papers/new`, `/papers/:id/edit`)
- 同一组件，路由 meta.mode 区分创建/编辑
- 居中表单（max-width 640px）
- 字段：标题*、作者*、学科*（select）、年份*（number）、重要度（rate ★）、关键词（逗号分隔）、摘要（textarea）、链接
- 编辑模式：表单预填已有数据，按钮文字变"保存修改"
- 创建模式：空白表单，按钮文字"提交论文"
- 取消 → router.back()
- 提交成功 → ElMessage + 跳转

### 5. 学科基础知识 (`/knowledge`)
- 学科 Tab 栏（7 学科横向排列）
- 力导向知识图谱（ECharts graph 系列）
- 节点=概念名，大小=重要度，颜色=学科
- 连线=概念关系（prerequisite/related/derived_from）
- 点击节点：右侧弹出概念描述和关联概念列表

### 6. 学科分布统计 (`/stats`)
- 顶部筛选栏：学科/年份范围/重要度 三联动
- 筛选摘要数字行：筛选后论文数 / 涉及学科 / 高峰年份 / 关键词数
- 左侧：环形饼图（学科分布）
- 右侧：柱状图（年度趋势）
- 下方全宽：标签云（关键词频率）
- 所有图表数据随筛选条件实时更新
- 底部显示当前数据范围说明文字

### 7. 个人知识库 (`/mylib`)
- 三 Tab：我的提交 / 我的收藏 / 阅读笔记
- 我的提交：网格卡片，每张有编辑/删除操作
- 我的收藏：列表项，每项右侧有掌握程度下拉选择
  - 五级：未开始 / 阅读中 / 理解中 / 已掌握 / 已应用
  - 阅读中有进度条（百分比）
  - 收藏/取消收藏星标按钮
- 顶部掌握度统计卡：已掌握数 / 进行中数 / 未开始数 / 整体掌握率%
- 阅读笔记：笔记时间线列表，显示关联论文 tag

### 8. 登录/注册 (`/login`, `/register`)
- 居中卡片式表单（max-width 320px）
- 品牌区："知识星图" + 副标题
- 登录：邮箱 + 密码 + 登录按钮 + "去注册"链接
- 注册：用户名 + 邮箱 + 密码 + 注册按钮 + "去登录"链接
- ElementPlus 表单校验（邮箱格式、密码长度、必填项）
- 登录成功后存储 token，跳转首页

## 数据实体

### Paper（论文）
```
id, title, authors, discipline(ENUM 7科), abstract, keywords, year, link, importance(1-5), created_at
```

### Bookmark（收藏）+ Mastery（掌握度）
```
id, paper_id(FK), user_id(FK), mastery_level(ENUM: unread/reading/understanding/mastered/applied), progress(int 0-100), created_at, updated_at
```

### ReadingNote（阅读笔记）
```
id, paper_id(FK), user_id(FK), content, created_at, updated_at
```

### ConceptNode / ConceptRelation（知识图谱）
```
id, name, discipline, description, importance
id, source_id(FK), target_id(FK), relation_type
```

### User（用户）
```
id, username, email, password_hash, created_at
```

### PaperRelation（论文关联）
```
id, source_paper_id(FK), target_paper_id(FK), relation_type(ENUM: citation/co_citation/shared_keywords/shared_authors), strength(int)
```

## 后端 API

### 认证
- `POST /api/v1/auth/register` — 注册
- `POST /api/v1/auth/login` — 登录，返回 JWT token

### Papers CRUD（需认证）
- `GET /api/v1/papers` — 分页列表 (search/discipline/tag/year_from/year_to/importance_min/sort_by/sort_order)
- `GET /api/v1/papers/{id}` — 详情（含关联论文列表）
- `POST /api/v1/papers` — 创建
- `PUT /api/v1/papers/{id}` — 更新
- `DELETE /api/v1/papers/{id}` — 删除

### 关系图谱
- `GET /api/v1/graph/relations` — 返回 {nodes, links} 供 3D 图谱渲染（支持筛选参数）

### 统计（支持筛选参数）
- `GET /api/v1/stats/disciplines` — 学科分布（支持 discipline/year_from/year_to/importance_min）
- `GET /api/v1/stats/year-trends` — 年度趋势
- `GET /api/v1/stats/keywords` — 关键词频率

### 知识图谱
- `GET /api/v1/knowledge/{discipline}` — 学科概念图谱
- `GET /api/v1/knowledge/disciplines` — 学科列表

### 个人库（需认证）
- `GET /api/v1/personal/papers` — 我的提交
- `GET /api/v1/personal/bookmarks` — 我的收藏（含 mastery 信息）
- `POST /api/v1/personal/bookmarks` — 添加收藏 (body: {paper_id, mastery_level})
- `PUT /api/v1/personal/bookmarks/{id}` — 更新掌握度
- `DELETE /api/v1/personal/bookmarks/{id}` — 取消收藏
- `GET /api/v1/personal/notes` — 我的笔记
- `POST/PUT/DELETE /api/v1/personal/notes` — 笔记 CRUD

### WebSocket
- `WS /ws` — 实时推送新论文（需 token 认证）

## 定时任务（论文抓取）

APScheduler 每 5 分钟从 arXiv API 抓取最新论文：
1. 调用 arXiv API（`http://export.arxiv.org/api/query`），按学科分类轮询
2. 解析返回的 Atom XML，提取：标题、作者、摘要、发布日期、链接
3. 自动分类学科（通过 arXiv 类别映射到 7 大学科）
4. 关键词自动提取（从标题和摘要中提取高频术语）
5. 重要度根据 arXiv 类别默认 3，可后续手动调整
6. 关联关系生成：
   - 引用关系：通过 Semantic Scholar API 获取参考文献和引用
   - 同关键词：与库内已有论文比对关键词重叠
   - 共引关系：与库内论文共享参考文献 > 2 篇
7. 去重检查（通过 arXiv ID 或标题相似度）
8. 写入 MySQL → WebSocket 广播给所有在线客户端

## 前端技术选型

| 功能 | 技术 |
|------|------|
| 框架 | Vue 3.4 + Composition API |
| 构建 | Vite 5 |
| UI 库 | Element Plus 2.14 |
| 路由 | Vue Router 4 |
| 状态管理 | Pinia 2 |
| HTTP | Axios |
| 3D 渲染 | Three.js 0.170 |
| 图表 | ECharts 5.5 + echarts-wordcloud |
| 事件总线 | mitt |
| 图标 | @element-plus/icons-vue |

## 路由表

| 路径 | 名称 | 页面 | 认证 |
|------|------|------|------|
| `/` | Home | 3D 关系图谱首页 | 否 |
| `/papers` | PaperSquare | 论文广场 | 否 |
| `/papers/new` | PaperCreate | 提交论文 | 是 |
| `/papers/:id` | PaperDetail | 论文详情 | 否 |
| `/papers/:id/edit` | PaperEdit | 编辑论文 | 是 |
| `/knowledge` | KnowledgeBase | 学科基础 | 否 |
| `/stats` | Stats | 数据统计 | 否 |
| `/mylib` | PersonalLib | 个人知识库 | 是 |
| `/login` | Login | 登录 | 否 |
| `/register` | Register | 注册 | 否 |

## 组件通信方式

- **Pinia**：论文数据/统计/知识图谱/个人库/WebSocket 状态跨组件共享
- **provide/inject**：AppLayout 向下提供 refreshTrigger
- **mitt event bus**：`paper:created` / `paper:updated` / `paper:deleted` / `bookmark:changed` 事件通知
- **路由传参**：详情/编辑通过 route.params.id
- **v-model**：搜索框/筛选器父子双向绑定
- **插槽**：PaperCard header/body/footer 插槽适应不同页面展示
