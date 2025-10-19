/**
 * Advanced Relationship Mapping Algorithm
 * Complements the Enhanced Content Extractor with intelligent relationship detection
 */

class RelationshipMapper {
    constructor(options = {}) {
        this.options = {
            enableSemanticAnalysis: true,
            enableCooccurrenceAnalysis: true,
            enableHierarchicalAnalysis: true,
            minRelationshipStrength: 0.3,
            ...options
        };

        // Relationship types
        this.relationshipTypes = {
            'enables': { strength: 0.9, direction: 'bidirectional' },
            'integrates': { strength: 0.8, direction: 'bidirectional' },
            'supports': { strength: 0.7, direction: 'bidirectional' },
            'enhances': { strength: 0.6, direction: 'unidirectional' },
            'related': { strength: 0.4, direction: 'bidirectional' },
            'contrasts': { strength: 0.3, direction: 'bidirectional' },
            'depends': { strength: 0.8, direction: 'unidirectional' },
            'includes': { strength: 0.6, direction: 'unidirectional' },
            'exemplifies': { strength: 0.5, direction: 'unidirectional' }
        };

        // Semantic relationship patterns
        this.semanticPatterns = {
            'enables': [
                /(?:enables?|allows?|provides?|makes possible)\s+(\w+)/i,
                /(\w+)\s+(?:can|is able to)\s+/i
            ],
            'integrates': [
                /(?:integrates?|works with|combines)\s+(?:with\s+)?(\w+)/i,
                /(\w+)\s+(?:integration|compatible)/i
            ],
            'supports': [
                /(?:supports?|helps|assists)\s+(\w+)/i,
                /(\w+)\s+(?:support|assistance)/i
            ],
            'depends': [
                /(?:requires?|needs?|depends on)\s+(\w+)/i,
                /(\w+)\s+(?:requirement|dependency)/i
            ],
            'enhances': [
                /(?:enhances?|improves?|optimizes?)\s+(\w+)/i,
                /(\w+)\s+(?:enhancement|improvement)/i
            ]
        };
    }

    /**
     * Map relationships between concepts
     * @param {Array} concepts - Array of concepts
     * @param {Array} segments - Video segments
     * @returns {Array} Relationships
     */
    mapRelationships(concepts, segments) {
        const relationships = [];

        // Co-occurrence based relationships
        if (this.options.enableCooccurrenceAnalysis) {
            const cooccurrenceRelationships = this.analyzeCooccurrence(concepts, segments);
            relationships.push(...cooccurrenceRelationships);
        }

        // Semantic analysis based relationships
        if (this.options.enableSemanticAnalysis) {
            const semanticRelationships = this.analyzeSemanticRelationships(concepts, segments);
            relationships.push(...semanticRelationships);
        }

        // Hierarchical relationships
        if (this.options.enableHierarchicalAnalysis) {
            const hierarchicalRelationships = this.analyzeHierarchicalRelationships(concepts);
            relationships.push(...hierarchicalRelationships);
        }

        // Category-based relationships
        const categoricalRelationships = this.analyzeCategoricalRelationships(concepts);
        relationships.push(...categoricalRelationships);

        // Temporal relationships (based on segment order)
        const temporalRelationships = this.analyzeTemporalRelationships(concepts, segments);
        relationships.push(...temporalRelationships);

        // Deduplicate and score relationships
        const processedRelationships = this.processRelationships(relationships);

        return processedRelationships;
    }

    /**
     * Analyze co-occurrence relationships
     * @param {Array} concepts - Concepts array
     * @param {Array} segments - Video segments
     * @returns {Array} Co-occurrence relationships
     */
    analyzeCooccurrence(concepts, segments) {
        const relationships = [];
        const cooccurrenceMatrix = this.buildCooccurrenceMatrix(concepts, segments);

        // Convert co-occurrence matrix to relationships
        for (let i = 0; i < concepts.length; i++) {
            for (let j = i + 1; j < concepts.length; j++) {
                const concept1 = concepts[i];
                const concept2 = concepts[j];
                const cooccurrenceCount = cooccurrenceMatrix[concept1.id]?.[concept2.id] || 0;

                if (cooccurrenceCount > 0) {
                    const strength = this.calculateCooccurrenceStrength(cooccurrenceCount, segments.length);

                    if (strength >= this.options.minRelationshipStrength) {
                        relationships.push({
                            source: concept1.id,
                            target: concept2.id,
                            relationship: this.inferRelationshipType(concept1, concept2),
                            strength: this.mapStrengthToLevel(strength),
                            confidence: Math.min(strength + 0.2, 1.0),
                            evidence: `Co-occurs in ${cooccurrenceCount} segment(s)`,
                            type: 'cooccurrence'
                        });
                    }
                }
            }
        }

        return relationships;
    }

