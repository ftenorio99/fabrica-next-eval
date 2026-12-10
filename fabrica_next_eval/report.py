"""Leitura e agregação de transcripts Claude Code."""

from collections import Counter, defaultdict
from dataclasses import dataclass, field
from hashlib import sha256
import json
from pathlib import Path
import re

from . import SCHEMA_VERSION

METRICS = ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens",
           "output_tokens", "thinking_tokens")
EFFORTS = frozenset({"low", "medium", "high", "xhigh", "max", "ultra"})
STAGES = frozenset({"triagem", "spec", "implementar", "revisar", "avancar",
                    "status", "metricas", "setup"})
ORIGINS = frozenset({"principal", "revisor-fabrica", "subagente", "outro", "desconhecida"})
COVERAGE = ("invalid_lines", "foreign_session_events", "unidentified_fragments",
            "ambiguous_responses", "missing_session_id", "missing_subagents",
            "unresolved_subagents")
MODEL = re.compile(r"claude-(?:opus|sonnet|haiku|fable)-[0-9]{1,2}(?:-[0-9]{1,2}){0,2}")
VERSION = re.compile(r"[0-9]{1,4}(?:\.[0-9]{1,4}){2}")


def object_value(value):
    return value if isinstance(value, dict) else {}


def identifier(value):
    return value if isinstance(value, str) and value else None


def known_model(value):
    return isinstance(value, str) and MODEL.fullmatch(value) is not None


def known_version(value):
    return isinstance(value, str) and VERSION.fullmatch(value) is not None


def count_value(value):
    return value if type(value) is int and value >= 0 else None


def model_name(value):
    if known_model(value):
        return value
    return "outro" if identifier(value) else "desconhecido"


def effort_name(event):
    value = identifier(event.get("perTurnEffort")) or identifier(event.get("effort"))
    return value if value in EFFORTS else "desconhecido"


def stage_name(event):
    value = identifier(event.get("attributionSkill"))
    if not value:
        return "sem-atribuicao"
    if value.startswith("fabrica:") and value[8:] in STAGES:
        return value[8:]
    return "outra"


def origin_name(query, is_subagent):
    if query == "agent:custom:fabrica:revisor":
        return "revisor-fabrica"
    if query and query.startswith("agent:"):
        return "subagente"
    if query == "repl_main_thread":
        return "principal"
    if query:
        return "outro"
    return "subagente" if is_subagent else "desconhecida"


def canonical_digest(value):
    data = json.dumps(value, ensure_ascii=True, sort_keys=True, separators=(",", ":"))
    return sha256(data.encode("ascii")).digest()


def reject_constant(_value):
    raise ValueError("JSON inválido")


@dataclass(frozen=True, order=True)
class Reference:
    source: str
    line: int

    def json(self):
        return {"source": self.source, "line": self.line}


@dataclass
class Fragment:
    ref: Reference
    message_id: str | None
    request_id: str | None
    request_ref: str | None
    model: str
    effort: str
    stage: str
    metrics: tuple
    version: str | None
    fabrica: bool


@dataclass
class Source:
    name: str
    digest: str
    lines: int
    agent_id: str | None = None
    session_ids: set[str] = field(default_factory=set)
    fragments: list[tuple[str | None, Fragment]] = field(default_factory=list)
    queries: list[tuple[str | None, str, str]] = field(default_factory=list)
    bash: list[tuple[str | None, str, bytes, Reference]] = field(default_factory=list)
    results: list[tuple[str | None, str, bytes | None]] = field(default_factory=list)
    agent_calls: list[tuple[str | None, str]] = field(default_factory=list)
    agent_returns: list[tuple[str | None, str, frozenset[str]]] = field(default_factory=list)
    failed_tools: list[tuple[str | None, str]] = field(default_factory=list)
    invalid_lines: int = 0


def read_blocks(source, event, message, ref, session):
    blocks = message.get("content")
    if not isinstance(blocks, list):
        return
    agent_id = identifier(object_value(event.get("toolUseResult")).get("agentId"))
    if event["type"] == "user" and agent_id:
        result_ids = frozenset(
            tool for block in blocks
            if isinstance(block, dict) and block.get("type") == "tool_result"
            if (tool := identifier(block.get("tool_use_id")))
        )
        source.agent_returns.append((session, agent_id, result_ids))
    for block in blocks:
        if not isinstance(block, dict):
            continue
        if event["type"] == "assistant" and block.get("type") == "tool_use":
            tool_id = identifier(block.get("id"))
            if tool_id and block.get("name") in ("Agent", "Task"):
                source.agent_calls.append((session, tool_id))
            command = identifier(object_value(block.get("input")).get("command"))
            if block.get("name") == "Bash" and tool_id and command:
                cwd = identifier(event.get("cwd")) or source.name
                source.bash.append((session, tool_id, canonical_digest([cwd, command]), ref))
        if event["type"] == "user" and block.get("type") == "tool_result":
            tool_id = identifier(block.get("tool_use_id"))
            if tool_id:
                result = None
                if block.get("is_error", False) is False and block.get("content") is not None:
                    result = canonical_digest(block["content"])
                if block.get("is_error") is True:
                    source.failed_tools.append((session, tool_id))
                source.results.append((session, tool_id, result))


