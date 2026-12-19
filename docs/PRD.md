# CareerMax AI --- Product Requirements Document (PRD)

**Version:** 1.0\
**Date:** 20 December 2026\
**Status:** Hackathon MVP\
**Deployment:** Streamlit Community Cloud

## 1. Executive Summary

CareerMax AI is an AI-powered, multi-agent career intelligence platform
that supports professionals across the job-seeking journey.

It combines three specialized agents:

-   **JobMax:** Resume analysis, job-description matching, ATS-oriented
    keyword analysis, and skill-gap identification.
-   **InterviewIQ:** Personalized technical and HR interview
    preparation, answer evaluation, and improvement recommendations.
-   **CTCMax:** Compensation calculations, offer comparison, and salary
    negotiation guidance.

An orchestration layer coordinates the agents and consolidates their
outputs into a unified Career Success Report.

## 2. Problem Statement

Job seekers often struggle to understand resume-to-role fit, identify
skill gaps, prepare for role-specific interviews, evaluate compensation,
and connect these activities in one workflow.

**Proposed solution:** CareerMax AI connects these activities through
specialized AI agents that use candidate-provided context to generate
coordinated recommendations.

## 3. Product Vision and Objectives

**Vision:** Build an intelligent career companion that helps
professionals make better career decisions through personalized AI
guidance and explainable recommendations.

Objectives: - Improve resume relevance for target positions. - Identify
technical and professional skill gaps. - Improve interview readiness
through personalized practice. - Support informed compensation and
negotiation decisions. - Provide a consolidated view of career
readiness.

## 4. Target Users

  -----------------------------------------------------------------------
  User segment                        Primary need
  ----------------------------------- -----------------------------------
  Early-career professionals          Resume improvement and interview
                                      preparation

  Experienced IT professionals        Role alignment and technical
                                      interview preparation

  Senior professionals                Leadership interview preparation
                                      and compensation negotiation

  Career switchers                    Skill-gap identification and
                                      transition planning

  Active job seekers                  Connected career preparation
  -----------------------------------------------------------------------

## 5. Product and Technical Architecture

The current MVP uses a Python-based Streamlit application. Agent logic
runs within the application; FastAPI is not a separately deployed
service in this MVP.

  -----------------------------------------------------------------------
  Layer                   Technology              Purpose
  ----------------------- ----------------------- -----------------------
  User interface          Streamlit               Interactive web
                                                  application

  Core application logic  Python                  Agent logic and
                                                  orchestration

  AI inference            Groq API                LLM inference

  LLM                     Llama 3.3 70B Versatile Language-model
                                                  responses

  Data persistence        SQLite                  Application data
                                                  persistence where
                                                  configured

  Document processing     PDF, DOCX, TXT          Resume text extraction
                          libraries               

  Source control          GitHub                  Version control

  Cloud deployment        Streamlit Community     Public application
                          Cloud                   hosting
  -----------------------------------------------------------------------

**High-level flow:** Candidate inputs → Streamlit application → Agent
orchestration → JobMax / InterviewIQ / CTCMax → Groq LLM inference when
needed → Consolidated Career Success Report.

## 6. Functional Requirements

### 6.1 JobMax --- Resume and Job Intelligence

**Objective:** Evaluate candidate-provided resume information against a
target job description.

Requirements: - Accept PDF, DOCX, and TXT resume uploads. - Support
pasted resume text. - Accept job descriptions and target-role
information. - Identify relevant skills and technologies. - Analyze
resume-to-job alignment. - Identify missing or weakly represented
skills. - Generate resume improvement recommendations. - Provide an
explainable, heuristic ATS-oriented score. - Associate recommendations
with available resume evidence.

Expected outputs: resume summary, job-alignment insights, matched and
missing skills, keyword recommendations, and resume improvement
suggestions.

### 6.2 InterviewIQ --- Interview Intelligence

**Objective:** Prepare candidates for role-specific technical and HR
interviews.

Requirements: - Generate questions using target-role and job-description
context. - Support configurable question counts. - Cover relevant
technical, architecture, troubleshooting, security, and leadership
topics. - Allow candidates to select questions. - Accept candidate
answers. - Evaluate answers and provide constructive feedback. -
Identify strengths and improvement areas. - Suggest ways to improve
answers.

