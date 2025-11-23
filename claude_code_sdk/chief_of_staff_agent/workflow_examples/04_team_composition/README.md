# Workflow 4: Team Composition Optimization for Product Launch

## Overview
**Business Question:** "We need to ship a new product vertical in 6 months - what's the optimal team structure?"

This workflow helps you design the ideal team composition for new initiatives by comparing build vs. hire strategies and modeling financial/velocity tradeoffs.

## Scenario
TechStart Inc. is launching a new AI-powered analytics product. They need to:
- Ship MVP in 6 months
- Build sustainable team for ongoing development
- Balance speed, cost, and quality
- Decide: hire new team, redeploy existing, or hybrid?

## Workflow Steps

### Step 1: Define Requirements
Identify needed roles and skills:
- Technical requirements (backend, frontend, ML, etc.)
- Product/design needs
- Timeline constraints

### Step 2: Compare Team Composition Options
Run decision matrix across options:
```bash
python run_team_optimization.py
```

Options evaluated:
- **Option A:** Hire all new FTEs
- **Option B:** Redeploy existing + hire critical gaps
- **Option C:** Hybrid with contractors for speed

### Step 3: Financial Impact Analysis
Model cost and runway impact for each option using existing financial tools.

### Step 4: Risk Assessment
Evaluate risks:
- Hiring timeline risks
- Knowledge transfer risks
- Quality/velocity tradeoffs

### Step 5: Generate Recommendation
Executive brief with phased hiring plan and success metrics.

## Running the Workflow

```bash
cd workflow_examples/04_team_composition
python run_team_optimization.py
```

## Output
- `outputs/team_composition_analysis.md` - Detailed comparison
- `outputs/hiring_plan.md` - Phased hiring timeline
- `outputs/budget_impact.md` - Financial modeling

## Key Insights

✅ **Use this workflow when:**
- Launching new product lines
- Expanding into new markets
- Building new technical capabilities
- Restructuring teams

## Success Metrics
- Team assembled on time
- Within budget constraints
- Product launch on schedule
- Team velocity targets met

## Related Workflows
- **Workflow 1:** Headcount Planning (overall strategy)
- **Workflow 2:** Candidate Evaluation (once roles defined)
