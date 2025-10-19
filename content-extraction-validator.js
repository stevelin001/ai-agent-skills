/**
 * Content Extraction Quality Validation and Testing System
 * Provides comprehensive validation, testing, and quality assurance for content extraction algorithms
 */

class ContentExtractionValidator {
    constructor(options = {}) {
        this.options = {
            enableDetailedReporting: true,
            enablePerformanceTesting: true,
            enableQualityMetrics: true,
            confidenceThreshold: 0.7,
            ...options
        };

        // Quality thresholds
        this.qualityThresholds = {
            centralTopicConfidence: 0.8,
            branchRelevance: 0.7,
            subtopicClarity: 0.6,
            relationshipAccuracy: 0.6,
            overallConfidence: 0.75,
            processingTime: 3000, // 3 seconds max
            maxBranches: 15,
            minBranches: 3
        };

        // Test cases
        this.testCases = this.initializeTestCases();

        // Validation results
        this.validationResults = [];
    }

    /**
     * Initialize test cases
     * @returns {Array} Test cases
     */
    initializeTestCases() {
        return [
            {
                name: 'Basic Technology Content',
                input: {
                    segments: [
                        {
                            id: 'intro',
                            title: 'Introduction to Web Framework',
                            content: {
                                topics: ['Web framework overview', 'Modern JavaScript'],
                                keyPoints: ['Framework provides structure', 'Simplifies development'],
                                examples: [
                                    { title: 'Installation', code: 'npm install framework' }
                                ]
                            }
                        },
                        {
                            id: 'features',
                            title: 'Key Features',
                            content: {
                                topics: ['Component system', 'State management'],
                                keyPoints: ['Reusable components', 'Centralized state'],
                                useCases: ['Building web applications', 'Enterprise solutions']
                            }
                        }
                    ]
                },
                expected: {
                    centralTopicContains: ['web', 'framework'],
                    branchCount: { min: 2, max: 4 },
                    categoriesPresent: ['core-technology', 'feature'],
                    importanceLevels: ['critical', 'important']
                }
            },
            {
                name: 'Empty Input Handling',
                input: { segments: [] },
                expected: {
                    hasCentralTopic: false,
                    branchCount: { min: 0, max: 1 },
                    hasErrorHandling: true
                }
            },
            {
                name: 'Complex Multi-domain Content',
                input: {
                    segments: [
                        {
                            id: 'intro',
                            title: 'AI-Powered Development Platform',
                            content: {
                                topics: ['AI integration', 'Machine learning SDK'],
                                keyPoints: ['Automated code generation', 'Intelligent debugging'],
                                examples: [
                                    { title: 'API Setup', code: 'const ai = new AIClient()' }
                                ]
                            }
                        },
                        {
                            id: 'deployment',
                            title: 'Cloud Deployment Strategies',
                            content: {
                                topics: ['AWS integration', 'CI/CD pipelines'],
                                keyPoints: ['Automated deployment', 'Cloud infrastructure'],
                                useCases: ['Enterprise scaling', 'Multi-region deployment']
                            }
                        },
                        {
                            id: 'monitoring',
                            title: 'Performance Monitoring',
                            content: {
                                topics: ['Real-time analytics', 'Performance metrics'],
                                keyPoints: ['Live dashboards', 'Alert systems'],
                                examples: [
                                    { title: 'Monitor Setup', code: 'monitor.start()' }
                                ]
                            }
                        }
                    ]
                },
                expected: {
                    centralTopicContains: ['ai', 'platform'],
                    branchCount: { min: 3, max: 6 },
                    categoriesPresent: ['core-technology', 'integration', 'use-case'],
                    hasMultipleDomains: true
                }
            },
            {
                name: 'Best Practices Content',
                input: {
                    segments: [
                        {
                            id: 'intro',
                            title: 'Security Best Practices',
                            content: {
                                topics: ['Application security', 'Data protection'],
                                keyPoints: ['Input validation', 'Secure authentication'],
                                examples: [
                                    { title: 'Security Middleware', code: 'app.use(security())' }
                                ]
                            }
                        },
                        {
                            id: 'guidelines',
                            title: 'Development Guidelines',
                            content: {
                                topics: ['Code quality', 'Testing strategies'],
                                keyPoints: ['Comprehensive testing', 'Code review process'],
                                useCases: ['Team collaboration', 'Quality assurance']
                            }
                        }
                    ]
                },
                expected: {
                    centralTopicContains: ['security', 'practices'],
                    branchCount: { min: 2, max: 4 },
                    categoriesPresent: ['best-practice', 'feature'],
                    hasGuidance: true
                }
            }
        ];
    }

