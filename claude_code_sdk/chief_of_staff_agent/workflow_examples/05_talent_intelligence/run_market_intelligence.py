#!/usr/bin/env python3
"""
Talent Market Intelligence Workflow

Generates market intelligence reports to inform proactive sourcing strategies.
"""

from pathlib import Path
from datetime import datetime
import random


# Simulated market data (in real workflow, would fetch from APIs/surveys)
MARKET_DATA = {
    "Senior Backend Engineer": {
        "roles_open": 1250,
        "avg_salary_2024": 210000,
        "avg_salary_2023": 195000,
        "time_to_fill_days": 52,
        "offer_acceptance_rate": 0.58,
        "top_skills": ["Python", "Go", "Kubernetes", "AWS", "System Design"],
        "top_companies_hiring": ["Meta", "Google", "Stripe", "Airbnb", "Databricks"],
        "shortage_level": "HIGH"
    },
    "ML Engineer": {
        "roles_open": 850,
        "avg_salary_2024": 225000,
        "avg_salary_2023": 205000,
        "time_to_fill_days": 58,
        "offer_acceptance_rate": 0.52,
        "top_skills": ["PyTorch", "TensorFlow", "Python", "MLOps", "Statistics"],
        "top_companies_hiring": ["OpenAI", "Anthropic", "Google", "Meta", "Scale AI"],
        "shortage_level": "CRITICAL"
    },
    "Frontend Engineer": {
        "roles_open": 920,
        "avg_salary_2024": 195000,
        "avg_salary_2023": 185000,
        "time_to_fill_days": 45,
        "offer_acceptance_rate": 0.62,
        "top_skills": ["React", "TypeScript", "Next.js", "CSS", "Performance"],
        "top_companies_hiring": ["Vercel", "Airbnb", "Stripe", "Shopify", "Linear"],
        "shortage_level": "MODERATE"
    }
}