Expected outputs: personalized question bank, question-level evaluation,
answer feedback, improvement recommendations, and interview-readiness
insights.

### 6.3 CTCMax --- Compensation Intelligence

**Objective:** Help candidates understand and evaluate compensation
opportunities.

Requirements: - Accept current compensation, expected compensation, and
proposed offer details. - Calculate compensation differences and
percentage changes. - Compare current and proposed offers. - Provide
negotiation guidance based on user-provided information. - Distinguish
calculations from market-based estimates.

Expected outputs: compensation comparison, percentage change, offer
analysis, negotiation talking points, and suggested discussion strategy.

### 6.4 Career Orchestrator --- Unified Intelligence

**Objective:** Coordinate the three specialized agents.

Requirements: - Collect relevant application inputs. - Invoke relevant
agents. - Consolidate agent outputs. - Generate a unified Career Success
Report. - Highlight strengths, gaps, and recommended next actions. -
Distinguish candidate evidence from AI-generated suggestions.

Expected report sections: 1. Candidate profile summary. 2. Job-alignment
analysis. 3. Skill-gap analysis. 4. Interview-preparation insights. 5.
Compensation analysis. 6. Prioritized career-improvement plan.

## 7. User Experience Requirements

-   Simple, intuitive navigation.
-   Clearly separated JobMax, InterviewIQ, and CTCMax sections.
-   Interactive input fields and actions.
-   Resume upload and clear/delete functionality.
-   Readable analysis results.
-   Clear loading and error states.
-   Responsive desktop and mobile browser layout.
-   Easy access to the unified Career Success Report.

## 8. Non-Functional Requirements

  -----------------------------------------------------------------------
  Area                                Requirement
  ----------------------------------- -----------------------------------
  Performance                         Responsive interactions within
                                      available LLM service limits

  Security                            Store API keys in Streamlit
                                      Secrets, never in source code

  Privacy                             Avoid unnecessary retention of
                                      personal resume information

  Reliability                         Handle missing API keys, provider
                                      errors, and rate limits

  Maintainability                     Keep agent and service components
                                      modular

  Scalability                         Allow future separation of agents
                                      into independent services

  Explainability                      Trace recommendations to supplied
                                      candidate information

  Usability                           Keep workflows understandable for
                                      non-technical users
  -----------------------------------------------------------------------

## 9. Security and Privacy

-   Store Groq credentials in Streamlit Community Cloud Secrets.
-   Never expose API keys in the frontend or GitHub repository.
-   Validate uploaded file types and handle malformed documents.
-   Avoid presenting generated claims as verified candidate experience.
-   Provide resume clearing/deletion controls.
-   Minimize retention of sensitive candidate information.
-   Ask users to review AI-generated recommendations before use.

## 10. MVP Scope

### Included

-   Streamlit web application.
-   Resume upload and text input.
-   Job-description analysis.
-   JobMax matching and skill-gap recommendations.
-   InterviewIQ question generation and answer evaluation.
-   CTCMax compensation calculations and guidance.
-   Groq API integration.
-   SQLite persistence where implemented.
-   Unified Career Success Report.
-   Resume clear/delete interaction.
-   Streamlit Community Cloud deployment.

### Out of scope

-   Automated job applications.
-   Live job-board scraping.
-   Guaranteed ATS scoring or compatibility.
-   Verified live salary benchmarking.
-   Voice and video interviews.
-   Native mobile applications.
-   Payment and subscription management.
-   Enterprise integrations and recruiter dashboards.

## 11. Key User Journey

1.  Candidate opens CareerMax AI and provides resume information.
2.  Candidate enters a target job description; JobMax evaluates
    alignment and identifies gaps.
3.  InterviewIQ generates role-specific questions and evaluates
    responses.
4.  CTCMax analyzes current compensation, expected salary, and proposed
    offers.
5.  Orchestrator consolidates insights into a Career Success Report.
6.  Candidate receives prioritized recommendations for resume
    improvement, interview preparation, and compensation discussions.