    /**
     * Run comprehensive validation
     * @param {Function} extractor - Content extractor function
     * @returns {Object} Validation results
     */
    async validateExtractor(extractor) {
        console.log('Starting comprehensive content extraction validation...');

        const startTime = performance.now();
        const results = {
            functionalTests: [],
            performanceTests: [],
            qualityTests: [],
            edgeCaseTests: [],
            summary: {
                totalTests: 0,
                passedTests: 0,
                failedTests: 0,
                overallScore: 0,
                recommendations: []
            }
        };

        // Run functional tests
        results.functionalTests = await this.runFunctionalTests(extractor);

        // Run performance tests
        if (this.options.enablePerformanceTesting) {
            results.performanceTests = await this.runPerformanceTests(extractor);
        }

        // Run quality tests
        if (this.options.enableQualityMetrics) {
            results.qualityTests = await this.runQualityTests(extractor);
        }

        // Run edge case tests
        results.edgeCaseTests = await this.runEdgeCaseTests(extractor);

        // Calculate summary
        results.summary = this.calculateValidationSummary(results);
        results.validationTime = performance.now() - startTime;

        this.validationResults = results;
        return results;
    }

    /**
     * Run functional tests
     * @param {Function} extractor - Content extractor function
     * @returns {Array} Functional test results
     */
    async runFunctionalTests(extractor) {
        const results = [];

        for (const testCase of this.testCases) {
            const testResult = {
                name: testCase.name,
                status: 'pending',
                duration: 0,
                errors: [],
                passed: 0,
                total: 0,
                details: {}
            };

            try {
                const startTime = performance.now();

                // Run extraction
                const extractionResult = extractor(testCase.input);

                testResult.duration = performance.now() - startTime;
                testResult.extractionResult = extractionResult;

                // Validate central topic
                if (testCase.expected.centralTopicContains) {
                    const topicValidation = this.validateCentralTopic(
                        extractionResult.centralTopic,
                        testCase.expected.centralTopicContains
                    );
                    testResult.details.centralTopic = topicValidation;
                    if (topicValidation.passed) testResult.passed++;
                    testResult.total++;
                } else if (testCase.expected.hasCentralTopic === false) {
                    const hasTopic = extractionResult.centralTopic && extractionResult.centralTopic.confidence > 0;
                    testResult.details.centralTopic = {
                        passed: !hasTopic,
                        expected: 'No central topic',
                        actual: hasTopic ? 'Has central topic' : 'No central topic'
                    };
                    if (!hasTopic) testResult.passed++;
                    testResult.total++;
                }

                // Validate branch count
                if (testCase.expected.branchCount) {
                    const branchValidation = this.validateBranchCount(
                        extractionResult.branches,
                        testCase.expected.branchCount
                    );
                    testResult.details.branchCount = branchValidation;
                    if (branchValidation.passed) testResult.passed++;
                    testResult.total++;
                }

                // Validate categories
                if (testCase.expected.categoriesPresent) {
                    const categoryValidation = this.validateCategories(
                        extractionResult.branches,
                        testCase.expected.categoriesPresent
                    );
                    testResult.details.categories = categoryValidation;
                    if (categoryValidation.passed) testResult.passed++;
                    testResult.total++;
                }

                // Validate importance levels
                if (testCase.expected.importanceLevels) {
                    const importanceValidation = this.validateImportanceLevels(
                        extractionResult.branches,
                        testCase.expected.importanceLevels
                    );
                    testResult.details.importanceLevels = importanceValidation;
                    if (importanceValidation.passed) testResult.passed++;
                    testResult.total++;
                }

                // Validate special properties
                if (testCase.expected.hasMultipleDomains) {
                    const domainValidation = this.validateMultipleDomains(extractionResult);
                    testResult.details.multipleDomains = domainValidation;
                    if (domainValidation.passed) testResult.passed++;
                    testResult.total++;
                }

                if (testCase.expected.hasGuidance) {
                    const guidanceValidation = this.validateGuidanceContent(extractionResult);
                    testResult.details.guidance = guidanceValidation;
                    if (guidanceValidation.passed) testResult.passed++;
                    testResult.total++;
                }

                if (testCase.expected.hasErrorHandling) {
                    const errorValidation = this.validateErrorHandling(extractionResult);
                    testResult.details.errorHandling = errorValidation;
                    if (errorValidation.passed) testResult.passed++;
                    testResult.total++;
                }

                testResult.status = testResult.passed === testResult.total ? 'passed' : 'failed';

            } catch (error) {
                testResult.status = 'error';
                testResult.errors.push({
                    message: error.message,
                    stack: error.stack
                });
            }

            results.push(testResult);
        }

        return results;
    }

