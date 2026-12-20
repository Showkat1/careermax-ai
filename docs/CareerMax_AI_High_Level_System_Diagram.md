# CareerMax AI — High-Level System Architecture

> Current MVP: Streamlit Community Cloud application. Agent modules run inside the Python application; FastAPI is not a separately deployed service in this version.

## System diagram

```mermaid
flowchart TB
    U["Candidate / Job Seeker"]

    subgraph APP["Streamlit Community Cloud"]
        UI["Streamlit UI<br/>Resume · Job description · Answers · Compensation"]
        ORCH["Python Application / Orchestrator<br/>Input handling · Agent coordination · Aggregation"]
        subgraph AGENTS["Specialized AI Agents"]
            J["JobMax<br/>Resume analysis · Job matching · Skill gaps"]
            I["InterviewIQ<br/>Question generation · Answer evaluation"]
            C["CTCMax<br/>Compensation calculations · Offer comparison"]
        end
        R["Career Success Report<br/>Combined insights · Recommended next steps"]
        DB[("SQLite<br/>Persistence where configured")]
        UI --> ORCH
        ORCH --> J
        ORCH --> I
        ORCH --> C
        J --> R
        I --> R
        C --> R
        ORCH <--> DB
        R --> UI
    end

    G["Groq API<br/>Llama 3.3 70B Versatile"]
    S["Streamlit Secrets<br/>GROQ_API_KEY · GROQ_MODEL"]
    GH["GitHub<br/>Source code · Requirements · Documentation"]

    U --> UI
    ORCH <-->|"LLM requests / responses when needed"| G
    S -. "Secure credentials" .-> ORCH
    GH -->|"Deployment / updates"| UI

    classDef user fill:#eaf2ff,stroke:#3973c6,color:#16345c
    classDef app fill:#f1edff,stroke:#7656c5,color:#30205c
    classDef agent fill:#eaf8f0,stroke:#36966a,color:#164d34
    classDef external fill:#fff4e5,stroke:#d18a2e,color:#68420e
    classDef data fill:#f2f4f7,stroke:#667085,color:#263244
    class U user
    class UI,ORCH,R app
    class J,I,C agent
    class G,S,GH external
    class DB data
```

## Component responsibilities

| Component | Responsibility |
|---|---|
| Candidate | Supplies resume, job description, interview answers, and compensation inputs |
| Streamlit UI | Presents workflows, inputs, results, and the consolidated report |
| Python orchestrator | Coordinates agent execution and combines outputs |
| JobMax | Analyzes resume-to-job alignment and skill gaps |
| InterviewIQ | Generates role-relevant questions and evaluates answers |
| CTCMax | Calculates compensation differences and provides negotiation guidance |
| Groq API | Provides LLM inference when AI-generated content is required |
| SQLite | Persists application data where configured |
| Streamlit Secrets | Supplies API credentials without committing them to source control |
| GitHub | Stores source code and documentation used for deployment |

## End-to-end flow

1. Candidate enters information in the Streamlit application.
2. The Python orchestration layer handles inputs and invokes relevant agent modules.
3. Agents perform application logic and call Groq when LLM generation is required.
4. Agent outputs are consolidated into a Career Success Report.
5. The report is displayed to the candidate.
6. SQLite persists only the data configured by the implementation.

## Architecture boundaries and accuracy

- This is the current Streamlit MVP architecture; it does not imply a separately deployed FastAPI backend.
- Groq is an external inference provider. Store its API key in Streamlit Secrets, never in GitHub.
- The ATS-oriented score is a heuristic estimate, not a guarantee of compatibility with an employer's ATS.
- Distinguish salary arithmetic from external market benchmarks. Do not claim verified live salary data unless a verified source is integrated.
- Clearing Streamlit session inputs does not necessarily erase separately persisted records.
- Describe the Career Evidence Graph as implemented only to the extent supported by the current code.

## Future direction

Future versions may separate the UI, API/backend, agent services, and persistent storage. Authentication, job-board integrations, verified compensation data, and independent agent services are roadmap capabilities, not assumed components of the current MVP.
