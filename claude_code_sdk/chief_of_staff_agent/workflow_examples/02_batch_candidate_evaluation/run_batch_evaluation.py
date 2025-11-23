#!/usr/bin/env python3
"""
High-Volume Candidate Evaluation Workflow

Processes multiple candidates through the talent scoring system
to enable data-driven hiring decisions at scale.
"""

import csv
import json
import sys
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any


# Import the talent scorer logic (we'll replicate it here for independence)
def calculate_education_score(education: str) -> float:
    """Score education level (0-10 scale)"""
    education = education.lower()
    if "phd" in education or "doctorate" in education:
        return 10
    elif "masters" in education or "ms" in education or "mba" in education:
        return 8
    elif "bachelors" in education or "bs" in education or "ba" in education:
        return 6
    else:
        return 4


def calculate_experience_score(years: float) -> float:
    """
    Score years of experience (0-10 scale)
    Peaks at around 8 years - not strictly linear
    """
    if years < 1:
        return 2
    elif years < 2:
        return 4
    elif years < 4:
        return 6
    elif years <= 8:
        return 8 + (years - 4) * 0.5  # Peak at 8 years = 10 points
    elif years <= 12:
        return 10 - (years - 8) * 0.25  # Slight decline after 8
    else:
        return 9 - (years - 12) * 0.1  # Overqualified risk


def score_candidate(candidate: Dict[str, Any], budget_salary: int = 200000) -> Dict[str, Any]:
    """
    Score a candidate across multiple dimensions.

    Returns dict with score, recommendation, and risk factors.
    """
    # Extract candidate data
    name = candidate.get('name', 'Unknown')
    years = float(candidate.get('years_experience', 0))
    tech_match = float(candidate.get('tech_match', 0))
    has_startup = candidate.get('startup_experience', 'no').lower() == 'yes'
    education = candidate.get('education', 'bachelors')
    culture_fit = float(candidate.get('culture_fit', 0))
    salary_expectation = float(candidate.get('salary_expectation', 0))
    notice_weeks = float(candidate.get('notice_period_weeks', 0))

    # Calculate component scores
    tech_score = tech_match / 10  # Convert 0-100 to 0-10
    experience_score = calculate_experience_score(years)
    startup_score = 10 if has_startup else 5
    education_score = calculate_education_score(education)
    culture_score = culture_fit / 10  # Convert 0-100 to 0-10

    # Salary alignment (penalize if over budget)
    salary_ratio = salary_expectation / budget_salary
    if salary_ratio <= 1.0:
        salary_score = 10
    elif salary_ratio <= 1.1:
        salary_score = 8
    elif salary_ratio <= 1.2:
        salary_score = 6
    else:
        salary_score = 10 - (salary_ratio - 1.0) * 10  # Significant penalty
        salary_score = max(0, salary_score)

    # Weighted total score
    weights = {
        'technical': 0.30,
        'experience': 0.20,
        'startup': 0.15,
        'education': 0.10,
        'culture': 0.15,
        'salary': 0.10
    }

    weighted_score = (
        tech_score * weights['technical'] +
        experience_score * weights['experience'] +
        startup_score * weights['startup'] +
        education_score * weights['education'] +
        culture_score * weights['culture'] +
        salary_score * weights['salary']
    )

    # Convert to 0-100 scale
    final_score = weighted_score * 10

    # Determine recommendation
    if final_score >= 85:
        recommendation = "STRONG HIRE"
    elif final_score >= 75:
        recommendation = "HIRE"
    elif final_score >= 65:
        recommendation = "MAYBE"
    elif final_score >= 55:
        recommendation = "WEAK"
    else:
        recommendation = "NO HIRE"

    # Identify risk factors
    risks = []
    if tech_match < 70:
        risks.append(f"Technical gap (skill match only {tech_match}%)")
    if years < 2:
        risks.append(f"Limited experience ({years} years)")
    if years > 15:
        risks.append(f"Potential overqualification ({years} years)")
    if not has_startup:
        risks.append("No startup experience")
    if salary_ratio > 1.2:
        risks.append(f"Salary significantly over budget (+{(salary_ratio-1)*100:.0f}%)")
    elif salary_ratio > 1.1:
        risks.append(f"Salary slightly over budget (+{(salary_ratio-1)*100:.0f}%)")
    if notice_weeks > 8:
        risks.append(f"Long notice period ({notice_weeks} weeks)")
    if culture_fit < 75:
        risks.append(f"Lower culture fit score ({culture_fit}%)")

    # Identify strengths
    strengths = []
    if tech_match >= 90:
        strengths.append(f"Exceptional technical skills ({tech_match}%)")
    if culture_fit >= 90:
        strengths.append(f"Outstanding culture fit ({culture_fit}%)")
    if has_startup and years >= 5:
        strengths.append("Experienced startup operator")
    if notice_weeks <= 2:
        strengths.append(f"Can start quickly ({notice_weeks} weeks)")
    if salary_ratio <= 0.9:
        strengths.append("Below budget (good value)")

    return {
        'name': name,
        'overall_score': round(final_score, 1),
        'recommendation': recommendation,
        'component_scores': {
            'technical_skills': round(tech_score, 1),
            'experience': round(experience_score, 1),
            'startup_fit': round(startup_score, 1),
            'education': round(education_score, 1),
            'culture_fit': round(culture_score, 1),
            'salary_alignment': round(salary_score, 1)
        },
        'risks': risks,
        'strengths': strengths,
        'details': {
            'years_experience': years,
            'tech_match': tech_match,
            'startup_experience': has_startup,
            'education': education,
            'culture_fit': culture_fit,
            'salary_expectation': salary_expectation,
            'notice_period': notice_weeks,
            'current_company': candidate.get('current_company', 'Unknown'),
            'location': candidate.get('location', 'Unknown'),
            'notes': candidate.get('notes', '')
        }
    }