    /**
     * Run performance tests
     * @param {Function} extractor - Content extractor function
     * @returns {Array} Performance test results
     */
    async runPerformanceTests(extractor) {
        const results = [];

        // Test with different input sizes
        const testSizes = [1, 3, 7, 15, 30]; // Number of segments

        for (const size of testSizes) {
            const testResult = {
                name: `Performance test - ${size} segments`,
                inputSize: size,
                status: 'pending',
                duration: 0,
                memoryUsage: 0,
                throughput: 0,
                passed: false,
                details: {}
            };

            try {
                // Generate test data
                const testData = this.generateTestSegments(size);

                // Measure performance
                const startTime = performance.now();
                const startMemory = this.getMemoryUsage();

                const result = extractor(testData);

                const endTime = performance.now();
                const endMemory = this.getMemoryUsage();

                testResult.duration = endTime - startTime;
                testResult.memoryUsage = endMemory - startMemory;
                testResult.throughput = size / (testResult.duration / 1000); // segments per second
                testResult.extractionResult = result;

                // Validate performance
                testResult.details.timeValidation = {
                    passed: testResult.duration <= this.qualityThresholds.processingTime,
                    expected: `≤ ${this.qualityThresholds.processingTime}ms`,
                    actual: `${Math.round(testResult.duration)}ms`
                };

                testResult.details.memoryValidation = {
                    passed: testResult.memoryUsage < 50 * 1024 * 1024, // Less than 50MB
                    expected: '< 50MB',
                    actual: `${Math.round(testResult.memoryUsage / 1024 / 1024)}MB`
                };

                testResult.details.throughputValidation = {
                    passed: testResult.throughput >= 1, // At least 1 segment per second
                    expected: '≥ 1 segment/sec',
                    actual: `${testResult.throughput.toFixed(2)} segments/sec`
                };

                testResult.passed = testResult.details.timeValidation.passed &&
                                    testResult.details.memoryValidation.passed &&
                                    testResult.details.throughputValidation.passed;

                testResult.status = testResult.passed ? 'passed' : 'failed';

            } catch (error) {
                testResult.status = 'error';
                testResult.errors = [{
                    message: error.message,
                    stack: error.stack
                }];
            }

            results.push(testResult);
        }

        return results;
    }

    /**
     * Run quality tests
     * @param {Function} extractor - Content extractor function
     * @returns {Array} Quality test results
     */
    async runQualityTests(extractor) {
        const results = [];

        // Test extraction quality metrics
        const qualityTests = [
            {
                name: 'Confidence Quality Test',
                test: (result) => this.testConfidenceQuality(result)
            },
            {
                name: 'Content Relevance Test',
                test: (result) => this.testContentRelevance(result)
            },
            {
                name: 'Structural Integrity Test',
                test: (result) => this.testStructuralIntegrity(result)
            },
            {
                name: 'Semantic Coherence Test',
                test: (result) => this.testSemanticCoherence(result)
            }
        ];

        for (const qualityTest of qualityTests) {
            const testResult = {
                name: qualityTest.name,
                status: 'pending',
                score: 0,
                details: {},
                recommendations: []
            };

            try {
                // Run test with sample data
                const sampleData = this.testCases[0].input;
                const result = extractor(sampleData);

                const qualityResult = qualityTest.test(result);
                testResult.score = qualityResult.score;
                testResult.details = qualityResult.details;
                testResult.recommendations = qualityResult.recommendations;

                testResult.status = qualityResult.score >= this.options.confidenceThreshold ? 'passed' : 'failed';

            } catch (error) {
                testResult.status = 'error';
                testResult.errors = [{
                    message: error.message,
                    stack: error.stack
                }];
            }

            results.push(testResult);
        }

        return results;
    }

