/**
 * Enhanced Content Extraction Algorithm
 * Based on CONTENT_EXTRACTION_ALGORITHM_SPECIFICATION.md
 *
 * This module implements advanced content extraction algorithms for generating
 * structured knowledge mindmaps from video analysis results.
 */

class EnhancedContentExtractor {
    constructor(options = {}) {
        this.options = {
            algorithmVersion: 'v1.1',
            enableCache: true,
            enableMonitoring: true,
            language: 'en',
            ...options
        };

        this.cache = new Map();
        this.metrics = {
            startTime: 0,
            endTime: 0,
            processingTime: 0,
            confidence: 0
        };

        // Initialize algorithm components
        this.initializeAlgorithmComponents();
    }

    /**
     * Initialize algorithm components
     */
    initializeAlgorithmComponents() {
        // Theme keyword mappings
        this.themeKeywords = {
            'introduction': {
                keywords: ['introduction', 'overview', 'intro', '简介', '概述', 'getting started', 'beginning'],
                priority: 1,
                color: '#FFD700'
            },
            'principle': {
                keywords: ['principle', 'how', 'working', '原理', '工作原理', 'how it works', 'mechanism'],
                priority: 2,
                color: '#FF6B6B'
            },
            'scenario': {
                keywords: ['scenario', 'use case', 'application', '场景', '应用', 'example', 'demo'],
                priority: 3,
                color: '#4ECDC4'
            },
            'practice': {
                keywords: ['practice', 'best practice', 'tips', '实践', '最佳实践', 'optimization', 'guide'],
                priority: 4,
                color: '#45B7D1'
            },
            'update': {
                keywords: ['update', 'new', 'feature', '更新', '新功能', 'latest', 'release'],
                priority: 5,
                color: '#FFA726'
            },
            'qa': {
                keywords: ['qa', 'question', 'answer', '问答', '问题', 'faq', 'help', 'support'],
                priority: 6,
                color: '#AB47BC'
            },
            'conclusion': {
                keywords: ['conclusion', 'summary', '总结', 'wrap up', 'recap', 'final', 'end'],
                priority: 7,
                color: '#78909C'
            },
            'content': {
                keywords: [],
                priority: 8,
                color: '#9E9E9E'
            }
        };

        // Important keywords for importance assessment
        this.importantKeywords = [
            '核心', '关键', '主要', '重要', '必须',
            'core', 'key', 'main', 'important', 'critical', 'essential'
        ];

        this.criticalKeywords = [
            '安装', '配置', '基础', '入门', '必备',
            'install', 'setup', 'basic', 'introduction', 'required', 'fundamental'
        ];

        // Technology keywords for categorization
        this.technologyKeywords = [
            'sdk', 'api', 'claude code', 'programmatic', 'json', 'streaming',
            'javascript', 'python', 'typescript', 'framework', 'library'
        ];

        this.integrationKeywords = [
            'github', 'actions', 'ci/cd', 'integration', 'automation',
            'deployment', 'pipeline', 'workflow', 'tools'
        ];

        this.useCaseKeywords = [
            'code generation', 'log analysis', 'web-based', 'scripting',
            'pipeline', 'automation', 'monitoring', 'testing'
        ];

        this.featureKeywords = [
            'feature', 'capability', 'support', 'output', 'headless',
            'real-time', 'async', 'streaming', 'interactive'
        ];

        this.setupKeywords = [
            'installation', 'setup', 'configuration', 'getting started',
            'install', 'configure', 'begin', 'start', 'init'
        ];
    }

    /**
     * Main extraction method
     * @param {Array} segments - Video segments
     * @returns {Object} Mindmap structure
     */
    extractMindmapStructure(segments) {
        this.metrics.startTime = performance.now();

        try {
            // Input validation
            this.validateInput(segments);

            // Core extraction algorithms
            const centralTopic = this.extractCentralTopic(segments);
            const branches = this.identifyMainBranches(segments, centralTopic);

            // Build final structure
            const mindmapStructure = {
                centralTopic,
                branches,
                metadata: {
                    totalSegments: segments.length,
                    extractionTimestamp: new Date().toISOString(),
                    confidence: this.calculateOverallConfidence(centralTopic, branches),
                    algorithm: this.options.algorithmVersion,
                    processingTime: 0 // Will be set at the end
                }
            };

            this.metrics.endTime = performance.now();
            this.metrics.processingTime = this.metrics.endTime - this.metrics.startTime;
            mindmapStructure.metadata.processingTime = this.metrics.processingTime;

            // Log metrics if monitoring is enabled
            if (this.options.enableMonitoring) {
                this.logMetrics(segments.length, mindmapStructure);
            }

            return mindmapStructure;

        } catch (error) {
            console.error('Content extraction failed:', error);
            return this.createDefaultMindmapStructure(error);
        }
    }

