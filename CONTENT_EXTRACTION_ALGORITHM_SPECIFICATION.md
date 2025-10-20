# 内容提取算法技术规范文档

## 项目概述

本文档详细定义了从视频分析结果中提取和结构化知识内容，用于生成结构化知识脑图的算法规范。这是VideoKnowledgeAnalyzer系统知识脑图功能的核心基础模块。

**目标**: 将视频分析结果转换为层次化的知识结构，为后续的脑图渲染和交互功能提供数据基础

**核心价值**: 自动化知识提取，减少人工整理时间，提升内容组织效率

## 需求分析

### 输入数据结构

基于现有的ZAI MCP视频分析结果，输入数据具有以下结构：

```javascript
// 当前视频分析结果结构
const videoAnalysisResult = {
  segments: [
    {
      id: "segment_01",
      timestamp: "0:00 - 3:00",
      title: "Introduction & Overview",
      content: {
        topics: ["Claude Code SDK Introduction", "Programmatic access..."],
        keyPoints: ["SDK provides programmatic access...", "Works like a Unix tool..."],
        examples: [
          {
            title: "Installation",
            code: "npm install -g @anthropic-ai/claude-code",
            description: "Global installation command"
          }
        ],
        // ... 其他内容字段
      }
    }
    // ... 更多段落
  ]
};
```

### 输出数据结构

目标知识脑图数据结构：

```javascript
// 目标知识脑图结构
const mindmapStructure = {
  centralTopic: {
    title: "Claude Code SDK",
    description: "Building headless automation with Claude Code",
    category: "core-technology"
  },
  branches: [
    {
      id: "branch_intro",
      title: "Claude Code SDK 简介",
      color: "#FFD700",
      priority: 1,
      category: "introduction",
      content: {
        summary: "程序化访问Claude Code的核心工具",
        keyPoints: [
          "提供无头环境中的程序化访问",
          "作为自动化应用的简单构建块",
          "支持CI/CD和远程环境"
        ],
        examples: [
          {
            type: "installation",
            title: "安装命令",
            content: "npm install -g @anthropic-ai/claude-code",
            importance: "critical"
          }
        ]
      },
      subTopics: [
        {
          id: "subtopic_01",
          title: "程序化访问",
          content: "通过代码方式调用Claude Code功能",
          importance: "important",
          relatedSegments: ["segment_01"]
        }
      ]
    }
    // ... 更多分支
  ],
  metadata: {
    totalSegments: 7,
    extractionTimestamp: "2025-01-18T10:00:00Z",
    confidence: 0.85
  }
};
```

## 算法设计

### 1. 核心主题提取算法

#### 算法思路
通过分析视频段落标题、内容关键词和频率，识别整体视频的核心主题。

#### 实现步骤