    /**
     * Run edge case tests
     * @param {Function} extractor - Content extractor function
     * @returns {Array} Edge case test results
     */
    async runEdgeCaseTests(extractor) {
        const results = [];

        const edgeCases = [
            {
                name: 'Null Input Test',
                input: null,
                expectedResult: 'error'
            },
            {
                name: 'Undefined Input Test',
                input: undefined,
                expectedResult: 'error'
            },
            {
                name: 'Invalid Structure Test',
                input: { invalid: 'structure' },
                expectedResult: 'error'
            },
            {
                name: 'Empty Segments Test',
                input: { segments: [{ id: 'empty', title: '', content: {} }] },
                expectedResult: 'handled'
            },
            {
                name: 'Very Long Text Test',
                input: this.generateLongTextTestData(),
                expectedResult: 'handled'
            },
            {
                name: 'Special Characters Test',
                input: this.generateSpecialCharacterTestData(),
                expectedResult: 'handled'
            }
        ];

        for (const edgeCase of edgeCases) {
            const testResult = {
                name: edgeCase.name,
                status: 'pending',
                expectedResult: edgeCase.expectedResult,
                actualResult: null,
                passed: false,
                details: {},
                errors: []
            };

            try {
                const result = extractor(edgeCase.input);

                testResult.actualResult = result ? 'handled' : 'error';

                if (edgeCase.expectedResult === 'error' && testResult.actualResult === 'error') {
                    testResult.passed = true;
                } else if (edgeCase.expectedResult === 'handled' && testResult.actualResult === 'handled') {
                    testResult.passed = true;
                }

                testResult.details = {
                    hasCentralTopic: !!result.centralTopic,
                    hasBranches: Array.isArray(result.branches),
                    hasMetadata: !!result.metadata
                };

                testResult.status = testResult.passed ? 'passed' : 'failed';

            } catch (error) {
                testResult.actualResult = 'error';
                testResult.status = edgeCase.expectedResult === 'error' ? 'passed' : 'failed';

                if (edgeCase.expectedResult !== 'error') {
                    testResult.errors.push({
                        message: error.message,
                        stack: error.stack
                    });
                }
            }

            results.push(testResult);
        }

        return results;
    }

    /**
     * Validate central topic
     * @param {Object} centralTopic - Central topic object
     * @param {Array} expectedKeywords - Expected keywords
     * @returns {Object} Validation result
     */
    validateCentralTopic(centralTopic, expectedKeywords) {
        if (!centralTopic || !centralTopic.title) {
            return {
                passed: false,
                expected: `Contains keywords: ${expectedKeywords.join(', ')}`,
                actual: 'No central topic or title',
                confidence: 0
            };
        }

        const title = centralTopic.title.toLowerCase();
        const description = (centralTopic.description || '').toLowerCase();
        const combinedText = `${title} ${description}`;

        const matchedKeywords = expectedKeywords.filter(keyword =>
            combinedText.includes(keyword.toLowerCase())
        );

        const passed = matchedKeywords.length > 0;
        const confidence = centralTopic.confidence || 0;

        return {
            passed: passed,
            expected: `Contains keywords: ${expectedKeywords.join(', ')}`,
            actual: `Title: "${centralTopic.title}", Confidence: ${confidence}`,
            matchedKeywords: matchedKeywords,
            confidence: confidence
        };
    }

    /**
     * Validate branch count
     * @param {Array} branches - Branches array
     * @param {Object} expectedCount - Expected count range
     * @returns {Object} Validation result
     */
    validateBranchCount(branches, expectedCount) {
        const actualCount = Array.isArray(branches) ? branches.length : 0;
        const withinRange = actualCount >= expectedCount.min && actualCount <= expectedCount.max;

        return {
            passed: withinRange,
            expected: `Between ${expectedCount.min} and ${expectedCount.max} branches`,
            actual: `${actualCount} branches`,
            count: actualCount
        };
    }

    /**
     * Validate categories
     * @param {Array} branches - Branches array
     * @param {Array} expectedCategories - Expected categories
     * @returns {Object} Validation result
     */
    validateCategories(branches, expectedCategories) {
        if (!Array.isArray(branches)) {
            return {
                passed: false,
                expected: `Contains categories: ${expectedCategories.join(', ')}`,
                actual: 'No branches array',
                foundCategories: []
            };
        }

        const foundCategories = [...new Set(branches.map(b => b.category).filter(Boolean))];
        const matchedCategories = expectedCategories.filter(cat => foundCategories.includes(cat));

        const passed = matchedCategories.length >= Math.ceil(expectedCategories.length * 0.6); // At least 60% match

        return {
            passed: passed,
            expected: `Contains categories: ${expectedCategories.join(', ')}`,
            actual: `Found categories: ${foundCategories.join(', ')}`,
            matchedCategories: matchedCategories,
            foundCategories: foundCategories
        };
    }