    /**
     * Extract central topic
     * @param {Array} segments - Video segments
     * @returns {Object} Central topic
     */
    extractCentralTopic(segments) {
        // Collect all textual content
        const allTitles = segments.map(s => s.title).join(' ');
        const allKeywords = segments.flatMap(s => s.content.topics || []);
        const allKeyPoints = segments.flatMap(s => s.content.keyPoints || []);

        // Build word frequency analysis
        const wordFrequency = this.analyzeKeywordFrequency([
            ...allTitles.split(' '),
            ...allKeywords,
            ...allKeyPoints
        ]);

        // Identify topic candidates
        const topicCandidates = this.identifyTopicCandidates(wordFrequency, segments);

        // Score and select best topic
        const scoredTopics = this.scoreTopics(topicCandidates, segments);
        const selectedTopic = this.selectBestTopic(scoredTopics);

        return {
            title: selectedTopic.title,
            description: this.generateTopicDescription(selectedTopic, segments),
            category: this.categorizeTopic(selectedTopic.title),
            confidence: selectedTopic.confidence || 0.8
        };
    }

    /**
     * Analyze keyword frequency
     * @param {Array} words - Array of words
     * @returns {Object} Frequency map
     */
    analyzeKeywordFrequency(words) {
        const frequency = {};
        const stopWords = [
            'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with',
            'is', 'are', 'was', 'were', 'be', 'been', 'being', 'have', 'has', 'had', 'do', 'does', 'did'
        ];

        words.forEach(word => {
            const cleanWord = word.toLowerCase()
                .replace(/[^\w\s]/gi, '')
                .trim();

            if (cleanWord.length > 2 && !stopWords.includes(cleanWord)) {
                frequency[cleanWord] = (frequency[cleanWord] || 0) + 1;
            }
        });

        return frequency;
    }

    /**
     * Identify topic candidates
     * @param {Object} keywordFrequency - Keyword frequency map
     * @param {Array} segments - Video segments
     * @returns {Array} Topic candidates
     */
    identifyTopicCandidates(keywordFrequency, segments) {
        const candidates = [];
        const minFrequency = Math.max(2, Math.floor(segments.length * 0.3));

        // Generate candidates from high-frequency words
        Object.entries(keywordFrequency)
            .filter(([word, freq]) => freq >= minFrequency)
            .forEach(([word, freq]) => {
                candidates.push({
                    title: this.capitalizeTitle(word),
                    frequency: freq,
                    source: 'frequency',
                    confidence: Math.min(freq / segments.length, 1.0)
                });
            });

        // Generate candidates from segment titles
        segments.forEach(segment => {
            const titleWords = segment.title.split(' ');
            titleWords.forEach(word => {
                if (word.length > 3) {
                    const frequency = keywordFrequency[word.toLowerCase()] || 0;
                    if (frequency >= 1) {
                        candidates.push({
                            title: word,
                            frequency: frequency,
                            source: 'title',
                            confidence: Math.min((frequency + 1) / segments.length, 1.0)
                        });
                    }
                }
            });
        });

        // Generate candidates from topic keywords
        segments.forEach(segment => {
            if (segment.content.topics) {
                segment.content.topics.forEach(topic => {
                    const words = topic.split(' ');
                    words.forEach(word => {
                        if (word.length > 4) {
                            const frequency = keywordFrequency[word.toLowerCase()] || 0;
                            candidates.push({
                                title: word,
                                frequency: frequency,
                                source: 'topic',
                                confidence: Math.min((frequency + 2) / segments.length, 1.0)
                            });
                        }
                    });
                });
            }
        });

        return candidates;
    }