    /**
     * Build co-occurrence matrix
     * @param {Array} concepts - Concepts array
     * @param {Array} segments - Video segments
     * @returns {Object} Co-occurrence matrix
     */
    buildCooccurrenceMatrix(concepts, segments) {
        const matrix = {};

        // Initialize matrix
        concepts.forEach(concept => {
            matrix[concept.id] = {};
            concepts.forEach(otherConcept => {
                matrix[concept.id][otherConcept.id] = 0;
            });
        });

        // Count co-occurrences in each segment
        segments.forEach(segment => {
            const segmentConcepts = concepts.filter(concept =>
                concept.segments && concept.segments.includes(segment.id)
            );

            // Increment co-occurrence count for each pair
            for (let i = 0; i < segmentConcepts.length; i++) {
                for (let j = i + 1; j < segmentConcepts.length; j++) {
                    const concept1 = segmentConcepts[i];
                    const concept2 = segmentConcepts[j];
                    matrix[concept1.id][concept2.id]++;
                    matrix[concept2.id][concept1.id]++;
                }
            }
        });

        return matrix;
    }

    /**
     * Calculate co-occurrence strength
     * @param {Number} cooccurrenceCount - Number of co-occurrences
     * @param {Number} totalSegments - Total segments
     * @returns {Number} Strength score (0-1)
     */
    calculateCooccurrenceStrength(cooccurrenceCount, totalSegments) {
        // Normalize by total segments
        const baseStrength = cooccurrenceCount / totalSegments;

        // Apply logarithmic scaling for better distribution
        const scaledStrength = Math.log(baseStrength + 1) / Math.log(2);

        return Math.min(scaledStrength, 1.0);
    }

    /**
     * Analyze semantic relationships
     * @param {Array} concepts - Concepts array
     * @param {Array} segments - Video segments
     * @returns {Array} Semantic relationships
     */
    analyzeSemanticRelationships(concepts, segments) {
        const relationships = [];

        segments.forEach(segment => {
            const segmentText = this.extractSegmentText(segment);
            const segmentConcepts = concepts.filter(concept =>
                concept.segments && concept.segments.includes(segment.id)
            );

            // Analyze semantic patterns in segment text
            segmentConcepts.forEach(concept1 => {
                segmentConcepts.forEach(concept2 => {
                    if (concept1.id !== concept2.id) {
                        const semanticRelation = this.detectSemanticRelationship(
                            concept1, concept2, segmentText
                        );

                        if (semanticRelation) {
                            relationships.push({
                                source: concept1.id,
                                target: concept2.id,
                                relationship: semanticRelation.type,
                                strength: semanticRelation.strength,
                                confidence: semanticRelation.confidence,
                                evidence: semanticRelation.evidence,
                                type: 'semantic',
                                segmentId: segment.id
                            });
                        }
                    }
                });
            });
        });

        return relationships;
    }

    /**
     * Extract text from segment
     * @param {Object} segment - Video segment
     * @returns {String} Extracted text
     */
    extractSegmentText(segment) {
        const textParts = [
            segment.title,
            ...(segment.content.topics || []),
            ...(segment.content.keyPoints || []),
            ...(segment.content.examples || []).map(e => e.title),
            ...(segment.content.useCases || [])
        ];

        return textParts.join(' ').toLowerCase();
    }

