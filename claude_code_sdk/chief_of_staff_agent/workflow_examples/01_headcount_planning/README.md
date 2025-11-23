# Workflow 1: Strategic Quarterly Headcount Planning

## Overview
**Business Question:** "Should we hire 5 senior engineers or 8 junior engineers this quarter?"

This workflow helps companies make data-driven headcount planning decisions by comparing multiple hiring strategies across financial impact, team composition, and strategic alignment.

## Scenario
TechStart Inc. needs to expand their engineering team to support Q2 product roadmap. They have budget constraints (20 months runway) but need to increase velocity. The VP of Engineering must decide between:
- **Option A:** Hire 5 Senior Engineers ($200K average salary)
- **Option B:** Hire 8 Junior Engineers ($120K average salary)

## Workflow Steps

### Step 1: Define Hiring Options
Input the scenarios you want to compare in `sample_data/hiring_scenarios.json`

### Step 2: Financial Impact Analysis
Run financial modeling for each option:
```bash
python ../../scripts/hiring_impact.py \
  --engineers 5 \
  --salary 200000 \
  --current-burn 500000 \
  --current-runway 20
```

### Step 3: Strategic Comparison
Use the decision matrix to compare weighted criteria:
```bash
python ../../scripts/decision_matrix.py \
  --scenario sample_data/hiring_scenarios.json
```

### Step 4: Market Research
Engage the recruiter subagent for market intelligence:
- Time to hire estimates
- Talent availability by seniority
- Competitive salary ranges

### Step 5: Generate Recommendation
The orchestration script combines all analysis into an executive report with:
- Financial impact comparison
- Strategic pros/cons
- Risk assessment
- Clear recommendation with confidence level

## Running the Workflow

### Quick Start
```bash
cd workflow_examples/01_headcount_planning
python run_workflow.py
```

### Custom Scenarios
Edit `sample_data/hiring_scenarios.json` to model your specific situation.

## Output
- `outputs/financial_comparison.md` - Burn rate and runway analysis
- `outputs/decision_matrix_report.md` - Weighted criteria comparison
- `outputs/executive_recommendation.md` - Final recommendation with action plan

## Key Insights
✅ **Use this workflow when:**
- Planning quarterly/annual headcount
- Evaluating budget constraints
- Balancing growth vs. runway
- Optimizing team composition

❌ **Not suitable for:**
- Emergency hiring needs (< 2 week timeline)
- Single-role decisions (use talent_scorer instead)
- Non-engineering roles (requires customization)

## Success Metrics
- **Decision Quality:** Clear winner with >15% score margin
- **Financial Clarity:** Exact burn rate and runway impact
- **Risk Awareness:** All major risks identified
- **Actionability:** Concrete next steps with timeline

## Related Workflows
- **Workflow 4:** Team Composition Optimization (for product-specific hiring)
- **Workflow 2:** Batch Candidate Evaluation (once strategy is decided)
