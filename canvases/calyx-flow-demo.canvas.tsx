import { useMemo } from "react";
import {
  Button,
  Callout,
  Card,
  CardBody,
  CardHeader,
  Code,
  computeDAGLayout,
  Divider,
  Grid,
  H1,
  H2,
  H3,
  Pill,
  Row,
  Stack,
  Stat,
  Table,
  Text,
  TodoList,
  useCanvasAction,
  useCanvasState,
  useHostTheme,
} from "cursor/canvas";

type PhaseId = "problem" | "install" | "capture" | "distill" | "enforce" | "output";

type Phase = {
  id: PhaseId;
  label: string;
  short: string;
  automated: boolean;
  artifact: string;
  command?: string;
  fixture?: string;
  detail: string;
  output: string;
  excerpt: string;
};

const PHASES: Phase[] = [
  {
    id: "problem",
    label: "Problem",
    short: "Why goes missing",
    automated: false,
    artifact: "git commit message",
    fixture: "examples/demo-walkthrough/00-problem-commit-message.txt",
    detail:
      "Solo AI makes you fast. Teams need the constraints, rejected options, and dead ends from sessions to survive beside the code.",
    output: "Recognition: commits alone are too thin.",
    excerpt: `fix: use redis for session cache

# That's the whole story in git history — unless Calyx captured the why elsewhere.`,
  },
  {
    id: "install",
    label: "Install",
    short: "Wire capture once",
    automated: true,
    artifact: ".cursor/hooks.json + git post-commit",
    command: "bash .calyx/core/tooling/calyx-setup-capture.sh",
    fixture: "examples/demo-walkthrough/01-install-commands.sh",
    detail:
      "After clone or folder move: submodule init, install hooks, restart Cursor, verify until green.",
    output: "Capture plumbing is live on this machine.",
    excerpt: `git submodule update --init --recursive
bash .calyx/core/tooling/calyx-setup-capture.sh
bash .calyx/core/tooling/calyx-verify-capture.sh`,
  },
  {
    id: "capture",
    label: "Capture",
    short: "Raw signal",
    automated: true,
    artifact: "local/chat-log/ + .calyx/reasoning/inbox/",
    fixture: "examples/demo-walkthrough/03-inbox-stub.md",
    detail:
      "Cursor hooks append turns to a gitignored chat log. Git post-commit drops inbox stubs after substantive commits. Not transcript dumping.",
    output: "Raw material for distill — low friction, short retention on chat.",
    excerpt: `## Turn — user
We're on multiple API replicas now. In-process session cache is wrong after deploys. Redis vs Memcached?

## Inbox stub
- Commit: feat(api): add Redis session cache with timeout fallback
- Open questions: Failover if Redis partition? Key namespace per tenant?`,
  },
  {
    id: "distill",
    label: "Distill & bind",
    short: "Durable memory",
    automated: false,
    artifact: ".calyx/reasoning/ + .calyx/decisions/",
    fixture: "examples/demo-walkthrough/04-reasoning-log.md",
    detail:
      "Human or agent judgment promotes stubs and chat into reasoning logs. Decisions that bind future work become ADRs with supersession chains.",
    output: "Versioned why beside the code.",
    excerpt: `Options considered
| Redis (managed) | Existing skill, TTL | Cost, network hop | Chosen |
| Memcached | Simple | Second system | Rejected |
| In-process only | Fast | Wrong for multi-replica | Rejected |

ADR-0003 — Status: ratified
Supersedes: ADR-0001-in-process-session-cache.md
Use managed Redis. Timeout 50ms. On error, degrade to the uncached path.`,
  },
  {
    id: "enforce",
    label: "Enforce",
    short: "Policy near change",
    automated: true,
    artifact: ".calyx/reasoning/reports/feedback/",
    command: "bash .calyx/core/tooling/calyx-feedback-loop.sh --mode guided",
    fixture: "examples/demo-walkthrough/06-latest-feedback.md",
    detail:
      "Feedback loop classifies diffs. Architecture-binding changes expect reasoning + ADR, or an explicit override with owner and expiry.",
    output: "Guardrails at PR time — not surveillance.",
    excerpt: `Class: architecture_binding
Mode: guided
Reasoning log: present (04-reasoning-log.md)
ADR: present (ADR-0003, ratified)

The report names the class and the evidence. It does not score a person.`,
  },
  {
    id: "output",
    label: "Actionable",
    short: "What to do next",
    automated: true,
    artifact: "latest-status.md + EOW reports",
    command: "bash .calyx/core/tooling/calyx-status-report.sh",
    fixture: "examples/demo-walkthrough/07-latest-status.md",
    detail:
      "Status report and weekly governance surface inbox depth, decision memory, conflicts, and next actions — artifact-level, never people rankings.",
    output: "Monday checklist: distill inbox, link ADR, run EOW.",
    excerpt: `Learned
Replace in-process cache with Redis — finished
Redis (managed) — Chosen
Memcached — Rejected
In-process only — Rejected
Outcome: 50ms timeout, fallback to no cache. Keys prefixed by service name.

Next actions
- Distill remaining inbox stubs
- Link ADR-0003 in the pull request
- Run end-of-week governance before Friday review`,
  },
];