    /**
     * Detect semantic relationship
     * @param {Object} concept1 - First concept
     * @param {Object} concept2 - Second concept
     * @param {String} text - Segment text
     * @returns {Object|null} Semantic relationship
     */
    detectSemanticRelationship(concept1, concept2, text) {
        const label1 = concept1.label.toLowerCase();
        const label2 = concept2.label.toLowerCase();

        // Check semantic patterns
        for (const [relationType, patterns] of Object.entries(this.semanticPatterns)) {
            for (const pattern of patterns) {
                const match1 = text.match(new RegExp(`${label1}.*?${pattern.source}.*?${label2}`, 'i'));
                const match2 = text.match(new RegExp(`${label2}.*?${pattern.source}.*?${label1}`, 'i'));

                if (match1 || match2) {
                    const config = this.relationshipTypes[relationType];
                    return {
                        type: relationType,
                        strength: config.strength,
                        confidence: 0.8,
                        evidence: `Pattern match: ${match1?.[0] || match2?.[0]}`
                    };
                }
            }
        }

        // Check for keyword proximity
        const proximity = this.calculateKeywordProximity(label1, label2, text);
        if (proximity.proximity < 50 && proximity.context > 0.6) {
            return {
                type: 'related',
                strength: 0.4,
                confidence: proximity.context,
                evidence: `Keyword proximity: ${proximity.proximity} words apart`
            };
        }

        return null;
    }

    /**
     * Calculate keyword proximity
     * @param {String} word1 - First word
     * @param {String} word2 - Second word
     * @param {String} text - Text to search
     * @returns {Object} Proximity analysis
     */
    calculateKeywordProximity(word1, word2, text) {
        const words = text.split(/\s+/);
        const indices1 = [];
        const indices2 = [];

        words.forEach((word, index) => {
            if (word.includes(word1)) indices1.push(index);
            if (word.includes(word2)) indices2.push(index);
        });

        if (indices1.length === 0 || indices2.length === 0) {
            return { proximity: Infinity, context: 0 };
        }

        // Find minimum distance
        let minDistance = Infinity;
        for (const i1 of indices1) {
            for (const i2 of indices2) {
                const distance = Math.abs(i1 - i2);
                minDistance = Math.min(minDistance, distance);
            }
        }

        // Calculate context score based on surrounding words
        const contextWindow = 20;
        const avgIndex = (Math.min(...indices1) + Math.min(...indices2)) / 2;
        const startIdx = Math.max(0, Math.floor(avgIndex - contextWindow / 2));
        const endIdx = Math.min(words.length, Math.ceil(avgIndex + contextWindow / 2));
        const contextWords = words.slice(startIdx, endIdx);

        // Calculate context relevance
        const relevantWords = contextWords.filter(word =>
            word.length > 3 && !this.isStopWord(word)
        ).length;

        const contextScore = relevantWords / contextWords.length;

        return {
            proximity: minDistance,
            context: contextScore
        };
    }

    /**
     * Check if word is a stop word
     * @param {String} word - Word to check
     * @returns {Boolean} Is stop word
     */
    isStopWord(word) {
        const stopWords = [
            'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with',
            'is', 'are', 'was', 'were', 'be', 'been', 'being', 'have', 'has', 'had', 'do', 'does', 'did',
            'this', 'that', 'these', 'those', 'i', 'you', 'he', 'she', 'it', 'we', 'they'
        ];

        return stopWords.includes(word.toLowerCase());
    }

    /**
     * Analyze hierarchical relationships
     * @param {Array} concepts - Concepts array
     * @returns {Array} Hierarchical relationships
     */
    analyzeHierarchicalRelationships(concepts) {
        const relationships = [];

        concepts.forEach(concept1 => {
            concepts.forEach(concept2 => {
                if (concept1.id !== concept2.id) {
                    const hierarchyRelation = this.detectHierarchicalRelationship(concept1, concept2);

                    if (hierarchyRelation) {
                        relationships.push({
                            source: hierarchyRelation.parent.id,
                            target: hierarchyRelation.child.id,
                            relationship: 'includes',
                            strength: 0.6,
                            confidence: hierarchyRelation.confidence,
                            evidence: hierarchyRelation.reason,
                            type: 'hierarchical'
                        });
                    }
                }
            });
        });

        return relationships;
    }

