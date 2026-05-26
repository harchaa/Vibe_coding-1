# AI-Powered Restaurant Recommendation System

**Project type:** End-to-end application (Zomato-inspired use case)  
**Core stack:** Structured restaurant data + Large Language Model (LLM)

---

## 1. Overview

Build an intelligent restaurant recommendation service that helps users discover places to eat based on their preferences. The system combines a real-world restaurant dataset with an LLM to produce personalized, human-readable suggestions—not just a filtered list, but ranked options with clear reasoning.

**Input model:** All end-user preferences are entered through a **basic web UI** (React frontend). The UI submits structured data to the backend API; there is no CLI or alternate user-facing input channel for recommendations.

---

## 2. Project Objectives

The application must:

| # | Objective | Description |
|---|-----------|-------------|
| 1 | **Capture preferences** | Collect location, budget, cuisine, and minimum rating via the web UI preference form |
| 2 | **Use real data** | Load and process a production-style restaurant dataset |
| 3 | **Leverage AI** | Use an LLM to rank options and generate natural-language explanations |
| 4 | **Present results clearly** | Surface top recommendations in a readable, actionable format |

---

## 3. Scope

### In scope

- Dataset ingestion and preprocessing
- Preference-based filtering of restaurants
- LLM-powered ranking and explanation generation
- Basic web UI as the sole source of user preference input
- User-facing output of top recommendations in the web UI

### Out of scope (unless extended later)

- User accounts, authentication, or persistent history
- Live booking or payment integration
- Real-time restaurant availability

---

## 4. Data Source

| Item | Detail |
|------|--------|
| **Dataset** | Zomato restaurant recommendation dataset |
| **Provider** | Hugging Face |
| **URL** | [ManikaSaini/zomato-restaurant-recommendation](https://huggingface.co/datasets/ManikaSaini/zomato-restaurant-recommendation) |

**Fields to extract (minimum):**

- Restaurant name  
- Location  
- Cuisine type(s)  
- Cost / price range  
- Rating  
- Any other fields useful for filtering and LLM context

---

## 5. User Inputs (Web UI)

The **basic web UI** collects the following preferences when the user submits the recommendation form:

| Input | Examples | Notes |
|-------|----------|-------|
| **Location** | Delhi, Bangalore | City or area |
| **Budget** | Low, medium, high | Map to dataset cost fields |
| **Cuisine** | Italian, Chinese, North Indian | One or more types |
| **Minimum rating** | e.g. 4.0+ | Threshold filter |
| **Additional preferences** | Family-friendly, quick service | Free-text or tags for LLM context |

---

## 6. System Workflow

```
┌─────────────┐     ┌──────────────┐     ┌─────────────────┐     ┌──────────────┐
│   Dataset   │────▶│  Preprocess  │────▶│  Filter by      │────▶│  LLM prompt  │
│  (Hugging   │     │  & extract   │     │  user prefs     │     │  + ranking   │
│   Face)     │     │  fields      │     │                 │     │              │
└─────────────┘     └──────────────┘     └─────────────────┘     └──────┬───────┘
                                                                        │
┌─────────────┐     ┌──────────────┐                                    ▼
│  Web UI     │────▶│  Preference  │──────────────────────────▶  Recommendations
│  (form)     │     │  form POST   │                              + explanations
└─────────────┘     └──────────────┘
```

### 6.1 Data ingestion

1. Load the Zomato dataset from Hugging Face  
2. Clean and normalize relevant columns  
3. Retain fields needed for filtering and LLM prompts  

### 6.2 Web UI input

1. Render a preference form (location, budget, cuisine, minimum rating, optional free text)  
2. Validate inputs on the client; backend re-validates on `POST /api/v1/recommendations`  

### 6.3 Integration layer

1. Filter the dataset using structured user criteria  
2. Prepare a concise subset (or summary) for the LLM  
3. Design a prompt that instructs the model to reason over options and rank them  

### 6.4 Recommendation engine

The LLM should:

- **Rank** restaurants by fit to user preferences  
- **Explain** why each recommendation matches  
- **Optionally summarize** the overall set of choices  

### 6.5 Output display

Present results in the web UI in a consistent, user-friendly format (recommendation cards).

---

## 7. Expected Output

For each top recommendation, display:

| Field | Source |
|-------|--------|
| Restaurant name | Dataset |
| Cuisine | Dataset |
| Rating | Dataset |
| Estimated cost | Dataset |
| AI-generated explanation | LLM |

---

## 8. Success Criteria

The project is complete when:

- [ ] The dataset loads and preprocesses without manual intervention  
- [ ] User preferences correctly narrow the candidate restaurant set  
- [ ] The LLM returns ranked recommendations with meaningful explanations  
- [ ] Output is readable in the web UI and includes all required fields from Section 7  
- [ ] Users can submit preferences and view results entirely through the web UI  

---

## 9. Suggested Implementation Phases

| Phase | Focus |
|-------|--------|
| **Phase 1** | Data pipeline: load, clean, explore dataset |
| **Phase 2** | Filtering logic and preference handling |
| **Phase 3** | LLM integration: prompts, ranking, explanations |
| **Phase 4** | Web UI preference form and formatted results display |
| **Phase 5** | Testing, edge cases, and documentation |

---

*This document defines the problem scope for the Zomato-inspired AI restaurant recommendation project.*
