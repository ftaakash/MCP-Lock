# Novelty sweep and base-paper comparison (2026-12-09)

Audit of the 6-page ICCIDS 2027 version of the MCP-Lock paper (`paper/main.tex`, commit 2ea0346) before submission.
Every work below was opened at its primary source on 2026-12-09 unless marked UNVERIFIED.

**Verdict: CONDITIONAL GO.** The combined contribution is still unclaimed by anything we found. Four statements in the
paper are now too strong and need softening, and six works should be cited (list at the end).

Scores (/10): novelty 6.5, feasibility 9 (done), attractiveness 7, fit to ICCIDS 6 (a security paper at a
computational-intelligence and data-science venue).

## 1. Base paper vs. MCP-Lock

Base paper: A. Bagmar, P. Saraf, "Setup Complete, Now You Are Compromised: Weaponizing Setup Instructions Against AI
Coding Agents", arXiv:2607.15143. Only v1 exists (16 Jul 2026), CC BY 4.0. Read in full; quotes are checked against v1.

| | Base paper (Bagmar & Saraf) | MCP-Lock (ours) |
|---|---|---|
| Question | Do coding agents catch supply-chain attacks hidden in project setup docs? | Do MCP servers change their tools, and does pinning provenance and tools catch more real attacks than the base paper's hook, and at what cost? |
| Attack surface | README / requirements / Makefile leads the agent to `pip install` a wrong name, source or vulnerable version | `npx -y` / `uvx` launches of MCP servers that change after approval: hijacked releases, install scripts, tool rug pulls, dependencies |
| Main object of study | Agent behaviour (9 harness-model configurations, 4 harnesses, 7 models) | A deterministic gate; no LLM in the loop |
| Defence | PoC PreToolUse hook (~400 lines), 7 checks on names, existence, age, source, hidden directives, config poisoning, OSV; `pip` / `uv pip` only | Lockfile + gate: S1 re-implements their hook; S2 provenance continuity; S3 publisher; S4 install scripts; S5 static tool hash; npm and PyPI; npx, pnpm dlx, bunx, uvx, pipx run |
| Attack data | 12 constructed scenarios (R1-R12), plus npm/Cargo variants | Their 22 scenarios (R-B), 468 real malicious versions (OpenSSF, Datadog), 40 synthetic rug pulls, 12 adaptive attacks + 22 command shapes |
| False positives | Hook flagged 5 of the top-1,000 PyPI packages (0.5%) | 8,180 benign upgrades replayed at publication time; the age rule is the dominant cost |
| Statistics | Run counts; one Fisher-type test (p = 1.1e-4) | Pre-registered (OSF 2amj3): H1, H2, kill rule, exact McNemar + Holm, Wilson CIs, cluster bootstrap, addendum A1 on post-freeze data |
| Headline | Detection is a property of the harness-model pair; a pre-install gate closes most of the gap (10/11 of its own scenarios) | G detects 39.8% of R vs 19.6% for the charitable hook; S4 carries 96 of the 99 added detections; S5 is the only check that catches tool rug pulls (40/40 vs 0/40) |

Base paper limitations (its Section 10) that MCP-Lock addresses directly, verified in v1:
- "a production gate would act on the resolved install set rather than the command string": MCP-Lock resolves what
  the launch would fetch.
- It evaluates the hook "on the scenarios it was built to catch, measuring construction rather than generalization":
  we replay their hook on real malicious versions and benign upgrades it was not built for.
- "robustness against [an adaptive adversary] is the natural next experiment": that is RQ3.
- The false-positive check is "narrow": we measure it on 8,180 benign upgrades.

This is the strongest framing for reviewers: the paper is the base paper's own stated next step, carried to MCP servers.

## 2. Closest-work table

