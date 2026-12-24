<!-- generated from architecture/use-cases/graphic-designer/spec.md sha256:1eae72e6a343465ca2a32093ea99caeae16d21baaddf3de5274e1e1319ca6ac2; edit the use case -->
# UC-W17 Graphic designer

## Purpose

**Brief Description:**

Graphic designer: consistently beautiful graphics in Meaningfy style, fitted to the purpose (LinkedIn and blog posts, generated pictures, documentation diagrams, concept/commercial/explanatory slides, brochures, offer and pitch visuals) in draw.io, Miro, Canva, Mermaid.

**Trigger:** a post, document, slide deck, brochure or offer needs a visual

**Stakeholders and Interests:**

- **The colleague:** a visual that fits its purpose without a design round of its own.
- **The audience (readers, clients, followers):** a visual that is clear and readable.
- **The company:** one recognisable Meaningfy style in everything it shows.

**Out of Scope:**

The words of a post (UC-W24), the narrative of a slide deck (`executive-communication`), proposal
content (UC-W8), and the content of architecture diagrams (UC-W19).

**Artefacts:**

- Planned: the visual in its tool (a Mermaid source, a draw.io file, a Miro board, a Canva design or an
  image file), read by the colleague and the audience (`add-visual-design`).
- Planned: the brand and visual design skill in the `meaningfy-design` bundle (`add-visual-design`).

**Evidence:**

Planned: `tests/features/agents/graphic-designer.feature` and a brand check on sample outputs
(`add-visual-design`).

**Feedback Loop:**

A visual the colleague rejected or redrew becomes a Defect issue; it ends as a rule in the brand skill
or a worked example. Accepted visuals are kept as examples.

**Slices:**

1. The brand guide as a skill: planned (`add-visual-design`).
2. Documentation diagrams (Mermaid, draw.io): planned (`add-visual-design`).
3. Posts, slides, brochures and offer visuals (Canva, Miro, generated pictures): planned
   (`add-visual-design`).

**Open Points:**

**Confidence:** low. The brief lists purposes and tools; the brand guide and design examples are not
in hand.

- Where is the brand guide today, and is it complete enough to check against?
- Which purposes and tools come first?
- Who approves a visual before external use?

## Requirements

### Requirement: UC-W17 Graphic designer
The catalogue SHALL ensure that the visual exists in Meaningfy style, fitted to its purpose, in the requested tool.
**Level:** White · **Primary actor:** a Meaningfy colleague who needs a visual · **Scope:** the catalogue

#### Scenario: UC-W17.MS Main success
- **GIVEN** The brand guide is in hand (colours, type, logo, image style). The connector or tool for the requested
  output is available.
- **WHEN** 1. The colleague names the purpose (a post, a documentation diagram, a slide, a brochure, an offer or
  pitch visual), the content and the tool.
- **AND** 2. The agent asks for what is missing: the audience, the format and the one message.
- **AND** 3. The agent proposes a concept in Meaningfy style.
- **AND** 4. **[human]** The colleague picks or amends the concept.
- **AND** 5. The agent produces the visual in the requested tool (draw.io, Miro, Canva, Mermaid, or a generated
  picture).
- **AND** 6. The agent checks it against the brand guide and for readability.
- **AND** 7. **[human]** The colleague accepts the visual and uses it.
- **THEN** the visual exists in Meaningfy style, fitted to its purpose, in the requested tool

#### Scenario: UC-W17.E1a No tool named
- **WHEN** at step 1 no tool named
- **THEN** the agent asks; it does not choose for the colleague.
- **AND** Nothing is published by the agent. A visual that breaks the brand guide is returned with the breach
  named, not passed off as on-style.

#### Scenario: UC-W17.E5a The tool's connector is not available
- **WHEN** at step 5 the tool's connector is not available
- **THEN** the agent says which one is missing and returns the
  concept as a description.
- **AND** Nothing is published by the agent. A visual that breaks the brand guide is returned with the breach
  named, not passed off as on-style.

#### Scenario: UC-W17.E6a The check fails
- **WHEN** at step 6 the check fails
- **THEN** the agent fixes the visual and checks again, or names what it could not fix.
- **AND** Nothing is published by the agent. A visual that breaks the brand guide is returned with the breach
  named, not passed off as on-style.