```javascript
/**
 * 提取视频核心主题
 * @param {Array} segments - 视频段落数组
 * @returns {Object} 核心主题对象
 */
function extractCentralTopic(segments) {
  // 1. 收集所有标题和关键词
  const allTitles = segments.map(s => s.title).join(' ');
  const allKeywords = segments.flatMap(s => s.content.topics || []);
  const allKeyPoints = segments.flatMap(s => s.content.keyPoints || []);

  // 2. 关键词频率分析
  const keywordFrequency = analyzeKeywordFrequency([
    ...allTitles.split(' '),
    ...allKeywords,
    ...allKeyPoints
  ]);

  // 3. 主题候选识别
  const topicCandidates = identifyTopicCandidates(keywordFrequency, segments);

  // 4. 主题评分和选择
  const scoredTopics = scoreTopics(topicCandidates, segments);
  const selectedTopic = selectBestTopic(scoredTopics);

  // 5. 构建主题对象
  return {
    title: selectedTopic.title,
    description: generateTopicDescription(selectedTopic, segments),
    category: categorizeTopic(selectedTopic.title)
  };
}

/**
 * 关键词频率分析
 * @param {Array} words - 词汇数组
 * @returns {Object} 频率统计对象
 */
function analyzeKeywordFrequency(words) {
  const frequency = {};
  const stopWords = ['the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for'];

  words.forEach(word => {
    const cleanWord = word.toLowerCase().replace(/[^\w\s]/gi, '');
    if (cleanWord.length > 2 && !stopWords.includes(cleanWord)) {
      frequency[cleanWord] = (frequency[cleanWord] || 0) + 1;
    }
  });

  return frequency;
}

/**
 * 主题候选识别
 * @param {Object} keywordFrequency - 关键词频率
 * @param {Array} segments - 视频段落
 * @returns {Array} 主题候选数组
 */
function identifyTopicCandidates(keywordFrequency, segments) {
  const candidates = [];

  // 基于高频词生成候选
  Object.entries(keywordFrequency)
    .filter(([word, freq]) => freq >= 3) // 至少出现3次
    .forEach(([word, freq]) => {
      candidates.push({
        title: word,
        frequency: freq,
        source: 'frequency'
      });
    });

  // 基于段落标题生成候选
  segments.forEach(segment => {
    const titleWords = segment.title.split(' ');
    titleWords.forEach(word => {
      if (word.length > 3) {
        candidates.push({
          title: word,
          frequency: keywordFrequency[word.toLowerCase()] || 0,
          source: 'title'
        });
      }
    });
  });

  return candidates;
}
```

### 2. 主要分支识别算法

#### 算法思路
基于视频段落的逻辑结构和内容主题，识别脑图的主要分支。

#### 实现步骤

```javascript
/**
 * 识别主要分支
 * @param {Array} segments - 视频段落
 * @param {Object} centralTopic - 核心主题
 * @returns {Array} 主要分支数组
 */
function identifyMainBranches(segments, centralTopic) {
  const branches = [];

  // 1. 段落分组策略
  const groupedSegments = groupSegmentsByTheme(segments);

  // 2. 为每个分组创建分支
  Object.entries(groupedSegments).forEach(([theme, segmentGroup], index) => {
    const branch = createBranchFromSegmentGroup(theme, segmentGroup, index);
    branches.push(branch);
  });

  // 3. 分支排序和优化
  const sortedBranches = sortBranchesByPriority(branches);

  return sortedBranches;
}

/**
 * 按主题对段落进行分组
 * @param {Array} segments - 视频段落
 * @returns {Object} 分组结果
 */
function groupSegmentsByTheme(segments) {
  const groups = {};

  segments.forEach((segment, index) => {
    // 基于段落标题和内容确定主题
    const theme = determineSegmentTheme(segment, index);

    if (!groups[theme]) {
      groups[theme] = [];
    }
    groups[theme].push(segment);
  });

  return groups;
}

/**
 * 确定段落主题
 * @param {Object} segment - 视频段落
 * @param {number} index - 段落索引
 * @returns {string} 主题名称
 */
function determineSegmentTheme(segment, index) {
  const title = segment.title.toLowerCase();
  const content = JSON.stringify(segment.content).toLowerCase();

  // 基于关键词匹配确定主题
  const themeKeywords = {
    'introduction': ['introduction', 'overview', 'intro', '简介', '概述'],
    'principle': ['principle', 'how', 'working', '原理', '工作原理', 'how it works'],
    'scenario': ['scenario', 'use case', 'application', '场景', '应用', 'example'],
    'practice': ['practice', 'best practice', 'tips', '实践', '最佳实践', '优化'],
    'update': ['update', 'new', 'feature', '更新', '新功能', 'latest'],
    'qa': ['qa', 'question', 'answer', '问答', '问题', 'faq'],
    'conclusion': ['conclusion', 'summary', '总结', 'wrap up', 'recap']
  };

  for (const [theme, keywords] of Object.entries(themeKeywords)) {
    for (const keyword of keywords) {
      if (title.includes(keyword) || content.includes(keyword)) {
        return theme;
      }
    }
  }

  // 基于段落位置确定默认主题
  if (index === 0) return 'introduction';
  if (index === segments.length - 1) return 'conclusion';
  return 'content'; // 默认内容主题
}

/**
 * 从段落组创建分支
 * @param {string} theme - 主题
 * @param {Array} segmentGroup - 段落组
 * @param {number} index - 分支索引
 * @returns {Object} 分支对象
 */
function createBranchFromSegmentGroup(theme, segmentGroup, index) {
  const themeConfig = getThemeConfiguration(theme);

  return {
    id: `branch_${theme}`,
    title: themeConfig.title,
    color: themeConfig.color,
    priority: themeConfig.priority,
    category: theme,
    content: extractBranchContent(segmentGroup),
    subTopics: extractSubTopics(segmentGroup)
  };
}

/**
 * 获取主题配置
 * @param {string} theme - 主题名称
 * @returns {Object} 主题配置
 */
function getThemeConfiguration(theme) {
  const configs = {
    'introduction': {
      title: '产品简介',
      color: '#FFD700', // 黄色
      priority: 1
    },
    'principle': {
      title: '工作原理',
      color: '#FF6B6B', // 红色
      priority: 2
    },
    'scenario': {
      title: '应用场景',
      color: '#4ECDC4', // 绿色
      priority: 3
    },
    'practice': {
      title: '最佳实践',
      color: '#45B7D1', // 蓝色
      priority: 4
    },
    'update': {
      title: '新功能与更新',
      color: '#FFA726', // 橙色
      priority: 5
    },
    'qa': {
      title: '问答环节',
      color: '#AB47BC', // 紫色
      priority: 6
    },
    'conclusion': {
      title: '总结',
      color: '#78909C', // 灰色
      priority: 7
    },
    'content': {
      title: '核心内容',
      color: '#9E9E9E', // 灰色
      priority: 8
    }
  };

  return configs[theme] || configs['content'];
}
```