    /**
     * Validate importance levels
     * @param {Array} branches - Branches array
     * @param {Array} expectedLevels - Expected importance levels
     * @returns {Object} Validation result
     */
    validateImportanceLevels(branches, expectedLevels) {
        if (!Array.isArray(branches)) {
            return {
                passed: false,
                expected: `Contains importance levels: ${expectedLevels.join(', ')}`,
                actual: 'No branches array',
                foundLevels: []
            };
        }

        const allSubtopics = branches.flatMap(b => b.subTopics || []);
        const foundLevels = [...new Set(allSubtopics.map(st => st.importance).filter(Boolean))];
        const matchedLevels = expectedLevels.filter(level => foundLevels.includes(level));

        const passed = matchedLevels.length > 0;

        return {
            passed: passed,
            expected: `Contains importance levels: ${expectedLevels.join(', ')}`,
            actual: `Found levels: ${foundLevels.join(', ')}`,
            matchedLevels: matchedLevels,
            foundLevels: foundLevels
        };
    }

    /**
     * Validate multiple domains
     * @param {Object} extractionResult - Extraction result
     * @returns {Object} Validation result
     */
    validateMultipleDomains(extractionResult) {
        if (!extractionResult.branches || !Array.isArray(extractionResult.branches)) {
            return {
                passed: false,
                expected: 'Multiple domains detected',
                actual: 'No valid branches'
            };
        }

        const categories = [...new Set(extractionResult.branches.map(b => b.category).filter(Boolean))];
        const hasMultipleDomains = categories.length >= 3;

        return {
            passed: hasMultipleDomains,
            expected: 'At least 3 different domains',
            actual: `${categories.length} domains: ${categories.join(', ')}`,
            categories: categories
        };
    }

    /**
     * Validate guidance content
     * @param {Object} extractionResult - Extraction result
     * @returns {Object} Validation result
     */
    validateGuidanceContent(extractionResult) {
        if (!extractionResult.branches || !Array.isArray(extractionResult.branches)) {
            return {
                passed: false,
                expected: 'Contains guidance or best practices',
                actual: 'No valid branches'
            };
        }

        const hasBestPractice = extractionResult.branches.some(branch =>
            branch.category === 'best-practice' ||
            branch.title.toLowerCase().includes('practice') ||
            branch.title.toLowerCase().includes('guideline')
        );

        return {
            passed: hasBestPractice,
            expected: 'Contains guidance or best practices',
            actual: hasBestPractice ? 'Guidance content found' : 'No guidance content'
        };
    }

    /**
     * Validate error handling
     * @param {Object} extractionResult - Extraction result
     * @returns {Object} Validation result
     */
    validateErrorHandling(extractionResult) {
        const hasGracefulHandling = extractionResult &&
            extractionResult.centralTopic &&
            extractionResult.metadata &&
            extractionResult.metadata.confidence !== undefined;

        return {
            passed: hasGracefulHandling,
            expected: 'Graceful error handling',
            actual: hasGracefulHandling ? 'Graceful handling present' : 'No error handling'
        };
    }

    /**
     * Test confidence quality
     * @param {Object} result - Extraction result
     * @returns {Object} Quality test result
     */
    testConfidenceQuality(result) {
        const centralTopicConfidence = result.centralTopic?.confidence || 0;
        const overallConfidence = result.metadata?.confidence || 0;

        const avgConfidence = (centralTopicConfidence + overallConfidence) / 2;
        const score = Math.min(avgConfidence / 0.8, 1.0); // Normalize against 0.8 threshold

        return {
            score: score,
            details: {
                centralTopicConfidence: centralTopicConfidence,
                overallConfidence: overallConfidence,
                averageConfidence: avgConfidence
            },
            recommendations: score < 0.7 ? [
                'Improve confidence scoring algorithm',
                'Add more validation checks',
                'Enhance input data quality assessment'
            ] : []
        };
    }