class BatchCandidateEvaluationWorkflow:
    def __init__(self, candidates_file="sample_data/candidates.csv", budget_salary=200000):
        self.workflow_dir = Path(__file__).parent
        self.candidates_file = self.workflow_dir / candidates_file
        self.budget_salary = budget_salary
        self.outputs_dir = self.workflow_dir / "outputs"
        self.outputs_dir.mkdir(exist_ok=True)

        self.candidates = []
        self.scored_candidates = []

    def print_header(self, title):
        """Print formatted section header"""
        print("\n" + "=" * 80)
        print(f"  {title}")
        print("=" * 80 + "\n")

    def load_candidates(self):
        """Load candidates from CSV file"""
        self.print_header("Loading Candidate Data")

        with open(self.candidates_file, 'r') as f:
            reader = csv.DictReader(f)
            self.candidates = list(reader)

        print(f"✅ Loaded {len(self.candidates)} candidates from {self.candidates_file.name}")
        print(f"📊 Budget salary: ${self.budget_salary:,}")
        return self.candidates

    def score_all_candidates(self):
        """Score all candidates and rank them"""
        self.print_header("Scoring All Candidates")

        print("Processing candidates...\n")

        for candidate in self.candidates:
            scored = score_candidate(candidate, self.budget_salary)
            self.scored_candidates.append(scored)

            # Print quick summary
            emoji = "🟢" if scored['recommendation'] in ['STRONG HIRE', 'HIRE'] else "🟡" if scored['recommendation'] == 'MAYBE' else "🔴"
            print(f"{emoji} {scored['name']:<25} Score: {scored['overall_score']:>5.1f}/100  [{scored['recommendation']}]")

        # Sort by score (highest first)
        self.scored_candidates.sort(key=lambda x: x['overall_score'], reverse=True)

        print(f"\n✅ Scored all {len(self.scored_candidates)} candidates")
        return self.scored_candidates

    def generate_rankings_report(self):
        """Generate CSV with all candidates ranked"""
        self.print_header("Generating Rankings Report")

        output_file = self.outputs_dir / "candidate_rankings.csv"

        with open(output_file, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow([
                'Rank', 'Name', 'Overall Score', 'Recommendation',
                'Tech Score', 'Experience Score', 'Startup Score',
                'Education Score', 'Culture Score', 'Salary Score',
                'Current Company', 'Location', 'Salary Expectation',
                'Notice (weeks)', 'Risk Count', 'Strength Count'
            ])

            for rank, candidate in enumerate(self.scored_candidates, 1):
                writer.writerow([
                    rank,
                    candidate['name'],
                    candidate['overall_score'],
                    candidate['recommendation'],
                    candidate['component_scores']['technical_skills'],
                    candidate['component_scores']['experience'],
                    candidate['component_scores']['startup_fit'],
                    candidate['component_scores']['education'],
                    candidate['component_scores']['culture_fit'],
                    candidate['component_scores']['salary_alignment'],
                    candidate['details']['current_company'],
                    candidate['details']['location'],
                    candidate['details']['salary_expectation'],
                    candidate['details']['notice_period'],
                    len(candidate['risks']),
                    len(candidate['strengths'])
                ])

        print(f"✅ Rankings saved to: {output_file}")
        return output_file

    def generate_detailed_analysis(self):
        """Generate detailed markdown analysis"""
        self.print_header("Generating Detailed Analysis")

        output = f"""# Candidate Evaluation Analysis
**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M')}
**Total Candidates:** {len(self.scored_candidates)}
**Budget Salary:** ${self.budget_salary:,}

---

## Summary Statistics

**Recommendation Breakdown:**
"""
        # Count recommendations
        rec_counts = {}
        for candidate in self.scored_candidates:
            rec = candidate['recommendation']
            rec_counts[rec] = rec_counts.get(rec, 0) + 1

        for rec, count in sorted(rec_counts.items()):
            pct = (count / len(self.scored_candidates)) * 100
            output += f"- **{rec}:** {count} candidates ({pct:.1f}%)\n"

        # Average scores
        avg_score = sum(c['overall_score'] for c in self.scored_candidates) / len(self.scored_candidates)
        output += f"\n**Average Score:** {avg_score:.1f}/100\n"

        output += f"\n---\n\n## Top 10 Candidates\n\n"

        for rank, candidate in enumerate(self.scored_candidates[:10], 1):
            output += f"### {rank}. {candidate['name']} - {candidate['overall_score']:.1f}/100 [{candidate['recommendation']}]\n\n"

            # Details
            output += f"**Current Role:** {candidate['details']['current_company']} | {candidate['details']['location']}\n\n"
            output += f"**Experience:** {candidate['details']['years_experience']} years | "
            output += f"**Education:** {candidate['details']['education'].title()}\n\n"
            output += f"**Salary Expectation:** ${candidate['details']['salary_expectation']:,} | "
            output += f"**Notice Period:** {candidate['details']['notice_period']} weeks\n\n"

            # Component scores
            output += f"**Component Scores:**\n"
            for component, score in candidate['component_scores'].items():
                output += f"- {component.replace('_', ' ').title()}: {score}/10\n"

            # Strengths
            if candidate['strengths']:
                output += f"\n**Strengths:**\n"
                for strength in candidate['strengths']:
                    output += f"- ✅ {strength}\n"

            # Risks
            if candidate['risks']:
                output += f"\n**Risks:**\n"
                for risk in candidate['risks']:
                    output += f"- ⚠️  {risk}\n"

            # Notes
            if candidate['details']['notes']:
                output += f"\n**Notes:** {candidate['details']['notes']}\n"

            output += "\n---\n\n"

        output_file = self.outputs_dir / "candidate_analysis.md"
        with open(output_file, 'w') as f:
            f.write(output)

        print(f"✅ Detailed analysis saved to: {output_file}")
        return output_file

    def generate_shortlist_recommendation(self, shortlist_size=5):
        """Generate shortlist with hiring recommendation"""
        self.print_header(f"Generating Top {shortlist_size} Shortlist")

        shortlist = self.scored_candidates[:shortlist_size]

        output = f"""# Hiring Shortlist Recommendation
**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M')}
**Shortlist Size:** {shortlist_size} candidates
**Budget:** ${self.budget_salary:,} per hire

---

## Executive Summary

Based on evaluation of {len(self.scored_candidates)} candidates, we recommend focusing on the following {shortlist_size} for final interviews and offers:

"""

        total_cost = 0
        for rank, candidate in enumerate(shortlist, 1):
            output += f"{rank}. **{candidate['name']}** - {candidate['overall_score']:.1f}/100 [{candidate['recommendation']}]\n"
            total_cost += candidate['details']['salary_expectation']

        avg_salary = total_cost / shortlist_size
        output += f"\n**Average Salary Expectation:** ${avg_salary:,.0f}\n"
        output += f"**Total Annual Cost (if all hired):** ${total_cost:,.0f}\n\n"

        if avg_salary > self.budget_salary:
            over_pct = ((avg_salary / self.budget_salary) - 1) * 100
            output += f"⚠️  **Note:** Shortlist average is {over_pct:.1f}% over budget. Consider:\n"
            output += f"- Negotiating salary ranges\n"
            output += f"- Adjusting equity compensation\n"
            output += f"- Including lower-salary candidates from rankings\n\n"
        else:
            under_pct = (1 - (avg_salary / self.budget_salary)) * 100
            output += f"✅ **Budget Status:** Shortlist average is {under_pct:.1f}% under budget\n\n"

        output += "---\n\n## Detailed Shortlist\n\n"

        for rank, candidate in enumerate(shortlist, 1):
            output += f"### {rank}. {candidate['name']}\n\n"
            output += f"**Score:** {candidate['overall_score']:.1f}/100 | **Recommendation:** {candidate['recommendation']}\n\n"
            output += f"**Profile:**\n"
            output += f"- Current: {candidate['details']['current_company']} ({candidate['details']['location']})\n"
            output += f"- Experience: {candidate['details']['years_experience']} years\n"
            output += f"- Education: {candidate['details']['education'].title()}\n"
            output += f"- Startup Experience: {'Yes' if candidate['details']['startup_experience'] else 'No'}\n"
            output += f"- Salary: ${candidate['details']['salary_expectation']:,}\n"
            output += f"- Notice: {candidate['details']['notice_period']} weeks\n\n"

            output += f"**Why This Candidate:**\n"
            if candidate['strengths']:
                for strength in candidate['strengths']:
                    output += f"- {strength}\n"
            else:
                output += f"- Solid all-around candidate with no major weaknesses\n"

            if candidate['risks']:
                output += f"\n**Considerations:**\n"
                for risk in candidate['risks']:
                    output += f"- {risk}\n"

            output += f"\n**Interviewing Notes:**\n{candidate['details']['notes']}\n\n"
            output += "---\n\n"

        output += "## Next Steps\n\n"
        output += "1. **This Week:**\n"
        output += "   - Send final interview invitations to shortlisted candidates\n"
        output += "   - Schedule onsite/final technical interviews\n"
        output += "   - Prepare hiring team on evaluation criteria\n\n"

        output += "2. **Interview Process (2-3 weeks):**\n"
        output += "   - Conduct final technical assessments\n"
        output += "   - Team fit interviews\n"
        output += "   - Reference checks for top candidates\n\n"

        output += "3. **Offer Stage:**\n"
        output += "   - Prepare competitive offer packages\n"
        output += "   - Align on equity and benefits\n"
        output += "   - Move quickly on top choices (assume 5-7 day decision window)\n\n"

        output += "## Alternative Candidates\n\n"
        output += "If any shortlisted candidates decline, consider these backup options:\n\n"

        backups = self.scored_candidates[shortlist_size:shortlist_size+3]
        for candidate in backups:
            output += f"- **{candidate['name']}** ({candidate['overall_score']:.1f}/100) - "
            output += f"{candidate['details']['current_company']}, ${candidate['details']['salary_expectation']:,}\n"

        output_file = self.outputs_dir / "shortlist_recommendation.md"
        with open(output_file, 'w') as f:
            f.write(output)

        print(f"✅ Shortlist recommendation saved to: {output_file}")

        # Also save as JSON for programmatic use
        shortlist_json = {
            'generated_at': datetime.now().isoformat(),
            'budget_salary': self.budget_salary,
            'shortlist': shortlist
        }
        json_file = self.outputs_dir / "shortlist.json"
        with open(json_file, 'w') as f:
            json.dump(shortlist_json, f, indent=2)

        print(f"✅ Shortlist JSON saved to: {json_file}")

        return output_file

    def generate_risk_report(self):
        """Generate risk analysis across all candidates"""
        self.print_header("Generating Risk Report")

        # Aggregate risks
        all_risks = {}
        for candidate in self.scored_candidates:
            for risk in candidate['risks']:
                # Extract risk type (before the parenthetical detail)
                risk_type = risk.split('(')[0].strip()
                if risk_type not in all_risks:
                    all_risks[risk_type] = []
                all_risks[risk_type].append(candidate['name'])

        output = f"""# Candidate Pool Risk Analysis
**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M')}
**Total Candidates:** {len(self.scored_candidates)}

---

## Risk Factor Summary

This report identifies common risk factors across the candidate pool
to inform hiring strategy and risk mitigation.

"""

        # Sort risks by frequency
        sorted_risks = sorted(all_risks.items(), key=lambda x: len(x[1]), reverse=True)

        for risk_type, candidates in sorted_risks:
            count = len(candidates)
            pct = (count / len(self.scored_candidates)) * 100
            output += f"### {risk_type}\n\n"
            output += f"**Affected Candidates:** {count} ({pct:.1f}%)\n\n"
            output += f"**Candidates:**\n"
            for candidate_name in candidates[:10]:  # Show top 10
                output += f"- {candidate_name}\n"
            if len(candidates) > 10:
                output += f"- ...and {len(candidates) - 10} more\n"
            output += "\n"

        output += "---\n\n## Recommendations\n\n"

        # Generate recommendations based on common risks
        if "No startup experience" in all_risks and len(all_risks["No startup experience"]) > 5:
            output += "**⚠️  Many candidates lack startup experience:**\n"
            output += "- Consider stronger onboarding for startup culture\n"
            output += "- Look for adaptability and learning agility in interviews\n"
            output += "- Provide mentorship from existing startup-experienced team\n\n"

        if "Salary significantly over budget" in all_risks or "Salary slightly over budget" in all_risks:
            output += "**💰 Salary expectations above budget:**\n"
            output += "- Market rates may have increased - consider budget adjustment\n"
            output += "- Emphasize equity and growth potential in offers\n"
            output += "- Be prepared to negotiate or lose top candidates\n\n"

        if "Long notice period" in all_risks and len(all_risks["Long notice period"]) > 3:
            output += "**⏰ Long notice periods delaying start dates:**\n"
            output += "- Start recruiting process earlier\n"
            output += "- Consider signing bonuses to offset extended notice\n"
            output += "- Maintain candidate engagement during notice period\n\n"

        output_file = self.outputs_dir / "risk_report.md"
        with open(output_file, 'w') as f:
            f.write(output)

        print(f"✅ Risk report saved to: {output_file}")
        return output_file

    def run(self):
        """Execute the complete workflow"""
        print("\n" + "👥" * 40)
        print("  HIGH-VOLUME CANDIDATE EVALUATION WORKFLOW")
        print("👥" * 40)

        # Run workflow steps
        self.load_candidates()
        self.score_all_candidates()
        self.generate_rankings_report()
        self.generate_detailed_analysis()
        self.generate_shortlist_recommendation(shortlist_size=5)
        self.generate_risk_report()

        self.print_header("WORKFLOW COMPLETE")

        print("✅ All analysis complete!")
        print(f"✅ Reports saved to: {self.outputs_dir}\n")

        print("📄 Generated files:")
        print("  • candidate_rankings.csv - Full ranked list")
        print("  • candidate_analysis.md - Detailed top 10 analysis")
        print("  • shortlist_recommendation.md - Top 5 with hiring strategy")
        print("  • shortlist.json - Programmatic access to shortlist")
        print("  • risk_report.md - Risk analysis across pool")

        # Print quick summary
        print("\n🎯 Quick Summary:")
        print(f"   Total Candidates: {len(self.scored_candidates)}")

        strong_hires = sum(1 for c in self.scored_candidates if c['recommendation'] == 'STRONG HIRE')
        hires = sum(1 for c in self.scored_candidates if c['recommendation'] == 'HIRE')
        print(f"   Strong Hires: {strong_hires}")
        print(f"   Hires: {hires}")
        print(f"   Quality Pool: {strong_hires + hires} candidates worth pursuing")

        print(f"\n   Top Candidate: {self.scored_candidates[0]['name']} ({self.scored_candidates[0]['overall_score']:.1f}/100)")


if __name__ == "__main__":
    # Allow custom budget via command line
    budget = 200000
    if len(sys.argv) > 1:
        budget = int(sys.argv[1])

    workflow = BatchCandidateEvaluationWorkflow(budget_salary=budget)
    workflow.run()