## 12. Success Metrics

  -----------------------------------------------------------------------
  KPI                                 Measurement
  ----------------------------------- -----------------------------------
  Resume processing                   Successful processing of supported
                                      file types

  Job analysis                        Successful generation of matching
                                      insights

  Interview generation                Successful generation of
                                      role-relevant questions

  Answer evaluation                   Successful generation of feedback

  Compensation analysis               Correct arithmetic and comparison

  Report generation                   Successful consolidation of agent
                                      outputs

  User experience                     Completion of the end-to-end
                                      workflow

  Reliability                         Application error and failure rate
  -----------------------------------------------------------------------

Targets should be established after testing with representative users.

## 13. Product Differentiation --- Career Evidence Graph

The proposed differentiator is an evidence-based recommendation
approach. Recommendations should be associated with candidate-supplied
resume statements, skills, work experience, certifications, projects, or
interview responses.

Each recommendation should distinguish: - **EVIDENCED:** Supported by
supplied candidate information. - **NOT FOUND:** Not identified in the
supplied information. - **RECOMMENDED:** A suggested improvement, not a
claim about existing experience.

This approach is intended to reduce unsupported resume claims and
improve transparency.

## 14. Future Roadmap

### Phase 1 --- Hackathon MVP

-   Deliver three specialized agents.
-   Complete the end-to-end workflow.
-   Improve interactive UI.
-   Validate outputs and demo reliability.

### Phase 2 --- Product Enhancement

-   Candidate accounts and secure authentication.
-   Persistent career history.
-   Resume-version comparison.
-   Interview-performance tracking.
-   Career-readiness dashboards.

### Phase 3 --- Intelligence Expansion

-   Job-discovery integrations.
-   Verified salary data sources.
-   Advanced agent memory and coordination.
-   Personalized learning recommendations.
-   Career-progression insights.

### Phase 4 --- SaaS Platform

-   Subscription plans.
-   Enterprise and institutional offerings.
-   Recruiter and career-coach dashboards.
-   Multi-provider AI inference.
-   Independent backend services and scalable infrastructure.

## 15. Risks and Mitigation

  -----------------------------------------------------------------------
  Risk                                Mitigation
  ----------------------------------- -----------------------------------
  Groq API rate limits                Graceful error handling, bounded
                                      retries where appropriate, and
                                      provider fallback if configured

  AI hallucinations                   Evidence-based prompts and
                                      candidate verification

  Incorrect resume extraction         File validation and extracted-text
                                      preview

  Misleading ATS estimates            Clearly label scores as heuristic

  Incorrect salary guidance           Separate calculations from
                                      estimates and assumptions

  Data privacy concerns               Minimize retention and provide
                                      clear deletion controls

  Cloud resource limitations          Keep the MVP lightweight and
                                      optimize inference requests
  -----------------------------------------------------------------------

## 16. Hackathon Demonstration Plan

Use one sample candidate journey: 1. Upload a sample resume. 2. Enter a
target Cloud Architect job description. 3. Demonstrate JobMax matching
and skill-gap analysis. 4. Generate personalized InterviewIQ questions.
5. Submit an answer and demonstrate evaluation. 6. Enter compensation
details into CTCMax. 7. Generate the consolidated Career Success Report.

**Demo objective:** Show how three specialized AI agents work together
to support one connected career-decision journey.

## 17. Acceptance Criteria

The MVP is ready for demonstration when: - The deployed application
opens successfully. - Resume upload and text input work. - JobMax
generates meaningful analysis. - InterviewIQ generates questions and
evaluates answers. - CTCMax produces correct compensation
calculations. - The unified report combines the agent outputs. - Resume
clearing works correctly. - API failures are handled without crashing
the application. - No API secrets are exposed in the public repository.

## 18. Conclusion

CareerMax AI aims to make career development more intelligent,
connected, and actionable. By combining resume intelligence, interview
preparation, and compensation guidance within a coordinated multi-agent
platform, CareerMax AI provides a unified experience for professionals
navigating their career journey.

**Tagline:** Intelligence for Every Career Decision.
