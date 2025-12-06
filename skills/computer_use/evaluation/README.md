# Evaluation Framework for Computer Use Automations

This directory contains tools and guidelines for evaluating whether Computer Use is right for your task and how to measure your automation's reliability.

## Contents

- [`decision_tree.md`](decision_tree.md) - Is Computer Use right for your task?
- Guidelines for measuring automation reliability

## Key Metrics

When evaluating Computer Use automations, track these metrics:

| Metric | Description | Target |
|--------|-------------|--------|
| **Action Success Rate** | % of individual actions that succeed | > 95% |
| **Workflow Completion Rate** | % of full workflows that complete | > 90% |
| **Verification Accuracy** | % of verifications that correctly identify state | > 98% |
| **Recovery Rate** | % of failures recovered via retry/fallback | > 80% |
| **Human Escalation Rate** | % of runs requiring human intervention | < 10% |
| **Mean Time to Complete** | Average workflow duration | Varies by task |

## Quick Assessment Checklist

Before building an automation, answer these questions:

### Task Suitability

- [ ] No good API exists for this task
- [ ] The task is currently done manually by a human
- [ ] The UI is relatively stable (doesn't change weekly)
- [ ] The task takes at least 5 minutes manually
- [ ] The task runs at least weekly (worth automating)

### Technical Feasibility

- [ ] I can capture screenshots of the target application
- [ ] I can execute mouse/keyboard actions
- [ ] The UI elements are visually distinguishable
- [ ] Loading states are predictable
- [ ] Error states are detectable

### ROI Estimation

Calculate potential savings:

```
Manual time per run:     ___ minutes
Runs per month:          ___
Total monthly time:      ___ hours

Development time:        ___ hours
Maintenance (monthly):   ___ hours

Break-even point:        ___ months
```

If break-even is < 3 months, likely worth automating.

## Reliability Testing

Test your automation against these scenarios:

### Happy Path
- [ ] Complete workflow works end-to-end
- [ ] All verifications pass
- [ ] Data extracted correctly

### Error Handling
- [ ] Network timeout during workflow
- [ ] Element temporarily obscured
- [ ] Unexpected popup/modal
- [ ] Page loaded slowly
- [ ] Session expired mid-workflow

### Edge Cases
- [ ] Empty data (no results to process)
- [ ] Large data (pagination, scrolling)
- [ ] Special characters in input
- [ ] Different screen resolutions

## Logging Best Practices

Log these for debugging:

1. **Screenshots at each step** - Essential for debugging
2. **Action timestamps** - Track performance
3. **Verification results** - Including confidence scores
4. **Error details** - Full context for failures
5. **Recovery attempts** - What was tried

Example log entry:
```json
{
  "timestamp": "2024-01-15T10:30:45Z",
  "step": "click_submit",
  "action": "click",
  "target": "Submit button",
  "result": "success",
  "verification": {
    "expected": "confirmation page",
    "verified": true,
    "confidence": 0.95
  },
  "duration_ms": 1250,
  "screenshot_path": "logs/step_5.png"
}
```

## Continuous Monitoring

For production automations:

1. **Track success rate over time** - Detect degradation
2. **Alert on repeated failures** - Quick response
3. **Review escalations weekly** - Improve automation
4. **Update for UI changes** - Proactive maintenance