    /**
     * Test content relevance
     * @param {Object} result - Extraction result
     * @returns {Object} Quality test result
     */
    testContentRelevance(result) {
        if (!result.branches || result.branches.length === 0) {
            return {
                score: 0,
                details: { reason: 'No branches to analyze' },
                recommendations: ['Ensure input data contains extractable content']
            };
        }

        // Calculate relevance based on content length and structure
        const avgContentLength = result.branches.reduce((sum, branch) => {
            const contentLength = JSON.stringify(branch.content || {}).length;
            return sum + contentLength;
        }, 0) / result.branches.length;

        const hasSubtopics = result.branches.some(branch => branch.subTopics && branch.subTopics.length > 0);
        const hasExamples = result.branches.some(branch => branch.content?.examples?.length > 0);

        const score = Math.min(
            (avgContentLength / 200) * 0.4 +  // Content length score
            (hasSubtopics ? 0.3 : 0) +          // Subtopics score
            (hasExamples ? 0.3 : 0),            // Examples score
            1.0
        );

        return {
            score: score,
            details: {
                avgContentLength: avgContentLength,
                hasSubtopics: hasSubtopics,
                hasExamples: hasExamples
            },
            recommendations: score < 0.6 ? [
                'Improve content extraction to capture more details',
                'Enhance subtopic identification',
                'Add example extraction logic'
            ] : []
        };
    }

    /**
     * Test structural integrity
     * @param {Object} result - Extraction result
     * @returns {Object} Quality test result
     */
    testStructuralIntegrity(result) {
        let score = 0;
        const checks = {
            hasCentralTopic: !!result.centralTopic,
            hasValidTitle: !!(result.centralTopic?.title),
            hasBranches: Array.isArray(result.branches) && result.branches.length > 0,
            hasMetadata: !!result.metadata,
            hasValidTimestamp: !!result.metadata?.extractionTimestamp,
            hasValidConfidence: typeof result.metadata?.confidence === 'number'
        };

        const passedChecks = Object.values(checks).filter(Boolean).length;
        score = passedChecks / Object.keys(checks).length;

        return {
            score: score,
            details: checks,
            recommendations: score < 0.8 ? [
                'Ensure all required fields are populated',
                'Add comprehensive metadata',
                'Validate data structure integrity'
            ] : []
        };
    }

    /**
     * Test semantic coherence
     * @param {Object} result - Extraction result
     * @returns {Object} Quality test result
     */
    testSemanticCoherence(result) {
        if (!result.branches || result.branches.length === 0) {
            return {
                score: 0,
                details: { reason: 'No branches to analyze' },
                recommendations: ['Add semantic analysis to improve coherence']
            };
        }

        // Check for semantic coherence in branch titles
        const titles = result.branches.map(b => b.title).filter(Boolean);
        const titleSimilarity = this.calculateSemanticSimilarity(titles);

        // Check category consistency
        const categories = result.branches.map(b => b.category).filter(Boolean);
        const categoryConsistency = this.calculateCategoryConsistency(categories);

        const score = (titleSimilarity + categoryConsistency) / 2;

        return {
            score: score,
            details: {
                titleSimilarity: titleSimilarity,
                categoryConsistency: categoryConsistency,
                titleCount: titles.length,
                categoryCount: categories.length
            },
            recommendations: score < 0.6 ? [
                'Improve semantic analysis for better coherence',
                'Enhance category assignment logic',
                'Add title similarity validation'
            ] : []
        };
    }

    /**
     * Calculate semantic similarity between texts
     * @param {Array} texts - Array of texts
     * @returns {Number} Similarity score (0-1)
     */
    calculateSemanticSimilarity(texts) {
        if (texts.length < 2) return 1.0;

        let totalSimilarity = 0;
        let comparisons = 0;

        for (let i = 0; i < texts.length; i++) {
            for (let j = i + 1; j < texts.length; j++) {
                const similarity = this.calculateTextSimilarity(texts[i], texts[j]);
                totalSimilarity += similarity;
                comparisons++;
            }
        }

        return comparisons > 0 ? totalSimilarity / comparisons : 0;
    }

    /**
     * Calculate text similarity
     * @param {String} text1 - First text
     * @param {String} text2 - Second text
     * @returns {Number} Similarity score (0-1)
     */
    calculateTextSimilarity(text1, text2) {
        const words1 = new Set(text1.toLowerCase().split(/\s+/));
        const words2 = new Set(text2.toLowerCase().split(/\s+/));

        const intersection = new Set([...words1].filter(word => words2.has(word)));
        const union = new Set([...words1, ...words2]);

        return union.size > 0 ? intersection.size / union.size : 0;
    }

