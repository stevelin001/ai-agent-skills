/**
 * Advanced Semantic Analysis and Categorization System
 * Provides intelligent text analysis, concept categorization, and semantic understanding
 */

class SemanticAnalyzer {
    constructor(options = {}) {
        this.options = {
            language: 'en',
            enableMultiLanguage: true,
            confidenceThreshold: 0.6,
            ...options
        };

        // Initialize semantic components
        this.initializeSemanticComponents();
    }

    /**
     * Initialize semantic analysis components
     */
    initializeSemanticComponents() {
        // Semantic categories with detailed definitions
        this.semanticCategories = {
            'core-technology': {
                keywords: [
                    'sdk', 'api', 'claude code', 'programmatic', 'json', 'streaming',
                    'framework', 'library', 'interface', 'protocol', 'architecture',
                    'system', 'platform', 'engine', 'runtime', 'environment'
                ],
                patterns: [
                    /(?:software development kit|application programming interface)/i,
                    /(?:programming interface|development framework)/i
                ],
                weight: 1.0,
                description: 'Core technological components and platforms'
            },
            'integration': {
                keywords: [
                    'github', 'actions', 'ci/cd', 'integration', 'automation',
                    'deployment', 'pipeline', 'workflow', 'tools', 'connector',
                    'bridge', 'adapter', 'plugin', 'extension', 'compatibility'
                ],
                patterns: [
                    /(?:continuous integration|continuous deployment)/i,
                    /(?:workflow automation|build pipeline)/i
                ],
                weight: 0.9,
                description: 'Integration and automation tools and processes'
            },
            'use-case': {
                keywords: [
                    'code generation', 'log analysis', 'web-based', 'scripting',
                    'pipeline', 'automation', 'monitoring', 'testing', 'debugging',
                    'documentation', 'refactoring', 'optimization', 'scaling'
                ],
                patterns: [
                    /(?:use case|application scenario|practical application)/i,
                    /(?:real-world example|implementation scenario)/i
                ],
                weight: 0.8,
                description: 'Practical applications and use cases'
            },
            'feature': {
                keywords: [
                    'feature', 'capability', 'support', 'output', 'headless',
                    'real-time', 'async', 'streaming', 'interactive', 'dynamic',
                    'responsive', 'scalable', 'performant', 'efficient'
                ],
                patterns: [
                    /(?:feature set|functionality|capabilities)/i,
                    /(?:performance feature|technical capability)/i
                ],
                weight: 0.7,
                description: 'Features and technical capabilities'
            },
            'setup': {
                keywords: [
                    'installation', 'setup', 'configuration', 'getting started',
                    'install', 'configure', 'begin', 'start', 'init', 'onboard',
                    'prerequisites', 'requirements', 'dependencies', 'environment'
                ],
                patterns: [
                    /(?:installation guide|setup instructions)/i,
                    /(?:getting started|quick start|initial setup)/i
                ],
                weight: 0.6,
                description: 'Setup, installation, and configuration processes'
            },
            'best-practice': {
                keywords: [
                    'best practice', 'guideline', 'recommendation', 'tip',
                    'optimization', 'pattern', 'approach', 'methodology',
                    'standard', 'convention', 'principle', 'rule'
                ],
                patterns: [
                    /(?:best practice|recommended approach)/i,
                    /(?:guideline|standard practice)/i
                ],
                weight: 0.8,
                description: 'Best practices and recommended approaches'
            },
            'troubleshooting': {
                keywords: [
                    'error', 'issue', 'problem', 'debug', 'fix', 'resolve',
                    'troubleshoot', 'diagnose', 'solution', 'workaround',
                    'common issue', 'faq', 'help', 'support'
                ],
                patterns: [
                    /(?:troubleshooting|problem solving)/i,
                    /(?:common error|known issue)/i
                ],
                weight: 0.7,
                description: 'Error handling and troubleshooting guidance'
            }
        };

        // Importance indicators
        this.importanceIndicators = {
            critical: {
                keywords: [
                    'critical', 'essential', 'required', 'must', 'mandatory',
                    'fundamental', 'core', 'primary', 'key', 'vital',
                    'indispensable', 'prerequisite', 'foundation'
                ],
                patterns: [
                    /(?:must have|required for)/i,
                    /(?:critical component|essential feature)/i
                ],
                score: 1.0
            },
            important: {
                keywords: [
                    'important', 'significant', 'major', 'main', 'primary',
                    'valuable', 'beneficial', 'useful', 'helpful',
                    'recommended', 'advantageous', 'preferred'
                ],
                patterns: [
                    /(?:important to|significant for)/i,
                    /(?:highly recommended|strongly suggest)/i
                ],
                score: 0.7
            },
            supplementary: {
                keywords: [
                    'optional', 'additional', 'extra', 'bonus', 'nice-to-have',
                    'enhancement', 'improvement', 'optimization', 'refinement'
                ],
                patterns: [
                    /(?:optional feature|enhancement)/i,
                    /(?:nice to have|additional benefit)/i
                ],
                score: 0.4
            }
        };

        // Semantic relationship patterns
        this.relationshipPatterns = {
            causation: [
                /(?:because|since|due to|as a result of|leads to|causes)/i,
                /(?:results in|produces|generates|creates)/i
            ],
            enablement: [
                /(?:enables|allows|permits|makes possible|facilitates)/i,
                /(?:provides|offers|gives|supports)/i
            ],
            dependency: [
                /(?:requires|needs|depends on|relies on)/i,
                /(?:prerequisite|condition for)/i
            ],
            enhancement: [
                /(?:enhances|improves|optimizes|refines|upgrades)/i,
                /(?:better than|superior to|more efficient)/i
            ],
            comparison: [
                /(?:similar to|like|compared to|versus|vs)/i,
                /(?:different from|unlike|in contrast)/i
            ],
            example: [
                /(?:for example|such as|like|including)/i,
                /(?:demonstration|illustration|showcase)/i
            ]
        };

        // Technical domain patterns
        this.technicalDomains = {
            'software-development': {
                keywords: ['code', 'programming', 'development', 'software', 'application'],
                weight: 1.0
            },
            'devops-automation': {
                keywords: ['devops', 'ci/cd', 'deployment', 'automation', 'pipeline'],
                weight: 0.9
            },
            'ai-ml': {
                keywords: ['ai', 'machine learning', 'artificial intelligence', 'model', 'training'],
                weight: 0.95
            },
            'web-development': {
                keywords: ['web', 'frontend', 'backend', 'api', 'http', 'javascript'],
                weight: 0.85
            },
            'cloud-computing': {
                keywords: ['cloud', 'aws', 'azure', 'gcp', 'serverless', 'container'],
                weight: 0.9
            }
        };
    }