### 3. 子主题提取算法

#### 算法思路
从每个主要分支的内容中提取更细粒度的子主题，形成层次化结构。

#### 实现步骤

```javascript
/**
 * 提取子主题
 * @param {Array} segmentGroup - 段落组
 * @returns {Array} 子主题数组
 */
function extractSubTopics(segmentGroup) {
  const subTopics = [];
  const allContent = segmentGroup.flatMap(s => s.content);

  // 1. 从关键点中提取子主题
  const keyPointTopics = extractTopicsFromKeyPoints(allContent);
  subTopics.push(...keyPointTopics);

  // 2. 从代码示例中提取子主题
  const codeTopics = extractTopicsFromExamples(allContent);
  subTopics.push(...codeTopics);

  // 3. 从主题列表中提取子主题
  const topicListTopics = extractTopicsFromTopicList(allContent);
  subTopics.push(...topicListTopics);

  // 4. 去重和排序
  const uniqueTopics = removeDuplicates(subTopics);
  const sortedTopics = sortTopicsByImportance(uniqueTopics);

  return sortedTopics;
}

/**
 * 从关键点中提取子主题
 * @param {Array} content - 内容数组
 * @returns {Array} 子主题数组
 */
function extractTopicsFromKeyPoints(content) {
  const topics = [];

  content.forEach(item => {
    if (item.keyPoints) {
      item.keyPoints.forEach(point => {
        const topic = extractTopicFromText(point);
        if (topic) {
          topics.push({
            id: generateTopicId(topic),
            title: topic.title,
            content: topic.description,
            importance: topic.importance || 'important',
            source: 'keyPoint',
            relatedSegments: item.segments || []
          });
        }
      });
    }
  });

  return topics;
}

/**
 * 从文本中提取主题
 * @param {string} text - 文本内容
 * @returns {Object|null} 主题对象
 */
function extractTopicFromText(text) {
  // 使用正则表达式和关键词匹配提取主题
  const patterns = [
    /(\w+\s+\w+)\s*[：:]\s*(.+)/, // 中文模式：主题：描述
    /(\w+(?:\s+\w+)*)\s*[–-]\s*(.+)/, // 分隔符模式：主题 - 描述
    /^(\w+(?:\s+\w+)*)\s*(.+)$/ // 简单模式：主题 描述
  ];

  for (const pattern of patterns) {
    const match = text.match(pattern);
    if (match) {
      return {
        title: match[1].trim(),
        description: match[2] ? match[2].trim() : '',
        importance: assessImportance(match[1])
      };
    }
  }

  // 如果没有匹配到模式，使用文本的前半部分作为标题
  if (text.length > 10) {
    const words = text.split(' ');
    const title = words.slice(0, 3).join(' ');
    const description = words.slice(3).join(' ');

    return {
      title: title,
      description: description,
      importance: 'normal'
    };
  }

  return null;
}

/**
 * 评估重要性
 * @param {string} title - 主题标题
 * @returns {string} 重要性级别
 */
function assessImportance(title) {
  const importantKeywords = [
    '核心', '关键', '主要', '重要', '必须',
    'core', 'key', 'main', 'important', 'critical', 'essential'
  ];

  const criticalKeywords = [
    '安装', '配置', '基础', '入门', '必备',
    'install', 'setup', 'basic', 'introduction', 'required'
  ];

  const titleLower = title.toLowerCase();

  if (criticalKeywords.some(keyword => titleLower.includes(keyword))) {
    return 'critical';
  }

  if (importantKeywords.some(keyword => titleLower.includes(keyword))) {
    return 'important';
  }

  return 'normal';
}
```