    /**
     * Detect hierarchical relationship
     * @param {Object} concept1 - First concept
     * @param {Object} concept2 - Second concept
     * @returns {Object|null} Hierarchy relation
     */
    detectHierarchicalRelationship(concept1, concept2) {
        const label1 = concept1.label.toLowerCase();
        const label2 = concept2.label.toLowerCase();

        // Check for inclusion patterns
        const includesPatterns = [
            { parent: concept1, child: concept2, pattern: new RegExp(`${label2}`, 'i') },
            { parent: concept2, child: concept1, pattern: new RegExp(`${label1}`, 'i') }
        ];

        for (const { parent, child, pattern } of includesPatterns) {
            if (pattern.test(parent.label.toLowerCase())) {
                // Check if parent is more general than child
                const generalToSpecific = this.isGeneralToSpecific(parent.label, child.label);
                if (generalToSpecific) {
                    return {
                        parent: parent,
                        child: child,
                        confidence: 0.7,
                        reason: `${parent.label} appears to be a general category containing ${child.label}`
                    };
                }
            }
        }

        // Check category hierarchy
        if (concept1.category !== concept2.category) {
            const categoryRelation = this.getCategoryHierarchy(concept1.category, concept2.category);
            if (categoryRelation) {
                return {
                    parent: categoryRelation.higher === concept1.category ? concept1 : concept2,
                    child: categoryRelation.higher === concept1.category ? concept2 : concept1,
                    confidence: 0.6,
                    reason: `Category hierarchy: ${categoryRelation.higher} → ${categoryRelation.lower}`
                };
            }
        }

        return null;
    }

    /**
     * Check if relationship is general to specific
     * @param {String} general - General concept
     * @param {String} specific - Specific concept
     * @returns {Boolean} Is general to specific
     */
    isGeneralToSpecific(general, specific) {
        const generalWords = general.toLowerCase().split(' ').length;
        const specificWords = specific.toLowerCase().split(' ').length;

        // General concept typically has fewer words
        if (generalWords < specificWords) {
            // Check if specific contains general words
            const generalWordsLower = general.toLowerCase().split(' ');
            const specificLower = specific.toLowerCase();

            return generalWordsLower.some(word => specificLower.includes(word));
        }

        return false;
    }

    /**
     * Get category hierarchy
     * @param {String} category1 - First category
     * @param {String} category2 - Second category
     * @returns {Object|null} Category hierarchy
     */
    getCategoryHierarchy(category1, category2) {
        const hierarchy = {
            'core-technology': ['feature', 'integration', 'use-case'],
            'integration': ['use-case', 'feature'],
            'feature': ['use-case'],
            'setup': ['core-technology', 'feature']
        };

        // Check if one category is parent of another
        for (const [parent, children] of Object.entries(hierarchy)) {
            if ((parent === category1 && children.includes(category2)) ||
                (parent === category2 && children.includes(category1))) {
                return {
                    higher: parent,
                    lower: parent === category1 ? category2 : category1
                };
            }
        }

        return null;
    }

    /**
     * Analyze categorical relationships
     * @param {Array} concepts - Concepts array
     * @returns {Array} Categorical relationships
     */
    analyzeCategoricalRelationships(concepts) {
        const relationships = [];
        const categoryGroups = {};

        // Group concepts by category
        concepts.forEach(concept => {
            if (!categoryGroups[concept.category]) {
                categoryGroups[concept.category] = [];
            }
            categoryGroups[concept.category].push(concept);
        });

        // Create relationships within categories
        Object.values(categoryGroups).forEach(group => {
            if (group.length > 1) {
                for (let i = 0; i < group.length; i++) {
                    for (let j = i + 1; j < group.length; j++) {
                        relationships.push({
                            source: group[i].id,
                            target: group[j].id,
                            relationship: 'related',
                            strength: 0.3,
                            confidence: 0.5,
                            evidence: `Same category: ${group[i].category}`,
                            type: 'categorical'
                        });
                    }
                }
            }
        });

        return relationships;
    }

    /**
     * Analyze temporal relationships
     * @param {Array} concepts - Concepts array
     * @param {Array} segments - Video segments
     * @returns {Array} Temporal relationships
     */
    analyzeTemporalRelationships(concepts, segments) {
        const relationships = [];

        concepts.forEach(concept1 => {
            concepts.forEach(concept2 => {
                if (concept1.id !== concept2.id) {
                    const temporalRelation = this.detectTemporalRelationship(concept1, concept2, segments);

                    if (temporalRelation) {
                        relationships.push({
                            source: concept1.id,
                            target: concept2.id,
                            relationship: 'related',
                            strength: temporalRelation.strength,
                            confidence: temporalRelation.confidence,
                            evidence: temporalRelation.evidence,
                            type: 'temporal'
                        });
                    }
                }
            });
        });

        return relationships;
    }

