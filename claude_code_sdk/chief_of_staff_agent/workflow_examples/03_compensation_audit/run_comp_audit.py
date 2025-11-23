#!/usr/bin/env python3
"""
Competitive Compensation Audit Workflow

Analyzes employee compensation against market benchmarks to identify
flight risks and calculate retention budget requirements.
"""

import csv
import sys
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any


# Market benchmarks (from hiring_costs.csv + inflation)
MARKET_BENCHMARKS = {
    ('Backend Engineer', 'Senior'): {'salary': 200000, 'equity': 0.15},
    ('Backend Engineer', 'Mid'): {'salary': 160000, 'equity': 0.12},
    ('Backend Engineer', 'Junior'): {'salary': 120000, 'equity': 0.10},
    ('Frontend Engineer', 'Senior'): {'salary': 190000, 'equity': 0.15},
    ('Frontend Engineer', 'Mid'): {'salary': 150000, 'equity': 0.12},
    ('Frontend Engineer', 'Junior'): {'salary': 115000, 'equity': 0.10},
    ('DevOps Engineer', 'Senior'): {'salary': 205000, 'equity': 0.16},
    ('DevOps Engineer', 'Mid'): {'salary': 165000, 'equity': 0.13},
    ('ML Engineer', 'Senior'): {'salary': 210000, 'equity': 0.18},
    ('ML Engineer', 'Mid'): {'salary': 175000, 'equity': 0.15},
    ('Engineering Manager', 'Manager'): {'salary': 215000, 'equity': 0.25},
    ('Product Manager', 'Senior'): {'salary': 185000, 'equity': 0.18},
    ('Product Manager', 'Mid'): {'salary': 150000, 'equity': 0.14},
    ('Designer', 'Senior'): {'salary': 170000, 'equity': 0.14},
    ('Designer', 'Mid'): {'salary': 140000, 'equity': 0.11},
    ('Data Scientist', 'Senior'): {'salary': 190000, 'equity': 0.17},
    ('Data Scientist', 'Mid'): {'salary': 165000, 'equity': 0.14},
}


def calculate_flight_risk(gap_pct, months_since_raise, performance, is_critical):
    """
    Calculate flight risk based on multiple factors.

    Returns: (risk_level, risk_score, risk_factors)
    """
    risk_score = 0
    risk_factors = []

    # Salary gap impact
    if gap_pct < -15:  # 15% below market
        risk_score += 40
        risk_factors.append(f"Significantly underpaid ({gap_pct:.1f}% below market)")
    elif gap_pct < -10:
        risk_score += 25
        risk_factors.append(f"Below market ({gap_pct:.1f}%)")
    elif gap_pct < -5:
        risk_score += 10
        risk_factors.append(f"Slightly below market ({gap_pct:.1f}%)")

    # Time since last raise
    if months_since_raise > 18:
        risk_score += 20
        risk_factors.append(f"No raise in {months_since_raise} months")
    elif months_since_raise > 12:
        risk_score += 10
        risk_factors.append(f"No raise in {months_since_raise} months")

    # High performer bonus risk
    if performance in ['Outstanding', 'Exceeds']:
        risk_score += 15
        risk_factors.append(f"{performance} performer - high market demand")

    # Critical role multiplier
    if is_critical and risk_score > 0:
        risk_score = min(100, risk_score * 1.3)
        risk_factors.append("Critical role - high replacement cost")

    # Determine risk level
    if risk_score >= 60:
        risk_level = "HIGH"
    elif risk_score >= 35:
        risk_level = "MODERATE"
    elif risk_score >= 15:
        risk_level = "LOW"
    else:
        risk_level = "MINIMAL"

    return risk_level, int(risk_score), risk_factors


