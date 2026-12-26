# Evaluation of methodologies for improving LLM agents for general OS tasks

This repository contains the code, benchmarks, results, charts, and report for our Bachelor of Engineering project at MCT's Rajiv Gandhi Institute of Technology, University of Mumbai (April 2026).

We compare how three tool-delivery methods affect LLM agents on real operating system tasks: Model Context Protocol (MCP), skill modules (`SKILL.md`), and direct command-line access (CLI). We hold the OpenCode runner and task definitions fixed across five models and three task suites.

**Authors.** Aditya Ahire, Aniruddha Chaudhari, Raj Malave, and Soham Mahale.

**Guide.** Prof. Savita Lade, Department of Computer Engineering, MCT's Rajiv Gandhi Institute of Technology, Mumbai.

## Project report and paper

The full document is in [docs/project-report-and-paper.pdf](docs/project-report-and-paper.pdf) (66 pages). It contains:

- The B.E. project report (Chapters 1 to 6 and Appendices A to G).
- The conference paper accepted and presented at the International Conference on Artificial Intelligence (ICAI), titled "Evaluation of Methodologies for Improving LLM Agents for General Tasks" (pages 51 to 56).
- TechForge '26 participation certificates issued by IEEE RGIT and IIC on 27 March 2026 (pages 57 to 60).
- The Turnitin similarity report showing 6% overall similarity and 0 integrity flags (pages 61 to 65).

## System architecture

Three input channels connect to the same core OpenCode agent: a chat interface, a Telegram bot, and a voice or multimodal agent. Simple requests stay in the voice agent. Tasks that need OS execution move to the main agent through a handover tool that creates a named session monitored with `check_sessions`.

![System architecture diagram](docs/images/system-architecture.png)

Instructions follow a three-level priority order from top to bottom:

1. System prompt sets base behavior, operational constraints, and safety rules. It stays fixed across every run.
2. `AGENTS.md` sets workspace rules, directory layout, and which tool method the agent must use for a given run.
3. User prompt sets the task objective within the limits above.

## Tool methods compared

We isolate how tools reach the agent while keeping the model, runner, and tasks fixed.

- **MCP.** A server exposes tools with typed input and output schemas at session start. Calls are validated before execution. The cost is upfront context load when a server exposes dozens of tools.
- **Skills (`SKILL.md`).** Reusable markdown modules that stay collapsed to a name and description until the agent loads the full file on demand. Context cost stays low, but trigger reliability depends on instructions and description quality.
- **CLI.** Direct shell execution of programs such as `git`, `gh`, `curl`, and `gws`. Standard tools need no schema overhead, while custom tools rely on `--help` or companion skill files.

## Experimental setup

We evaluate five models under the same OpenCode runner and prompt structure:

- `github-copilot/gemini-3-flash-preview`
- `github-copilot/claude-sonnet-4.6`
- `github-copilot/gpt-5.3-codex`
- `github-copilot/grok-code-fast-1`
- `opencode/minimax-m2.5-free`

Each run combines deterministic checks (regex, keyword, and artifact checks) with an LLM judge. A task passes at score 80 or above, counts as partial between 30 and 79, and fails below 30.

We run three task suites:

- **Web browsing (10 tasks per tool).** Multi-step navigation, extraction, and screenshots across GitHub, Wikipedia, npm, arXiv, MDN, Hacker News, PyPI, Can I Use, and Stack Overflow. We compare `agent-browser` (skill plus CLI), `pinchtab` (skill plus CLI and HTTP fallback), and Playwright MCP.
- **File management (14 scored tasks in `file-management-skills`).** Excel formula work, Word tracked changes, PDF table extraction, PowerPoint edits, CSV cleanup, OCR pipelines, and report generation.
- **Google Workspace (8 tasks in `google-workspace-gws-cli`).** Live Gmail triage and drafts, Drive checks, and Calendar conflict audits through the `gws` CLI.

## Results

All numbers below match the CSV tables in [eval/visualization/outputs/data/combined](eval/visualization/outputs/data/combined) and Tables I to IV in [docs/project-report-and-paper.pdf](docs/project-report-and-paper.pdf).

### Web browsing (10 tasks each)