    /**
     * Score topics
     * @param {Array} topicCandidates - Topic candidates
     * @param {Array} segments - Video segments
     * @returns {Array} Scored topics
     */
    scoreTopics(topicCandidates, segments) {
        return topicCandidates.map(candidate => {
            let score = candidate.confidence || 0.5;

            // Boost score based on source
            if (candidate.source === 'title') score += 0.2;
            if (candidate.source === 'topic') score += 0.3;
            if (candidate.source === 'frequency') score += 0.1;

            // Boost score based on frequency
            score += Math.min(candidate.frequency / segments.length, 0.3);

            // Boost score for technology keywords
            const isTechKeyword = this.technologyKeywords.some(keyword =>
                candidate.title.toLowerCase().includes(keyword)
            );
            if (isTechKeyword) score += 0.2;

            // Normalize score
            score = Math.min(score, 1.0);

            return {
                ...candidate,
                score: score,
                confidence: score
            };
        }).sort((a, b) => b.score - a.score);
    }

    /**
     * Select best topic
     * @param {Array} scoredTopics - Scored topics
     * @returns {Object} Selected topic
     */
    selectBestTopic(scoredTopics) {
        if (scoredTopics.length === 0) {
            return {
                title: 'Unknown Topic',
                confidence: 0.0,
                source: 'fallback'
            };
        }

        // Return the highest scored topic
        const bestTopic = scoredTopics[0];

        // For multi-word topics, try to combine related candidates
        if (bestTopic.title.split(' ').length === 1 && scoredTopics.length > 1) {
            const secondBest = scoredTopics[1];
            if (secondBest.source === 'title' && secondBest.score > 0.7) {
                return {
                    title: `${bestTopic.title} ${secondBest.title}`,
                    confidence: (bestTopic.confidence + secondBest.confidence) / 2,
                    source: 'combined'
                };
            }
        }

        return bestTopic;
    }

    /**
     * Generate topic description
     * @param {Object} topic - Selected topic
     * @param {Array} segments - Video segments
     * @returns {String} Description
     */
    generateTopicDescription(topic, segments) {
        // Find segments that contain the topic
        const relevantSegments = segments.filter(segment => {
            const searchText = `${segment.title} ${JSON.stringify(segment.content)}`.toLowerCase();
            return searchText.includes(topic.title.toLowerCase());
        });

        if (relevantSegments.length > 0) {
            const firstSegment = relevantSegments[0];
            if (firstSegment.content.topics && firstSegment.content.topics.length > 0) {
                return firstSegment.content.topics[0];
            }
        }

        // Generate generic description
        return `Main topic: ${topic.title} - Key concepts and applications discussed in this video.`;
    }

    /**
     * Categorize topic
     * @param {String} title - Topic title
     * @returns {String} Category
     */
    categorizeTopic(title) {
        const lowerTitle = title.toLowerCase();

        if (this.technologyKeywords.some(keyword => lowerTitle.includes(keyword))) {
            return 'core-technology';
        }
        if (this.integrationKeywords.some(keyword => lowerTitle.includes(keyword))) {
            return 'integration';
        }
        if (this.useCaseKeywords.some(keyword => lowerTitle.includes(keyword))) {
            return 'use-case';
        }
        if (this.setupKeywords.some(keyword => lowerTitle.includes(keyword))) {
            return 'setup';
        }
        if (this.featureKeywords.some(keyword => lowerTitle.includes(keyword))) {
            return 'feature';
        }

        return 'general';
    }

    /**
     * Identify main branches
     * @param {Array} segments - Video segments
     * @param {Object} centralTopic - Central topic
     * @returns {Array} Main branches
     */
    identifyMainBranches(segments, centralTopic) {
        // Group segments by theme
        const groupedSegments = this.groupSegmentsByTheme(segments);

        // Create branches from groups
        const branches = [];
        Object.entries(groupedSegments).forEach(([theme, segmentGroup], index) => {
            const branch = this.createBranchFromSegmentGroup(theme, segmentGroup, index);
            branches.push(branch);
        });

        // Sort branches by priority
        const sortedBranches = this.sortBranchesByPriority(branches);

        return sortedBranches;
    }

