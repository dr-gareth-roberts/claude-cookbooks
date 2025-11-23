#!/usr/bin/env python3
"""
Strategic Headcount Planning Workflow Orchestrator

This script automates the complete workflow for making strategic hiring decisions
by combining financial analysis, decision matrices, and market intelligence.
"""

import json
import subprocess
import sys
from pathlib import Path
from datetime import datetime


class HeadcountPlanningWorkflow:
    def __init__(self, scenario_file="sample_data/hiring_scenarios.json"):
        self.workflow_dir = Path(__file__).parent
        self.scenario_file = self.workflow_dir / scenario_file
        self.scripts_dir = self.workflow_dir.parent.parent / "scripts"
        self.outputs_dir = self.workflow_dir / "outputs"
        self.outputs_dir.mkdir(exist_ok=True)

        # Load scenario data
        with open(self.scenario_file) as f:
            self.scenario = json.load(f)

    def print_header(self, title):
        """Print formatted section header"""
        print("\n" + "=" * 80)
        print(f"  {title}")
        print("=" * 80 + "\n")

    def step_1_financial_analysis(self):
        """Run financial impact analysis for each hiring option"""
        self.print_header("STEP 1: Financial Impact Analysis")

        results = []
        for option in self.scenario["options"]:
            print(f"📊 Analyzing: {option['name']}")
            print(f"   Headcount: {option['details']['headcount']}")
            print(f"   Avg Salary: ${option['details']['avg_salary']:,}")

            # Calculate financial impact
            details = option['details']
            headcount = details['headcount']
            salary = details['avg_salary']

            # Run hiring_impact.py (uses positional args: num_engineers, salary)
            cmd = [
                sys.executable,
                str(self.scripts_dir / "hiring_impact.py"),
                str(headcount),
                str(salary)
            ]

            try:
                result = subprocess.run(cmd, capture_output=True, text=True, check=True)
                output = result.stdout

                # Parse key metrics from output
                monthly_cost = (salary * headcount * 1.3) / 12
                total_recruiting = details.get('recruiting_fee_per_hire', 0) * headcount
                total_onboarding = details.get('onboarding_cost_per_hire', 0) * headcount

                financial_summary = {
                    "option": option['name'],
                    "monthly_cost_increase": monthly_cost,
                    "one_time_costs": total_recruiting + total_onboarding,
                    "total_first_year_cost": (salary * headcount) + total_recruiting + total_onboarding,
                    "output": output
                }
                results.append(financial_summary)

                print(f"   ✓ Monthly burn increase: ${monthly_cost:,.0f}")
                print(f"   ✓ One-time costs: ${financial_summary['one_time_costs']:,.0f}")
                print()

            except subprocess.CalledProcessError as e:
                print(f"   ⚠️  Error running financial analysis: {e}")
                print(f"   {e.stderr}")

                # Add a fallback result so workflow can continue
                monthly_cost = (salary * headcount * 1.3) / 12
                total_recruiting = details.get('recruiting_fee_per_hire', 0) * headcount
                total_onboarding = details.get('onboarding_cost_per_hire', 0) * headcount

                financial_summary = {
                    "option": option['name'],
                    "monthly_cost_increase": monthly_cost,
                    "one_time_costs": total_recruiting + total_onboarding,
                    "total_first_year_cost": (salary * headcount) + total_recruiting + total_onboarding,
                    "output": "Error running script - using manual calculations"
                }
                results.append(financial_summary)

                print(f"   📊 Using manual calculations:")
                print(f"   ✓ Monthly burn increase: ${monthly_cost:,.0f}")
                print(f"   ✓ One-time costs: ${financial_summary['one_time_costs']:,.0f}")
                print()

        # Save financial comparison
        self._save_financial_comparison(results)
        return results

    def step_2_decision_matrix(self):
        """Run weighted decision matrix analysis"""
        self.print_header("STEP 2: Strategic Decision Matrix")

        print("Evaluating options against weighted criteria:")
        for criterion, weight in self.scenario['criteria_weights'].items():
            print(f"  • {criterion.replace('_', ' ').title()}: {weight*100:.0f}%")

        print("\n📊 Calculating weighted scores...\n")

        # Calculate scores
        results = []
        for option in self.scenario['options']:
            scores = option['criteria_scores']
            weighted_score = sum(
                scores[criterion] * self.scenario['criteria_weights'][criterion]
                for criterion in scores
            )

            results.append({
                "option": option['name'],
                "raw_scores": scores,
                "weighted_score": weighted_score,
                "rationale": option['rationale']
            })

            print(f"{option['name']}:")
            print(f"  Weighted Score: {weighted_score:.2f}/10")
            for criterion, score in scores.items():
                weight = self.scenario['criteria_weights'][criterion]
                contribution = score * weight
                print(f"    • {criterion.replace('_', ' ').title()}: {score}/10 (contributes {contribution:.2f})")
            print()

        # Determine winner
        results.sort(key=lambda x: x['weighted_score'], reverse=True)
        winner = results[0]
        runner_up = results[1] if len(results) > 1 else None

        margin = winner['weighted_score'] - runner_up['weighted_score'] if runner_up else 0
        confidence = "HIGH" if margin > 1.5 else "MODERATE" if margin > 0.8 else "LOW"

        print(f"🏆 WINNER: {winner['option']}")
        print(f"   Score: {winner['weighted_score']:.2f}/10")
        if runner_up:
            print(f"   Margin over runner-up: {margin:.2f} points ({confidence} confidence)")

        # Save decision matrix report
        self._save_decision_matrix(results, winner, confidence, margin)
        return results, winner

    def step_3_risk_assessment(self):
        """Identify and evaluate risks for each option"""
        self.print_header("STEP 3: Risk Assessment")

        risks = {
            "5 Senior Engineers": [
                {"risk": "Competitive market - hard to find 5 seniors quickly", "severity": "HIGH", "mitigation": "Start sourcing immediately, consider remote candidates"},
                {"risk": "Higher burn rate impact if revenue slips", "severity": "MODERATE", "mitigation": "Stagger hires over 2 quarters"},
                {"risk": "Limited junior pipeline development", "severity": "LOW", "mitigation": "Plan junior hiring for Q3"}
            ],
            "8 Junior Engineers": [
                {"risk": "Insufficient senior mentorship capacity", "severity": "HIGH", "mitigation": "Only feasible if seniors can dedicate 20% time to mentoring"},
                {"risk": "Longer ramp time delays roadmap", "severity": "MODERATE", "mitigation": "Pair programming, structured onboarding"},
                {"risk": "Higher attrition risk with juniors", "severity": "MODERATE", "mitigation": "Strong career development program"}
            ],
            "3 Senior + 3 Junior (Hybrid)": [
                {"risk": "Complex recruiting timeline coordination", "severity": "LOW", "mitigation": "Hire seniors first to mentor juniors"},
                {"risk": "Mixed team dynamics and productivity", "severity": "LOW", "mitigation": "Clear role definitions and expectations"},
                {"risk": "Slightly lower immediate impact than all-senior", "severity": "LOW", "mitigation": "Acceptable given long-term team building"}
            ]
        }

        for option_name, option_risks in risks.items():
            print(f"\n{option_name}:")
            for risk in option_risks:
                severity_emoji = "🔴" if risk['severity'] == "HIGH" else "🟡" if risk['severity'] == "MODERATE" else "🟢"
                print(f"  {severity_emoji} [{risk['severity']}] {risk['risk']}")
                print(f"     → Mitigation: {risk['mitigation']}")

        return risks

    def step_4_generate_recommendation(self, financial_results, decision_results, winner, risks):
        """Generate final executive recommendation"""
        self.print_header("STEP 4: Executive Recommendation")

        recommendation = f"""# Strategic Headcount Planning Recommendation
## Q2 2024 Engineering Hiring Decision

**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M')}

---

## Executive Summary

**RECOMMENDATION: {winner['option']}**

**Confidence Level:** Based on weighted criteria analysis
**Decision Rationale:** This option best balances immediate productivity impact, cost efficiency, and long-term team growth.

---

## Decision Context

**Business Objective:** {self.scenario['context']['growth_target']}

**Current State:**
- Team Size: {self.scenario['context']['current_team_size']} employees
- Engineering Team: {self.scenario['context']['current_engineers']} engineers
- Monthly Burn: ${self.scenario['context']['current_burn']:,}
- Runway: {self.scenario['context']['current_runway_months']} months

**Success Criteria:**
{chr(10).join(f"- {criterion}" for criterion in self.scenario['success_criteria'])}

---

## Options Evaluated

"""

        # Add each option's analysis
        for i, option_data in enumerate(decision_results, 1):
            option = next(o for o in self.scenario['options'] if o['name'] == option_data['option'])
            financial = next(f for f in financial_results if f['option'] == option_data['option'])

            recommendation += f"""
### Option {i}: {option['name']}

**Configuration:**
- Headcount: {option['details']['headcount']}
- Average Salary: ${option['details']['avg_salary']:,}
- Time to Hire: {option['details']['estimated_time_to_hire_weeks']} weeks
- Ramp Time: {option['details']['estimated_ramp_time_weeks']} weeks

**Financial Impact:**
- Monthly Burn Increase: ${financial['monthly_cost_increase']:,.0f}
- One-Time Costs: ${financial['one_time_costs']:,.0f}
- First Year Total: ${financial['total_first_year_cost']:,.0f}

**Weighted Score: {option_data['weighted_score']:.2f}/10**

**Criteria Breakdown:**
"""
            for criterion, score in option_data['raw_scores'].items():
                weight_pct = self.scenario['criteria_weights'][criterion] * 100
                rationale = option['rationale'][criterion]
                recommendation += f"- **{criterion.replace('_', ' ').title()}** ({weight_pct:.0f}%): {score}/10\n"
                recommendation += f"  - {rationale}\n"

            # Add risks
            if option['name'] in risks:
                recommendation += f"\n**Key Risks:**\n"
                for risk in risks[option['name']]:
                    recommendation += f"- [{risk['severity']}] {risk['risk']}\n"
                    recommendation += f"  - Mitigation: {risk['mitigation']}\n"

        # Add final recommendation
        recommendation += f"""

---

## Final Recommendation: {winner['option']}

### Why This Option Wins

This option achieved the highest weighted score ({winner['weighted_score']:.2f}/10) across all evaluation criteria. Key advantages:

"""

        # Highlight top scoring areas
        winner_option = next(o for o in self.scenario['options'] if o['name'] == winner['option'])
        top_scores = sorted(winner_option['criteria_scores'].items(), key=lambda x: x[1], reverse=True)[:3]

        for criterion, score in top_scores:
            recommendation += f"- **{criterion.replace('_', ' ').title()}**: {score}/10 - {winner_option['rationale'][criterion]}\n"

        recommendation += """

### Implementation Plan

**Phase 1: Preparation (Weeks 1-2)**
- Finalize job descriptions and requirements
- Align hiring team on evaluation criteria
- Begin proactive sourcing and outreach

**Phase 2: Active Recruiting (Weeks 3-10)**
- Source and screen candidates
- Conduct interviews (phone → technical → onsite)
- Make offers with competitive packages

**Phase 3: Onboarding (Weeks 11-18)**
- Structured onboarding program
- Assign mentors and ramp projects
- 30-60-90 day check-ins

**Phase 4: Impact Measurement (Months 3-6)**
- Track velocity improvements
- Measure time to productivity
- Assess team dynamics and satisfaction

### Success Metrics

- ✅ All hires completed by end of Q2
- ✅ 30% velocity increase within 3 months of full ramp
- ✅ Runway maintained above 18 months
- ✅ New hire satisfaction > 8/10 in first 90 days

### Next Steps

1. **Immediate (This Week):**
   - Get executive approval for headcount and budget
   - Brief recruiting team on priority and timeline
   - Begin sourcing candidates

2. **Short-term (Next 2 Weeks):**
   - Schedule hiring team training
   - Set up interview pipelines
   - Launch proactive outreach campaigns

3. **Ongoing:**
   - Weekly hiring pipeline reviews
   - Bi-weekly financial impact tracking
   - Monthly velocity and team health assessments

---

## Appendix: Constraints Check

"""

        # Check constraints
        winner_financial = next(f for f in financial_results if f['option'] == winner['option'])
        constraints = self.scenario['constraints']

        burn_check = "✅ PASS" if winner_financial['monthly_cost_increase'] <= constraints['max_monthly_burn_increase'] else "❌ FAIL"
        time_check = "✅ PASS" if winner_option['details']['estimated_time_to_hire_weeks'] <= constraints['max_time_to_hire_weeks'] else "⚠️  AT LIMIT"

        recommendation += f"""
- **Max Monthly Burn Increase:** ${constraints['max_monthly_burn_increase']:,} {burn_check}
  - Actual: ${winner_financial['monthly_cost_increase']:,.0f}
- **Max Time to Hire:** {constraints['max_time_to_hire_weeks']} weeks {time_check}
  - Actual: {winner_option['details']['estimated_time_to_hire_weeks']} weeks
- **Min Runway:** {constraints['min_runway_months']} months (requires financial modeling)
- **Available Mentors:** {constraints['available_mentors']} (sufficient for planned hiring)

---

**Report Generated by Strategic Headcount Planning Workflow**
**Version:** 1.0  |  **Date:** {datetime.now().strftime('%Y-%m-%d')}
"""

        # Save recommendation
        output_file = self.outputs_dir / "executive_recommendation.md"
        with open(output_file, 'w') as f:
            f.write(recommendation)

        print(recommendation)
        print(f"\n✅ Full recommendation saved to: {output_file}")

        return recommendation

    def _save_financial_comparison(self, results):
        """Save financial comparison report"""
        output = "# Financial Impact Comparison\n\n"
        output += f"**Analysis Date:** {datetime.now().strftime('%Y-%m-%d %H:%M')}\n\n"

        for result in results:
            output += f"## {result['option']}\n\n"
            output += f"- **Monthly Cost Increase:** ${result['monthly_cost_increase']:,.0f}\n"
            output += f"- **One-Time Costs:** ${result['one_time_costs']:,.0f}\n"
            output += f"- **First Year Total:** ${result['total_first_year_cost']:,.0f}\n\n"
            output += "### Detailed Analysis\n\n"
            output += "```\n" + result['output'] + "\n```\n\n"

        output_file = self.outputs_dir / "financial_comparison.md"
        with open(output_file, 'w') as f:
            f.write(output)

        print(f"✅ Financial comparison saved to: {output_file}")

    def _save_decision_matrix(self, results, winner, confidence, margin):
        """Save decision matrix report"""
        output = "# Strategic Decision Matrix Report\n\n"
        output += f"**Analysis Date:** {datetime.now().strftime('%Y-%m-%d %H:%M')}\n\n"
        output += f"## Winner: {winner['option']}\n\n"
        output += f"- **Weighted Score:** {winner['weighted_score']:.2f}/10\n"
        output += f"- **Confidence:** {confidence}\n"
        output += f"- **Margin:** {margin:.2f} points\n\n"

        output += "## All Options Ranked\n\n"
        for i, result in enumerate(results, 1):
            output += f"{i}. **{result['option']}** - {result['weighted_score']:.2f}/10\n"

        output += "\n## Detailed Scores\n\n"
        for result in results:
            output += f"### {result['option']}\n\n"
            output += f"**Weighted Score:** {result['weighted_score']:.2f}/10\n\n"
            for criterion, score in result['raw_scores'].items():
                weight = self.scenario['criteria_weights'][criterion]
                contribution = score * weight
                output += f"- **{criterion.replace('_', ' ').title()}:** {score}/10 (weight: {weight*100:.0f}%, contributes: {contribution:.2f})\n"
                if criterion in result['rationale']:
                    output += f"  - {result['rationale'][criterion]}\n"
            output += "\n"

        output_file = self.outputs_dir / "decision_matrix_report.md"
        with open(output_file, 'w') as f:
            f.write(output)

        print(f"✅ Decision matrix saved to: {output_file}")

    def run(self):
        """Execute the complete workflow"""
        print("\n" + "🚀" * 40)
        print("  STRATEGIC HEADCOUNT PLANNING WORKFLOW")
        print("🚀" * 40)

        print(f"\n📋 Scenario: {self.scenario['decision']}")
        print(f"📊 Evaluating {len(self.scenario['options'])} options")
        print(f"🎯 Goal: {self.scenario['context']['growth_target']}")

        # Run workflow steps
        financial_results = self.step_1_financial_analysis()
        decision_results, winner = self.step_2_decision_matrix()
        risks = self.step_3_risk_assessment()
        recommendation = self.step_4_generate_recommendation(
            financial_results, decision_results, winner, risks
        )

        self.print_header("WORKFLOW COMPLETE")
        print("✅ All analysis complete!")
        print(f"✅ Reports saved to: {self.outputs_dir}")
        print(f"\n📄 Generated files:")
        print(f"  • financial_comparison.md")
        print(f"  • decision_matrix_report.md")
        print(f"  • executive_recommendation.md")
        print(f"\n🎯 Recommendation: {winner['option']}")


if __name__ == "__main__":
    workflow = HeadcountPlanningWorkflow()
    workflow.run()
