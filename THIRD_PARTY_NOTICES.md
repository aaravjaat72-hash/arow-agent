# Third-party source notices

Arow Master includes Arow Core derived from Hermes Agent (MIT; see the root
LICENSE and NOVA_ORIGIN.md) and pins eight additional worker engines as Git
submodules. Source folders remain separate to avoid combining incompatible
dependency stacks. Each submodule retains its upstream LICENSE and notices.

| Arow worker label | Upstream project | Pinned source commit | License |
|---|---|---|---|
| Reasoning Worker | Agent Zero — https://github.com/agent0ai/agent-zero | a6e41ca5330af21371f15fc62798f09f0393eedb | MIT |
| Engineering Worker | OpenHands — https://github.com/OpenHands/OpenHands | 820efc5da1f3ad1a87e093dcf9438f18c3b312d7 | MIT |
| Computer Worker | Open Interpreter — https://github.com/openinterpreter/openinterpreter | 95fba1197093e999e29109ed7646ee67fcc5d1ed | Apache-2.0 |
| Team Worker | CrewAI — https://github.com/crewAIInc/crewAI | 574aea425967b742a330841a1a0d6d5ec9596612 | MIT |
| Workflow Worker | LangGraph — https://github.com/langchain-ai/langgraph | 897b78b92a6895d96f128ecc1d0597361785a78b | MIT |
| Web Worker | Browser Use — https://github.com/browser-use/browser-use | 8e6a1c11b8f869f066a8331f6c53975480946aee | MIT |
| Code Repair Worker | mini-SWE-agent — https://github.com/SWE-agent/mini-swe-agent | 04d809ceab9df28f9adaed044884180159172930 | MIT |
| Multi-runtime Worker | Microsoft Agent Framework — https://github.com/microsoft/agent-framework | 1807b4fd83fb0c412273337909a2e38368bb1984 | MIT |

Upstream copyright notices and license texts must remain with their respective
source. Arow's user-facing worker labels are independent display names; they do
not imply ownership, endorsement, or authorship of upstream projects.

AutoGen is not bundled as an additional engine: Microsoft archived that project
in November 2026 and directs new projects to Microsoft Agent Framework.

## Runtime and security status

This integration pins the upstream source trees. It does not claim that all
eight engines are already running or that their native APIs are interchangeable.
Arow Master currently provides a common registry, source health check, and
transparent task planner. Engine-specific runtime adapters, model configuration,
container profiles, and end-to-end dispatch must be completed before an engine
can execute tasks.

All external execution must remain approval-gated. Use isolated worker
containers, scoped credentials, and explicit network permissions. Never expose
tokens in source files or logs. Browser workers must not bypass access controls,
bot protections, CAPTCHAs, or website restrictions.
