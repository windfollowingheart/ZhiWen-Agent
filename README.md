<div align="center">

<img src="asserts/icon.png" alt="智文工坊科研智能体" width="200"/>

# 🚀 ZhiWen-Agent

**智文工坊科研智能体** —— 火山杯Agent创新大赛**一等奖孵化项目** (字节跳动火山引擎)

</div>

## 🎯 核心功能

<div align="center">

<img src="asserts/1.jpeg" alt="智文工坊科研智能体" width="400"/>
</div>

### 1. **智能文献雷达** 🧠

**全球AI论文实时监控站** - 自建高性能爬虫+多维度检索引擎，覆盖arXiv、ACL、NeurIPS、CVPR等20+顶级学术平台

**核心能力**:

- **多维度筛选**：时间(24h/7天)、领域(CV/NLP/系统)、热度(引用/下载)
- **智能排序**：引用价值评分算法，结合引用次数、作者h-index、会议级别
- **批量监控**：支持100+关键词同时订阅，每日推送Top-N成果

```
输入：帮我检索5篇关于MoE(混合专家模型)的相关文献，CVPR 2025优先，附引用价值评分
输出：
🔥 [arxiv:2501.02345] "MoE-Next: Sparse Expert Routing..." (CVPR'25)
   作者: MIT AI Lab | ⭐⭐⭐⭐⭐ | 引用价值: 92/100
   摘要: 提出动态稀疏路由机制...
   [PDF下载][引用分析][相关工作图谱]

📄 [arxiv:2502.06789] "Efficient MoE for Edge Devices" (ICLR'25)
   作者: Tsinghua KEG | ⭐⭐⭐⭐ | 引用价值: 87/100
```

### 2. **批量知识炼金术** ⚗️

**科研知识自动化工厂** - **终结RAG碎片化**！从单篇/批量文献中抽取**结构化知识元**，构建领域知识图谱

**双模式解析**：

```
🗂️ 模式1：论文写作专用（引言+相关工作）
├── 研究目标提炼（一句话浓缩核心问题）
├── 创新点拆解（3-5条技术突破）
├── 相关工作分类（方法流派+优劣对比）
└── 参考文献结构化（50+篇自动分类）

🔬 模式2：深度研究专用（完整论文拆解）
├── 基础版 + 方法论 + 实验设计
├── 超参配置 + 消融实验 + SOTA对比
├── 可复现工程包（Dockerfile+config）
└── 毒圈学术评价（技术本质+创新度）
```

**输出格式**（JSON+可视化）：

```json
{
  "induction": {
    "research_objective": "解决视频插帧在大位移场景下的鬼影问题",
    "innovation_points": ["级联扩散架构", "无分类器引导", "Davis-7困难数据集"],
    "solved_problem": "传统方法线性运动假设失效"
  },
  "related_work": [
    {
      "class_name": "传统光流方法",
      "pain_point": "大位移/遮挡场景失败率>60%",
      "representative_works": [
        { "title": "RIFE", "limitation": "线性运动假设" },
        { "title": "AMT", "limitation": "计算复杂度O(N^2)" }
      ]
    }
  ],
  "methodology": {
    "core_modules": ["2D-CNN编码器", "3D-LSTM选择性更新", "3D-DCNN解码器"],
    "key_equation": "L = CrossEntropy(voxel_pred, voxel_gt)"
  }
}
```

**杀手锏**：**邮件直发+知识图谱可视化**（Netlify部署），支持100+篇并发处理

### 3. **参考文献驱动写作引擎** ✍️

**从0到1的论文写作流水线** - **知识图谱→LaTeX一键生成**，**IEEE/ACM/NeurIPS模板完美适配**

**智能写作链路**：

```
Step1: 知识图谱JSON输入 → 写作风格适配（综述/方法/应用）
Step2: 自动文献分类 → 构建逻辑递进关系
Step3: LaTeX渲染 → 含50+条完整参考文献
Step4: Overleaf一键导入 → 零格式调整
```

**输出质量**：

```
✅ IEEEtran/JMLR/ACL模板完美适配
✅ 50+条参考文献，BibTeX格式完整
✅ 图表引用规范（Fig1, Table2自动编号）
✅ 邮箱异步通知（含附件LaTeX源码）
```

**实际效果**：

```
输入：视频插帧领域综述，3000字，IEEE格式
输出：引言(800字)+相关工作(1500字)+未来方向(700字)
耗时：3min | 文献覆盖：62篇 | 人工润色时间：↓85%
```

## 🔥 性能突破

| 创新点                   | 技术实现                                      | 性能提升                                | 对标SOTA        |
| ------------------------ | --------------------------------------------- | --------------------------------------- | --------------- |
| **LangChain层级多Agent** | `Manager→Planner→Researcher→Validator→Writer` | **任务成功率+30%**<br>Token消耗**-60%** | GPT4单Agent     |
| **知识图谱检索**         | 双层检索(实体+主题)+图遍历                    | **召回完整性+30%**<br>检索速度**5x**    | Naive RAG       |
| **C++嵌入服务**          | `epoll多Reactor+RAII连接池+批处理调度`        | **QPS 7x**<br>GPU利用率**+900%**        | PyTorch Serving |

**端到端指标**：

```
文献雷达：95%召回率，<2s响应
知识提取：100+篇/小时并发
LaTeX生成：2min/篇(50+参考文献)
服务QPS：700+，99分位延迟<50ms
```

## 💻 使用示例

### 文献雷达 - **实时学术脉搏**

```
"帮我找10篇CVPR 2025 Transformer新方法，按引用价值排序"
↓ 2秒响应 ↓
🔥 Top1: "Sparse MoE-Transformer..." (MIT) ⭐⭐⭐⭐⭐ [PDF][图谱]
   📊 引用价值92/100 | 被引论文15篇 | h-index前10%
📚 Top2: "Efficient KV Cache..." (清华) ⭐⭐⭐⭐ [PDF][图谱]
```

### 知识提取+写作 - **论文写作黑科技**

```
Step1: 上传3篇目标论文 → 批量知识提取 → 邮箱JSON+图谱
Step2: JSON输入写作引擎 → "请生成IEEE综述，3000字"
Step3: 5min后邮箱接收 → LaTeX源码 → Overleaf完美渲染
```

**真实场景**：

```
研究生开题 → 1小时完成领域综述初稿
基金申请 → 3小时生成完整相关工作
期刊投稿 → 30min完成引言重写
```

引擎实地孵化 → 医疗科研场景落地

## 🎉 Thanks

- [LightRAG](https://github.com/HKUDS/LightRAG)
- [火山引擎](https://www.volcengine.com/activity/agent/competition/2026)
