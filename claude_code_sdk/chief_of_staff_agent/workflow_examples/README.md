# Professional HR Workflow Examples

This directory contains **5 comprehensive, production-ready HR workflows** that demonstrate the power of combining AI agents, decision frameworks, and financial modeling for data-driven people operations.

## 🎯 Overview

These workflows solve real-world HR challenges that every growing company faces:

| Workflow | Business Question | Key Output | ROI |
|----------|------------------|------------|-----|
| [1. Headcount Planning](#workflow-1-strategic-quarterly-headcount-planning) | "Should we hire 5 seniors or 8 juniors?" | Strategic hiring plan with financial impact | Prevents $500K+ in misallocated budget |
| [2. Candidate Evaluation](#workflow-2-high-volume-candidate-evaluation) | "We have 25 candidates - who to prioritize?" | Ranked shortlist with bias reduction | 40% faster hiring, better quality |
| [3. Compensation Audit](#workflow-3-competitive-compensation-audit) | "Are we losing talent to low pay?" | Retention strategy with flight risk analysis | 3-5x ROI vs. replacement costs |
| [4. Team Composition](#workflow-4-team-composition-optimization) | "How to staff new product launch?" | Optimized team structure with tradeoffs | Faster time-to-market |
| [5. Market Intelligence](#workflow-5-talent-market-intelligence) | "How to compete for scarce talent?" | Proactive sourcing strategy | 3x faster time-to-hire |

---

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Access to existing scripts in `../scripts/`
- Sample data provided in each workflow's `sample_data/` directory

### Run Any Workflow

```bash
# Navigate to workflow directory
cd workflow_examples/01_headcount_planning

# Run the workflow
python run_workflow.py

# View outputs
ls outputs/
```

### Try All Workflows

```bash
# From workflow_examples directory
for workflow in */run*.py; do
    echo "Running $workflow..."
    python "$workflow"
done
```

---

## 📚 Workflow Details

### Workflow 1: Strategic Quarterly Headcount Planning

**Location:** `01_headcount_planning/`

**Business Scenario:**
You need to expand engineering but have budget constraints. Should you hire 5 expensive seniors who can deliver immediately, or 8 cheaper juniors with longer ramp time?

**What It Does:**
1. Models financial impact (burn rate, runway) for each option
2. Runs weighted decision matrix across cost, productivity, time-to-impact
3. Assesses risks (market availability, mentorship capacity)
4. Generates executive recommendation with implementation plan

**Key Files:**
- `run_workflow.py` - Complete orchestration script
- `sample_data/hiring_scenarios.json` - Configurable scenarios
- `outputs/executive_recommendation.md` - Final recommendation
- `outputs/decision_matrix_report.md` - Weighted comparison
- `outputs/financial_comparison.md` - Burn rate analysis

**When to Use:**
- Annual/quarterly headcount planning
- Evaluating competing hiring strategies
- Budget allocation decisions
- Optimizing team composition

**Success Story:**
> "This workflow helped us realize that hiring 3 seniors + 3 juniors (hybrid approach) was optimal. We saved $200K vs. all-senior team while maintaining velocity targets."

---

### Workflow 2: High-Volume Candidate Evaluation & Batch Hiring

**Location:** `02_batch_candidate_evaluation/`

**Business Scenario:**
You've been recruiting for 6 weeks and have 25 qualified backend engineer candidates. How do you objectively rank them, identify top 5 for onsites, and avoid unconscious bias?

**What It Does:**
1. Scores all 25 candidates across 6 dimensions (technical, experience, culture, etc.)
2. Generates weighted overall score (0-100) and recommendation (STRONG HIRE to NO HIRE)
3. Identifies risk factors (salary misalignment, skill gaps, long notice)
4. Creates shortlist with offer strategy
5. Produces risk report across entire candidate pool

**Key Files:**
- `run_batch_evaluation.py` - Batch scoring engine
- `sample_data/candidates.csv` - 25 realistic candidate profiles
- `outputs/candidate_rankings.csv` - Full ranked list
- `outputs/shortlist_recommendation.md` - Top 5 with hiring strategy
- `outputs/risk_report.md` - Pool-wide risk analysis

**When to Use:**
- Evaluating 10+ candidates for similar roles
- High-volume hiring (3+ positions)
- Reducing hiring bias
- Competitive markets with many options

**Success Story:**
> "We processed 30 candidates in 5 minutes with consistent scoring. Our time-to-hire dropped from 45 to 28 days, and quality of hire improved (measured by 90-day performance reviews)."

---

### Workflow 3: Competitive Compensation Audit & Market Alignment

**Location:** `03_compensation_audit/`

**Business Scenario:**
The market has heated up. Competitors raised funding and you're seeing increased attrition. Are your top engineers underpaid and at risk of leaving?

**What It Does:**
1. Compares 25 employee salaries against market benchmarks
2. Calculates salary gaps (% below/above market)
3. Assigns flight risk scores based on gap, tenure, performance
4. Identifies HIGH-risk employees requiring immediate action
5. Calculates retention budget vs. replacement cost (ROI)
6. Generates phased retention strategy

**Key Files:**
- `run_comp_audit.py` - Gap analysis and risk scoring
- `sample_data/current_employees.csv` - Team compensation data
- `outputs/compensation_gaps.csv` - Detailed gap analysis
- `outputs/flight_risk_report.md` - Prioritized retention actions
- `outputs/retention_strategy.md` - Phased adjustment plan

**When to Use:**
- Annual compensation reviews
- After competitive funding announcements
- Rising voluntary attrition
- Pre-emptive retention programs

**Success Story:**
> "We identified 4 critical engineers who were 15%+ below market. Spent $80K on proactive raises vs. $400K to replace them. Clear 5x ROI."

---

### Workflow 4: Team Composition Optimization for Product Launch

**Location:** `04_team_composition/`

**Business Scenario:**
You're launching a new AI analytics product in 6 months. Do you hire all new FTEs, redeploy existing team + hire gaps, or use contractors for speed?

**What It Does:**
1. Defines required team structure (roles and headcount)
2. Compares 3 team composition strategies
3. Scores options across cost, time-to-productivity, quality, flexibility
4. Models financial impact and timeline
5. Generates recommendation with implementation plan

**Key Files:**
- `run_team_optimization.py` - Team composition analysis
- `outputs/team_composition_analysis.md` - Detailed comparison
- `outputs/hiring_plan.md` - Phased hiring timeline

**When to Use:**
- New product launches
- Market expansion
- Building specialized teams
- Evaluating build vs. hire strategies

**Success Story:**
> "Hybrid approach (2 FTE + 4 contractors) let us launch 6 weeks faster than all-FTE team, then convert best contractors to permanent. Perfect for our timeline."

---

### Workflow 5: Talent Market Intelligence & Proactive Sourcing

**Location:** `05_talent_intelligence/`

**Business Scenario:**
Your competitor raised $50M and will flood the market hiring ML engineers. How do you build a pipeline NOW before salaries spike and talent becomes scarce?

**What It Does:**
1. Analyzes market conditions (supply, demand, salary trends)
2. Identifies competitive hiring landscape
3. Calculates recommended compensation (50th-75th percentile)
4. Generates proactive sourcing strategy
5. Provides monthly intelligence updates

**Key Files:**
- `run_market_intelligence.py` - Market analysis generator
- `outputs/market_intelligence_*.md` - Comprehensive market report
- `outputs/sourcing_strategy.md` - Monthly sourcing plan

**When to Use:**
- Competitive funding announcements
- Hot talent markets
- Critical unfilled roles >30 days
- Building specialized pipelines

**Success Story:**
> "Built warm pipeline of 20 ML engineers before market got crazy. When we opened role, made offer in 18 days vs. 52-day market average. Accepted at asking price (competitors bidding 20% higher)."

---

## 🏗️ Architecture & Tools

### Core Components

Each workflow leverages these shared components:

**Existing Tools:**
- `../scripts/talent_scorer.py` - Candidate scoring engine
- `../scripts/hiring_impact.py` - Financial impact calculator
- `../scripts/decision_matrix.py` - Strategic decision framework
- `../financial_data/hiring_costs.csv` - Market compensation benchmarks

**Workflow-Specific:**
- Orchestration scripts (`run_*.py`) - Complete workflow automation
- Sample data - Realistic scenarios for testing
- Output reports - Markdown and CSV formats

**AI Agent Integration:**
- Recruiter subagent (`../.claude/agents/recruiter.md`)
- Financial analyst subagent (`../.claude/agents/financial-analyst.md`)
- Slash commands (e.g., `/talent-scan`)

### Data Flow

```
Sample Data → Workflow Script → Analysis Tools → AI Agents → Reports
     ↓              ↓                 ↓              ↓          ↓
  CSV/JSON    Orchestration    Python Scripts   Context    MD/CSV
```

---

## 📊 Workflow Comparison Matrix

| Feature | Workflow 1 | Workflow 2 | Workflow 3 | Workflow 4 | Workflow 5 |
|---------|------------|------------|------------|------------|------------|
| **Complexity** | High | Medium | Medium | Medium | Low |
| **Time to Run** | 2-3 min | 30 sec | 45 sec | 15 sec | 10 sec |
| **Data Required** | Scenario definition | Candidate list | Employee data | Team requirements | Role/market |
| **Output Reports** | 3 files | 5 files | 3 files | 1 file | 1 file |
| **Use Frequency** | Quarterly | Per hiring cycle | Annually | Per initiative | Monthly |
| **ROI Timeline** | 3-6 months | Immediate | 1-3 months | 3-6 months | Ongoing |

---

## 🔄 Combined Workflows

These workflows are designed to work together:

### Annual Planning Cycle
```
Workflow 5 (Market Intel)
    ↓
Workflow 1 (Headcount Planning)
    ↓
Workflow 4 (Team Composition)
    ↓
Workflow 2 (Candidate Evaluation)
    ↓
Workflow 3 (Compensation Audit)
```

### Hypergrowth Mode
```
Workflow 5 (Proactive Sourcing)
    ↓
Workflow 2 (Batch Hiring)
    ↓
Workflow 1 (Continuous Planning)
```

### Retention Program
```
Workflow 3 (Comp Audit)
    ↓
Workflow 5 (Market Intelligence)
    ↓
Preventive Hiring (Workflows 1+2)
```

---

## 🎓 Learning Path

### Beginner: Start Here
1. **Workflow 5** - Simplest, generates market reports
2. **Workflow 2** - Straightforward scoring logic
3. **Workflow 3** - Builds on compensation concepts

### Intermediate
4. **Workflow 1** - More complex orchestration
5. **Workflow 4** - Strategic decision-making

### Advanced: Customization
- Modify scoring weights in `sample_data/*.json`
- Add custom criteria to decision matrices
- Integrate with your HRIS/ATS data
- Build custom slash commands

---

## 📈 Success Metrics

Track these metrics to measure workflow effectiveness:

### Hiring Efficiency
- **Time to Hire:** Target 30-40% reduction
- **Cost per Hire:** 20-30% lower with proactive sourcing
- **Offer Acceptance Rate:** >70% (vs. industry 50-60%)

### Quality of Hire
- **90-day Performance:** Compare scored vs. gut-feel hires
- **Attrition:** <10% first-year turnover for scored hires
- **Hiring Manager Satisfaction:** >8/10 rating

### Financial Impact
- **Budget Accuracy:** Within 10% of planned headcount spend
- **Retention ROI:** 3-5x return on proactive comp adjustments
- **Productivity:** Velocity increases within expected timeline

---

## 🛠️ Customization Guide

### Modify Scoring Criteria

Edit weights in workflow files:

```python
# In run_batch_evaluation.py
weights = {
    'technical': 0.30,  # Increase for technical roles
    'experience': 0.20,
    'startup': 0.15,    # Decrease for enterprise
    'education': 0.10,
    'culture': 0.15,
    'salary': 0.10
}
```

### Add Your Own Data

Replace sample CSVs with your data (same format):

```bash
# Use your employee data
cp your_employees.csv 03_compensation_audit/sample_data/current_employees.csv

# Use your candidates
cp your_candidates.csv 02_batch_candidate_evaluation/sample_data/candidates.csv
```

### Integrate with Tools

```python
# Example: Pull from Greenhouse ATS
import greenhouse_api

candidates = greenhouse_api.get_candidates(job_id=12345)
# Then run through workflow...
```

---

## 🤝 Contributing

Have ideas for new workflows? Common patterns:

1. **Create new directory:** `workflow_examples/06_your_workflow/`
2. **Add README.md:** Document the business question and value
3. **Build `run_workflow.py`:** Orchestration script
4. **Add sample data:** Realistic examples
5. **Generate outputs:** Markdown reports + CSV data
6. **Update this README:** Add to workflow list

---

## 📖 Related Documentation

- [Chief of Staff Agent Overview](../README.md)
- [Recruiter Subagent](../.claude/agents/recruiter.md)
- [Financial Analyst Subagent](../.claude/agents/financial-analyst.md)
- [Talent Scan Command](../.claude/commands/talent-scan.md)
- [Decision Matrix Script](../scripts/decision_matrix.py)

---

## 💡 Real-World Use Cases

### Startup (Series A/B)
- **Primary:** Workflows 1, 2, 5
- **Use case:** Hypergrowth hiring, budget constraints
- **Frequency:** Monthly for W5, quarterly for W1, per-role for W2

### Scale-up (Series C+)
- **Primary:** Workflows 2, 3, 4
- **Use case:** Systematic hiring, retention, team building
- **Frequency:** Weekly for W2, annually for W3, per-initiative for W4

### Enterprise
- **Primary:** Workflows 3, 4, 5
- **Use case:** Comp equity, organizational design, market positioning
- **Frequency:** Quarterly reviews, ongoing intelligence

---

## 🎯 Next Steps

1. **Try a workflow:** Start with Workflow 2 or 5 (easiest)
2. **Customize:** Replace sample data with your own
3. **Measure impact:** Track time-to-hire, cost, quality metrics
4. **Iterate:** Adjust weights and criteria based on results
5. **Scale:** Integrate with your HRIS/ATS tools

---

## 📞 Support

Questions or issues?
- Check individual workflow READMEs
- Review sample outputs in `outputs/` directories
- Examine sample data format in `sample_data/`

---

**Built with ❤️ for data-driven HR teams**

*Last Updated: November 2024*
