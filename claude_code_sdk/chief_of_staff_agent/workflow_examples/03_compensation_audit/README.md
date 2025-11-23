# Workflow 3: Competitive Compensation Audit & Market Alignment

## Overview
**Business Question:** "Are we at risk of losing talent due to below-market compensation?"

This workflow helps companies proactively identify compensation gaps before they lead to employee attrition. It compares current employee salaries against market benchmarks and calculates the cost of bringing compensation up to market rates.

## Scenario
TechStart Inc. hasn't done a comprehensive compensation review in 18 months. The talent market has heated up significantly, with several competitors raising large rounds and increasing salaries. The Head of People wants to:

1. Identify which employees are significantly below market
2. Assess flight risk for underpaid high performers
3. Calculate the budget needed to bring everyone to market rates
4. Prioritize compensation adjustments

## Why This Matters

**Cost of Losing One Engineer:**
- Recruiting fee: ~$30,000 (15% of salary)
- Lost productivity: 3-6 months
- Training/onboarding new hire: $5,000+ and 3 months ramp
- **Total cost: $100,000+**

Proactive compensation adjustments typically cost far less than turnover.

## Workflow Steps

### Step 1: Gather Current Compensation Data
Extract from your HRIS:
- Employee name and role
- Current salary and equity
- Years at company
- Last raise date
- Performance rating

### Step 2: Collect Market Benchmark Data
Sources:
- `hiring_costs.csv` (baseline data)
- Salary surveys (Radford, Pave, Option Impact)
- Recent job postings
- Recruiter intelligence

### Step 3: Run Compensation Gap Analysis
```bash
python run_comp_audit.py --employees sample_data/current_employees.csv --benchmarks ../../financial_data/hiring_costs.csv
```

### Step 4: Identify Flight Risks
The analysis flags employees who are:
- >15% below market (HIGH flight risk)
- >10% below market (MODERATE flight risk)
- High performers below market
- Haven't received raise in 12+ months

### Step 5: Calculate Budget Impact
Model the cost of retention adjustments:
- Bring all employees to market (100th percentile)
- Bring high performers to market (targeted approach)
- Phased approach over 2 quarters

### Step 6: Generate Executive Recommendation
Present a retention strategy with prioritized list of adjustments.

## Running the Workflow

### Quick Start
```bash
cd workflow_examples/03_compensation_audit
python run_comp_audit.py
```

### Custom Data
Replace `sample_data/current_employees.csv` with your team data and update benchmark sources.

## Output
- `outputs/compensation_gaps.csv` - Gap analysis for all employees
- `outputs/flight_risk_report.md` - High-risk employees requiring immediate action
- `outputs/retention_strategy.md` - Budget and prioritized adjustment plan
- `outputs/market_comparison.md` - Market trends and competitive positioning

## Key Insights

✅ **Use this workflow when:**
- Annual compensation review cycle
- After competitors raise funding
- Seeing increased voluntary attrition
- Market salary inflation detected
- Planning annual budget

❌ **Not suitable for:**
- New hire offer decisions (use Workflow 2)
- Performance-based raises (different framework)
- Equity refresh programs (requires separate analysis)

## Success Metrics
- **Attrition Reduction:** Track voluntary turnover after adjustments
- **Retention ROI:** Cost of raises vs. cost of replacement hires
- **Employee Satisfaction:** Survey results on compensation fairness
- **Time to Market:** Close compensation gaps within 1-2 quarters

## Compensation Philosophy

This workflow assumes a **market-competitive** philosophy:
- Target: 50th percentile (market median)
- High performers: 65th-75th percentile
- Critical roles: 75th percentile+

Adjust thresholds based on your company's compensation strategy.

## Risk Mitigation

**If budget is constrained:**
1. Prioritize high performers and critical roles
2. Stagger adjustments over 2-3 quarters
3. Use equity refreshes to supplement cash
4. Communicate transparent timeline to employees

**Communication Strategy:**
- Be transparent about market calibration
- Explain how decisions were made
- Set expectations for future review cycles
- Individual conversations for significant adjustments

## Related Workflows
- **Workflow 1:** Headcount Planning (budget for market adjustments)
- **Workflow 2:** Candidate Evaluation (ensure new hire offers don't create inequities)
- **Workflow 5:** Market Intelligence (ongoing salary tracking)
