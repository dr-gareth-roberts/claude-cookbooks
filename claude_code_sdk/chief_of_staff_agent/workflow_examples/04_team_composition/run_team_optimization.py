#!/usr/bin/env python3
"""
Team Composition Optimization Workflow

Helps determine optimal team structure for new product initiatives
by comparing hiring strategies and modeling financial/velocity tradeoffs.
"""

import json
from pathlib import Path
from datetime import datetime


# Sample team composition scenarios
PRODUCT_LAUNCH_SCENARIO = {
    "initiative": "AI-Powered Analytics Product Launch",
    "timeline_months": 6,
    "current_team_available": 3,  # can redeploy
    "required_roles": {
        "Backend Engineers": 2,
        "Frontend Engineers": 1,
        "ML Engineer": 1,
        "Product Manager": 1,
        "Designer": 1
    },
    "options": [
        {
            "name": "All New Hires",
            "description": "Hire all 6 roles as full-time employees",
            "team_composition": {
                "new_hires": 6,
                "redeployed": 0,
                "contractors": 0
            },
            "avg_salary": 180000,
            "time_to_hire_weeks": 10,
            "ramp_time_weeks": 8,
            "criteria_scores": {
                "cost": 5,
                "time_to_productivity": 6,
                "quality": 9,
                "knowledge_retention": 10,
                "flexibility": 7
            },
            "pros": [
                "Long-term team building",
                "Full knowledge retention",
                "Team cohesion and culture",
                "No disruption to existing products"
            ],
            "cons": [
                "Longest time to hire (10 weeks)",
                "Higher upfront recruiting costs",
                "Longest total ramp time",
                "Increased fixed costs"
            ]
        },
        {
            "name": "Redeploy + Hire Gaps",
            "description": "Redeploy 3 existing engineers, hire 3 critical roles",
            "team_composition": {
                "new_hires": 3,
                "redeployed": 3,
                "contractors": 0
            },
            "avg_salary": 180000,
            "time_to_hire_weeks": 8,
            "ramp_time_weeks": 4,
            "criteria_scores": {
                "cost": 8,
                "time_to_productivity": 8,
                "quality": 8,
                "knowledge_retention": 9,
                "flexibility": 6
            },
            "pros": [
                "Fastest time to productivity (existing team context)",
                "Lower recruiting costs (3 vs 6 hires)",
                "Proven culture fit (redeployed team)",
                "Better cross-product knowledge"
            ],
            "cons": [
                "Disrupts existing product roadmaps",
                "May need backfills eventually",
                "Limited fresh perspectives",
                "Dependency on existing team availability"
            ]
        },
        {
            "name": "Hybrid with Contractors",
            "description": "2 FTE core team + 4 contractors for speed",
            "team_composition": {
                "new_hires": 2,
                "redeployed": 0,
                "contractors": 4
            },
            "avg_salary": 150000,  # Contractors cost more per month but no long-term commitment
            "time_to_hire_weeks": 4,
            "ramp_time_weeks": 3,
            "criteria_scores": {
                "cost": 6,
                "time_to_productivity": 9,
                "quality": 7,
                "knowledge_retention": 5,
                "flexibility": 10
            },
            "pros": [
                "Fastest to assemble (contractors available quickly)",
                "Highest flexibility (scale up/down)",
                "Lower long-term fixed costs",
                "Test team composition before committing"
            ],
            "cons": [
                "Knowledge retention risk (contractors leave)",
                "Higher hourly rates",
                "Less cultural integration",
                "May need to convert to FTE later"
            ]
        }
    ],
    "criteria_weights": {
        "cost": 0.25,
        "time_to_productivity": 0.30,
        "quality": 0.20,
        "knowledge_retention": 0.15,
        "flexibility": 0.10
    },
    "constraints": {
        "max_budget_monthly": 120000,
        "must_launch_by_months": 6,
        "min_team_size": 4
    }
}