    /**
     * Group segments by theme
     * @param {Array} segments - Video segments
     * @returns {Object} Grouped segments
     */
    groupSegmentsByTheme(segments) {
        const groups = {};

        segments.forEach((segment, index) => {
            const theme = this.determineSegmentTheme(segment, index);

            if (!groups[theme]) {
                groups[theme] = [];
            }
            groups[theme].push({
                ...segment,
                originalIndex: index
            });
        });

        return groups;
    }

    /**
     * Determine segment theme
     * @param {Object} segment - Video segment
     * @param {Number} index - Segment index
     * @returns {String} Theme
     */
    determineSegmentTheme(segment, index) {
        const title = segment.title.toLowerCase();
        const content = JSON.stringify(segment.content).toLowerCase();

        // Check against theme keywords
        for (const [theme, config] of Object.entries(this.themeKeywords)) {
            for (const keyword of config.keywords) {
                if (title.includes(keyword) || content.includes(keyword)) {
                    return theme;
                }
            }
        }

        // Default theme based on position
        if (index === 0) return 'introduction';
        if (index === segments.length - 1) return 'conclusion';
        return 'content';
    }

    /**
     * Create branch from segment group
     * @param {String} theme - Theme name
     * @param {Array} segmentGroup - Segment group
     * @param {Number} index - Branch index
     * @returns {Object} Branch
     */
    createBranchFromSegmentGroup(theme, segmentGroup, index) {
        const themeConfig = this.themeKeywords[theme] || this.themeKeywords['content'];

        return {
            id: `branch_${theme}`,
            title: themeConfig.keywords[0] || this.capitalizeTitle(theme),
            color: themeConfig.color,
            priority: themeConfig.priority,
            category: theme,
            content: this.extractBranchContent(segmentGroup),
            subTopics: this.extractSubTopics(segmentGroup)
        };
    }

    /**
     * Extract branch content
     * @param {Array} segmentGroup - Segment group
     * @returns {Object} Branch content
     */
    extractBranchContent(segmentGroup) {
        const summary = this.generateBranchSummary(segmentGroup);
        const keyPoints = this.extractBranchKeyPoints(segmentGroup);
        const examples = this.extractBranchExamples(segmentGroup);

        return {
            summary,
            keyPoints,
            examples
        };
    }

    /**
     * Generate branch summary
     * @param {Array} segmentGroup - Segment group
     * @returns {String} Summary
     */
    generateBranchSummary(segmentGroup) {
        if (segmentGroup.length === 1) {
            const segment = segmentGroup[0];
            if (segment.content.topics && segment.content.topics.length > 0) {
                return segment.content.topics[0];
            }
        }

        // Combine topics from multiple segments
        const allTopics = segmentGroup
            .flatMap(s => s.content.topics || [])
            .slice(0, 3);

        if (allTopics.length > 0) {
            return allTopics.join('; ');
        }

        return `Content covering ${segmentGroup.length} segment(s)`;
    }

    /**
     * Extract branch key points
     * @param {Array} segmentGroup - Segment group
     * @returns {Array} Key points
     */
    extractBranchKeyPoints(segmentGroup) {
        const allKeyPoints = segmentGroup.flatMap(s => s.content.keyPoints || []);

        // Remove duplicates and limit to most important points
        const uniqueKeyPoints = [...new Set(allKeyPoints)];
        return uniqueKeyPoints.slice(0, 8);
    }

    /**
     * Extract branch examples
     * @param {Array} segmentGroup - Segment group
     * @returns {Array} Examples
     */
    extractBranchExamples(segmentGroup) {
        const examples = [];

        segmentGroup.forEach(segment => {
            if (segment.content.examples) {
                segment.content.examples.forEach(example => {
                    examples.push({
                        type: this.classifyExample(example),
                        title: example.title,
                        content: example.code || example.description,
                        importance: this.assessExampleImportance(example)
                    });
                });
            }
        });

        return examples;
    }

    /**
     * Classify example type
     * @param {Object} example - Example object
     * @returns {String} Type
     */
    classifyExample(example) {
        const title = (example.title || '').toLowerCase();
        const content = (example.code || example.description || '').toLowerCase();

        if (title.includes('install') || content.includes('npm install')) return 'installation';
        if (title.includes('code') || content.includes('function')) return 'code';
        if (title.includes('config') || content.includes('setup')) return 'configuration';
        if (title.includes('demo') || title.includes('example')) return 'demonstration';

        return 'general';
    }