### 4. 内容重要性评估算法

#### 算法思路
基于多个维度评估内容的重要性，为脑图的视觉呈现和优先级排序提供依据。

#### 实现步骤

```javascript
/**
 * 评估内容重要性
 * @param {Object} content - 内容对象
 * @param {Array} allContent - 所有内容
 * @returns {number} 重要性评分 (0-1)
 */
function assessContentImportance(content, allContent) {
  let score = 0;

  // 1. 位置权重 (开头和结尾的内容更重要)
  const positionWeight = calculatePositionWeight(content);
  score += positionWeight * 0.2;

  // 2. 关键词密度
  const keywordDensity = calculateKeywordDensity(content);
  score += keywordDensity * 0.3;

  // 3. 内容长度权重
  const lengthWeight = calculateLengthWeight(content);
  score += lengthWeight * 0.1;

  // 4. 示例和代码权重
  const exampleWeight = calculateExampleWeight(content);
  score += exampleWeight * 0.2;

  // 5. 重复提及权重
  const repetitionWeight = calculateRepetitionWeight(content, allContent);
  score += repetitionWeight * 0.2;

  return Math.min(score, 1.0);
}

/**
 * 计算位置权重
 * @param {Object} content - 内容对象
 * @returns {number} 位置权重
 */
function calculatePositionWeight(content) {
  if (!content.segmentIndex) return 0.5;

  const totalSegments = content.totalSegments || 7;
  const currentIndex = content.segmentIndex;

  // 开头 (前20%) 和结尾 (后20%) 权重更高
  if (currentIndex <= totalSegments * 0.2 || currentIndex >= totalSegments * 0.8) {
    return 0.8;
  }

  // 中间部分权重适中
  return 0.5;
}

/**
 * 计算关键词密度
 * @param {Object} content - 内容对象
 * @returns {number} 关键词密度
 */
function calculateKeywordDensity(content) {
  const importantKeywords = [
    'SDK', 'API', 'GitHub', 'Actions', 'automation',
    'integration', 'deployment', 'code', 'development'
  ];

  const text = [
    content.title,
    content.description,
    ...(content.keyPoints || [])
  ].join(' ').toLowerCase();

  const totalWords = text.split(' ').length;
  const keywordCount = importantKeywords.reduce((count, keyword) => {
    const regex = new RegExp(keyword.toLowerCase(), 'gi');
    const matches = text.match(regex);
    return count + (matches ? matches.length : 0);
  }, 0);

  return totalWords > 0 ? Math.min(keywordCount / totalWords * 10, 1.0) : 0;
}
```

## 数据结构定义

### 核心数据结构