    /**
     * Analyze text and return semantic classification
     * @param {String} text - Input text
     * @returns {Object} Semantic analysis results
     */
    analyzeText(text) {
        const normalizedText = this.normalizeText(text);

        return {
            categories: this.classifyCategories(normalizedText),
            importance: this.assessImportance(normalizedText),
            domains: this.identifyDomains(normalizedText),
            relationships: this.extractRelationships(normalizedText),
            entities: this.extractEntities(normalizedText),
            sentiment: this.analyzeSentiment(normalizedText),
            complexity: this.assessComplexity(normalizedText)
        };
    }

    /**
     * Classify text into semantic categories
     * @param {String} text - Normalized text
     * @returns {Array} Category classifications
     */
    classifyCategories(text) {
        const classifications = [];

        Object.entries(this.semanticCategories).forEach(([category, config]) => {
            const score = this.calculateCategoryScore(text, config);

            if (score >= this.options.confidenceThreshold) {
                classifications.push({
                    category: category,
                    score: score,
                    confidence: this.calculateConfidence(score, config.weight),
                    description: config.description,
                    evidence: this.getCategoryEvidence(text, config)
                });
            }
        });

        // Sort by confidence score
        return classifications.sort((a, b) => b.confidence - a.confidence);
    }

    /**
     * Calculate category score
     * @param {String} text - Input text
     * @param {Object} config - Category configuration
     * @returns {Number} Category score (0-1)
     */
    calculateCategoryScore(text, config) {
        let keywordScore = 0;
        let patternScore = 0;

        // Calculate keyword matching score
        const textWords = text.split(/\s+/);
        const keywordMatches = config.keywords.filter(keyword =>
            textWords.some(word => word.includes(keyword.toLowerCase()) ||
                               keyword.toLowerCase().includes(word))
        );

        keywordScore = keywordMatches.length / config.keywords.length;

        // Calculate pattern matching score
        const patternMatches = config.patterns.filter(pattern =>
            pattern.test(text)
        );

        patternScore = patternMatches.length / config.patterns.length;

        // Combine scores with weights
        const combinedScore = (keywordScore * 0.7 + patternScore * 0.3) * config.weight;

        return Math.min(combinedScore, 1.0);
    }

    /**
     * Calculate confidence score
     * @param {Number} score - Category score
     * @param {Number} weight - Category weight
     * @returns {Number} Confidence score (0-1)
     */
    calculateConfidence(score, weight) {
        // Adjust confidence based on score and category weight
        const baseConfidence = score * weight;
        const adjustedConfidence = Math.min(baseConfidence + (1 - baseConfidence) * 0.2, 1.0);

        return adjustedConfidence;
    }

