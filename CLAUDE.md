# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Repository Overview

This is a collection of AI agent skills defined as SKILL.md files following the Claude Code Skills standard. Each skill represents a specialized agent capability with specific triggers, instructions, and tool bindings.

## Architecture

### Agent Skills Structure

The repository uses the standard Claude Code skills structure in the `.claude/skills/` directory:

- **travel_expert/**: Travel planning and recommendation agent
- **video_knowledge_analyzer/**: Video content analysis and knowledge extraction agent
- **web_search_summary/**: Real-time web search and summarization agent

Each skill is organized as a separate directory containing a `SKILL.md` file with the complete agent definition and optional supporting files.

### Claude Code Skills Standard Structure

Each skill follows the official Claude Code Skills format:

```
skill-name/
├── SKILL.md (required) - Main skill definition with YAML frontmatter
├── examples.md (optional) - Usage examples and sample outputs
├── reference.md (optional) - Additional documentation
├── scripts/ (optional) - Helper scripts and utilities
└── templates/ (optional) - Template files for generating responses
```

### Skill Configuration Schema

Each SKILL.md file contains:

**YAML Frontmatter (Required)**:
- **name**: Unique identifier for the skill
- **description**: Third-person description of the skill's purpose

**Markdown Content**:
- **When to Use This Skill**: Activation scenarios and use cases
- **Trigger Keywords**: Keywords that activate the skill
- **Instructions**: Step-by-step processing workflow
- **Example Queries**: Sample inputs that should trigger the skill
- **Available Tools**: MCP tools and external integrations

## Agent Specializations

### TravelExpert
- **Purpose**: Travel planning, destination recommendations, itinerary creation
- **Trigger**: Travel-related keywords in multiple languages
- **Tools**: Web-search-prime MCP for real-time travel information
- **Features**: Personalized recommendations, budget planning, multilingual support
- **Template**: Includes itinerary generation template

### VideoKnowledgeAnalyzer
- **Purpose**: Academic video analysis, knowledge extraction, mindmap generation
- **Trigger**: Video analysis and educational content keywords
- **Tools**: ZAI MCP for video slicing and image analysis
- **Features**: Intelligent video slicing, subtitle extraction, interactive HTML mindmaps
- **Scripts**: Includes Python video processing utilities
- **Examples**: Comprehensive usage examples and sample outputs

### WebSearchSummary
- **Purpose**: Real-time web search and information summarization
- **Trigger**: Keywords indicating need for current information
- **Tools**: Web-search-prime MCP for web search capabilities
- **Features**: Current events, fact-checking, real-time data retrieval

## Development Notes

- **Standard Compliance**: All skills follow official Claude Code Skills specification with SKILL.md format
- **YAML Frontmatter**: Each skill uses proper name/description frontmatter for discovery
- **Third-Person Descriptions**: All skill descriptions use third-person as required by the specification
- **MCP Integration**: External capabilities integrated through Model Context Protocol (MCP) bindings
- **Multilingual Support**: Skills support both English and Chinese trigger keywords
- **Resource Management**: Supporting files loaded on-demand to optimize context usage

## Skills Directory Structure

```
.claude/skills/
├── travel_expert/
│   ├── SKILL.md
│   └── templates/
│       └── itinerary-template.md
├── video_knowledge_analyzer/
│   ├── SKILL.md
│   ├── examples.md
│   └── scripts/
│       └── video_processor.py
└── web_search_summary/
    └── SKILL.md
```

## Adding New Skills

To add a new agent skill:

1. **Create Directory**: `.claude/skills/{skill_name}/`
2. **Create SKILL.md**: With required YAML frontmatter (name, description) and markdown content
3. **Add Trigger Keywords**: In the appropriate section of SKILL.md
4. **Define Instructions**: Clear step-by-step workflow in third person
5. **Include Examples**: Sample queries that demonstrate skill activation
6. **Add Supporting Files**: Optional templates, scripts, or documentation as needed
7. **Test Activation**: Verify skill triggers with appropriate keywords

## MCP Tool Bindings

External capabilities are integrated through MCP connections:

**Web-search-prime MCP** (`https://open.bigmodel.cn/api/mcp/web_search_prime/mcp`)
- Tool: `webSearchPrime`
- Used by: TravelExpert, WebSearchSummary
- Provides: Real-time web search with location and recency filtering

**ZAI MCP Server**
- Tools: `analyze_video`, `analyze_image`
- Used by: VideoKnowledgeAnalyzer
- Provides: Video slicing and image analysis capabilities

## Skill Discovery and Activation

Skills are automatically discovered by Claude Code through:
- YAML frontmatter metadata (name, description)
- Trigger keyword matching in user queries
- Content analysis for contextual relevance
- Tool requirement matching

The third-person description format ensures proper skill discovery and avoids perspective conflicts in the system prompt.