def read_source(path, name, agent_id=None):
    source = Source(name, "", 0, agent_id)
    digest = sha256()
    with path.open("rb") as stream:
        for line, raw in enumerate(stream, 1):
            source.lines = line
            digest.update(raw)
            try:
                event = json.loads(raw, parse_constant=reject_constant)
            except (ValueError, UnicodeError, RecursionError):
                source.invalid_lines += 1
                continue
            if not isinstance(event, dict):
                source.invalid_lines += 1
                continue
            session = identifier(event.get("sessionId"))
            if session:
                source.session_ids.add(session)
            kind = event.get("type")
            ref = Reference(name, line)
            if kind == "api-request":
                query = identifier(event.get("querySource"))
                identity = identifier(event.get("id"))
                if query and identity:
                    source.queries.append((session, identity, query))
            if kind not in ("assistant", "user"):
                continue
            message = object_value(event.get("message"))
            read_blocks(source, event, message, ref, session)
            if kind != "assistant" or message.get("model") == "<synthetic>":
                continue
            usage = object_value(message.get("usage"))
            if not (usage or identifier(event.get("requestId")) or
                    identifier(event.get("requestRef")) or identifier(message.get("model"))):
                continue
            metrics = tuple(count_value(usage.get(name)) for name in METRICS[:-1])
            metrics += (count_value(object_value(usage.get("output_tokens_details")).get(
                "thinking_tokens")),)
            version = event.get("version")
            skill = identifier(event.get("attributionSkill")) or ""
            source.fragments.append((session, Fragment(
                ref, identifier(message.get("id")), identifier(event.get("requestId")),
                identifier(event.get("requestRef")), model_name(message.get("model")),
                effort_name(event), stage_name(event), metrics,
                version if known_version(version) else None,
                skill.startswith("fabrica:") or event.get("attributionPlugin") == "fabrica",
            )))
    source.digest = digest.hexdigest()
    return source


def requests_by_reference(fragments):
    request_for_ref = defaultdict(set)
    for fragment in fragments:
        if fragment.request_ref and fragment.request_id:
            request_for_ref[fragment.request_ref].add(fragment.request_id)
    return request_for_ref


def grouped_fragments(fragments, request_for_ref, diagnostics):
    by_message = defaultdict(list)
    message_for_request = defaultdict(set)
    message_for_ref = defaultdict(set)
    orphaned = []
    for fragment in fragments:
        if not fragment.message_id:
            orphaned.append(fragment)
            continue
        message = ("message", fragment.message_id)
        by_message[message].append(fragment)
        if fragment.request_id:
            message_for_request[fragment.request_id].add(message)
        if fragment.request_ref:
            message_for_ref[fragment.request_ref].add(message)
    for fragment in orphaned:
        requests = request_for_ref.get(fragment.request_ref, set())
        if fragment.request_id:
            requests = {fragment.request_id}
        candidates = set(message_for_ref.get(fragment.request_ref, ()))
        for request in requests:
            candidates.update(message_for_request.get(request, ()))
        if len(candidates) == 1:
            key = next(iter(candidates))
        elif not candidates and len(requests) == 1:
            key = ("request", next(iter(requests)))
        elif not candidates and not requests and fragment.request_ref:
            key = ("request-ref", fragment.request_ref)
        else:
            diagnostics["unidentified_fragments"] += 1
            continue
        by_message[key].append(fragment)
    return by_message.items()


def consensus(values, unknown):
    known = set(values) - {unknown}
    return (next(iter(known)) if len(known) == 1 else unknown, len(known) > 1)