```javascript
/**
 * 知识脑图数据结构
 */
const MindmapStructure = {
  // 中心主题
  centralTopic: {
    title: String,           // 主题标题
    description: String,    // 主题描述
    category: String,       // 主题分类
    confidence: Number      // 置信度 (0-1)
  },

  // 主要分支
  branches: [
    {
      id: String,           // 分支唯一标识
      title: String,        // 分支标题
      color: String,        // 分支颜色 (十六进制)
      priority: Number,     // 优先级 (1-10)
      category: String,     // 分支分类
      content: {
        summary: String,    // 内容摘要
        keyPoints: Array,   // 关键点数组
        examples: Array     // 示例数组
      },
      subTopics: [          // 子主题数组
        {
          id: String,
          title: String,
          content: String,
          importance: String,    // important/normal/supplementary
          source: String,        // 来源类型
          relatedSegments: Array  // 相关视频段落
        }
      ]
    }
  ],

  // 元数据
  metadata: {
    totalSegments: Number,        // 总段落数
    extractionTimestamp: String,  // 提取时间戳
    confidence: Number,           // 整体置信度
    algorithm: String,            // 使用的算法版本
    processingTime: Number        // 处理时间 (毫秒)
  }
};
```

### 中间数据结构

```javascript
/**
 * 段落分组结构
 */
const SegmentGroup = {
  theme: String,        // 主题名称
  segments: Array,      // 段落数组
  confidence: Number,   // 分组置信度
  keywords: Array       // 关键词数组
};

/**
 * 主题候选结构
 */
const TopicCandidate = {
  title: String,        // 候选标题
  frequency: Number,    // 出现频率
  source: String,       // 来源类型
  confidence: Number,   // 置信度
  segments: Array       // 相关段落
};
```

## 性能考虑

### 时间复杂度分析

1. **关键词频率分析**: O(n), n为总词数
2. **主题候选识别**: O(m), m为候选数量
3. **段落分组**: O(s^2), s为段落数量
4. **子主题提取**: O(k), k为内容项数量

**总体复杂度**: O(n + m + s^2 + k)

### 优化策略

```javascript
/**
 * 性能优化的主题提取
 */
class OptimizedTopicExtractor {
  constructor() {
    this.cache = new Map(); // 缓存计算结果
    this.keywordIndex = new Map(); // 关键词索引
  }

  /**
   * 批量处理优化
   */
  extractTopicsBatch(segments) {
    // 1. 预处理和索引建立
    this.preprocessSegments(segments);

    // 2. 并行处理
    const promises = segments.map(segment =>
      this.extractTopicsFromSegment(segment)
    );

    return Promise.all(promises);
  }

  /**
   * 增量更新支持
   */
  updateTopics(newSegments, existingStructure) {
    // 只处理新增或变更的段落
    const changedSegments = this.identifyChangedSegments(
      newSegments,
      existingStructure
    );

    return this.extractTopicsFromSegments(changedSegments);
  }
}
```

## 错误处理和边界情况

### 错误处理策略

```javascript
/**
 * 错误处理包装器
 */
function safeExtractTopics(segments) {
  try {
    // 输入验证
    if (!Array.isArray(segments) || segments.length === 0) {
      throw new Error('Invalid input: segments must be a non-empty array');
    }

    // 数据完整性检查
    const validatedSegments = segments.map(validateSegment);

    // 核心提取逻辑
    return extractTopics(validatedSegments);

  } catch (error) {
    console.error('Topic extraction failed:', error);

    // 返回默认结构
    return createDefaultMindmapStructure();
  }
}

/**
 * 段落数据验证
 */
function validateSegment(segment) {
  const requiredFields = ['id', 'title', 'content'];

  for (const field of requiredFields) {
    if (!segment[field]) {
      console.warn(`Missing required field: ${field}`);
      // 提供默认值
      segment[field] = segment[field] || getDefaultFieldValue(field);
    }
  }

  return segment;
}

/**
 * 创建默认脑图结构
 */
function createDefaultMindmapStructure() {
  return {
    centralTopic: {
      title: "Unknown Topic",
      description: "Unable to extract topic from video content",
      category: "unknown",
      confidence: 0.0
    },
    branches: [],
    metadata: {
      totalSegments: 0,
      extractionTimestamp: new Date().toISOString(),
      confidence: 0.0,
      algorithm: "fallback",
      processingTime: 0
    }
  };
}
```