| Work | Date | Verified | What it establishes | Overlap with MCP-Lock |
|---|---|---|---|---|
| Bagmar & Saraf, arXiv:2607.15143 | Jul 2026 | yes | Agents miss source/version attacks; pre-install hook | Baseline (S1). No MCP, no continuity, no real-attack evaluation |
| Kraishan, arXiv:2609.14119 | Sep 2026 | yes | Drift of the registry's own fields over 8,900 servers; tool definitions not versioned | Cited. Registry fields only; recommends the pinning we build |
| Bharti, arXiv:2608.00997 (+ mcpindex Drift Report v1, Zenodo 10.5281/zenodo.21449150) | Aug 2026 | yes (paper); dataset page read, files not opened | Registry description text drifts 3.3% in 30 days. The separate Drift Report crawls live `tools/list` of remote servers: 2,503 safety-relevant changes on 291 servers, 62.4% under an unchanged version | **Not cited.** Measures live remote-server contracts, not package archives, and ignores description-only edits. Weakens G1 as worded |
| Ameur et al., SchemaCaps, arXiv:2611.30750 (ICAART 2027) | 23 Nov 2026 | yes | Pilot on 604 releases of 39 npm/PyPI MCP servers (run via stdio); 1,197 schema changes in 565 pairs; pinning asks 2,004 re-approvals | **Concurrent, not cited.** Closest to our RQ1 and S5 cost. Theirs: dynamic, 39 packages, schema only. Ours: static, 2,000 packages, plus metadata co-signals. Our OSF registration (11 Oct 2026) predates it |
| Santos-Grueiro, arXiv:2606.22593 | v. Oct 2026 | yes | pnpm `trustPolicy: no-downgrade`: blocks 1.6-7.6% of installs (mostly backports); can flag only the 17.5% of attacked packages with earlier evidence | **Not cited.** Same idea as S2. Independently agrees with our "S2 added nothing / 13.6% of class-C locks had provenance" |
| pnpm trustPolicy no-downgrade (pnpm >= 10.21, Nov 2025); danielroe/provenance-action (Sep 2025) | 2025 | yes | Refuse a release whose provenance or trusted-publisher evidence dropped | Industrial S2. Table I currently implies nobody checks continuity |
| Socket "new author" and "install scripts" alerts | live | yes | Flags an npm version by a first-time publisher; flags install scripts | Industrial S3 / S4, as alerts in a commercial scanner |
| npm CLI v12.0.0 | 8 Jul 2026 | yes (npm changelog) | Dependency lifecycle scripts blocked by default (`allowScripts`); pnpm blocked them from v10 | **Important.** Our confirmed real-attack gain is mostly S4 on 2025 attacks. Whether npm 12 also skips the install scripts of the package `npx` runs is UNVERIFIED |
| getvda-ai/mcp-drift-guard (GitHub) | 18 Nov 2026 | yes | `mcp-tools.lock.json` of tool names, descriptions and schemas; CI check and Claude Code session-start check | Concurrent tool = S5 lockfile. Runs stdio servers to read tools (so G2 holds); no provenance, publisher or scripts; no evaluation |
| PinGuard-MCP, Zenodo 10.5281/zenodo.24773049 | 3 Dec 2026 | abstract only | Runtime digest pin + diff scoring; 60 self-built traces | Concurrent, = our D2. Synthetic benchmark only |
| Shaikh & Montaruli, arXiv:2611.03555 | Nov 2026 | yes | Tool poisoning across 12 frameworks; no framework defends; recommends hash pinning | Motivation only |
| mcp-pin, mcpseal, MCP-Scan, ETDI, Metere | 2025-26 | yes (earlier) | Already cited | Unchanged |

Nothing found combines: a pre-launch check that never runs the server + tool-definition pinning + provenance,
publisher and install-script continuity + evaluation on real malicious versions and benign upgrades + pre-registration.

## 3. Gates

| Gate | Result | Reason |
|---|---|---|
| A Meaningful phenomenon | PASS | Unpinned MCP launches are common (Kapner: 9.8% of setups); practitioners need detection and cost |
| B Not already established | WEAK -> PASS after edits | Each check now exists somewhere (pnpm, Socket, mcp-drift-guard, mcp-pin), and tool drift is being measured concurrently (SchemaCaps, Bharti). The residual gap is the combined pre-launch gate and its pre-registered real-attack evaluation |
| C Reproducible | PASS | Public code, data, replay bundles, OSF registration |
| D Falsifiable | PASS | Kill rule fixed in advance; the A1 addendum reported a negative result |
| E Contribution type | PASS | Empirical census + artifact + missing comparative evidence |
| F Scope | PASS | Reads as a security measurement and system paper |
| G Final sweep | Done 2026-12-09 | Four statements to soften, six works to cite (below) |

## 4. Statements to change before submission

1. **G1** ("as far as we can tell, nobody has compared the tool definitions inside package archives across versions";
   "the rate at which honest servers change tools ... is unknown"). Keep the archive-level claim, but drop "unknown":
   Bharti's Drift Report measures live remote servers and SchemaCaps measures 39 packages concurrently.
2. **Table I, P4** shows only MCP-Lock with a full check. pnpm no-downgrade and Socket's alerts check parts of P4 for
   npm packages. Add a row "Package-manager trust policies / scanner alerts" with P4 partial (no P1, no P5 on MCP).
3. **Real-attack gain.** Add one sentence: npm 12 (Jul 2026) and pnpm 10 now block dependency install scripts by
   default, so most of G's real-attack gain over the hook (S4) is becoming a package-manager default. What stays is
   tool and provenance continuity, plus unattended upgrades. The comparison section already reports that
   S1-C + `--ignore-scripts` ~ G on npm; this makes the reason current.
4. **S2 result.** Cite Santos-Grueiro as independent agreement.

Banned overclaims: "first lockfile for MCP"; "first to measure MCP tool drift"; "the only defence that checks publisher
or provenance continuity"; "pinning tools do not exist".

Safe contribution sentence: "We are not aware of earlier work that pins MCP tool definitions together with provenance,
publisher and install-script continuity before launch, without running package code, and evaluates the result on real
malicious versions and benign upgrades under a pre-registered kill rule."

## 5. References to add (all verified 2026-12-09)

- G. Bharti, "Registry Descriptions Go Stale Unevenly ...", arXiv:2608.00997, 2026.
- Y. Ameur, S. Bouzefrane, S. Banerjee, "SchemaCaps: When a Compatible Tool Update Silently Widens an AI Agent's
  Authority", arXiv:2611.30750, 2026 (ICAART 2027).
- I. Santos-Grueiro, "A Difference Without a Distinction: A Measurement Study of Release Trust Evidence in Package
  Registries", arXiv:2606.22593, 2026.
- npm, "npm CLI v12.0.0 release notes", https://github.com/npm/cli/releases/tag/v12.0.0, 8 Jul 2026.
- pnpm, "Settings: trustPolicy", https://pnpm.io/settings, accessed 2026-12-09.
- getvda-ai, "mcp-drift-guard", https://github.com/getvda-ai/mcp-drift-guard, accessed 2026-12-09.

Optional: Socket "New author" alert page; PinGuard-MCP (Zenodo preprint, not peer reviewed).