def response(fragments, queries, diagnostics):
    models, bad_model = consensus((f.model for f in fragments), "desconhecido")
    efforts, bad_effort = consensus((f.effort for f in fragments), "desconhecido")
    stages, bad_stage = consensus((f.stage for f in fragments), "sem-atribuicao")
    ids = {f.request_id for f in fragments if f.request_id}
    native_queries = {query for f in fragments for query in queries.get(f.request_ref, ())}
    bad_origin = len(native_queries) > 1
    origin = origin_name(
        next(iter(native_queries)) if len(native_queries) == 1 else None,
        any(f.ref.source != "main" for f in fragments),
    )
    if bad_origin:
        origin = "desconhecida"
    if bad_model or bad_effort or bad_stage or bad_origin:
        diagnostics["attribution_conflicts"] += 1
    values = []
    bad_usage = False
    for index, field in enumerate(METRICS):
        seen = {f.metrics[index] for f in fragments} - {None}
        if field in ("output_tokens", "thinking_tokens"):
            value = max(seen, default=None)
        else:
            value, conflict = consensus(seen, None)
            bad_usage |= conflict
        values.append(value)
    if values[-1] is not None and values[-2] is not None and values[-1] > values[-2]:
        bad_usage = True
    identity_conflict = len(ids) > 1
    if bad_usage or identity_conflict:
        diagnostics["ambiguous_responses"] += 1
        values = [None] * len(METRICS)
    dimensions = (models, efforts, stages, origin)
    reference = min(f.ref for f in fragments)
    return dimensions, values, reference, bad_stage


@dataclass
class Aggregate:
    calls: int = 0
    totals: Counter = field(default_factory=Counter)
    observed: Counter = field(default_factory=Counter)
    example: Reference | None = None

    def add(self, values, ref):
        self.calls += 1
        if self.example is None or ref < self.example:
            self.example = ref
        for name, value in zip(METRICS, values, strict=True):
            if value is not None:
                self.totals[name] += value
                self.observed[name] += 1

    def json(self):
        return {
            "calls": self.calls,
            "tokens": {
                name: {"total": self.totals[name] if self.observed[name] else None,
                       "observed_calls": self.observed[name]}
                for name in METRICS
            },
            "example": self.example.json() if self.example else None,
        }


def repeat_commands(commands, results):
    by_digest = defaultdict(list)
    for tool_id, uses in commands.items():
        command_digests = {command for command, ref in uses}
        outputs = results[tool_id]
        if len(command_digests) == 1 and len(outputs) == 1 and None not in outputs:
            key = next(iter(command_digests)), next(iter(outputs))
            by_digest[key].append(min(ref for command, ref in uses))
    return sorted(
        ({"calls": len(refs), "examples": [ref.json() for ref in sorted(refs)[:2]]}
         for refs in by_digest.values() if len(refs) > 1),
        key=lambda value: (-value["calls"], value["examples"][0]["source"],
                           value["examples"][0]["line"]),
    )


def session_records(records, session, diagnostics):
    for record_session, *fields in records:
        if record_session and session and record_session != session:
            diagnostics["foreign_session_events"] += 1
        else:
            yield fields


def has_conflicting_requests(fragments, request_for_ref):
    identities = set()
    for fragment in fragments:
        # A reference can be shared by distinct calls. Follow it only to fill a missing request ID.
        if fragment.request_id:
            identities.add(("request", fragment.request_id))
        elif fragment.request_ref:
            requests = request_for_ref.get(fragment.request_ref)
            if requests and len(requests) > 1:
                return True
            if requests:
                identities.add(("request", next(iter(requests))))
            else:
                identities.add(("request-ref", fragment.request_ref))
        if len(identities) > 1:
            return True
    return False


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Campo repetido no registro de etapas.")
        result[key] = value
    return result


def read_stage_assignments(path, sources):
    try:
        with path.open("rb") as stream:
            data = json.load(stream, parse_constant=reject_constant, object_pairs_hook=unique_object)
    except (ValueError, RecursionError) as exc:
        raise ValueError("Registro de etapas JSON inválido.") from exc
    if (not isinstance(data, dict) or data.keys() != {"source_hashes", "assignments"}
            or not isinstance(data["assignments"], list)):
        raise ValueError("Formato inválido no registro de etapas.")
    if data["source_hashes"] != {source.name: source.digest for source in sources}:
        raise ValueError("As fontes do registro de etapas divergem das fontes observadas.")
    labels = {}
    for assignment in data["assignments"]:
        if not isinstance(assignment, dict) or assignment.keys() != {"message_id", "stage"}:
            raise ValueError("Atribuição inválida no registro de etapas.")
        message_id = identifier(assignment["message_id"])
        stage = identifier(assignment["stage"])
        if message_id is None or stage not in STAGES:
            raise ValueError("ID ou etapa inválida no registro de etapas.")
        if message_id in labels:
            raise ValueError("ID de mensagem repetido no registro de etapas.")
        labels[message_id] = stage
    return labels