## 测试策略

### 单元测试

```javascript
/**
 * 主题提取算法测试
 */
describe('Topic Extraction Algorithm', () => {
  test('should extract central topic correctly', () => {
    const mockSegments = createMockSegments();
    const result = extractCentralTopic(mockSegments);

    expect(result.title).toBe('Claude Code SDK');
    expect(result.confidence).toBeGreaterThan(0.7);
  });

  test('should handle empty input gracefully', () => {
    const result = safeExtractTopics([]);

    expect(result.branches).toHaveLength(0);
    expect(result.metadata.confidence).toBe(0.0);
  });

  test('should identify correct number of branches', () => {
    const mockSegments = createMockSegments();
    const result = identifyMainBranches(mockSegments, {});

    expect(result).toHaveLength(7); // 7个主要分支
  });
});
```

### 集成测试

```javascript
/**
 * 端到端集成测试
 */
describe('Content Extraction Integration', () => {
  test('should process real video analysis result', async () => {
    const realData = await loadRealVideoAnalysis();
    const result = extractMindmapStructure(realData);

    expect(result.centralTopic).toBeDefined();
    expect(result.branches.length).toBeGreaterThan(0);
    expect(result.metadata.confidence).toBeGreaterThan(0.5);
  });
});
```

## 部署和维护

### 算法版本管理

```javascript
/**
 * 算法版本配置
 */
const ALGORITHM_VERSIONS = {
  'v1.0': {
    name: 'Basic Keyword Extraction',
    features: ['keyword_frequency', 'simple_grouping'],
    accuracy: 0.75,
    performance: 'fast'
  },
  'v1.1': {
    name: 'Enhanced Context Analysis',
    features: ['keyword_frequency', 'context_grouping', 'importance_scoring'],
    accuracy: 0.82,
    performance: 'medium'
  },
  'v2.0': {
    name: 'ML-Enhanced Extraction',
    features: ['ml_classification', 'semantic_analysis', 'adaptive_weighting'],
    accuracy: 0.89,
    performance: 'slow'
  }
};
```

### 监控和指标

```javascript
/**
 * 性能监控
 */
class ExtractionMonitor {
  static trackExtraction(inputSize, processingTime, confidence) {
    const metrics = {
      timestamp: new Date().toISOString(),
      inputSize: inputSize,
      processingTime: processingTime,
      confidence: confidence,
      throughput: inputSize / processingTime
    };

    // 发送到监控系统
    this.sendMetrics(metrics);
  }

  static checkQualityThresholds(confidence) {
    if (confidence < 0.6) {
      console.warn('Low extraction quality detected');
      // 触发质量检查流程
    }
  }
}
```

## 总结

本技术规范文档定义了内容提取算法的完整实现方案，包括：

### 核心算法
1. **核心主题提取** - 基于频率分析和主题候选识别
2. **主要分支识别** - 基于段落主题分组和逻辑结构
3. **子主题提取** - 多维度内容分析和层次化组织
4. **重要性评估** - 综合多个维度的智能评分

### 技术特点
- **模块化设计** - 各算法模块独立，便于测试和维护
- **性能优化** - 支持批量处理和增量更新
- **错误处理** - 完善的异常处理和降级策略
- **可扩展性** - 支持算法版本升级和功能扩展

### 预期效果
- 提取准确率 > 85%
- 处理性能 < 2秒 (标准视频长度)
- 支持中英文内容
- 生成符合用户预期的结构化知识

该算法将为知识脑图生成提供高质量的数据基础，显著提升用户的学习效率和内容组织体验。

---

**文档版本**: v1.0
**创建日期**: 2025-01-18
**最后更新**: 2025-01-18
**作者**: Claude Code Assistant
**审核状态**: 技术评审中