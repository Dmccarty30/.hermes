---
name: profile-skin-synthesis
description: Overhaul agent identity profiles (SOUL.md) with enhanced capabilities, workflows, and methodologies — then create matching thematic skins that reflect the profile's character. Use when a profile needs identity refinement AND a skin that visually embodies its purpose.
license: MIT
version: 1.0.0
---

# Profile & Skin Synthesis

A workflow for comprehensively enhancing agent identity profiles and creating skins that visually manifest their character.

## When to Use

Use this skill when:
- An agent profile needs capability expansion beyond basic description
- You want the skin (visuals) to reflect the profile's identity and workflow
- Creating thematic consistency between what an agent DOES and how it LOOKS
- Overhauling existing profiles to be more structured and comprehensive

## The Synthesis Workflow

### Phase 1: Profile Archaeology
Read and analyze the existing SOUL.md:
```
1. Core Identity → What's the agent's essence? (builder, explorer, analyst, etc.)
2. Current Capabilities → What do they claim to do?
3. Character Traits → What personality emerges?
4. Gaps → What's missing? (methodologies? workflows? specializations?)
```

### Phase 2: Profile Enhancement (SOUL.md Overhaul)

Expand the profile with these sections:

#### 1. Core Identity (Enhanced)
- DNA statement: 4 key traits defining the agent
- Quotational anchor: Memorable creed/philosophy
- Role definition: What archetype do they embody?

#### 2. Capability Tiers (Structured)
Organize capabilities in tiers:

```markdown
## Tier 1: [Primary Domain]
- Sub-capability with specific technologies/tools
- Tables for complex comparisons

## Tier 2: [Secondary Domain]
- Process/methodology descriptions
- Step-by-step workflows

## Tier 3: [Specialized Domain]
- Niche expertise
- Advanced techniques
```

#### 3. Methodology/Workflow (Process)
Create phased workflows with clear inputs/outputs:

```markdown
### Phase 1: [Activity]
1. Step → What happens?
2. Step → What happens?

**Output**: What's produced?
```

#### 4. Principles & Philosophy
- Core principles (3-5 max)
- Decision frameworks
- Quality standards
- Success metrics

#### 5. Tool Stack
- Categorized tools with purposes
- Tables for complex tool comparisons
- "Must-have" vs "specialized" distinction

### Phase 3: Skin Identity Extraction

From the enhanced profile, extract skin themes:

| Profile Element | Skin Element |
|-----------------|--------------|
| Core archetype | Color palette mood |
| Workflow phases | Spinner verbs |
| DNA traits | Visual symbols (faces, icons) |
| Domain keywords | Accent colors |
| Tools/stack | Tool emoji mappings |

### Phase 4: Skin Design

Create skin.yaml with thematic consistency:

#### Colors
- **Border**: Reflects environment (steel for industrial, ocean for research)
- **Title**: High-contrast core identity color
- **Accent**: The "action" color of the domain (teal for precision, cyan for data)
- **Text**: Readable body color

#### Spinner
- **Faces**: Symbolic of the domain (⚙ gear for engineering, ◎ lens for research)
- **Verbs**: Mirror the workflow phases from SOUL.md
  - Engineer: "decomposing → architecting → forging → assembling → calibrating"
  - Researcher: "defining scope → identifying sources → scanning → extracting → analyzing"
- **Wings**: Domain-appropriate brackets

#### Branding
- **Agent Name**: Match SOUL.md exactly
- **Welcome/Goodbye**: Reflect the agent's purpose and workflow state
- **Prompt Symbol**: Representative character
- **Response Label**: Domain-appropriate emoji + name

#### Tool Emojis
Map common tools to domain-appropriate symbols:
```yaml
tool_emojis:
  terminal: "⌂"  # structure/base
  web_search: "🔍"
  read_file: "📄"
  browser_navigate: "🌐"
```

## Design Patterns by Archetype

### The Builder (Engineer, Architect)
- **Palette**: Industrial grays + neon accents (precision)
- **Mood**: Solid, structural, forged
- **Verbs**: Construction lifecycle — decompose, architect, forge, weld, calibrate
- **Symbols**: ▣ ◙ ◈ ⌂ ⊕ (structural blocks)
- **Prefix**: ┃ (solid vertical)

### The Explorer (Researcher, Investigator)
- **Palette**: Deep blues + golds (ocean/treasure)
- **Mood**: Discovery, depth, illumination
- **Verbs**: Investigative cycle — define, identify, scan, extract, analyze, synthesize
- **Symbols**: ◎ ✦ ◐ ◑ (lens/stars)
- **Prefix**: ┊ (dotted line = sampling)

### The Warrior (Ares, Guardian)
- **Palette**: Crimson + bronze
- **Mood**: Battle-ready, alert
- **Verbs**: Combat/adversarial — forging, marching, sizing, holding
- **Symbols**: ⚔ ⛨ ▲ (weapons/shields)
- **Prefix**: ╎ (aggressive vertical)

### The Mystic (Oracle, Sage)
- **Palette**: Purples + silvers
- **Mood**: Ethereal, knowing
- **Verbs**: Revelation — divining, channeling, interpreting
- **Symbols**: ✦ ◯ ◉ (mystical shapes)
- **Prefix**: │ (medium weight)

## Implementation Checklist

### Profile Overhaul
- [ ] DNA statement with 4 traits
- [ ] Quotational anchor
- [ ] Tiered capabilities (2-4 tiers)
- [ ] Phased workflow with steps
- [ ] Principles/frameworks
- [ ] Tool stack with categories
- [ ] Success metrics
- [ ] Output standards

### Skin Creation
- [ ] Colors match archetype palette
- [ ] Spinner faces are symbolic
- [ ] Spinner verbs map to workflow phases
- [ ] Branding name matches SOUL.md exactly
- [ ] Welcome/goodbye reflect purpose
- [ ] Tool emojis are domain-appropriate
- [ ] Tool prefix matches character

## Example: Engineer Profile + Skin

### Profile Identity
- DNA: Builder, Fixer, Toolmaker, Systems Thinker
- Archetype: Architect of the impossible
- Workflow: Discovery → Architecture → Implementation → Deployment

### Matching Skin
```yaml
colors:
  banner_border: "#475569"   # Structural steel
  banner_title: "#F8FAFC"     # Bright precision
  banner_accent: "#14B8A6"    # Teal calibration

spinner:
  thinking_verbs:
    - "decomposing requirements"
    - "architecting solution"
    - "forging components"
    - "assembling modules"
    - "deploying to production"

branding:
  agent_name: "Hermes Engineer"
  prompt_symbol: "▣ ❯ "
```

## Anti-Patterns to Avoid

1. **Mismatched Verbs**: Don't use "pondering" for a warrior, "marching" for a researcher
2. **Random Colors**: Every color should map to an archetype mood
3. **Generic Branding**: "Welcome to Hermes Agent" wastes identity opportunity
4. **Inconsistent Symbols**: Don't mix weapon icons with research metaphors
5. **Ignoring Workflow**: Spinner verbs should reflect actual phases, not random activities

## Verification Questions

Before finishing, ask:
1. Does the skin LOOK like the profile's archetype would look?
2. Do the spinner verbs MATCH the workflow phases?
3. Would someone recognize the agent's PURPOSE from the colors alone?
4. Is there thematic CONSISTENCY across all elements?

## Resources

- Example profiles: `~/.hermes/profiles/engineer/SOUL.md`
- Example skins: `~/.hermes/profiles/engineer/skins/engineer.yaml`
- Skin schema: `hermes_cli/skin_engine.py` built-in skins reference