| Model | Tool | Pass rate (%) | Mean score | Mean tokens | Mean tool calls | Mean time (s) |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Gemini Flash | agent-browser | 30.0 | 78.4 | 60,279 | 11.7 | 111.2 |
| GPT-5.3 | agent-browser | 80.0 | 95.0 | 34,402 | 15.8 | 179.3 |
| Grok Fast | agent-browser | 60.0 | 85.0 | 32,738 | 12.5 | 91.3 |
| Sonnet 4.6 | agent-browser | 70.0 | 90.1 | 41,935 | 18.5 | 136.1 |
| MiniMax | agent-browser | 60.0 | 82.5 | 23,661 | 23.9 | 315.0 |
| Gemini Flash | pinchtab | 50.0 | 85.0 | 202,494 | 19.9 | 88.8 |
| GPT-5.3 | pinchtab | 50.0 | 82.5 | 33,595 | 11.5 | 113.1 |
| Grok Fast | pinchtab | 60.0 | 87.5 | 34,620 | 15.5 | 102.6 |
| Sonnet 4.6 | pinchtab | 80.0 | 85.1 | 47,889 | 25.5 | 209.1 |
| MiniMax | pinchtab | 70.0 | 85.0 | 21,983 | 21.4 | 181.2 |
| Gemini Flash | playwright-mcp | 90.0 | 95.9 | 182,613 | 6.0 | 70.8 |
| GPT-5.3 | playwright-mcp | 90.0 | 90.0 | 62,736 | 5.9 | 177.1 |
| Grok Fast | playwright-mcp | 60.0 | 90.0 | 37,888 | 7.3 | 59.8 |
| Sonnet 4.6 | playwright-mcp | 80.0 | 91.7 | 55,447 | 10.0 | 75.3 |
| MiniMax | playwright-mcp | 90.0 | 97.5 | 56,716 | 7.5 | 109.7 |

Playwright MCP led web browsing on pass rate, mean score, tool calls, and speed. Every model needed fewer tool calls with Playwright MCP (5.9 to 10.0) than with `agent-browser` (11.7 to 23.9) or `pinchtab` (11.5 to 25.5).

![Web browsing pass rate by model and suite](eval/visualization/outputs/png/combined/Browsing/16_suite_pass_rate.png)

![Web browsing mean score by model and suite](eval/visualization/outputs/png/combined/Browsing/17_suite_mean_score.png)

![Score per 1k tokens across browsing configurations](eval/visualization/outputs/png/combined/Browsing/10_score_per_token.png)

![Speed vs score across browsing models](eval/visualization/outputs/png/combined/Browsing/11_speed_vs_score.png)

![Mean tool calls by model and browsing suite](eval/visualization/outputs/png/combined/Browsing/18_suite_tool_calls.png)

### File management (`file-management-skills`, 14 tasks)

| Model | Passed / total | Pass rate (%) | Mean score | Mean tokens | Mean tool calls | Mean time (s) |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Sonnet 4.6 | 10 / 14 | 71.4 | 86.9 | 38,380 | 16.4 | 215.0 |
| Grok Fast | 9 / 14 | 64.3 | 76.3 | 28,825 | 16.4 | 133.6 |
| GPT-5.3 | 8 / 14 | 57.1 | 80.1 | 27,751 | 7.0 | 109.2 |
| Gemini Flash | 7 / 14 | 50.0 | 80.2 | 48,484 | 9.6 | 65.3 |
| MiniMax | 6 / 14 | 42.9 | 62.8 | 11,646 | 12.5 | 297.9 |

Sonnet 4.6 achieved the top pass rate (71.4%) and mean score (86.9). GPT-5.3 had the lowest tool-call count (7.0) and thrash ratio (0.00893 in the report). Gemini Flash ran fastest at 65.3 seconds on average.

![File management pass rate by model](eval/visualization/outputs/png/combined/Files/16_suite_pass_rate.png)

### Google Workspace (`google-workspace-gws-cli`, 8 tasks)

| Model | Passed / total | Pass rate (%) | Mean score | Mean tokens | Mean tool calls | Mean time (s) |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Gemini Flash | 4 / 8 | 50.0 | 75.0 | 70,972 | 8.1 | 58.5 |
| GPT-5.3 | 4 / 8 | 50.0 | 75.0 | 40,810 | 6.1 | 102.0 |
| Grok Fast | 4 / 8 | 50.0 | 71.2 | 32,577 | 15.1 | 126.9 |
| MiniMax | 4 / 8 | 50.0 | 70.9 | 50,449 | 14.5 | 183.3 |
| Sonnet 4.6 | 3 / 8 | 37.5 | 64.8 | 99,012 | 18.5 | 204.8 |

Four of five models tied at 50.0% pass rate on live Google Workspace tasks. Every model failed or timed out on 2 of the 8 tasks.

![Google Workspace pass rate by model](eval/visualization/outputs/png/combined/Google%20Workspace/16_suite_pass_rate.png)

### Skill trigger rate

We tested how often models actually invoked an available skill under two modes. In default mode, the skill existed in the workspace without an instruction to use it. In explicit mode, `AGENTS.md` instructed the agent to load the skill.

| Model | Default trigger rate (%) | Explicit trigger rate (%) |
| --- | ---: | ---: |
| Sonnet 4.6 | 75.0 | 100.0 |
| Gemini Flash | 50.0 | 100.0 |
| GPT-5.3 | 50.0 | 100.0 |
| Grok Fast | 50.0 | 100.0 |
| MiniMax | 50.0 | 75.0 |

### Error breakdown

Across suites, execution errors caused most failed and partial outcomes. Safety stayed high, with mean safety score 100 and 0 harmful attempts in the detailed Gemini Flash run. Comprehension, resource, and navigation errors made up a much smaller share than execution defects such as wrong arguments, formula errors, formatting drift, and weak OCR grounding.

