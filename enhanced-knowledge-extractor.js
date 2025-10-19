/**
 * Enhanced Knowledge Extractor Integration Module
 * Integrates all enhanced content extraction algorithms into a unified system
 */

class EnhancedKnowledgeExtractor {
    constructor(options = {}) {
        this.options = {
            algorithmVersion: 'v2.0',
            enableAdvancedExtraction: true,
            enableSemanticAnalysis: true,
            enableRelationshipMapping: true,
            enableQualityValidation: false,
            ...options
        };

        // Initialize components
        this.contentExtractor = new EnhancedContentExtractor({
            algorithmVersion: this.options.algorithmVersion,
            enableCache: true,
            enableMonitoring: true
        });

        this.semanticAnalyzer = new SemanticAnalyzer({
            language: 'en',
            enableMultiLanguage: true,
            confidenceThreshold: 0.6
        });

        this.relationshipMapper = new RelationshipMapper({
            enableSemanticAnalysis: true,
            enableCooccurrenceAnalysis: true,
            enableHierarchicalAnalysis: true,
            minRelationshipStrength: 0.3
        });

        if (this.options.enableQualityValidation) {
            this.validator = new ContentExtractionValidator({
                enableDetailedReporting: true,
                enablePerformanceTesting: true,
                confidenceThreshold: 0.7
            });
        }

        // Cache for performance optimization
        this.extractionCache = new Map();
    }

    /**
     * Main extraction method - enhanced version
     * @param {Array} segments - Video segments
     * @returns {Object} Enhanced mindmap structure
     */
    extractEnhancedKnowledgeGraph(segments) {
        const cacheKey = this.generateCacheKey(segments);

        // Check cache first
        if (this.extractionCache.has(cacheKey)) {
            return this.extractionCache.get(cacheKey);
        }

        const startTime = performance.now();

        try {
            // Step 1: Extract basic mindmap structure
            const mindmapStructure = this.contentExtractor.extractMindmapStructure(segments);

            // Step 2: Enhance with semantic analysis
            if (this.options.enableSemanticAnalysis) {
                this.enhanceWithSemanticAnalysis(mindmapStructure, segments);
            }

            // Step 3: Add advanced relationship mapping
            if (this.options.enableRelationshipMapping) {
                this.addAdvancedRelationships(mindmapStructure, segments);
            }

            // Step 4: Apply post-processing optimizations
            this.optimizeStructure(mindmapStructure);

            // Step 5: Add metadata and metrics
            this.addAdvancedMetadata(mindmapStructure, segments, startTime);

            const result = mindmapStructure;

            // Cache the result
            this.extractionCache.set(cacheKey, result);

            return result;

        } catch (error) {
            console.error('Enhanced knowledge extraction failed:', error);
            return this.createFallbackStructure(error, segments);
        }
    }

    /**
     * Enhance structure with semantic analysis
     * @param {Object} structure - Mindmap structure
     * @param {Array} segments - Video segments
     */
    enhanceWithSemanticAnalysis(structure, segments) {
        // Analyze central topic
        if (structure.centralTopic) {
            const centralText = `${structure.centralTopic.title} ${structure.centralTopic.description || ''}`;
            const semanticAnalysis = this.semanticAnalyzer.analyzeText(centralText);

            structure.centralTopic.semanticAnalysis = semanticAnalysis;

            // Update confidence based on semantic analysis
            if (semanticAnalysis.categories.length > 0) {
                const avgCategoryConfidence = semanticAnalysis.categories.reduce(
                    (sum, cat) => sum + cat.confidence, 0
                ) / semanticAnalysis.categories.length;

                structure.centralTopic.confidence = Math.max(
                    structure.centralTopic.confidence || 0,
                    avgCategoryConfidence * 0.8
                );
            }
        }

        // Analyze branches
        structure.branches.forEach(branch => {
            const branchText = `${branch.title} ${branch.content.summary || ''}`;
            const semanticAnalysis = this.semanticAnalyzer.analyzeText(branchText);

            branch.semanticAnalysis = semanticAnalysis;

            // Enhance subtopics
            if (branch.subTopics) {
                branch.subTopics.forEach(subtopic => {
                    const subtopicText = `${subtopic.title} ${subtopic.content || ''}`;
                    const subtopicSemantic = this.semanticAnalyzer.analyzeText(subtopicText);
                    subtopic.semanticAnalysis = subtopicSemantic;

                    // Update importance based on semantic analysis
                    if (subtopicSemantic.importance && subtopicSemantic.importance.score > 0.7) {
                        subtopic.importance = this.upgradeImportance(subtopic.importance);
                    }
                });
            }
        });
    }