    /**
     * Get category evidence
     * @param {String} text - Input text
     * @param {Object} config - Category configuration
     * @returns {Array} Evidence items
     */
    getCategoryEvidence(text, config) {
        const evidence = [];

        // Find keyword evidence
        config.keywords.forEach(keyword => {
            if (text.toLowerCase().includes(keyword.toLowerCase())) {
                evidence.push({
                    type: 'keyword',
                    match: keyword,
                    context: this.extractContext(text, keyword, 50)
                });
            }
        });

        // Find pattern evidence
        config.patterns.forEach(pattern => {
            const matches = text.match(pattern);
            if (matches) {
                evidence.push({
                    type: 'pattern',
                    match: matches[0],
                    context: this.extractContext(text, matches[0], 50)
                });
            }
        });

        return evidence;
    }

    /**
     * Extract context around a match
     * @param {String} text - Full text
     * @param {String} match - Matched text
     * @param {Number} windowSize - Context window size
     * @returns {String} Context snippet
     */
    extractContext(text, match, windowSize) {
        const index = text.toLowerCase().indexOf(match.toLowerCase());
        if (index === -1) return '';

        const start = Math.max(0, index - windowSize);
        const end = Math.min(text.length, index + match.length + windowSize);

        return text.substring(start, end).trim();
    }

    /**
     * Assess importance of text
     * @param {String} text - Normalized text
     * @returns {Object} Importance assessment
     */
    assessImportance(text) {
        let maxScore = 0;
        let bestMatch = null;

        Object.entries(this.importanceIndicators).forEach(([level, config]) => {
            const score = this.calculateImportanceScore(text, config);

            if (score > maxScore) {
                maxScore = score;
                bestMatch = {
                    level: level,
                    score: score,
                    confidence: score * config.score,
                    evidence: this.getImportanceEvidence(text, config)
                };
            }
        });

        return bestMatch || {
            level: 'supplementary',
            score: 0.3,
            confidence: 0.3,
            evidence: []
        };
    }

    /**
     * Calculate importance score
     * @param {String} text - Input text
     * @param {Object} config - Importance configuration
     * @returns {Number} Importance score (0-1)
     */
    calculateImportanceScore(text, config) {
        let keywordScore = 0;
        let patternScore = 0;

        // Calculate keyword score
        const textWords = text.split(/\s+/);
        const keywordMatches = config.keywords.filter(keyword =>
            textWords.some(word => word.includes(keyword.toLowerCase()))
        );

        keywordScore = keywordMatches.length / Math.max(config.keywords.length, 1);

        // Calculate pattern score
        const patternMatches = config.patterns.filter(pattern =>
            pattern.test(text)
        );

        patternScore = patternMatches.length / Math.max(config.patterns.length, 1);

        // Combine scores
        return Math.min((keywordScore * 0.6 + patternScore * 0.4) * config.score, 1.0);
    }

    /**
     * Get importance evidence
     * @param {String} text - Input text
     * @param {Object} config - Importance configuration
     * @returns {Array} Evidence items
     */
    getImportanceEvidence(text, config) {
        const evidence = [];

        config.keywords.forEach(keyword => {
            if (text.toLowerCase().includes(keyword.toLowerCase())) {
                evidence.push({
                    type: 'keyword',
                    match: keyword,
                    context: this.extractContext(text, keyword, 30)
                });
            }
        });

        config.patterns.forEach(pattern => {
            const matches = text.match(pattern);
            if (matches) {
                evidence.push({
                    type: 'pattern',
                    match: matches[0],
                    context: this.extractContext(text, matches[0], 30)
                });
            }
        });

        return evidence;
    }

    /**
     * Identify technical domains
     * @param {String} text - Normalized text
     * @returns {Array} Domain identifications
     */
    identifyDomains(text) {
        const domains = [];

        Object.entries(this.technicalDomains).forEach(([domain, config]) => {
            const score = this.calculateDomainScore(text, config);

            if (score >= this.options.confidenceThreshold) {
                domains.push({
                    domain: domain,
                    score: score,
                    confidence: score * config.weight,
                    evidence: this.getDomainEvidence(text, config)
                });
            }
        });

        return domains.sort((a, b) => b.confidence - a.confidence);
    }