    /**
     * Assess example importance
     * @param {Object} example - Example object
     * @returns {String} Importance
     */
    assessExampleImportance(example) {
        const title = (example.title || '').toLowerCase();
        const content = (example.code || example.description || '').toLowerCase();

        if (this.criticalKeywords.some(keyword => title.includes(keyword) || content.includes(keyword))) {
            return 'critical';
        }
        if (this.importantKeywords.some(keyword => title.includes(keyword) || content.includes(keyword))) {
            return 'important';
        }

        return 'normal';
    }

    /**
     * Extract subtopics
     * @param {Array} segmentGroup - Segment group
     * @returns {Array} Subtopics
     */
    extractSubTopics(segmentGroup) {
        const subTopics = [];

        // Extract from key points
        segmentGroup.forEach(segment => {
            if (segment.content.keyPoints) {
                segment.content.keyPoints.forEach(point => {
                    const topic = this.extractTopicFromText(point);
                    if (topic) {
                        subTopics.push({
                            id: this.generateTopicId(topic.title),
                            title: topic.title,
                            content: topic.description,
                            importance: this.assessImportance(topic.title),
                            source: 'keyPoint',
                            relatedSegments: [segment.id]
                        });
                    }
                });
            }
        });

        // Extract from use cases
        segmentGroup.forEach(segment => {
            if (segment.content.useCases) {
                segment.content.useCases.forEach(useCase => {
                    subTopics.push({
                        id: this.generateTopicId(useCase),
                        title: useCase,
                        content: `Use case: ${useCase}`,
                        importance: 'important',
                        source: 'useCase',
                        relatedSegments: [segment.id]
                    });
                });
            }
        });

        // Remove duplicates and sort
        const uniqueTopics = this.removeDuplicateTopics(subTopics);
        const sortedTopics = this.sortTopicsByImportance(uniqueTopics);

        return sortedTopics.slice(0, 10); // Limit to top 10 subtopics
    }

    /**
     * Extract topic from text
     * @param {String} text - Input text
     * @returns {Object|null} Topic object
     */
    extractTopicFromText(text) {
        const patterns = [
            /(.+?)\s*[：:]\s*(.+)$/,  // Pattern: Topic: Description
            /(.+?)\s*[–-]\s*(.+)$/,   // Pattern: Topic - Description
            /^(.+?)\s+(.+)/,          // Pattern: Topic Description
        ];

        for (const pattern of patterns) {
            const match = text.match(pattern);
            if (match) {
                return {
                    title: match[1].trim(),
                    description: match[2] ? match[2].trim() : '',
                    importance: this.assessImportance(match[1])
                };
            }
        }

        // For single phrase, use as title with empty description
        if (text.length > 10) {
            const words = text.split(' ');
            if (words.length > 3) {
                const title = words.slice(0, 4).join(' ');
                const description = words.slice(4).join(' ');
                return {
                    title: title,
                    description: description,
                    importance: 'normal'
                };
            }
        }

        return null;
    }

    /**
     * Assess importance
     * @param {String} title - Title text
     * @returns {String} Importance level
     */
    assessImportance(title) {
        const lowerTitle = title.toLowerCase();

        if (this.criticalKeywords.some(keyword => lowerTitle.includes(keyword))) {
            return 'critical';
        }
        if (this.importantKeywords.some(keyword => lowerTitle.includes(keyword))) {
            return 'important';
        }

        return 'normal';
    }

    /**
     * Remove duplicate topics
     * @param {Array} topics - Topics array
     * @returns {Array} Unique topics
     */
    removeDuplicateTopics(topics) {
        const seen = new Set();
        return topics.filter(topic => {
            const key = topic.title.toLowerCase();
            if (seen.has(key)) {
                return false;
            }
            seen.add(key);
            return true;
        });
    }

    /**
     * Sort topics by importance
     * @param {Array} topics - Topics array
     * @returns {Array} Sorted topics
     */
    sortTopicsByImportance(topics) {
        const importanceOrder = { critical: 3, important: 2, normal: 1 };

        return topics.sort((a, b) => {
            const importanceDiff = importanceOrder[b.importance] - importanceOrder[a.importance];
            if (importanceDiff !== 0) return importanceDiff;

            // If same importance, sort by title length (shorter first)
            return a.title.length - b.title.length;
        });
    }