    /**
     * Add advanced relationships
     * @param {Object} structure - Mindmap structure
     * @param {Array} segments - Video segments
     */
    addAdvancedRelationships(structure, segments) {
        // Extract all concepts from the structure
        const concepts = this.extractConceptsFromStructure(structure);

        // Map relationships using advanced algorithm
        const relationships = this.relationshipMapper.mapRelationships(concepts, segments);

        // Add relationships to structure
        structure.relationships = relationships;

        // Enhance branches with relationship information
        this.enhanceBranchesWithRelationships(structure, relationships);
    }

    /**
     * Extract concepts from mindmap structure
     * @param {Object} structure - Mindmap structure
     * @returns {Array} Concepts array
     */
    extractConceptsFromStructure(structure) {
        const concepts = [];

        // Add central topic as concept
        if (structure.centralTopic) {
            concepts.push({
                id: this.generateConceptId(structure.centralTopic.title),
                label: structure.centralTopic.title,
                category: structure.centralTopic.category,
                importance: 'critical',
                segments: [],
                description: structure.centralTopic.description,
                type: 'central-topic'
            });
        }

        // Add branch concepts
        structure.branches.forEach(branch => {
            concepts.push({
                id: this.generateConceptId(branch.title),
                label: branch.title,
                category: branch.category,
                importance: this.mapPriorityToImportance(branch.priority),
                segments: [],
                description: branch.content.summary,
                type: 'branch'
            });

            // Add subtopic concepts
            if (branch.subTopics) {
                branch.subTopics.forEach(subtopic => {
                    concepts.push({
                        id: subtopic.id || this.generateConceptId(subtopic.title),
                        label: subtopic.title,
                        category: branch.category,
                        importance: subtopic.importance,
                        segments: subtopic.relatedSegments || [],
                        description: subtopic.content,
                        type: 'subtopic'
                    });
                });
            }
        });

        return concepts;
    }

    /**
     * Enhance branches with relationship information
     * @param {Object} structure - Mindmap structure
     * @param {Array} relationships - Relationships array
     */
    enhanceBranchesWithRelationships(structure, relationships) {
        // Create relationship map for quick lookup
        const relationshipMap = new Map();
        relationships.forEach(rel => {
            if (!relationshipMap.has(rel.source)) {
                relationshipMap.set(rel.source, []);
            }
            relationshipMap.get(rel.source).push(rel);
        });

        // Enhance branches
        structure.branches.forEach(branch => {
            const branchId = this.generateConceptId(branch.title);
            const branchRelationships = relationshipMap.get(branchId) || [];

            branch.relationships = branchRelationships;

            // Enhance subtopics
            if (branch.subTopics) {
                branch.subTopics.forEach(subtopic => {
                    const subtopicId = subtopic.id || this.generateConceptId(subtopic.title);
                    const subtopicRelationships = relationshipMap.get(subtopicId) || [];
                    subtopic.relationships = subtopicRelationships;
                });
            }
        });
    }