def build_report(transcript: Path, *, stages_path: Path | None = None):
    subdirectory = transcript.with_suffix("") / "subagents"
    children = [] if subdirectory.is_symlink() else sorted(
        f for f in subdirectory.glob("agent-*.jsonl") if f.is_file() and not f.is_symlink()
    )
    sources = [read_source(transcript, "main")]
    sources.extend(read_source(path, f"subagent-{index:03}", path.stem.removeprefix("agent-"))
                   for index, path in enumerate(children, 1))
    assignments = read_stage_assignments(stages_path, sources) if stages_path is not None else {}
    external = defaultdict(Aggregate)
    attribution = {"applied": 0, "unresolved": len(assignments), "ignored_native_stage": 0}
    if len(sources[0].session_ids) > 1:
        raise ValueError("O transcript principal contém mais de uma sessão.")
    session = next(iter(sources[0].session_ids), None)
    diagnostics = Counter(dict.fromkeys((*COVERAGE, "attribution_conflicts",
                                         "duplicate_fragments"), 0))
    diagnostics["missing_session_id"] = int(session is None)
    all_fragments = []
    queries = defaultdict(set)
    commands = defaultdict(list)
    results = defaultdict(set)
    agent_calls = set()
    agent_returns = set()
    available_agents = set()
    failed_tools = set()
    for source in sources:
        diagnostics["invalid_lines"] += source.invalid_lines
        fragments = [fragment for fragment, in session_records(
            source.fragments, session, diagnostics)]
        all_fragments.extend(fragments)
        if source.agent_id and fragments:
            available_agents.add(source.agent_id)
        for identity, query in session_records(source.queries, session, diagnostics):
            queries[identity].add(query)
        for tool, digest, ref in session_records(source.bash, session, diagnostics):
            commands[tool].append((digest, ref))
        for tool, digest in session_records(source.results, session, diagnostics):
            results[tool].add(digest)
        agent_calls.update(tool for tool, in session_records(
            source.agent_calls, session, diagnostics))
        agent_returns.update(tuple(record) for record in session_records(
            source.agent_returns, session, diagnostics))
        failed_tools.update(tool for tool, in session_records(
            source.failed_tools, session, diagnostics))
    expected_agents = {agent for agent, _ in agent_returns}
    reconciled = set()
    for _, tools in agent_returns:
        candidates = tools & agent_calls
        if len(candidates) == 1:
            reconciled.update(candidates)
        else:
            diagnostics["unresolved_subagents"] += 1
    failed_calls = {tool for tool in agent_calls & failed_tools if results[tool] == {None}}
    diagnostics["unresolved_subagents"] += len(agent_calls - reconciled - failed_calls)
    diagnostics["missing_subagents"] = len(expected_agents - available_agents)
    if not all_fragments:
        raise ValueError("Nenhum registro de resposta Claude Code encontrado.")
    request_for_ref = requests_by_reference(all_fragments)
    groups = grouped_fragments(all_fragments, request_for_ref, diagnostics)
    totals = Aggregate()
    partitions = defaultdict(Aggregate)
    versions = set()
    unversioned_calls = 0
    fabrica_observed = False
    for (identity_type, identity), fragments in groups:
        diagnostics["duplicate_fragments"] += len(fragments) - 1
        dims, values, ref, stage_conflict = response(fragments, queries, diagnostics)
        totals.add(values, ref)
        partitions[dims].add(values, ref)
        observed_versions = {fragment.version for fragment in fragments if fragment.version}
        versions.update(observed_versions)
        unversioned_calls += not observed_versions
        fabrica_observed |= dims[-1] == "revisor-fabrica" or any(f.fabrica for f in fragments)
        if (identity_type != "message" or identity not in assignments
                or has_conflicting_requests(fragments, request_for_ref)):
            continue
        attribution["unresolved"] -= 1
        if stage_conflict or dims[2] != "sem-atribuicao":
            attribution["ignored_native_stage"] += 1
        else:
            attribution["applied"] += 1
            external[assignments[identity]].add(values, ref)
    report = {
        "schema_version": SCHEMA_VERSION,
        "harness": "claude-code",
        "session_fingerprint": (canonical_digest(["claude-code:session", session]).hex()
                                if session else None),
        "harness_versions": sorted(versions),
        "unversioned_calls": unversioned_calls,
        "fabrica_observed": fabrica_observed,
        "sources": [{"source": s.name, "sha256": s.digest, "lines": s.lines} for s in sources],
        "diagnostics": dict(diagnostics),
        "totals": totals.json(),
        "partitions": [
            {"model": model, "effort": effort, "stage": stage, "origin": origin, **aggregate.json()}
            for (model, effort, stage, origin), aggregate in sorted(partitions.items())
        ],
        "identical_bash_results": repeat_commands(commands, results),
    }
    if stages_path is not None:
        report["external_stage_attribution"] = {
            **attribution,
            "stages": [{"stage": stage, **aggregate.json()}
                       for stage, aggregate in sorted(external.items())],
        }
    return report