    /**
     * Calculate category consistency
     * @param {Array} categories - Array of categories
     * @returns {Number} Consistency score (0-1)
     */
    calculateCategoryConsistency(categories) {
        if (categories.length < 2) return 1.0;

        const categoryCounts = {};
        categories.forEach(cat => {
            categoryCounts[cat] = (categoryCounts[cat] || 0) + 1;
        });

        const maxCount = Math.max(...Object.values(categoryCounts));
        return maxCount / categories.length;
    }

    /**
     * Generate test segments
     * @param {Number} count - Number of segments to generate
     * @returns {Object} Test data
     */
    generateTestSegments(count) {
        const segments = [];
        const topics = [
            'Introduction to System', 'Core Features', 'Advanced Configuration',
            'Integration Options', 'Performance Optimization', 'Security Considerations',
            'Best Practices', 'Troubleshooting Guide', 'API Reference',
            'Examples and Use Cases'
        ];

        for (let i = 0; i < count; i++) {
            segments.push({
                id: `segment_${i}`,
                title: topics[i % topics.length],
                content: {
                    topics: [`Topic ${i}`, `Concept ${i}`],
                    keyPoints: [`Key point ${i}.1`, `Key point ${i}.2`],
                    examples: i % 2 === 0 ? [{
                        title: `Example ${i}`,
                        code: `example_${i}()`,
                        description: `Example description ${i}`
                    }] : []
                }
            });
        }

        return { segments };
    }

    /**
     * Generate long text test data
     * @returns {Object} Test data with long text
     */
    generateLongTextTestData() {
        const longText = 'A'.repeat(10000); // 10k characters
        return {
            segments: [{
                id: 'long_text',
                title: 'Very Long Text Test',
                content: {
                    topics: [longText],
                    keyPoints: [longText, longText + ' B'],
                    examples: [{
                        title: 'Long Example',
                        code: longText,
                        description: longText
                    }]
                }
            }]
        };
    }

    /**
     * Generate special character test data
     * @returns {Object} Test data with special characters
     */
    generateSpecialCharacterTestData() {
        return {
            segments: [{
                id: 'special_chars',
                title: 'Special Characters Test !@#$%^&*()',
                content: {
                    topics: ['Special chars: áéíóú ñ 中文 🚀'],
                    keyPoints: ['Unicode test: αβγδε', 'Emoji test: 🎉🎊🎈'],
                    examples: [{
                        title: 'Special Example',
                        code: 'const special = "áéíóú 🚀";',
                        description: 'Description with special chars: café, naïve, résumé'
                    }]
                }
            }]
        };
    }

    /**
     * Get memory usage (simplified)
     * @returns {Number} Memory usage in bytes
     */
    getMemoryUsage() {
        if (performance.memory) {
            return performance.memory.usedJSHeapSize;
        }
        return 0; // Fallback for browsers without memory API
    }

    /**
     * Calculate validation summary
     * @param {Object} results - All test results
     * @returns {Object} Summary
     */
    calculateValidationSummary(results) {
        const allTests = [
            ...results.functionalTests,
            ...results.performanceTests,
            ...results.qualityTests,
            ...results.edgeCaseTests
        ];

        const totalTests = allTests.length;
        const passedTests = allTests.filter(test => test.status === 'passed').length;
        const failedTests = totalTests - passedTests;

        const overallScore = totalTests > 0 ? passedTests / totalTests : 0;

        // Generate recommendations
        const recommendations = this.generateRecommendations(results);

        return {
            totalTests,
            passedTests,
            failedTests,
            overallScore,
            passRate: overallScore * 100,
            recommendations,
            grade: this.calculateGrade(overallScore)
        };
    }

    /**
     * Generate recommendations
     * @param {Object} results - Test results
     * @returns {Array} Recommendations
     */
    generateRecommendations(results) {
        const recommendations = [];

        // Analyze functional test failures
        const functionalFailures = results.functionalTests.filter(test => test.status === 'failed');
        if (functionalFailures.length > 0) {
            recommendations.push({
                type: 'functional',
                priority: 'high',
                message: `${functionalFailures.length} functional test(s) failed. Review extraction logic.`
            });
        }

        // Analyze performance issues
        const performanceFailures = results.performanceTests.filter(test => test.status === 'failed');
        if (performanceFailures.length > 0) {
            recommendations.push({
                type: 'performance',
                priority: 'medium',
                message: `${performanceFailures.length} performance test(s) failed. Optimize algorithms.`
            });
        }

        // Analyze quality issues
        const qualityIssues = results.qualityTests.filter(test => test.status === 'failed');
        if (qualityIssues.length > 0) {
            recommendations.push({
                type: 'quality',
                priority: 'medium',
                message: `${qualityIssues.length} quality test(s) failed. Improve extraction quality.`
            });
        }

        // Analyze edge case issues
        const edgeCaseFailures = results.edgeCaseTests.filter(test => test.status === 'failed');
        if (edgeCaseFailures.length > 0) {
            recommendations.push({
                type: 'robustness',
                priority: 'high',
                message: `${edgeCaseFailures.length} edge case test(s) failed. Improve error handling.`
            });
        }

        return recommendations;
    }

