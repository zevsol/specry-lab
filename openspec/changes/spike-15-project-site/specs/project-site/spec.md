# Spec Delta

## Purpose

The site presents Specry's current research in a polished, navigable, responsive static experience that can be deployed to GitHub Pages without a runtime service.

## ADDED Requirements

### Requirement: Site content is grounded in repository evidence

The site MUST distinguish repository facts, exploratory results, assumptions, and undecided product choices.

#### Scenario: Opening a research page

- **WHEN** a reader opens a site page describing a spike
- **THEN** the page links to its source material and clearly labels evidence limits

### Requirement: Static research content is findable

The site MUST provide a research catalogue with local search and useful filtering over its committed content.

#### Scenario: Finding a topic

- **WHEN** a reader searches for a term or selects a topic filter
- **THEN** the visible catalogue narrows using local data without a server request

### Requirement: Core navigation works across devices

The site MUST support keyboard navigation and readable layouts at narrow and wide viewport sizes.

#### Scenario: Navigating without a pointer

- **WHEN** a reader uses the site with a keyboard
- **THEN** navigation, search, filters, and interactive demonstrations have visible focus and accessible names

### Requirement: Pages deployment uses portable static assets

The site MUST resolve links and assets when served from a repository project-page path and MUST not require a build server.

#### Scenario: Deploying a static artifact

- **WHEN** the Pages workflow uploads the site directory
- **THEN** the resulting artifact contains all required pages, styles, scripts, metadata, and a 404 page with no external runtime dependency

### Requirement: Demonstrations are safe and transparent

Interactive demos MUST use deterministic local examples and MUST not present generated examples as production findings.

#### Scenario: Running an example

- **WHEN** a reader changes an input in a demonstration
- **THEN** the displayed result is computed locally and the example's synthetic status is visible
