## ADDED Requirements

### Requirement: Every agent declares its iteration contract

Every agent definition SHALL declare one goal per session, its done and stop conditions, the skills
it loads, its tools and MCP servers, and its model, and SHALL list no tool it does not use.

#### Scenario: A lead whose goal spans the whole activity

- **WHEN** the lint runs on an agent whose stop condition is the whole deliverable rather than one
  phase or stage
- **THEN** the lint reports it under the agent requirement with the agent's name

#### Scenario: An agent without a model

- **WHEN** an agent definition names no model
- **THEN** the lint fails and names the agent