class CompensationAuditWorkflow:
    def __init__(self, employees_file="sample_data/current_employees.csv"):
        self.workflow_dir = Path(__file__).parent
        self.employees_file = self.workflow_dir / employees_file
        self.outputs_dir = self.workflow_dir / "outputs"
        self.outputs_dir.mkdir(exist_ok=True)

        self.employees = []
        self.audit_results = []

    def print_header(self, title):
        """Print formatted section header"""
        print("\n" + "=" * 80)
        print(f"  {title}")
        print("=" * 80 + "\n")

    def load_employees(self):
        """Load employee data from CSV"""
        self.print_header("Loading Employee Data")

        with open(self.employees_file, 'r') as f:
            reader = csv.DictReader(f)
            self.employees = list(reader)

        print(f"✅ Loaded {len(self.employees)} employees from {self.employees_file.name}")

        # Print summary stats
        roles = {}
        for emp in self.employees:
            role = emp['role']
            roles[role] = roles.get(role, 0) + 1

        print(f"\n📊 Team Composition:")
        for role, count in sorted(roles.items()):
            print(f"   • {role}: {count}")

        return self.employees

    def analyze_compensation_gaps(self):
        """Compare current compensation against market benchmarks"""
        self.print_header("Analyzing Compensation Gaps")

        print("Comparing against market benchmarks...\n")

        for emp in self.employees:
            name = emp['name']
            role = emp['role']
            level = emp['level']
            current_salary = float(emp['current_salary'])
            current_equity = float(emp['equity_pct'])
            years_at_company = float(emp['years_at_company'])
            months_since_raise = int(emp['months_since_last_raise'])
            performance = emp['performance_rating']
            is_critical = emp['is_critical'].lower() == 'yes'
            location = emp['location']

            # Get market benchmark
            benchmark_key = (role, level)
            if benchmark_key in MARKET_BENCHMARKS:
                market_data = MARKET_BENCHMARKS[benchmark_key]
                market_salary = market_data['salary']
                market_equity = market_data['equity']
            else:
                # Default estimate for missing roles
                market_salary = current_salary * 1.1
                market_equity = current_equity

            # Calculate gaps
            salary_gap = current_salary - market_salary
            salary_gap_pct = (salary_gap / market_salary) * 100
            equity_gap = current_equity - market_equity
            equity_gap_pct = (equity_gap / market_equity) * 100 if market_equity > 0 else 0

            # Calculate flight risk
            risk_level, risk_score, risk_factors = calculate_flight_risk(
                salary_gap_pct, months_since_raise, performance, is_critical
            )

            # Calculate recommended adjustment
            if salary_gap_pct < -15:
                # Bring to market immediately
                recommended_salary = market_salary
            elif salary_gap_pct < -10:
                # Bring to 95% of market
                recommended_salary = market_salary * 0.95
            elif salary_gap_pct < -5:
                # Bring to 90% of market
                recommended_salary = market_salary * 0.90
            else:
                # No immediate adjustment needed
                recommended_salary = current_salary

            adjustment_amount = recommended_salary - current_salary
            adjustment_pct = (adjustment_amount / current_salary) * 100 if current_salary > 0 else 0

            result = {
                'name': name,
                'role': role,
                'level': level,
                'current_salary': current_salary,
                'market_salary': market_salary,
                'salary_gap': salary_gap,
                'salary_gap_pct': salary_gap_pct,
                'current_equity': current_equity,
                'market_equity': market_equity,
                'equity_gap_pct': equity_gap_pct,
                'years_at_company': years_at_company,
                'months_since_raise': months_since_raise,
                'performance': performance,
                'is_critical': is_critical,
                'location': location,
                'risk_level': risk_level,
                'risk_score': risk_score,
                'risk_factors': risk_factors,
                'recommended_salary': recommended_salary,
                'adjustment_amount': adjustment_amount,
                'adjustment_pct': adjustment_pct
            }

            self.audit_results.append(result)

            # Print quick summary
            emoji = "🔴" if risk_level == "HIGH" else "🟡" if risk_level == "MODERATE" else "🟢"
            gap_indicator = "⬇️" if salary_gap_pct < -5 else "➡️" if abs(salary_gap_pct) <= 5 else "⬆️"

            print(f"{emoji} {name:<25} {gap_indicator} Gap: {salary_gap_pct:>6.1f}%  Risk: {risk_level}")

        # Sort by risk score (highest first)
        self.audit_results.sort(key=lambda x: x['risk_score'], reverse=True)

        print(f"\n✅ Analyzed compensation for all {len(self.audit_results)} employees")
        return self.audit_results

    def generate_gaps_report(self):
        """Generate CSV with all compensation gaps"""
        self.print_header("Generating Compensation Gaps Report")

        output_file = self.outputs_dir / "compensation_gaps.csv"

        with open(output_file, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow([
                'Name', 'Role', 'Level', 'Current Salary', 'Market Salary', 'Gap ($)', 'Gap (%)',
                'Current Equity %', 'Market Equity %', 'Years at Company', 'Months Since Raise',
                'Performance', 'Is Critical', 'Risk Level', 'Risk Score',
                'Recommended Salary', 'Adjustment ($)', 'Adjustment (%)', 'Location'
            ])

            for result in self.audit_results:
                writer.writerow([
                    result['name'],
                    result['role'],
                    result['level'],
                    f"${result['current_salary']:,.0f}",
                    f"${result['market_salary']:,.0f}",
                    f"${result['salary_gap']:,.0f}",
                    f"{result['salary_gap_pct']:.1f}%",
                    f"{result['current_equity']:.2f}%",
                    f"{result['market_equity']:.2f}%",
                    result['years_at_company'],
                    result['months_since_raise'],
                    result['performance'],
                    'Yes' if result['is_critical'] else 'No',
                    result['risk_level'],
                    result['risk_score'],
                    f"${result['recommended_salary']:,.0f}",
                    f"${result['adjustment_amount']:,.0f}",
                    f"{result['adjustment_pct']:.1f}%",
                    result['location']
                ])

        print(f"✅ Compensation gaps saved to: {output_file}")
        return output_file

    def generate_flight_risk_report(self):
        """Generate report focused on high flight risk employees"""
        self.print_header("Generating Flight Risk Report")

        # Filter for meaningful risk
        at_risk = [r for r in self.audit_results if r['risk_level'] in ['HIGH', 'MODERATE']]

        output = f"""# Employee Flight Risk Report
**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M')}
**Total Employees:** {len(self.employees)}
**At-Risk Employees:** {len(at_risk)}

---

## Executive Summary

This report identifies employees at risk of leaving due to below-market compensation.
Taking proactive action now is significantly more cost-effective than replacement hiring.

**Risk Distribution:**
"""

        risk_counts = {}
        for r in self.audit_results:
            level = r['risk_level']
            risk_counts[level] = risk_counts.get(level, 0) + 1

        for level in ['HIGH', 'MODERATE', 'LOW', 'MINIMAL']:
            count = risk_counts.get(level, 0)
            pct = (count / len(self.audit_results)) * 100
            emoji = "🔴" if level == "HIGH" else "🟡" if level == "MODERATE" else "🟢" if level == "LOW" else "⚪"
            output += f"- {emoji} **{level}:** {count} employees ({pct:.1f}%)\n"

        output += "\n---\n\n## High-Priority Actions Required\n\n"

        high_risk = [r for r in self.audit_results if r['risk_level'] == 'HIGH']
        if high_risk:
            output += f"### 🔴 {len(high_risk)} High-Risk Employees (Immediate Action Required)\n\n"

            for result in high_risk:
                output += f"#### {result['name']} - {result['role']} ({result['level']})\n\n"
                output += f"**Risk Score:** {result['risk_score']}/100 ({result['risk_level']})\n\n"
                output += f"**Current Situation:**\n"
                output += f"- Current Salary: ${result['current_salary']:,.0f}\n"
                output += f"- Market Rate: ${result['market_salary']:,.0f}\n"
                output += f"- Gap: {result['salary_gap_pct']:.1f}% below market\n"
                output += f"- Tenure: {result['years_at_company']:.1f} years\n"
                output += f"- Last Raise: {result['months_since_raise']} months ago\n"
                output += f"- Performance: {result['performance']}\n"
                output += f"- Critical Role: {'Yes' if result['is_critical'] else 'No'}\n\n"

                output += f"**Risk Factors:**\n"
                for factor in result['risk_factors']:
                    output += f"- {factor}\n"

                output += f"\n**Recommended Action:**\n"
                output += f"- Salary Adjustment: ${result['current_salary']:,.0f} → ${result['recommended_salary']:,.0f}\n"
                output += f"- Increase: ${result['adjustment_amount']:,.0f} ({result['adjustment_pct']:.1f}%)\n"
                output += f"- **Timeline: Within 2 weeks**\n\n"

                replacement_cost = result['market_salary'] * 0.15 + 5000 + (result['market_salary'] * 0.25)
                output += f"**Cost of Losing This Employee:**\n"
                output += f"- Recruiting fee: ${result['market_salary'] * 0.15:,.0f}\n"
                output += f"- Onboarding: $5,000\n"
                output += f"- Lost productivity (3 months): ${result['market_salary'] * 0.25:,.0f}\n"
                output += f"- **Total: ${replacement_cost:,.0f}**\n"
                output += f"- **Retention ROI: {replacement_cost / result['adjustment_amount']:.1f}x** (saving vs. replacement)\n\n"

                output += "---\n\n"

        moderate_risk = [r for r in self.audit_results if r['risk_level'] == 'MODERATE']
        if moderate_risk:
            output += f"### 🟡 {len(moderate_risk)} Moderate-Risk Employees (Address Within Quarter)\n\n"

            for result in moderate_risk:
                output += f"**{result['name']}** - {result['role']} ({result['level']})\n"
                output += f"- Gap: {result['salary_gap_pct']:.1f}% below market\n"
                output += f"- Recommended Adjustment: ${result['adjustment_amount']:,.0f} ({result['adjustment_pct']:.1f}%)\n"
                output += f"- Risk Factors: {', '.join(result['risk_factors'][:2])}\n\n"

        output += "---\n\n## Budget Impact Analysis\n\n"

        # Calculate total retention budget
        total_high_risk_adj = sum(r['adjustment_amount'] for r in high_risk)
        total_moderate_risk_adj = sum(r['adjustment_amount'] for r in moderate_risk)
        total_all_adj = sum(r['adjustment_amount'] for r in self.audit_results if r['adjustment_amount'] > 0)

        output += f"### Retention Budget Scenarios\n\n"
        output += f"**Scenario 1: Address High-Risk Only (Immediate)**\n"
        output += f"- Employees: {len(high_risk)}\n"
        output += f"- Total Annual Cost: ${total_high_risk_adj:,.0f}\n"
        output += f"- Monthly Burn Impact: ${total_high_risk_adj / 12:,.0f}\n\n"

        output += f"**Scenario 2: Address High + Moderate Risk (This Quarter)**\n"
        output += f"- Employees: {len(high_risk) + len(moderate_risk)}\n"
        output += f"- Total Annual Cost: ${total_high_risk_adj + total_moderate_risk_adj:,.0f}\n"
        output += f"- Monthly Burn Impact: ${(total_high_risk_adj + total_moderate_risk_adj) / 12:,.0f}\n\n"

        output += f"**Scenario 3: Bring All to Market (Full Audit)**\n"
        output += f"- Employees: {sum(1 for r in self.audit_results if r['adjustment_amount'] > 0)}\n"
        output += f"- Total Annual Cost: ${total_all_adj:,.0f}\n"
        output += f"- Monthly Burn Impact: ${total_all_adj / 12:,.0f}\n\n"

        output += "---\n\n## Next Steps\n\n"
        output += "1. **This Week:**\n"
        output += "   - Review and approve retention budget\n"
        output += "   - Schedule 1:1s with high-risk employees\n"
        output += "   - Prepare offer letters with adjustments\n\n"

        output += "2. **Within 2 Weeks:**\n"
        output += "   - Communicate adjustments to high-risk employees\n"
        output += "   - Process compensation changes in payroll\n"
        output += "   - Document decisions and rationale\n\n"

        output += "3. **This Quarter:**\n"
        output += "   - Address moderate-risk employees\n"
        output += "   - Establish regular market benchmarking cadence\n"
        output += "   - Update compensation philosophy documentation\n\n"

        output_file = self.outputs_dir / "flight_risk_report.md"
        with open(output_file, 'w') as f:
            f.write(output)

        print(f"✅ Flight risk report saved to: {output_file}")
        print(f"\n📊 Key Findings:")
        print(f"   • {len(high_risk)} high-risk employees")
        print(f"   • ${total_high_risk_adj:,.0f} to retain high-risk employees")
        print(f"   • ${total_all_adj:,.0f} to bring all employees to market")

        return output_file

    def generate_retention_strategy(self):
        """Generate executive retention strategy document"""
        self.print_header("Generating Retention Strategy")

        # Calculate metrics
        high_risk = [r for r in self.audit_results if r['risk_level'] == 'HIGH']
        moderate_risk = [r for r in self.audit_results if r['risk_level'] == 'MODERATE']

        total_high_adj = sum(r['adjustment_amount'] for r in high_risk)
        total_moderate_adj = sum(r['adjustment_amount'] for r in moderate_risk)

        # Prioritize by risk score and criticality
        priority_list = sorted(
            [r for r in self.audit_results if r['adjustment_amount'] > 0],
            key=lambda x: (x['is_critical'], x['risk_score']),
            reverse=True
        )

        output = f"""# Employee Retention Strategy
**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M')}

---

## Strategic Recommendation

**RECOMMENDED APPROACH:** Phased retention program targeting high-risk employees first,
followed by broader market alignment.

### Phase 1: Immediate (Next 2 Weeks)
**Target:** {len(high_risk)} high-risk employees
**Budget:** ${total_high_adj:,.0f} annual / ${total_high_adj/12:,.0f} monthly

Focus on employees with highest flight risk scores, particularly those in critical roles.

### Phase 2: Quarterly (Next 3 Months)
**Target:** {len(moderate_risk)} moderate-risk employees
**Budget:** ${total_moderate_adj:,.0f} annual / ${total_moderate_adj/12:,.0f} monthly

Broader market alignment for employees below market but not at immediate risk.

---

## Prioritized Action List

"""

        for i, emp in enumerate(priority_list[:15], 1):  # Top 15
            priority = "🔴 URGENT" if emp['risk_level'] == 'HIGH' else "🟡 SOON" if emp['risk_level'] == 'MODERATE' else "🟢 MONITOR"
            critical = " [CRITICAL ROLE]" if emp['is_critical'] else ""

            output += f"### {i}. {emp['name']}{critical}\n"
            output += f"**Priority:** {priority} | **Risk Score:** {emp['risk_score']}/100\n\n"
            output += f"- Role: {emp['role']} ({emp['level']})\n"
            output += f"- Current: ${emp['current_salary']:,.0f} → Recommended: ${emp['recommended_salary']:,.0f}\n"
            output += f"- Adjustment: ${emp['adjustment_amount']:,.0f} ({emp['adjustment_pct']:.1f}%)\n"
            output += f"- Key Risk: {emp['risk_factors'][0] if emp['risk_factors'] else 'Market gap'}\n\n"

        output += "\n---\n\n## Budget Summary\n\n"
        output += f"**Total Retention Investment:** ${total_high_adj + total_moderate_adj:,.0f}/year\n\n"
        output += f"**ROI Analysis:**\n"

        # Calculate replacement costs
        replacement_cost_high = sum(r['market_salary'] * 0.50 for r in high_risk)  # 50% of salary as replacement cost
        replacement_cost_all = sum(r['market_salary'] * 0.50 for r in high_risk + moderate_risk)

        output += f"- Cost of losing high-risk employees: ${replacement_cost_high:,.0f}\n"
        output += f"- Cost to retain high-risk employees: ${total_high_adj:,.0f}\n"
        output += f"- **Savings:** ${replacement_cost_high - total_high_adj:,.0f}\n"
        output += f"- **ROI:** {replacement_cost_high / total_high_adj:.1f}x return on retention investment\n\n"

        output += "---\n\n## Implementation Guidelines\n\n"
        output += "### Communication Approach\n\n"
        output += "**For Proactive Adjustments:**\n"
        output += '- "We recently completed a market compensation review..."\n'
        output += '- "Your contributions have been exceptional..."\n'
        output += '- "We want to ensure your compensation reflects your impact and market value..."\n\n'

        output += "**Key Messages:**\n"
        output += "- Emphasize company commitment to fair compensation\n"
        output += "- Reinforce individual contributions and value\n"
        output += "- Set expectations for future review cadence (annual)\n"
        output += "- Keep conversations private and individual\n\n"

        output += "### Risk Mitigation\n\n"
        output += "**If budget constraints exist:**\n"
        output += "1. Focus only on critical roles + high performers\n"
        output += "2. Use equity refreshes to supplement cash\n"
        output += "3. Stagger adjustments across Q1 and Q2\n"
        output += "4. Be transparent about timeline with employees\n\n"

        output += "**Prevent future inequities:**\n"
        output += "- Establish annual compensation review cycle\n"
        output += "- Track market data quarterly\n"
        output += "- Build retention budget into annual planning\n"
        output += "- Monitor voluntary attrition as leading indicator\n\n"

        output_file = self.outputs_dir / "retention_strategy.md"
        with open(output_file, 'w') as f:
            f.write(output)

        print(f"✅ Retention strategy saved to: {output_file}")
        return output_file

    def run(self):
        """Execute the complete workflow"""
        print("\n" + "💰" * 40)
        print("  COMPETITIVE COMPENSATION AUDIT WORKFLOW")
        print("💰" * 40)

        # Run workflow steps
        self.load_employees()
        self.analyze_compensation_gaps()
        self.generate_gaps_report()
        self.generate_flight_risk_report()
        self.generate_retention_strategy()

        self.print_header("WORKFLOW COMPLETE")

        print("✅ All analysis complete!")
        print(f"✅ Reports saved to: {self.outputs_dir}\n")

        print("📄 Generated files:")
        print("  • compensation_gaps.csv - Detailed gap analysis")
        print("  • flight_risk_report.md - High-priority retention actions")
        print("  • retention_strategy.md - Phased retention plan")

        # Quick summary
        high_risk = sum(1 for r in self.audit_results if r['risk_level'] == 'HIGH')
        total_adj = sum(r['adjustment_amount'] for r in self.audit_results if r['risk_level'] == 'HIGH')

        print(f"\n🎯 Key Metrics:")
        print(f"   • {high_risk} employees at HIGH flight risk")
        print(f"   • ${total_adj:,.0f} required to retain high-risk employees")
        print(f"   • Action required within 2 weeks")


if __name__ == "__main__":
    workflow = CompensationAuditWorkflow()
    workflow.run()