class TalentMarketIntelligence:
    def __init__(self):
        self.workflow_dir = Path(__file__).parent
        self.outputs_dir = self.workflow_dir / "outputs"
        self.outputs_dir.mkdir(exist_ok=True)

    def print_header(self, title):
        print("\n" + "=" * 80)
        print(f"  {title}")
        print("=" * 80 + "\n")

    def generate_market_report(self, role="Senior Backend Engineer"):
        """Generate comprehensive market intelligence report"""
        self.print_header(f"Market Intelligence: {role}")

        if role not in MARKET_DATA:
            print(f"⚠️  No market data available for {role}")
            return None

        data = MARKET_DATA[role]

        # Calculate trends
        salary_growth = ((data['avg_salary_2024'] - data['avg_salary_2023']) / data['avg_salary_2023']) * 100

        print(f"📊 Market Overview:")
        print(f"   Open Positions: {data['roles_open']:,}")
        print(f"   Shortage Level: {data['shortage_level']}")
        print(f"   Avg Time to Fill: {data['time_to_fill_days']} days")
        print(f"   Offer Acceptance: {data['offer_acceptance_rate']*100:.0f}%")
        print()

        print(f"💰 Compensation Trends:")
        print(f"   2024 Average: ${data['avg_salary_2024']:,}")
        print(f"   2023 Average: ${data['avg_salary_2023']:,}")
        print(f"   YoY Growth: +{salary_growth:.1f}%")
        print()

        print(f"🔧 Top Skills:")
        for skill in data['top_skills']:
            print(f"   • {skill}")
        print()

        print(f"🏢 Top Hiring Companies:")
        for company in data['top_companies_hiring']:
            print(f"   • {company}")
        print()

        # Generate detailed report
        output = f"""# Talent Market Intelligence Report: {role}
**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M')}
**Market Assessment:** {data['shortage_level']} Shortage

---

## Market Overview

**Supply & Demand:**
- Open Positions (SF Bay Area): {data['roles_open']:,}
- Shortage Level: **{data['shortage_level']}**
- Competition Intensity: {"EXTREME" if data['shortage_level'] == "CRITICAL" else "HIGH" if data['shortage_level'] == "HIGH" else "MODERATE"}

**Hiring Metrics:**
- Average Time to Fill: {data['time_to_fill_days']} days
- Offer Acceptance Rate: {data['offer_acceptance_rate']*100:.0f}%
- Candidate-to-Offer Ratio: Approximately 15:1

---

## Compensation Trends

**Salary Data (SF Bay Area):**
- **2024 Average:** ${data['avg_salary_2024']:,}
- **2023 Average:** ${data['avg_salary_2023']:,}
- **Year-over-Year Growth:** +{salary_growth:.1f}%
- **Projected 2025:** ${int(data['avg_salary_2024'] * 1.08):,} (+8% estimated)

**Compensation Breakdown:**
- Base Salary: ${data['avg_salary_2024']:,}
- Equity (typical): 0.15-0.25% for startups
- Signing Bonus: $20,000-$50,000 (competitive offers)
- Annual Bonus: 10-20% of base

**Recommendation:**
To compete effectively, target **75th percentile** (${int(data['avg_salary_2024'] * 1.15):,}) for top candidates.

---

## Required Skills & Experience

**Technical Skills (Must-Have):**
"""

        for skill in data['top_skills'][:3]:
            output += f"- {skill}\n"

        output += f"\n**Technical Skills (Nice-to-Have):**\n"
        for skill in data['top_skills'][3:]:
            output += f"- {skill}\n"

        output += f"""
**Experience Level:**
- Minimum: 5 years for senior roles
- Ideal: 7-10 years with startup experience
- Leadership: Experience mentoring 2-3 engineers

---

## Competitive Landscape

**Companies Actively Hiring:**
"""

        for i, company in enumerate(data['top_companies_hiring'], 1):
            output += f"{i}. **{company}** - "
            if i == 1:
                output += "Most aggressive, highest comp\n"
            elif i == 2:
                output += "Strong brand, competitive offers\n"
            else:
                output += "Active recruiting\n"

        output += f"""
**Your Competitive Position:**
- ⚠️  If offering below ${int(data['avg_salary_2024'] * 0.90):,}: Will lose to competitors
- ✅ If offering ${int(data['avg_salary_2024'] * 0.95):,}-${int(data['avg_salary_2024'] * 1.05):,}: Competitive
- 🏆 If offering above ${int(data['avg_salary_2024'] * 1.10):,}: Strong position

---

## Proactive Sourcing Strategy

### Immediate Actions (This Week)

1. **Build Warm Pipeline**
   - Identify 20-30 passive candidates
   - Initiate relationship building (no active recruiting)
   - Attend 1-2 relevant meetups/conferences

2. **Optimize Job Descriptions**
   - Emphasize top skills: {', '.join(data['top_skills'][:3])}
   - Highlight unique selling points (culture, impact, growth)
   - Transparent salary ranges

3. **Competitive Offers**
   - Prepare offer template at 75th percentile
   - Equity structure ready
   - Fast decision timeline (3-5 days)

### Ongoing (Monthly)

1. **GitHub Scouting**
   - Monitor {data['top_skills'][0]} and {data['top_skills'][1]} projects
   - Engage with contributors via issues/PRs

2. **Referral Program**
   - $5,000-$10,000 bonus for {role} referrals
   - Monthly referral leaderboard

3. **Content Marketing**
   - Technical blog posts on {data['top_skills'][0]}
   - Engineering culture content
   - Open-source contributions

### Long-term (Quarterly)

1. **University Relations**
   - Target schools with strong {data['top_skills'][0]} programs
   - Internship-to-hire pipeline

2. **Conference Presence**
   - Sponsor 2-3 major conferences
   - Speaker slots for engineering team

---

## Risk Mitigation

**Market Risks:**
- ⚠️  **High**: Salary inflation continuing at {salary_growth:.0f}%+ annually
- ⚠️  **High**: Increased competition from funded startups
- 🟡 **Moderate**: Long time-to-fill ({data['time_to_fill_days']} days average)
- 🟢 **Low**: Candidate quality (sufficient qualified candidates exist)

**Mitigation Strategies:**
1. **Build pipeline NOW** before market gets more competitive
2. **Move fast** on strong candidates (< 2 week decision)
3. **Emphasize non-comp** factors (mission, impact, growth)
4. **Consider remote** to expand talent pool

---

## Success Metrics

Track these metrics monthly:

- **Pipeline Health:** 15-20 warm candidates per open role
- **Time to Hire:** Target <35 days (vs. market {data['time_to_fill_days']})
- **Offer Acceptance:** Target >70% (vs. market {data['offer_acceptance_rate']*100:.0f}%)
- **Source Mix:** >40% from proactive pipeline vs. applicants
- **Cost per Hire:** <$25,000 (vs. agency $35,000+)

---

## Recommended Next Steps

1. **This Week:**
   - Approve competitive salary range (${int(data['avg_salary_2024'] * 0.95):,}-${int(data['avg_salary_2024'] * 1.10):,})
   - Assign recruiting capacity for proactive sourcing
   - Kickoff GitHub scouting program

2. **This Month:**
   - Build pipeline of 20+ warm candidates
   - Attend 2 relevant meetups/events
   - Launch referral campaign

3. **This Quarter:**
   - Execute 2-3 sourcing campaigns
   - Measure and optimize conversion rates
   - Build employer brand content

---

**Report Generated by Talent Market Intelligence Workflow**
**Version:** 1.0  |  **Date:** {datetime.now().strftime('%Y-%m-%d')}
"""

        output_file = self.outputs_dir / f"market_intelligence_{role.replace(' ', '_').lower()}.md"
        with open(output_file, 'w') as f:
            f.write(output)

        print(f"✅ Market intelligence report saved to: {output_file}")
        return output_file

    def run(self, role="Senior Backend Engineer"):
        """Execute the workflow"""
        print("\n" + "🔍" * 40)
        print("  TALENT MARKET INTELLIGENCE WORKFLOW")
        print("🔍" * 40)

        self.generate_market_report(role)

        self.print_header("WORKFLOW COMPLETE")
        print("✅ Market intelligence report generated!")
        print(f"✅ Saved to: {self.outputs_dir}")
        print(f"\n💡 Use this intelligence to:")
        print("   • Build proactive candidate pipelines")
        print("   • Set competitive compensation")
        print("   • Optimize sourcing strategies")
        print("   • Track market trends monthly")


if __name__ == "__main__":
    import sys

    role = "Senior Backend Engineer"
    if len(sys.argv) > 1:
        role = " ".join(sys.argv[1:])

    workflow = TalentMarketIntelligence()
    workflow.run(role)