    /**
     * Calculate grade
     * @param {Number} score - Score (0-1)
     * @returns {String} Grade
     */
    calculateGrade(score) {
        if (score >= 0.95) return 'A+';
        if (score >= 0.90) return 'A';
        if (score >= 0.85) return 'B+';
        if (score >= 0.80) return 'B';
        if (score >= 0.75) return 'C+';
        if (score >= 0.70) return 'C';
        if (score >= 0.60) return 'D';
        return 'F';
    }

    /**
     * Generate detailed report
     * @returns {String} Formatted report
     */
    generateReport() {
        if (!this.validationResults || this.validationResults.summary.totalTests === 0) {
            return 'No validation results available. Run validateExtractor() first.';
        }

        const summary = this.validationResults.summary;
        let report = '# Content Extraction Validation Report\n\n';
        report += `**Overall Grade:** ${summary.grade} (${summary.passRate.toFixed(1)}% pass rate)\n`;
        report += `**Total Tests:** ${summary.totalTests} (Passed: ${summary.passedTests}, Failed: ${summary.failedTests})\n`;
        report += `**Validation Time:** ${summary.validationTime.toFixed(2)}ms\n\n`;

        // Recommendations
        if (summary.recommendations.length > 0) {
            report += '## Recommendations\n\n';
            summary.recommendations.forEach((rec, index) => {
                report += `${index + 1}. **${rec.type.toUpperCase()}** (${rec.priority}): ${rec.message}\n`;
            });
            report += '\n';
        }

        // Functional tests
        report += '## Functional Tests\n\n';
        this.validationResults.functionalTests.forEach(test => {
            const status = test.status === 'passed' ? '✅' : '❌';
            report += `${status} **${test.name}** (${test.passed}/${test.total} checks passed)\n`;
            if (test.duration) {
                report += `   Duration: ${test.duration.toFixed(2)}ms\n`;
            }
            if (test.errors.length > 0) {
                report += `   Errors: ${test.errors.map(e => e.message).join(', ')}\n`;
            }
        });

        // Performance tests
        if (this.validationResults.performanceTests.length > 0) {
            report += '\n## Performance Tests\n\n';
            this.validationResults.performanceTests.forEach(test => {
                const status = test.status === 'passed' ? '✅' : '❌';
                report += `${status} **${test.name}**\n`;
                report += `   Duration: ${test.duration.toFixed(2)}ms, Throughput: ${test.throughput.toFixed(2)} segments/sec\n`;
                report += `   Memory: ${(test.memoryUsage / 1024 / 1024).toFixed(2)}MB\n`;
            });
        }

        // Quality tests
        if (this.validationResults.qualityTests.length > 0) {
            report += '\n## Quality Tests\n\n';
            this.validationResults.qualityTests.forEach(test => {
                const status = test.status === 'passed' ? '✅' : '❌';
                report += `${status} **${test.name}** (Score: ${(test.score * 100).toFixed(1)}%)\n`;
                if (test.recommendations.length > 0) {
                    report += `   Recommendations: ${test.recommendations.join(', ')}\n`;
                }
            });
        }

        // Edge case tests
        if (this.validationResults.edgeCaseTests.length > 0) {
            report += '\n## Edge Case Tests\n\n';
            this.validationResults.edgeCaseTests.forEach(test => {
                const status = test.status === 'passed' ? '✅' : '❌';
                report += `${status} **${test.name}**\n`;
                report += `   Expected: ${test.expectedResult}, Actual: ${test.actualResult}\n`;
            });
        }

        return report;
    }
}

// Export for use in other modules
if (typeof module !== 'undefined' && module.exports) {
    module.exports = ContentExtractionValidator;
}

// Global assignment for browser use
if (typeof window !== 'undefined') {
    window.ContentExtractionValidator = ContentExtractionValidator;
}