class TeamCompositionWorkflow:
    def __init__(self):
        self.workflow_dir = Path(__file__).parent
        self.outputs_dir = self.workflow_dir / "outputs"
        self.outputs_dir.mkdir(exist_ok=True)
        self.scenario = PRODUCT_LAUNCH_SCENARIO

    def print_header(self, title):
        print("\n" + "=" * 80)
        print(f"  {title}")
        print("=" * 80 + "\n")

    def analyze_options(self):
        """Analyze and score all team composition options"""
        self.print_header("Analyzing Team Composition Options")

        print(f"Initiative: {self.scenario['initiative']}")
        print(f"Timeline: {self.scenario['timeline_months']} months")
        print(f"Required Roles: {sum(self.scenario['required_roles'].values())}\n")

        results = []

        for option in self.scenario['options']:
            # Calculate weighted score
            weighted_score = sum(
                option['criteria_scores'][criterion] * self.scenario['criteria_weights'][criterion]
                for criterion in option['criteria_scores']
            )

            # Calculate costs
            team_size = option['team_composition']['new_hires'] + option['team_composition']['contractors']
            monthly_cost = (option['avg_salary'] / 12) * team_size * 1.3  # loaded cost

            results.append({
                'option': option,
                'weighted_score': weighted_score,
                'monthly_cost': monthly_cost,
                'total_time_weeks': option['time_to_hire_weeks'] + option['ramp_time_weeks']
            })

            print(f"📊 {option['name']}")
            print(f"   Score: {weighted_score:.2f}/10")
            print(f"   Monthly Cost: ${monthly_cost:,.0f}")
            print(f"   Total Time: {results[-1]['total_time_weeks']} weeks")
            print()

        # Sort by weighted score
        results.sort(key=lambda x: x['weighted_score'], reverse=True)
        winner = results[0]

        print(f"🏆 Recommended: {winner['option']['name']}")
        print(f"   Score: {winner['weighted_score']:.2f}/10")

        return results, winner

    def generate_analysis_report(self, results, winner):
        """Generate detailed analysis report"""
        self.print_header("Generating Analysis Report")

        output = f"""# Team Composition Optimization Analysis
**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M')}
**Initiative:** {self.scenario['initiative']}
**Timeline:** {self.scenario['timeline_months']} months

---

## Executive Summary

**Recommended Approach: {winner['option']['name']}**
**Weighted Score:** {winner['weighted_score']:.2f}/10
**Estimated Monthly Cost:** ${winner['monthly_cost']:,.0f}

---

## Required Team Structure

"""

        for role, count in self.scenario['required_roles'].items():
            output += f"- {role}: {count}\n"

        output += f"\n**Total Required:** {sum(self.scenario['required_roles'].values())} team members\n\n"

        output += "---\n\n## Options Evaluated\n\n"

        for i, result in enumerate(results, 1):
            option = result['option']
            output += f"### Option {i}: {option['name']}\n\n"
            output += f"**Description:** {option['description']}\n\n"
            output += f"**Team Composition:**\n"
            output += f"- New Hires: {option['team_composition']['new_hires']}\n"
            output += f"- Redeployed: {option['team_composition']['redeployed']}\n"
            output += f"- Contractors: {option['team_composition']['contractors']}\n\n"

            output += f"**Timeline:**\n"
            output += f"- Time to Hire: {option['time_to_hire_weeks']} weeks\n"
            output += f"- Ramp Time: {option['ramp_time_weeks']} weeks\n"
            output += f"- **Total:** {result['total_time_weeks']} weeks\n\n"

            output += f"**Financials:**\n"
            output += f"- Average Salary: ${option['avg_salary']:,.0f}\n"
            output += f"- Monthly Loaded Cost: ${result['monthly_cost']:,.0f}\n"
            output += f"- Annual Cost: ${result['monthly_cost'] * 12:,.0f}\n\n"

            output += f"**Weighted Score:** {result['weighted_score']:.2f}/10\n\n"

            output += f"**Pros:**\n"
            for pro in option['pros']:
                output += f"- ✅ {pro}\n"

            output += f"\n**Cons:**\n"
            for con in option['cons']:
                output += f"- ⚠️  {con}\n"

            output += "\n---\n\n"

        output += f"## Recommendation: {winner['option']['name']}\n\n"
        output += f"This option scored highest ({winner['weighted_score']:.2f}/10) based on weighted evaluation criteria.\n\n"

        output += "**Next Steps:**\n"
        output += "1. Approve team composition and budget\n"
        output += "2. Initiate hiring/redeployment process\n"
        output += "3. Set up product launch infrastructure\n"
        output += "4. Define success metrics and milestones\n"

        output_file = self.outputs_dir / "team_composition_analysis.md"
        with open(output_file, 'w') as f:
            f.write(output)

        print(f"✅ Analysis saved to: {output_file}")
        return output_file

    def run(self):
        """Execute the complete workflow"""
        print("\n" + "👥" * 40)
        print("  TEAM COMPOSITION OPTIMIZATION WORKFLOW")
        print("👥" * 40)

        results, winner = self.analyze_options()
        self.generate_analysis_report(results, winner)

        self.print_header("WORKFLOW COMPLETE")
        print("✅ Analysis complete!")
        print(f"✅ Reports saved to: {self.outputs_dir}")
        print(f"\n🎯 Recommendation: {winner['option']['name']}")
        print(f"   Monthly Cost: ${winner['monthly_cost']:,.0f}")
        print(f"   Timeline: {winner['total_time_weeks']} weeks total")


if __name__ == "__main__":
    workflow = TeamCompositionWorkflow()
    workflow.run()