    /**
     * Detect temporal relationship
     * @param {Object} concept1 - First concept
     * @param {Object} concept2 - Second concept
     * @param {Array} segments - Video segments
     * @returns {Object|null} Temporal relation
     */
    detectTemporalRelationship(concept1, concept2, segments) {
        if (!concept1.segments || !concept2.segments) {
            return null;
        }

        // Find the earliest segment for each concept
        const getEarliestSegment = (concept) => {
            return concept.segments
                .map(segmentId => segments.findIndex(s => s.id === segmentId))
                .filter(index => index !== -1)
                .sort((a, b) => a - b)[0];
        };

        const index1 = getEarliestSegment(concept1);
        const index2 = getEarliestSegment(concept2);

        if (index1 === undefined || index2 === undefined) {
            return null;
        }

        const distance = Math.abs(index1 - index2);

        // Close temporal proximity suggests relationship
        if (distance <= 1) {
            return {
                strength: 0.4,
                confidence: 0.6,
                evidence: `Appears in adjacent segments (${index1} and ${index2})`
            };
        } else if (distance <= 2) {
            return {
                strength: 0.2,
                confidence: 0.4,
                evidence: `Appears in nearby segments (${index1} and ${index2})`
            };
        }

        return null;
    }

    /**
     * Process relationships (deduplicate and score)
     * @param {Array} relationships - Raw relationships
     * @returns {Array} Processed relationships
     */
    processRelationships(relationships) {
        // Deduplicate relationships
        const uniqueRelationships = this.deduplicateRelationships(relationships);

        // Sort by strength and confidence
        const sortedRelationships = uniqueRelationships.sort((a, b) => {
            const scoreA = a.strength * a.confidence;
            const scoreB = b.strength * b.confidence;
            return scoreB - scoreA;
        });

        // Limit to top relationships
        return sortedRelationships.slice(0, Math.min(sortedRelationships.length, 200));
    }

    /**
     * Deduplicate relationships
     * @param {Array} relationships - Raw relationships
     * @returns {Array} Unique relationships
     */
    deduplicateRelationships(relationships) {
        const seen = new Set();
        const unique = [];

        relationships.forEach(rel => {
            // Create a unique key for bidirectional relationships
            const key = rel.source < rel.target
                ? `${rel.source}-${rel.target}`
                : `${rel.target}-${rel.source}`;

            if (!seen.has(key)) {
                seen.add(key);
                unique.push(rel);
            } else {
                // If relationship exists, merge if this one is stronger
                const existingIndex = unique.findIndex(u => {
                    const existingKey = u.source < u.target
                        ? `${u.source}-${u.target}`
                        : `${u.target}-${u.source}`;
                    return existingKey === key;
                });

                if (existingIndex !== -1) {
                    const existing = unique[existingIndex];
                    const existingScore = existing.strength * existing.confidence;
                    const newScore = rel.strength * rel.confidence;

                    if (newScore > existingScore) {
                        unique[existingIndex] = rel;
                    }
                }
            }
        });

        return unique;
    }

    /**
     * Infer relationship type
     * @param {Object} concept1 - First concept
     * @param {Object} concept2 - Second concept
     * @returns {String} Relationship type
     */
    inferRelationshipType(concept1, concept2) {
        const category1 = concept1.category;
        const category2 = concept2.category;

        // Core technology to integration
        if ((category1 === 'core-technology' && category2 === 'integration') ||
            (category2 === 'core-technology' && category1 === 'integration')) {
            return 'integrates';
        }

        // Core technology to use case
        if ((category1 === 'core-technology' && category2 === 'use-case') ||
            (category2 === 'core-technology' && category1 === 'use-case')) {
            return 'enables';
        }

        // Technology to feature
        if ((category1 === 'core-technology' && category2 === 'feature') ||
            (category2 === 'core-technology' && category1 === 'feature')) {
            return 'supports';
        }

        // Default to related
        return 'related';
    }

    /**
     * Map strength to level
     * @param {Number} strength - Numeric strength (0-1)
     * @returns {String} Strength level
     */
    mapStrengthToLevel(strength) {
        if (strength >= 0.8) return 'strong';
        if (strength >= 0.5) return 'medium';
        return 'weak';
    }
}

// Export for use in other modules
if (typeof module !== 'undefined' && module.exports) {
    module.exports = RelationshipMapper;
}

// Global assignment for browser use
if (typeof window !== 'undefined') {
    window.RelationshipMapper = RelationshipMapper;
}