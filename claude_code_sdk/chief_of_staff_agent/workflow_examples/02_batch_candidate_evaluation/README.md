# Workflow 2: High-Volume Candidate Evaluation & Batch Hiring

## Overview
**Business Question:** "We have 25 backend engineer candidates - who should we prioritize?"

This workflow enables data-driven, bias-reduced candidate evaluation at scale. Instead of relying solely on gut feel, it applies consistent scoring criteria across all candidates to identify top talent and hiring risks.

## Scenario
TechStart Inc. has been running active recruiting for backend engineering roles for 6 weeks. They've accumulated:
- 25 qualified candidates (passed phone screen)
- Mix of experience levels (2-12 years)
- Diverse technical stacks and backgrounds
- Budget to hire 3-5 of them

The hiring manager needs to:
1. Rank all candidates objectively
2. Identify top 5-7 for onsite interviews
3. Understand risks for each candidate
4. Plan offers within budget constraints

## Workflow Steps

### Step 1: Collect Candidate Data
Aggregate candidate information from your ATS or screening notes:
- Years of experience
- Technical skill match (0-100)
- Startup experience (yes/no)
- Education level
- Culture fit assessment (0-100)
- Salary expectations
- Notice period

### Step 2: Batch Score All Candidates
Run the talent scorer on all candidates:
```bash
python run_batch_evaluation.py --input sample_data/candidates.csv
```

### Step 3: Review Rankings
The script generates:
- Overall scores (0-100 weighted)
- Hiring recommendations (STRONG HIRE to NO HIRE)
- Risk factors per candidate
- Ranked shortlist

### Step 4: Financial Planning
Model the cost of hiring top 3 vs. top 5:
```bash
python analyze_cohort_cost.py --shortlist outputs/top_candidates.json
```

### Step 5: Generate Offer Strategy
Based on market benchmarks and candidate expectations, craft competitive offers.

## Running the Workflow

### Quick Start
```bash
cd workflow_examples/02_batch_candidate_evaluation
python run_batch_evaluation.py
```

### Custom Data
Replace `sample_data/candidates.csv` with your own candidate data (same format).

## Output
- `outputs/candidate_rankings.csv` - All candidates ranked by score
- `outputs/candidate_analysis.md` - Detailed analysis of each candidate
- `outputs/shortlist_recommendation.md` - Top candidates with offer strategy
- `outputs/risk_report.md` - Risk factors across the candidate pool

## Key Insights

✅ **Use this workflow when:**
- Evaluating 10+ candidates for similar roles
- Need to reduce unconscious bias
- Want consistent evaluation criteria
- Planning batch hiring (3+ hires)
- Multiple interviewers with different opinions

❌ **Not suitable for:**
- Executive/senior leadership roles (requires more nuanced evaluation)
- Single candidate assessment (use talent_scorer.py directly)
- Highly specialized/unique roles (may need custom criteria)

## Success Metrics
- **Evaluation Speed:** Process 25 candidates in < 5 minutes
- **Bias Reduction:** Consistent scoring across all candidates
- **Quality of Hire:** Track performance of scored candidates vs. gut-feel hires
- **Time to Fill:** Reduce from 45 days to 30 days with focused shortlist

## Scoring Methodology

The workflow uses a weighted scoring system:

| Criterion | Weight | Notes |
|-----------|--------|-------|
| Technical Skills Match | 30% | Match to job requirements (0-100) |
| Years of Experience | 20% | Peaks at 8 years (not linear) |
| Startup Experience | 15% | Critical for fast-paced environments |
| Education | 10% | Bachelor's = baseline, PhD = max |
| Culture Fit | 15% | Assessed via behavioral interviews |
| Salary Alignment | 10% | Penalty for >20% over budget |

**Risk Flags:**
- Technical gap: <70 skill match
- Experience gap: <2 years or >15 years
- Salary misalignment: >20% over budget
- Long notice period: >8 weeks

## Related Workflows
- **Workflow 1:** Strategic Headcount Planning (decide how many to hire)
- **Workflow 3:** Compensation Audit (ensure competitive offers)
- **Workflow 5:** Talent Market Intelligence (proactive sourcing)