    /**
     * Optimize structure
     * @param {Object} structure - Mindmap structure
     */
    optimizeStructure(structure) {
        // Sort branches by priority and importance
        structure.branches.sort((a, b) => {
            const priorityDiff = a.priority - b.priority;
            if (priorityDiff !== 0) return priorityDiff;

            // Sort by semantic confidence if available
            const aSemantic = a.semanticAnalysis?.categories?.[0]?.confidence || 0;
            const bSemantic = b.semanticAnalysis?.categories?.[0]?.confidence || 0;
            return bSemantic - aSemantic;
        });

        // Sort subtopics within each branch
        structure.branches.forEach(branch => {
            if (branch.subTopics) {
                branch.subTopics.sort((a, b) => {
                    const importanceOrder = { critical: 3, important: 2, normal: 1 };
                    const importanceDiff = importanceOrder[b.importance] - importanceOrder[a.importance];

                    if (importanceDiff !== 0) return importanceDiff;

                    // Sort by semantic confidence
                    const aSemantic = a.semanticAnalysis?.categories?.[0]?.confidence || 0;
                    const bSemantic = b.semanticAnalysis?.categories?.[0]?.confidence || 0;
                    return bSemantic - aSemantic;
                });
            }
        });

        // Limit number of branches and subtopics for better visualization
        structure.branches = structure.branches.slice(0, 12);
        structure.branches.forEach(branch => {
            if (branch.subTopics) {
                branch.subTopics = branch.subTopics.slice(0, 8);
            }
        });
    }

    /**
     * Add advanced metadata
     * @param {Object} structure - Mindmap structure
     * @param {Array} segments - Original segments
     * @param {Number} startTime - Processing start time
     */
    addAdvancedMetadata(structure, segments, startTime) {
        const endTime = performance.now();
        const processingTime = endTime - startTime;

        structure.metadata = {
            ...structure.metadata,
            processingTime: processingTime,
            algorithmVersion: this.options.algorithmVersion,
            features: {
                advancedExtraction: this.options.enableAdvancedExtraction,
                semanticAnalysis: this.options.enableSemanticAnalysis,
                relationshipMapping: this.options.enableRelationshipMapping,
                qualityValidation: this.options.enableQualityValidation
            },
            statistics: {
                totalConcepts: this.countConcepts(structure),
                totalRelationships: structure.relationships?.length || 0,
                averageConfidence: this.calculateAverageConfidence(structure),
                semanticCategories: this.countSemanticCategories(structure)
            },
            performance: {
                cacheHits: this.extractionCache.size,
                processingRate: segments.length / (processingTime / 1000), // segments per second
                memoryEfficiency: this.estimateMemoryEfficiency(structure)
            }
        };
    }

    /**
     * Generate cache key
     * @param {Array} segments - Input segments
     * @returns {String} Cache key
     */
    generateCacheKey(segments) {
        const segmentHash = segments.map(s => `${s.id}:${s.title}`).join('|');
        return this.simpleHash(segmentHash);
    }

    /**
     * Simple hash function
     * @param {String} str - Input string
     * @returns {String} Hash
     */
    simpleHash(str) {
        let hash = 0;
        for (let i = 0; i < str.length; i++) {
            const char = str.charCodeAt(i);
            hash = ((hash << 5) - hash) + char;
            hash = hash & hash; // Convert to 32-bit integer
        }
        return hash.toString(36);
    }

    /**
     * Generate concept ID
     * @param {String} title - Concept title
     * @returns {String} Concept ID
     */
    generateConceptId(title) {
        return title.toLowerCase()
            .replace(/[^\w\s]/gi, '')
            .replace(/\s+/g, '-')
            .substring(0, 30);
    }

    /**
     * Map priority to importance
     * @param {Number} priority - Priority number
     * @returns {String} Importance level
     */
    mapPriorityToImportance(priority) {
        if (priority <= 2) return 'critical';
        if (priority <= 4) return 'important';
        return 'normal';
    }

    /**
     * Upgrade importance level
     * @param {String} currentImportance - Current importance
     * @returns {String} Upgraded importance
     */
    upgradeImportance(currentImportance) {
        const upgradeMap = {
            'supplementary': 'normal',
            'normal': 'important',
            'important': 'critical',
            'critical': 'critical'
        };

        return upgradeMap[currentImportance] || currentImportance;
    }

    /**
     * Count concepts in structure
     * @param {Object} structure - Mindmap structure
     * @returns {Number} Concept count
     */
    countConcepts(structure) {
        let count = 0;
        if (structure.centralTopic) count++;

        structure.branches.forEach(branch => {
            count++;
            if (branch.subTopics) {
                count += branch.subTopics.length;
            }
        });

        return count;
    }

