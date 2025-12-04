# Swarm 2.0: Autonomous AI Research & Publication Ecosystem

## Objective
Build a sophisticated, multi-agent ecosystem that autonomously discovers, validates, dissects, and drafts high-value AI content for Medium, Substack, and LinkedIn.

**Core Philosophy**: "Specialized Agents, adversarial validation, and platform-native drafting."

## 1. Agent Architecture

### A. Data Collection Squad (The Scouts)
*Goal: Cast a wide net to find the best raw material.*
1.  **`GitHubScout`**: Monitors GitHub Trending & Search for high-star/velocity AI repos.
2.  **`ArxivScout`**: Monitors ArXiv (cs.AI, cs.LG) & HuggingFace Papers for breakthrough research.
3.  **`NewsScout`**: Monitors **HackerNews API** (Top Stories, Show HN) for trending AI discussions.
    *   *Why*: Higher signal-to-noise ratio than X.com/DDG; free API; developer-focused.

### B. Validation & Selection Squad (The Gatekeepers)
*Goal: Filter noise and select the Top 2 candidates.*
4.  **`ValidatorAgent`**: Checks validity (broken links, empty repos, junk papers).
5.  **`ScoringAgent`**: Reads summaries and scores items (0-100) based on:
    *   Impact/Novelty
    *   Technical Depth
    *   Viral Potential
    *   *Output*: Selects **Top 2** items for the pipeline.

### C. Content Processing Squad (The Researchers)
*Goal: Deep understanding and restructuring.*
6.  **`EditorAgent`**:
    *   Creates the "Cover Story" (Layman terms).
    *   Structures the "Technical Deep Dive".
    *   Finds "Similar Research" for comparison.
7.  **`ContentCreatorAgent`**:
    *   Drafts the full content based on Editor's structure.
    *   Generates **Architecture Diagrams** (Mermaid/SVG).
    *   Extracts/Generates **Code Base** (Folder structure + Snippets).

### D. Quality Assurance Squad (The Critics)
*Goal: Perfection through iteration.*
8.  **`JudgeAgent A` (Academic)**: Critiques for technical accuracy, citations, and logic.
9.  **`JudgeAgent B` (Viral)**: Critiques for readability, flow, and engagement.
10. **`SupervisorAgent`**:
    *   Synthesizes Judge feedback.
    *   **Loop**: Sends content back to `ContentCreator` for fixes until it passes strict criteria.

### E. Platform Publishing Squad (The Specialists)
*Goal: Native formatting and SEO.*
11. **`MediumAgent`**:
    *   Formats for Medium (Headers, Quotes, Code blocks).
    *   SEO: Title, Subtitle, Tags, Canonical Links.
    *   **Action**: Browser Automation -> **Save as Draft**.
12. **`SubstackAgent`**:
    *   Formats for Substack.
    *   Adds placeholder for Medium link.
    *   **Action**: Browser Automation -> **Save as Draft**.
13. **`LinkedInAgent`**:
    *   Writes "Human-style" engaging posts (no hype, pure value).
    *   SEO: Hashtags, spacing for readability.
    *   Adds placeholders for Medium/Substack links.
    *   **Action**: Browser Automation -> **Draft/Post**.

### F. Finalization Squad (The Closers)
14. **`StatusAgent`**: Verifies all drafts exist and are correctly saved.
15. **`EmailAgent`**:
    *   Compiles a summary of the run (Top 2 topics, status of drafts).
    *   Sends email to `abivarmasabari@gmail.com`.

## 2. Workflow (The Pipeline)

1.  **Trigger**: Laptop Active + Ollama Running.
2.  **Collect**: Scouts run in parallel -> Pool of ~20 candidates.
3.  **Filter**: Validator cleans pool -> Scorer ranks -> **Top 2 Selected**.
4.  **Process (Run 2x, once for each article)**:
    *   Editor structures the narrative.
    *   Creator drafts content + assets.
    *   **QA Loop**: Judges critique -> Supervisor checks -> Creator fixes (Repeat max 3x).
5.  **Publish**:
    *   MediumAgent -> Draft.
    *   SubstackAgent -> Draft.
    *   LinkedInAgent -> Draft.
6.  **Report**: StatusAgent checks -> EmailAgent notifies user.

## 3. Implementation Plan

### Phase 1: Refactoring Core (Scouts & Selection)
-   [ ] Split `Scout` into `GitHubScout`, `ArxivScout`, `NewsScout`.
-   [ ] Implement `ScoringAgent` with LLM-based rubric.

### Phase 2: Deep Research & QA Loop
-   [ ] Refactor `Author` into `Editor` + `ContentCreator`.
-   [ ] Implement `JudgeAgent` (Multi-persona).
-   [ ] Enhance `Supervisor` to manage the feedback loop.

### Phase 3: Platform Agents (Browser Automation)
-   [ ] Build `BrowserBase` (Playwright wrapper with profile persistence).
-   [ ] Implement `MediumAgent`, `SubstackAgent`, `LinkedInAgent`.

### Phase 4: Orchestration
-   [ ] Update `main.py` to handle the "Top 2" loop and parallel execution.
-   [ ] Implement `StatusAgent` and `EmailAgent`.

## 4. Tech Stack
-   **LLM**: Ollama (Llama 3) - *Local Inference*.
-   **Browser Automation**: Playwright (Python) - *Headless & Persistent Contexts*.
-   **Search**:
    -   `ddgs` (DuckDuckGo) for general queries.
    -   `HackerNews API` for tech news.
    -   `Arxiv` library for papers.
    -   `GitHub API` (via PyGithub or requests) for repo metadata.
-   **Orchestration**: Python (Sequential for v1, AsyncIO for v2).
-   **Diagrams**: Mermaid.js (via LLM generation) + `mermaid-cli` (optional for rendering) or simple Markdown rendering.

## 5. Architectural Review (by Senior AI Architect)

### Critique
1.  **Concurrency Bottlenecks**: Running Scouts sequentially is slow.
    *   *Mitigation*: Use `asyncio` for the Collection Squad to run GitHub, Arxiv, and News scouts in parallel.
2.  **LLM Context Limits**: "Deep Dissection" of large papers might hit Llama 3's context window.
    *   *Mitigation*: Implement a "Chunking & Summarization" strategy in the `Analyst` agent for PDFs > 20 pages.
3.  **Browser Fragility**: Playwright scripts break if UI changes.
    *   *Mitigation*: Implement "Self-Healing Selectors" (using LLM to find new button IDs if standard ones fail) or strict error handling with user alerts.
4.  **Quality Control**: A "Top 2" filter might miss gems if the `ScoringAgent` is too strict.
    *   *Mitigation*: Log *all* candidates to a `candidates.log` file so the user can audit what was rejected.

### Verdict
The architecture is **Solid**. It moves from a simple script to a robust "Pipeline Pattern". The separation of "Selection", "Processing", and "Publishing" is the correct design choice for scalability.

## 6. Next Steps
1.  **Approve this plan**.
2.  I will implement `monitor.py` and upgrade the agents to match the "Deep Dissection" requirements.