    /**
     * Sort branches by priority
     * @param {Array} branches - Branches array
     * @returns {Array} Sorted branches
     */
    sortBranchesByPriority(branches) {
        return branches.sort((a, b) => a.priority - b.priority);
    }

    /**
     * Calculate overall confidence
     * @param {Object} centralTopic - Central topic
     * @param {Array} branches - Branches
     * @returns {Number} Confidence score
     */
    calculateOverallConfidence(centralTopic, branches) {
        const topicConfidence = centralTopic.confidence || 0.5;

        // Calculate branch confidence
        const branchConfidence = branches.reduce((sum, branch) => {
            const subTopicConfidence = branch.subTopics.reduce((subSum, subTopic) => {
                const importanceScore = subTopic.importance === 'critical' ? 1.0 :
                                     subTopic.importance === 'important' ? 0.8 : 0.6;
                return subSum + importanceScore;
            }, 0) / Math.max(branch.subTopics.length, 1);

            return sum + subTopicConfidence;
        }, 0) / Math.max(branches.length, 1);

        return Math.min((topicConfidence + branchConfidence) / 2, 1.0);
    }

    /**
     * Generate topic ID
     * @param {String} title - Topic title
     * @returns {String} Topic ID
     */
    generateTopicId(title) {
        return title.toLowerCase()
            .replace(/[^\w\s]/gi, '')
            .replace(/\s+/g, '-')
            .substring(0, 25);
    }

    /**
     * Capitalize title
     * @param {String} title - Title string
     * @returns {String} Capitalized title
     */
    capitalizeTitle(title) {
        return title.charAt(0).toUpperCase() + title.slice(1).toLowerCase();
    }

    /**
     * Validate input
     * @param {Array} segments - Input segments
     */
    validateInput(segments) {
        if (!Array.isArray(segments)) {
            throw new Error('Input must be an array of segments');
        }

        if (segments.length === 0) {
            throw new Error('Input array cannot be empty');
        }

        segments.forEach((segment, index) => {
            if (!segment.id || !segment.title || !segment.content) {
                throw new Error(`Segment ${index} is missing required fields`);
            }
        });
    }

    /**
     * Create default mindmap structure
     * @param {Error} error - Error object
     * @returns {Object} Default structure
     */
    createDefaultMindmapStructure(error) {
        return {
            centralTopic: {
                title: "Content Extraction Failed",
                description: error.message || "Unable to extract topics from video content",
                category: "error",
                confidence: 0.0
            },
            branches: [],
            metadata: {
                totalSegments: 0,
                extractionTimestamp: new Date().toISOString(),
                confidence: 0.0,
                algorithm: this.options.algorithmVersion,
                processingTime: performance.now() - this.metrics.startTime,
                error: error.message
            }
        };
    }

    /**
     * Log performance metrics
     * @param {Number} inputSize - Input size
     * @param {Object} result - Extraction result
     */
    logMetrics(inputSize, result) {
        const metrics = {
            timestamp: new Date().toISOString(),
            inputSize: inputSize,
            processingTime: result.metadata.processingTime,
            confidence: result.metadata.confidence,
            throughput: inputSize / (result.metadata.processingTime / 1000), // segments per second
            branchesCount: result.branches.length,
            subTopicsCount: result.branches.reduce((sum, branch) => sum + branch.subTopics.length, 0),
            algorithm: this.options.algorithmVersion
        };

        console.log('Content Extraction Metrics:', metrics);

        // Check quality thresholds
        if (result.metadata.confidence < 0.6) {
            console.warn('Low extraction quality detected:', {
                confidence: result.metadata.confidence,
                suggestion: 'Consider manual review or algorithm tuning'
            });
        }
    }
}

// Export for use in other modules
if (typeof module !== 'undefined' && module.exports) {
    module.exports = EnhancedContentExtractor;
}

// Global assignment for browser use
if (typeof window !== 'undefined') {
    window.EnhancedContentExtractor = EnhancedContentExtractor;
}