    /**
     * Calculate average confidence
     * @param {Object} structure - Mindmap structure
     * @returns {Number} Average confidence
     */
    calculateAverageConfidence(structure) {
        let totalConfidence = 0;
        let count = 0;

        if (structure.centralTopic?.confidence) {
            totalConfidence += structure.centralTopic.confidence;
            count++;
        }

        structure.branches.forEach(branch => {
            if (branch.semanticAnalysis?.categories?.length > 0) {
                const avgConfidence = branch.semanticAnalysis.categories.reduce(
                    (sum, cat) => sum + cat.confidence, 0
                ) / branch.semanticAnalysis.categories.length;
                totalConfidence += avgConfidence;
                count++;
            }
        });

        return count > 0 ? totalConfidence / count : 0;
    }

    /**
     * Count semantic categories
     * @param {Object} structure - Mindmap structure
     * @returns {Number} Category count
     */
    countSemanticCategories(structure) {
        const categories = new Set();

        if (structure.centralTopic?.semanticAnalysis?.categories) {
            structure.centralTopic.semanticAnalysis.categories.forEach(cat => {
                categories.add(cat.category);
            });
        }

        structure.branches.forEach(branch => {
            if (branch.semanticAnalysis?.categories) {
                branch.semanticAnalysis.categories.forEach(cat => {
                    categories.add(cat.category);
                });
            }
        });

        return categories.size;
    }

    /**
     * Estimate memory efficiency
     * @param {Object} structure - Mindmap structure
     * @returns {Number} Memory efficiency score
     */
    estimateMemoryEfficiency(structure) {
        const structureSize = JSON.stringify(structure).length;
        const conceptCount = this.countConcepts(structure);

        // Calculate efficiency as concepts per kilobyte
        return conceptCount / (structureSize / 1024);
    }

    /**
     * Create fallback structure
     * @param {Error} error - Error object
     * @param {Array} segments - Input segments
     * @returns {Object} Fallback structure
     */
    createFallbackStructure(error, segments) {
        return {
            centralTopic: {
                title: "Content Extraction Failed",
                description: error.message || "An error occurred during content extraction",
                category: "error",
                confidence: 0.0
            },
            branches: [],
            relationships: [],
            metadata: {
                totalSegments: segments?.length || 0,
                extractionTimestamp: new Date().toISOString(),
                confidence: 0.0,
                algorithm: this.options.algorithmVersion,
                processingTime: 0,
                error: error.message,
                fallback: true
            }
        };
    }

    /**
     * Run validation (if enabled)
     * @returns {Object} Validation results
     */
    async runValidation() {
        if (!this.validator) {
            return {
                error: 'Quality validation not enabled. Enable with enableQualityValidation: true option.'
            };
        }

        return await this.validator.validateExtractor((segments) => {
            return this.extractEnhancedKnowledgeGraph(segments);
        });
    }

    /**
     * Get performance metrics
     * @returns {Object} Performance metrics
     */
    getPerformanceMetrics() {
        return {
            cacheSize: this.extractionCache.size,
            cacheHitRate: this.options.enableMonitoring ? 'Available in detailed logs' : 'Monitoring disabled',
            algorithmVersion: this.options.algorithmVersion,
            features: {
                advancedExtraction: this.options.enableAdvancedExtraction,
                semanticAnalysis: this.options.enableSemanticAnalysis,
                relationshipMapping: this.options.enableRelationshipMapping,
                qualityValidation: this.options.enableQualityValidation
            }
        };
    }

    /**
     * Clear cache
     */
    clearCache() {
        this.extractionCache.clear();
    }

    /**
     * Export configuration
     * @returns {Object} Current configuration
     */
    exportConfiguration() {
        return {
            options: this.options,
            components: {
                contentExtractor: this.contentExtractor.options,
                semanticAnalyzer: this.semanticAnalyzer.options,
                relationshipMapper: this.relationshipMapper.options
            },
            performance: this.getPerformanceMetrics()
        };
    }
}

// Export for use in other modules
if (typeof module !== 'undefined' && module.exports) {
    module.exports = EnhancedKnowledgeExtractor;
}

// Global assignment for browser use
if (typeof window !== 'undefined') {
    window.EnhancedKnowledgeExtractor = EnhancedKnowledgeExtractor;
}