const FLOW_NODES = [
  { id: "problem", label: "Problem" },
  { id: "install", label: "Install" },
  { id: "capture", label: "Capture" },
  { id: "distill", label: "Distill" },
  { id: "enforce", label: "Enforce" },
  { id: "output", label: "Action" },
];

const FLOW_EDGES = [
  { from: "problem", to: "install" },
  { from: "install", to: "capture" },
  { from: "capture", to: "distill" },
  { from: "distill", to: "enforce" },
  { from: "enforce", to: "output" },
];

const NODE_LABELS: Record<string, string> = Object.fromEntries(
  FLOW_NODES.map((n) => [n.id, n.label]),
);

function FlowDiagram({
  active,
  onSelect,
}: {
  active: PhaseId;
  onSelect: (id: PhaseId) => void;
}) {
  const theme = useHostTheme();
  const layout = useMemo(
    () =>
      computeDAGLayout({
        nodes: FLOW_NODES.map((n) => ({ id: n.id })),
        edges: FLOW_EDGES,
        direction: "horizontal",
        nodeWidth: 96,
        nodeHeight: 40,
        rankGap: 40,
        nodeGap: 20,
        padding: 16,
      }),
    [],
  );

  const activeFlowId = active;

  return (
    <svg
      width={layout.width}
      height={layout.height}
      style={{ display: "block", maxWidth: "100%" }}
      role="img"
      aria-label="Calyx flow: problem, install, capture, distill, enforce, actionable"
    >
      {layout.edges.map((edge) => (
        <line
          key={`${edge.from}-${edge.to}`}
          x1={edge.sourceX}
          y1={edge.sourceY}
          x2={edge.targetX}
          y2={edge.targetY}
          stroke={theme.stroke.secondary}
          strokeWidth={1.5}
          strokeDasharray={edge.isBackEdge ? "4 3" : undefined}
        />
      ))}
      {layout.nodes.map((node) => {
        const selected = node.id === activeFlowId;
        const fill = selected ? theme.accent.control : theme.fill.secondary;
        const stroke = selected ? theme.accent.primary : theme.stroke.primary;
        const textColor = selected ? theme.text.onAccent : theme.text.primary;
        return (
          <g
            key={node.id}
            style={{ cursor: "pointer" }}
            onClick={() => onSelect(node.id as PhaseId)}
          >
            <rect
              x={node.x}
              y={node.y}
              width={96}
              height={40}
              rx={6}
              fill={fill}
              stroke={stroke}
              strokeWidth={1}
            />
            <text
              x={node.x + 48}
              y={node.y + 24}
              textAnchor="middle"
              fill={textColor}
              fontSize={12}
              fontFamily="system-ui, sans-serif"
            >
              {NODE_LABELS[node.id] ?? node.id}
            </text>
          </g>
        );
      })}
    </svg>
  );
}

