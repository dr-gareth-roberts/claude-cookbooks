# Workflow 5: Talent Market Intelligence & Proactive Sourcing

## Overview
**Business Question:** "Our competitor just raised $50M - what roles will they hire, and how do we stay ahead?"

This workflow helps you build competitive advantage through proactive talent market intelligence, enabling you to source top candidates before your competitors flood the market.

## Scenario
A competitor in your space just announced major funding. Within weeks, they'll start aggressive hiring, driving up salaries and creating talent scarcity. You need to:

1. Predict which roles they'll target
2. Build a pipeline BEFORE market saturation
3. Monitor salary inflation trends
4. Maintain "warm" candidate relationships

## Why Proactive Sourcing Matters

**Speed to Hire:**
- Reactive recruiting: 45-60 days average
- Proactive pipeline: 15-30 days average
- **3-4x faster time to hire**

**Quality of Hire:**
- Reactive: Limited options, bidding wars
- Proactive: Access to passive candidates, better negotiating position

## Workflow Steps

### Step 1: Competitive Intelligence
Monitor market signals:
- Competitor funding announcements
- Job posting patterns
- Salary trend data
- LinkedIn hiring activity

### Step 2: Market Talent Scan
Use `/talent-scan` command or recruiter subagent to:
- Identify talent availability by role
- Track salary ranges
- Find passive candidates (GitHub, conferences)

### Step 3: Build Warm Pipeline
Proactive outreach:
- Informational coffee chats
- Conference networking
- GitHub/open-source community engagement
- Employee referrals

### Step 4: Rapid Evaluation
When roles open, use talent scorer to quickly evaluate pipeline:
```bash
python ../../scripts/talent_scorer.py --name "Candidate" --years 5 --tech-match 85 --startup
```

### Step 5: Budget Reservation
Reserve budget for opportunistic hires using hiring impact calculator.

### Step 6: Monthly Reporting
Track market trends, salary inflation, and pipeline health.

## Running the Workflow

### Market Research Example
```bash
cd workflow_examples/05_talent_intelligence
python run_market_intelligence.py --role "Senior Backend Engineer" --location "SF"
```

### Generate Intelligence Report
```bash
python generate_market_report.py
```

## Output
- `outputs/market_intelligence_report.md` - Competitive landscape analysis
- `outputs/salary_trends.csv` - Salary trend data by role
- `outputs/talent_pipeline.json` - Warm candidate pipeline
- `outputs/sourcing_strategy.md` - Monthly sourcing plan

## Key Insights

✅ **Use this workflow when:**
- Competitor funding announcements
- Market heating up (multiple companies hiring)
- Critical roles remain unfilled >30 days
- Planning hypergrowth phase
- Building specialized teams

❌ **Not suitable for:**
- Immediate hiring needs (use reactive recruiting)
- Budget-constrained environments
- Non-competitive markets

## Success Metrics
- **Time to Hire:** 30% reduction vs. reactive recruiting
- **Pipeline Quality:** >50% of hires from warm pipeline
- **Offer Acceptance Rate:** >70% (vs. industry 50-60%)
- **Cost per Hire:** 20% reduction (fewer agency fees)

## Proactive Sourcing Tactics

### 1. GitHub Scouting
- Monitor relevant open-source projects
- Identify active contributors
- Engage via code reviews and issues

### 2. Conference Presence
- Sponsor key conferences
- Host recruiting booths
- Speaker outreach

### 3. Content Marketing
- Technical blog posts
- Engineering culture content
- Podcast appearances

### 4. Employee Referrals
- Referral bonuses
- Referral competitions
- "Bring a friend" events

### 5. University Relations
- Campus recruiting
- Internship programs
- Hackathon sponsorships

## Monthly Intelligence Cycle

**Week 1:** Market monitoring and competitive intelligence
**Week 2:** Outreach and relationship building
**Week 3:** Pipeline evaluation and scoring
**Week 4:** Reporting and strategy adjustment

## Related Workflows
- **Workflow 1:** Headcount Planning (strategic hiring roadmap)
- **Workflow 2:** Candidate Evaluation (score pipeline candidates)
- **Workflow 3:** Compensation Audit (ensure competitive offers)