    /**
     * Calculate domain score
     * @param {String} text - Input text
     * @param {Object} config - Domain configuration
     * @returns {Number} Domain score (0-1)
     */
    calculateDomainScore(text, config) {
        const textWords = text.split(/\s+/);
        const keywordMatches = config.keywords.filter(keyword =>
            textWords.some(word => word.includes(keyword.toLowerCase()))
        );

        const score = keywordMatches.length / config.keywords.length;
        return Math.min(score * config.weight, 1.0);
    }

    /**
     * Get domain evidence
     * @param {String} text - Input text
     * @param {Object} config - Domain configuration
     * @returns {Array} Evidence items
     */
    getDomainEvidence(text, config) {
        const evidence = [];

        config.keywords.forEach(keyword => {
            if (text.toLowerCase().includes(keyword.toLowerCase())) {
                evidence.push({
                    type: 'keyword',
                    match: keyword,
                    context: this.extractContext(text, keyword, 40)
                });
            }
        });

        return evidence;
    }

    /**
     * Extract semantic relationships
     * @param {String} text - Normalized text
     * @returns {Array} Relationship extractions
     */
    extractRelationships(text) {
        const relationships = [];

        Object.entries(this.relationshipPatterns).forEach(([type, patterns]) => {
            patterns.forEach(pattern => {
                const matches = text.match(pattern);
                if (matches) {
                    relationships.push({
                        type: type,
                        match: matches[0],
                        context: this.extractContext(text, matches[0], 60),
                        confidence: 0.8
                    });
                }
            });
        });

        return relationships;
    }