function PhaseDetail({ phase }: { phase: Phase }) {
  const dispatch = useCanvasAction();
  const theme = useHostTheme();

  return (
    <Stack gap={12}>
      <Text>{phase.detail}</Text>
      <Grid columns={2} gap={12}>
        <Card>
          <CardHeader trailing={phase.automated ? "auto" : "human"}>
            Primary artifact
          </CardHeader>
          <CardBody>
            <Code>{phase.artifact}</Code>
          </CardBody>
        </Card>
        <Card>
          <CardHeader>Actionable output</CardHeader>
          <CardBody>
            <Text size="small">{phase.output}</Text>
          </CardBody>
        </Card>
      </Grid>
      <Card>
        <CardHeader>What this stage holds</CardHeader>
        <CardBody>
          <pre
            style={{
              margin: 0,
              whiteSpace: "pre-wrap",
              fontFamily: "ui-monospace, SFMono-Regular, Menlo, monospace",
              fontSize: 12,
              lineHeight: 1.45,
              color: theme.text.primary,
            }}
          >
            {phase.excerpt}
          </pre>
        </CardBody>
      </Card>
      {phase.command ? (
        <Text>
          Run <Code>{phase.command}</Code>
        </Text>
      ) : null}
      {phase.fixture ? (
        <Row gap={8}>
          <Button
            variant="ghost"
            onClick={() =>
              dispatch({ type: "openFile", path: phase.fixture! })
            }
          >
            Open fixture
          </Button>
          {phase.id === "distill" ? (
            <Button
              variant="ghost"
              onClick={() =>
                dispatch({
                  type: "openFile",
                  path: "examples/demo-walkthrough/05-ADR-0003-redis-session-cache.md",
                })
              }
            >
              Open ADR
            </Button>
          ) : null}
        </Row>
      ) : null}
    </Stack>
  );
}

export default function CalyxFlowDemo() {
  const [active, setActive] = useCanvasState<PhaseId>("activePhase", "problem");
  const phase = PHASES.find((p) => p.id === active) ?? PHASES[0];

  const todos = PHASES.map((p) => ({
    id: p.id,
    content: `${p.label}: ${p.short}`,
    status:
      p.id === active
        ? ("in_progress" as const)
        : PHASES.findIndex((x) => x.id === p.id) <
            PHASES.findIndex((x) => x.id === active)
          ? ("completed" as const)
          : ("pending" as const),
  }));

  return (
    <Stack gap={20}>
      <Stack gap={8}>
        <H1>Calyx flow — problem to actionable output</H1>
        <Text tone="secondary">
          Problem → Install → Capture → Distill & bind → Enforce → Actionable.
          Redis session cache, same story as the walkthrough fixtures.
        </Text>
      </Stack>

      <Grid columns={3} gap={12}>
        <Stat value="6" label="Stages" tone="info" />
        <Stat value="2" label="Automatic capture paths" />
        <Stat value="0" label="People scored" tone="success" />
      </Grid>

      <Callout tone="neutral" title="One-line framing">
        Calyx keeps the why from AI-assisted work as durable, reviewable artifacts
        in Git — capture, distill, apply, enforce.
      </Callout>

      <H2>Flow</H2>
      <Row gap={8} wrap>
        {PHASES.map((p) => (
          <Pill
            key={p.id}
            active={active === p.id}
            onClick={() => setActive(p.id)}
          >
            {p.label}
          </Pill>
        ))}
      </Row>

      <FlowDiagram active={active} onSelect={setActive} />

      <Divider />

      <H2>{phase.label}</H2>
      <H3>{phase.short}</H3>
      <PhaseDetail phase={phase} />

      <Divider />

      <H2>Redis example — files in order</H2>
      <Table
        headers={["#", "Stage", "Fixture", "Type"]}
        rows={[
          ["1", "Problem", "00-problem-commit-message.txt", "pain"],
          ["2", "Install", "01-install-commands.sh", "command"],
          ["3", "Capture", "02-local-chat-log-snippet.md", "raw"],
          ["4", "Capture", "03-inbox-stub.md", "raw"],
          ["5", "Distill", "04-reasoning-log.md", "memory"],
          ["6", "Bind", "05-ADR-0003-redis-session-cache.md", "memory"],
          ["7", "Enforce", "06-latest-feedback.md", "policy"],
          ["8", "Output", "07-latest-status.md", "action"],
        ]}
        striped
      />

      <H2>Progress</H2>
      <TodoList todos={todos} onTodoClick={(t) => setActive(t.id as PhaseId)} />

      <Divider />

      <H2>References</H2>
      <Text>
        Docs: <Code>docs/calyx-animated-flow.md</Code>,{" "}
        <Code>docs/cursor-first-showcase.md</Code>,{" "}
        <Code>docs/why-calyx-now.md</Code>. Video prompt:{" "}
        <Code>examples/demo-walkthrough/video-generation-prompt.txt</Code> (paste
        into Knowlify).
      </Text>
    </Stack>
  );
}
