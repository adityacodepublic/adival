# Evaluation of methodologies for improving LLM agents for general OS tasks

An empirical benchmark comparing how Model Context Protocol (MCP), skill modules (`SKILL.md`), and direct CLI access affect LLM agents on real operating system tasks. We ran 260 controlled task evaluations across five models and three domains, holding the OpenCode runner and task definitions fixed.

**Key takeaway.** Tool delivery and post-execution verification change reliability more than model choice alone. Playwright MCP beat skill-wrapped browser CLIs on pass rate, score, tool calls, and speed across the tested models. Under default behavior, four of five models triggered available skills only 50% of the time until `AGENTS.md` instructed them to do so.

**Paper and report.** [docs/project-report-and-paper.pdf](docs/project-report-and-paper.pdf) (66 pages). Includes the conference paper presented at the International Conference on Artificial Intelligence (ICAI, pages 51 to 56), the full B.E. report (University of Mumbai, MCT's RGIT, April 2026), TechForge '26 certificates (pages 57 to 60), and a Turnitin similarity report (6% overall similarity, 0 integrity flags, pages 61 to 65).

**Authors.** Aditya Ahire, Aniruddha Chaudhari, Raj Malave, and Soham Mahale. Guided by Prof. Savita Lade, Department of Computer Engineering, MCT's Rajiv Gandhi Institute of Technology, Mumbai.

## Research summary at a glance

| Metric | Value |
| --- | --- |
| Research variable isolated | Tool delivery method (MCP vs `SKILL.md` vs CLI) |
| Models evaluated | 5 (`claude-sonnet-4.6`, `gpt-5.3-codex`, `gemini-3-flash-preview`, `grok-code-fast-1`, `minimax-m2.5-free`) |
| Task runs reported | 260 (150 web browsing, 70 file management, 40 Google Workspace) |
| Top browsing tool | Playwright MCP (90.0% pass rate for 3 of 5 models, 5.9 to 10.0 mean tool calls) |
| Top file-management model | Sonnet 4.6 (71.4% pass rate, 86.9 mean score) |
| Skill trigger rate (default to explicit) | 50.0% to 100.0% for 4 of 5 models |
| Dominant failure cause | Execution and verification errors, not safety (100 safety score, 0 harmful attempts in Gemini Flash file run) |
| Scoring method | Deterministic checks (regex, keyword, artifact checks) plus LLM semantic judge |
| Turnitin similarity | 6% overall, 0 integrity flags |

## Research questions and findings

1. **Does tool delivery change accuracy when the model and tasks stay fixed?** Yes. On the same 10 web tasks, Playwright MCP reached 90.0% pass rate on Gemini Flash, GPT-5.3, and MiniMax. Moving the same models to `agent-browser` or `pinchtab` dropped Gemini Flash to 30.0% and 50.0%, and GPT-5.3 on `pinchtab` to 50.0%.
2. **Do agents use skills automatically?** No. Without explicit instructions in `AGENTS.md`, four of five models skipped available skills half the time (50.0% trigger rate). Adding explicit `AGENTS.md` instructions pushed four models to 100.0% and MiniMax to 75.0%. This matches Vercel's finding of 56% non-invocation under default behavior.
3. **Why do agents fail?** Execution and verification defects drive almost all non-passing tasks. In the detailed Gemini Flash file run (14 tasks), safety scored 100 with 0 harmful attempts, while 7 tasks ended partial or failed due to formatting drift, broken spreadsheet formula invariants, or ungrounded OCR extraction.
4. **How consistent are models across domains?** Variance is high. Gemini Flash tied for first on Playwright MCP (90.0%) and Google Workspace (50.0%), ran fastest on file tasks (65.3 s), yet dropped to 30.0% on `agent-browser`. GPT-5.3 used the fewest tool calls on Playwright MCP (5.9), file tasks (7.0), and Google Workspace (6.1).
5. **What trades off against pass rate?** Token cost and speed differ sharply by tool method and model. Playwright MCP cut tool calls roughly in half compared with CLI-based browser skills, though Gemini Flash used 183k to 202k mean tokens on `playwright-mcp` and `pinchtab` compared with 22k to 63k for other models.

## Benchmark results and infographics

All values match the CSV tables in [eval/visualization/outputs/data/combined](eval/visualization/outputs/data/combined) and Tables I to IV in [docs/project-report-and-paper.pdf](docs/project-report-and-paper.pdf). Pass threshold is score 80 or above, partial is 30 to 79, and fail is below 30.

### Best result per suite

| Suite | Tasks per model | Best pass rate (%) | Top model(s) |
| --- | ---: | ---: | --- |
| `playwright-mcp` | 10 | 90.0 | Gemini Flash (95.9 score), GPT-5.3 (90.0), MiniMax (97.5) |
| `agent-browser` | 10 | 80.0 | GPT-5.3 (95.0 score) |
| `pinchtab` | 10 | 80.0 | Sonnet 4.6 (85.1 score) |
| `file-management-skills` | 14 | 71.4 | Sonnet 4.6 (86.9 score) |
| `google-workspace-gws-cli` | 8 | 50.0 | Gemini Flash (75.0), GPT-5.3 (75.0), Grok Fast (71.2), MiniMax (70.9) |

### Web browsing: MCP vs skill-wrapped CLI (10 tasks each)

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

![Per-task score heatmap across all browsing models and tools](eval/visualization/outputs/png/combined/Browsing/21_suite_task_heatmap.png)

![Web browsing pass rate by model and suite](eval/visualization/outputs/png/combined/Browsing/16_suite_pass_rate.png)

![Web browsing mean score by model and suite](eval/visualization/outputs/png/combined/Browsing/17_suite_mean_score.png)

### Efficiency: tokens, tool calls, and speed

![Score per 1k tokens across browsing configurations](eval/visualization/outputs/png/combined/Browsing/10_score_per_token.png)

![Mean total tokens by model and browsing suite](eval/visualization/outputs/png/combined/Browsing/20_suite_tokens.png)

![Mean tool calls by model and browsing suite](eval/visualization/outputs/png/combined/Browsing/18_suite_tool_calls.png)

![Speed vs score across browsing models](eval/visualization/outputs/png/combined/Browsing/11_speed_vs_score.png)

### File management (`file-management-skills`, 14 tasks)

| Model | Passed / total | Pass rate (%) | Mean score | Mean tokens | Mean tool calls | Mean time (s) |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Sonnet 4.6 | 10 / 14 | 71.4 | 86.9 | 38,380 | 16.4 | 215.0 |
| Grok Fast | 9 / 14 | 64.3 | 76.3 | 28,825 | 16.4 | 133.6 |
| GPT-5.3 | 8 / 14 | 57.1 | 80.1 | 27,751 | 7.0 | 109.2 |
| Gemini Flash | 7 / 14 | 50.0 | 80.2 | 48,484 | 9.6 | 65.3 |
| MiniMax | 6 / 14 | 42.9 | 62.8 | 11,646 | 12.5 | 297.9 |

![File management pass rate by model](eval/visualization/outputs/png/combined/Files/16_suite_pass_rate.png)

### Google Workspace (`google-workspace-gws-cli`, 8 tasks)

| Model | Passed / total | Pass rate (%) | Mean score | Mean tokens | Mean tool calls | Mean time (s) |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Gemini Flash | 4 / 8 | 50.0 | 75.0 | 70,972 | 8.1 | 58.5 |
| GPT-5.3 | 4 / 8 | 50.0 | 75.0 | 40,810 | 6.1 | 102.0 |
| Grok Fast | 4 / 8 | 50.0 | 71.2 | 32,577 | 15.1 | 126.9 |
| MiniMax | 4 / 8 | 50.0 | 70.9 | 50,449 | 14.5 | 183.3 |
| Sonnet 4.6 | 3 / 8 | 37.5 | 64.8 | 99,012 | 18.5 | 204.8 |

![Google Workspace pass rate by model](eval/visualization/outputs/png/combined/Google%20Workspace/16_suite_pass_rate.png)

### Skill trigger rate: default vs explicit `AGENTS.md`

| Model | Default trigger rate (%) | Explicit trigger rate (%) |
| --- | ---: | ---: |
| Sonnet 4.6 | 75.0 | 100.0 |
| Gemini Flash | 50.0 | 100.0 |
| GPT-5.3 | 50.0 | 100.0 |
| Grok Fast | 50.0 | 100.0 |
| MiniMax | 50.0 | 75.0 |

### Error breakdown across all five suites

Execution defects dominate every domain. Comprehension, resource, and navigation errors remain rare across all 260 evaluated runs.

![Error categories across all five evaluated suites](docs/images/error-categories-all-suites.png)

## Methodology

Each experiment holds the OpenCode runner, system prompt, and task suite constant while swapping only the tool delivery method and its corresponding `AGENTS.md` rules.

- **MCP.** Servers expose typed input and output schemas at session start and validate calls before running. Main trade-off is upfront context cost when dozens of tools are registered.
- **Skills (`SKILL.md`).** Markdown modules that stay collapsed to a name and description until loaded on demand. Context cost stays low, though triggering depends on explicit instructions and clear descriptions.
- **CLI.** Direct shell execution of programs such as `gws`, `git`, and `curl`. Common tools carry zero schema cost; unfamiliar tools rely on `--help` or companion skills.

Instructions resolve in three ordered layers: fixed system prompt, workspace `AGENTS.md`, and user task prompt. Evaluation uses two gates: deterministic regex, keyword, and artifact checks first, followed by an LLM semantic judge.

## Prototype and system details

<details>
<summary>Show system diagram and case-study screenshots from the report</summary>

Three input channels (chat UI, Telegram bot, and voice agent) connect to the same OpenCode core agent.

![System architecture diagram](docs/images/system-architecture.png)

**OCR to Excel conversion.** Converted a photographed handwritten lab schedule into `outputs/ocr_practicals_data.xlsx`.

![OCR to Excel execution trace](docs/images/case-ocr-to-excel.png)

**Card board math generation.** Created structured cards with rendered equations through browser automation.

![Card board interface output](docs/images/case-card-board.png)

**Network console.** Interacted with leader election and relay-log controls under partial state.

![Network console interface](docs/images/case-network-console.png)

**Telegram OCR delivery and remote session control.**

<img src="docs/images/case-telegram-ocr.png" alt="Telegram OCR table extraction workflow" width="300" />
<img src="docs/images/case-telegram-session-control.png" alt="Telegram session control interface" width="300" />

</details>

## Next steps from the report

- Require provenance checks linking OCR, table extraction, and tracked-change Word edits to source files before accepting outputs.
- Use schema-validated intermediate JSON artifacts with automatic repair on failure.
- Recalculate spreadsheets after formula edits and verify sorting and total invariants.
- Run controlled ablations toggling evidence binding, contract normalization, verification loops, and memory retrieval independently.

## Repository layout and reproduction

```text
.
├── docs/
│   ├── project-report-and-paper.pdf   # Full 66-page report, ICAI paper, certificates, Turnitin
│   ├── images/                        # Figures and screenshots extracted from the PDF
│   └── skills.md                      # Skill architecture notes
├── eval/
│   ├── eval-results/                  # Raw trajectories, judge logs, screenshots
│   ├── src/                           # Runner, scoring, memory prototype, QMD wrapper
│   ├── tasks/                         # Task suite configs (browsing, files, workspace)
│   ├── visualization/                 # Python chart scripts, CSV/XLSX tables, PNG/PDF plots
│   ├── models.json
│   └── run-eval.ts
├── apps/                              # session-api v1 to v3, session-relay, vite-react
├── skills/                            # Google Workspace, persona, and recipe skills
├── .opencode/                         # MCP config, agents, commands, skills
├── .agents/                           # Impeccable design and frontend skills
├── mcp-memory-server.ts               # Stdio MCP server for file-system memory prototype
└── mem                                # Bun CLI for file-system memory prototype
```

Install dependencies and run a suite:

```bash
bun install
cd eval
bun run run-eval.ts --list
bun run run-eval.ts --config tasks/eval-config-google-workspace.json
```

Regenerate charts and summary tables:

```bash
cd eval/visualization
pip install -r requirements.txt
python generate_visualizations.py
```

Detailed CLI options live in [eval/README.md](eval/README.md) and chart scripts in [eval/visualization/README.md](eval/visualization/README.md).