    /**
     * Extract named entities
     * @param {String} text - Normalized text
     * @returns {Array} Entity extractions
     */
    extractEntities(text) {
        const entities = [];

        // Extract technology names
        const techPatterns = [
            /([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\s+(?:SDK|API|framework)/g,
            /(?:Claude|GitHub|AWS|Azure|Google|Microsoft|Apple)/g,
            /\b[A-Z]{2,}\b/g  // Acronyms
        ];

        techPatterns.forEach(pattern => {
            const matches = text.match(pattern);
            if (matches) {
                matches.forEach(match => {
                    if (match.length > 2) {  // Filter out short matches
                        entities.push({
                            type: 'technology',
                            text: match,
                            context: this.extractContext(text, match, 30),
                            confidence: 0.7
                        });
                    }
                });
            }
        });

        // Extract file extensions and code references
        const codePatterns = [
            /\w+\.(js|ts|py|java|cpp|go|rs|html|css|json|xml|yaml|yml)/g,
            /`([^`]+)`/g,  // Code in backticks
            /"([^"]+\.(?:js|ts|py|html|css))"/g  // Files in quotes
        ];

        codePatterns.forEach(pattern => {
            const matches = text.match(pattern);
            if (matches) {
                matches.forEach(match => {
                    entities.push({
                        type: 'code',
                        text: match,
                        context: this.extractContext(text, match, 30),
                        confidence: 0.8
                    });
                });
            }
        });

        return entities;
    }

    /**
     * Analyze sentiment
     * @param {String} text - Normalized text
     * @returns {Object} Sentiment analysis
     */
    analyzeSentiment(text) {
        const positiveWords = [
            'good', 'great', 'excellent', 'amazing', 'wonderful', 'fantastic',
            'helpful', 'useful', 'effective', 'efficient', 'powerful',
            'easy', 'simple', 'intuitive', 'robust', 'reliable'
        ];

        const negativeWords = [
            'bad', 'poor', 'terrible', 'awful', 'difficult', 'complex',
            'confusing', 'limited', 'restricted', 'problematic', 'issue',
            'error', 'bug', 'flaw', 'weakness', 'disadvantage'
        ];

        const textWords = text.toLowerCase().split(/\s+/);

        const positiveCount = textWords.filter(word =>
            positiveWords.some(pos => word.includes(pos) || pos.includes(word))
        ).length;

        const negativeCount = textWords.filter(word =>
            negativeWords.some(neg => word.includes(neg) || neg.includes(word))
        ).length;

        const totalWords = textWords.length;
        const sentimentScore = (positiveCount - negativeCount) / Math.max(totalWords, 1);

        let sentiment = 'neutral';
        let confidence = Math.abs(sentimentScore);

        if (sentimentScore > 0.1) {
            sentiment = 'positive';
        } else if (sentimentScore < -0.1) {
            sentiment = 'negative';
        }

        return {
            sentiment: sentiment,
            score: sentimentScore,
            confidence: Math.min(confidence * 2, 1.0),  // Scale confidence
            positiveWords: positiveCount,
            negativeWords: negativeCount
        };
    }

    /**
     * Assess text complexity
     * @param {String} text - Normalized text
     * @returns {Object} Complexity assessment
     */
    assessComplexity(text) {
        const words = text.split(/\s+/);
        const sentences = text.split(/[.!?]+/).filter(s => s.trim().length > 0);

        // Average sentence length
        const avgSentenceLength = words.length / Math.max(sentences.length, 1);

        // Average word length
        const avgWordLength = words.reduce((sum, word) => sum + word.length, 0) / Math.max(words.length, 1);

        // Technical term density
        const technicalTerms = words.filter(word =>
            word.length > 8 || /[A-Z]/.test(word)
        ).length;
        const technicalDensity = technicalTerms / Math.max(words.length, 1);

        // Calculate complexity score
        const complexityScore = (
            Math.min(avgSentenceLength / 20, 1) * 0.4 +
            Math.min(avgWordLength / 8, 1) * 0.3 +
            Math.min(technicalDensity * 5, 1) * 0.3
        );

        let complexityLevel = 'simple';
        if (complexityScore > 0.7) {
            complexityLevel = 'complex';
        } else if (complexityScore > 0.4) {
            complexityLevel = 'moderate';
        }

        return {
            level: complexityLevel,
            score: complexityScore,
            avgSentenceLength: avgSentenceLength,
            avgWordLength: avgWordLength,
            technicalDensity: technicalDensity,
            wordCount: words.length,
            sentenceCount: sentences.length
        };
    }

    /**
     * Normalize text for analysis
     * @param {String} text - Input text
     * @returns {String} Normalized text
     */
    normalizeText(text) {
        return text
            .toLowerCase()
            .replace(/[^\w\s\.\!?]/g, ' ')  // Remove special characters except punctuation
            .replace(/\s+/g, ' ')  // Normalize whitespace
            .trim();
    }

    /**
     * Batch analyze multiple texts
     * @param {Array} texts - Array of texts
     * @returns {Array} Analysis results
     */
    batchAnalyze(texts) {
        return texts.map(text => this.analyzeText(text));
    }

    /**
     * Compare two semantic analyses
     * @param {Object} analysis1 - First analysis
     * @param {Object} analysis2 - Second analysis
     * @returns {Object} Comparison results
     */
    compareAnalyses(analysis1, analysis2) {
        const categorySimilarity = this.calculateCategorySimilarity(
            analysis1.categories, analysis2.categories
        );

        const domainSimilarity = this.calculateDomainSimilarity(
            analysis1.domains, analysis2.domains
        );

        const importanceDiff = Math.abs(
            this.getImportanceScore(analysis1.importance) -
            this.getImportanceScore(analysis2.importance)
        );

        const overallSimilarity = (categorySimilarity + domainSimilarity) / 2;

        return {
            overallSimilarity: overallSimilarity,
            categorySimilarity: categorySimilarity,
            domainSimilarity: domainSimilarity,
            importanceDifference: importanceDiff,
            isSimilar: overallSimilarity > 0.7,
            recommendation: overallSimilarity > 0.7 ? 'Related content' : 'Different topics'
        };
    }

    /**
     * Calculate category similarity
     * @param {Array} categories1 - First categories
     * @param {Array} categories2 - Second categories
     * @returns {Number} Similarity score (0-1)
     */
    calculateCategorySimilarity(categories1, categories2) {
        const cats1 = new Set(categories1.map(c => c.category));
        const cats2 = new Set(categories2.map(c => c.category));

        const intersection = new Set([...cats1].filter(cat => cats2.has(cat)));
        const union = new Set([...cats1, ...cats2]);

        return intersection.size / union.size;
    }

    /**
     * Calculate domain similarity
     * @param {Array} domains1 - First domains
     * @param {Array} domains2 - Second domains
     * @returns {Number} Similarity score (0-1)
     */
    calculateDomainSimilarity(domains1, domains2) {
        const doms1 = new Set(domains1.map(d => d.domain));
        const doms2 = new Set(domains2.map(d => d.domain));

        const intersection = new Set([...doms1].filter(dom => doms2.has(dom)));
        const union = new Set([...doms1, ...doms2]);

        return intersection.size / union.size;
    }

    /**
     * Get importance score
     * @param {Object} importance - Importance object
     * @returns {Number} Importance score (0-1)
     */
    getImportanceScore(importance) {
        const scores = {
            critical: 1.0,
            important: 0.7,
            supplementary: 0.4
        };
        return scores[importance.level] || 0.3;
    }
}

// Export for use in other modules
if (typeof module !== 'undefined' && module.exports) {
    module.exports = SemanticAnalyzer;
}

// Global assignment for browser use
if (typeof window !== 'undefined') {
    window.SemanticAnalyzer = SemanticAnalyzer;
}