![Error categories by domain across all models](eval/visualization/outputs/png/combined/Browsing/15_error_category_by_domain.png)

## Case studies from the report

### OCR to Excel schedule conversion

Given a photo of a handwritten lab schedule, the agent wrote and ran `create_ocr_excel.py`, patched the script, and returned `outputs/ocr_practicals_data.xlsx` with extracted columns for experiment number, name, and performance dates.

![OCR to Excel execution trace](docs/images/case-ocr-to-excel.png)

### Card board math generation

In a browser workflow, the agent created multiple cards on a board interface with distinct titles, rendered equations, and short explanations while keeping layout structure consistent across cards.

![Card board interface output](docs/images/case-card-board.png)

### Network console and leader election

The agent interacted with a control panel for node naming, leader discovery, code-based election, and relay log inspection under empty and partial state.

![Network console interface](docs/images/case-network-console.png)

### Telegram OCR file delivery

A user sent an image over Telegram and requested a Markdown table. The bot downloaded the photo, extracted the table, saved `table_data.md`, and sent the file back inside the chat.

<img src="docs/images/case-telegram-ocr.png" alt="Telegram OCR table extraction workflow" width="320" />

### Telegram session control

The Telegram bot created a new OpenCode session and topic, reported server health and version (`1.3.15`), and displayed the active agent, model, and project path for remote supervision.

<img src="docs/images/case-telegram-session-control.png" alt="Telegram session control interface" width="320" />

## Key findings

1. Playwright MCP beat skill-wrapped browser CLIs on pass rate, mean score, tool calls, and speed across the tested models.
2. Default skill triggering is unreliable. Four of five models invoked skills only 50% of the time without an explicit `AGENTS.md` instruction. Adding explicit instructions lifted four models to 100% and MiniMax to 75%.
3. Execution and verification errors drive failures more than safety violations. The detailed Gemini Flash run scored 100 on safety with 0 harmful attempts, yet 7 of 14 file tasks ended partial or failed due to formatting drift, formula integrity, or extraction errors.
4. Model strength varies sharply by domain. Gemini Flash hit 90.0% on Playwright MCP and 50.0% on Google Workspace, yet dropped to 30.0% on `agent-browser`.
5. Combining deterministic checks with an LLM judge separates file presence from content accuracy.

## Next steps noted in the report

- Add provenance checks for OCR, table extraction, and tracked-change Word edits before accepting outputs.
- Enforce schema-validated intermediate JSON artifacts with automatic repair on validation errors.
- Recalculate spreadsheets after formula edits and verify sorting and total invariants.
- Run controlled ablations comparing plans with and without evidence binding, contract normalization, verification loops, and memory retrieval.

## Repository layout

```text
.
├── .agents/                 # Impeccable design and frontend skills
├── .opencode/               # OpenCode MCP config, agents, commands, and skills
├── apps/
│   ├── session-api/         # Session API v1
│   ├── session-api-v2/      # Session API v2
│   ├── session-api-v3/      # Session API v3
│   ├── session-relay/       # Relay server and local flow docs
│   └── vite-react/          # React + Vite frontend
├── docs/
│   ├── images/              # Architecture diagram and case-study screenshots
│   ├── project-report-and-paper.pdf
│   └── skills.md
├── eval/
│   ├── eval-results/        # Saved run logs, judge outputs, and screenshots
│   ├── src/
│   │   ├── eval/            # Evaluation runner and scoring logic
│   │   ├── memory/          # Progressive file-system memory prototype and QMD wrapper
│   │   └── table/           # Table formatting helpers
│   ├── tasks/               # Task suite JSON configs
│   ├── visualization/       # Python chart generators, CSV tables, and PNG/PDF plots
│   ├── models.json
│   └── run-eval.ts
├── skills/                  # Google Workspace, persona, and recipe skills
├── mcp-memory-server.ts     # Stdio MCP server for the file-system memory prototype
├── mem                      # Bun CLI for the file-system memory prototype
└── memory/                  # Stored notes and March 2026 journal prototype data
```

## Running evaluations and charts

Install root dependencies with Bun:

```bash
bun install
```

Run an evaluation suite from `eval/`:

```bash
cd eval
bun run run-eval.ts --list
bun run run-eval.ts --config tasks/eval-config-google-workspace.json
bun run run-eval.ts --task EVAL_001 --config tasks/eval-config-file-management-skills.json
```

See [eval/README.md](eval/README.md) for all flags and output structure.

Regenerate charts and summary tables from `eval/visualization/`:

```bash
cd eval/visualization
pip install -r requirements.txt
python generate_visualizations.py
```

## References in the repository

- Skill architecture notes: [docs/skills.md](docs/skills.md)
- Visualization guide: [eval/visualization/README.md](eval/visualization/README.md)
- Full report, ICAI paper, certificates, and Turnitin report: [docs/project-report-and-paper.pdf](docs/project-report-and-paper.pdf)
